"""돈 흐름: 묶음(미국주식, 반도체, 코인, 코스피 등)마다 거래대금이 평소(지난 20거래일 평균)의 몇 배인지와 1주 등락,
공포·환희 지수, 김치 프리미엄을 모아 flow.json으로 저장합니다. (GitHub Actions에서 1시간마다 실행)
쓰는 법: python3 flow.py <묶음 목록 flow-groups.json> <저장할 flow.json>   (저장할 파일이 이미 있으면 어제 순위와 비교하는 데 씀)"""
import io, json, re, sys, time, urllib.error, urllib.request, urllib.parse, zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, timedelta

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
KST = timezone(timedelta(hours=9))
NOW = time.time()


def get(url, data=None, head=None, tries=2):
    h = {"User-Agent": UA, "Accept": "*/*", "Accept-Language": "ko,en;q=0.8"}
    h.update(head or {})
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data, h), timeout=25) as r:
                return r.read().decode("utf-8", "replace")
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(1.5)


def safe(fn, name, errs):
    try:
        return fn()
    except Exception as e:
        errs.append(f"{name}: {repr(e)[:120]}")
        return None


def yahoo(sym):
    """하루 단위 종가와 거래량 석 달 치. 돌려주는 것: [(현지 날짜, 종가, 거래량)], 통화, (정규장 시작, 끝), 지금 가격"""
    j = json.loads(get("https://query1.finance.yahoo.com/v8/finance/chart/" + urllib.parse.quote(sym) + "?range=3mo&interval=1d"))["chart"]["result"][0]
    m, q = j["meta"], j["indicators"]["quote"][0]
    off = m.get("gmtoffset", 0)
    rows = []
    for t, c, v in zip(j["timestamp"], q["close"], q["volume"]):
        if c is None or v is None:
            continue
        rows.append((datetime.fromtimestamp(t + off, timezone.utc).strftime("%Y-%m-%d"), float(c), float(v)))
    reg = (m.get("currentTradingPeriod") or {}).get("regular") or {}
    return {"rows": rows, "cur": m.get("currency"), "reg": (reg.get("start", 0), reg.get("end", 0)), "off": off, "px": m.get("regularMarketPrice")}


def ticker_stat(y, fx):
    """한 종목의 (가장 최근 장의 거래대금 USD, 평소 거래대금 USD, 1주 등락 %, 그 장의 날짜, 장중인지)"""
    rows = y["rows"]
    if len(rows) < 16:
        return None
    k = fx if y["cur"] == "KRW" else 1.0
    dv = [c * v * k for _, c, v in rows]
    s, e = y["reg"]
    today = datetime.fromtimestamp(NOW + y["off"], timezone.utc).strftime("%Y-%m-%d")
    live = rows[-1][0] == today and s <= NOW < e
    last, base_rows = dv[-1], dv[-21:-1]
    if live:
        frac = (NOW - s) / max(1, e - s)
        if frac < 0.12:  # 장 초반에는 어림이 너무 흔들려서 지난 장을 씀
            live, last, base_rows, rows = False, dv[-2], dv[-22:-2], rows[:-1]
        else:
            last = dv[-1] / frac
    base = sum(base_rows) / len(base_rows) if base_rows else 0
    if not base > 0:
        return None
    w = (rows[-1][1] / rows[-6][1] - 1) * 100 if len(rows) >= 6 else None
    return last, base, w, rows[-1][0], live


def coingecko(cid):
    j = json.loads(get(f"https://api.coingecko.com/api/v3/coins/{cid}/market_chart?vs_currency=usd&days=30&interval=daily"))
    v, p = [x[1] for x in j["total_volumes"]], [x[1] for x in j["prices"]]
    base = v[-21:-1]
    return v[-1], sum(base) / len(base), (p[-1] / p[-8] - 1) * 100


def rsi(cl, n=14):
    g = l = 0.0
    for i in range(1, n + 1):
        d = cl[i] - cl[i - 1]
        g, l = g + max(d, 0), l + max(-d, 0)
    g, l = g / n, l / n
    for i in range(n + 1, len(cl)):
        d = cl[i] - cl[i - 1]
        g, l = (g * (n - 1) + max(d, 0)) / n, (l * (n - 1) + max(-d, 0)) / n
    return 100 - 100 / (1 + g / l) if l else 100.0


# ---------- 알트시즌 지수 ----------
# 시가총액이 큰 알트코인 50개 가운데, 최근 90일 동안 비트코인보다 더 오른 코인의 비율(%). 75 이상이면 알트시즌, 25 이하면 비트시즌이라고 부름(널리 쓰는 정의).
# 목록은 코인게코 시가총액 순위(한 번 호출), 가격은 바이낸스가 공개해 둔 하루봉 자료실(data.binance.vision, 하루 늦게 올라옴)에서 날짜 두 개의 종가만 받음.
# 스테이블코인, 다른 코인을 감싼 것(wrapped·staked), 금 토큰은 빼고, 바이낸스에 없거나 상장 90일이 안 된 코인은 건너뛰고 그다음 순위로 50개를 채움. 하루에 한 번만 새로 계산.
ALT_N, ALT_DAYS = 50, 90
ALT_SKIP = set("""usdt usdc dai usde usds fdusd pyusd tusd usdd busd usd1 rlusd usdtb bfusd usdf usdg usd0 usdx usdy usdp gusd lusd frax eurc eurs eurt susds susde sdai buidl usdt0 usyc ustb ousg
wbtc weth wbnb steth wsteth weeth reth cbbtc cbeth lbtc solvbtc tbtc meth ezeth rseth wbeth jitosol msol bnsol jlp lseth oseth sweth fbtc clbtc enzobtc pumpbtc kbtc ubtc xsolvbtc eeth ethx cmeth
xaut paxg kau btc""".split())
ALT_WRAP = re.compile(r"usd|dollar|wrapped|staked|staking|bridged|restaked|tokenized|binance.peg|\bbtc\b|\beth\b(?!ereum)", re.I)
# 코인게코를 못 받을 때 쓰는 목록(시가총액이 큰 순서로 대강). 평소에는 안 씀
ALT_LIST = """eth xrp bnb sol doge trx ada hype link bch xlm sui avax ltc hbar shib ton xmr dot uni aave pepe tao near etc icp ena ondo kas pol wld apt arb algo atom vet render fil trump sei jup bonk
fet op inj tia stx imx grt zec pengu virtual spx mnt cro qnt s floki pyth ldo crv xtz theta gala sand cake iota flow jasmy ens neo kaia""".split()


def getb(url, tries=2):
    """파일을 그대로 받음. 없는 파일(404)이면 None"""
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, None, {"User-Agent": UA, "Accept": "*/*"}), timeout=20) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (403, 404):
                return None
            if i == tries - 1:
                raise
        except Exception:
            if i == tries - 1:
                raise
        time.sleep(1)


def bclose(market, sym, day):
    """바이낸스 하루봉 자료실에서 그날의 종가. market: 'f'(선물) 또는 's'(현물). 없으면 None"""
    raw = getb("https://data.binance.vision/data/" + ("futures/um" if market == "f" else "spot") + f"/daily/klines/{sym}/1d/{sym}-1d-{day}.zip")
    if not raw:
        return None
    z = zipfile.ZipFile(io.BytesIO(raw))
    for line in z.read(z.namelist()[0]).decode("utf-8", "replace").splitlines():
        c = line.split(",")
        try:
            v = float(c[4])
        except (ValueError, IndexError):
            continue  # 머리글 줄
        if v > 0:
            return v
    return None


def alt_names(errs):
    """시가총액 순서의 알트코인 기호(소문자). 스테이블코인과 감싼 코인은 뺌"""
    try:
        rows = json.loads(get("https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&order=market_cap_desc&per_page=200&page=1&sparkline=false"))
        out = []
        for r in rows:
            sym, name = str(r.get("symbol") or "").lower(), str(r.get("name") or "")
            if not re.fullmatch(r"[a-z0-9]{1,12}", sym) or sym in ALT_SKIP or sym in out or ALT_WRAP.search(name) or ALT_WRAP.search(str(r.get("id") or "").replace("-", " ")):
                continue
            out.append(sym)
        if len(out) >= 60:
            return out, "cg"
        errs.append(f"알트 목록이 너무 짧음({len(out)})")
    except Exception as e:
        errs.append("알트 목록: " + repr(e)[:100])
    return list(ALT_LIST), "list"


def alt_season(old, errs, close=bclose, names=alt_names, now=None):
    """돌려주는 것: {"v": 지수(%), "k": 비트코인보다 더 오른 코인 수, "n": 센 코인 수, "d": 기준일, "w1": 1주 전 지수}. 이미 오늘 것을 계산했으면 그대로 돌려줌"""
    now = NOW if now is None else now
    day = lambda n: datetime.fromtimestamp(now - n * 86400, timezone.utc).strftime("%Y-%m-%d")
    back = lambda d, n: (datetime.strptime(d, "%Y-%m-%d") - timedelta(days=n)).strftime("%Y-%m-%d")
    T = next((day(n) for n in (1, 2, 3) if close("f", "BTCUSDT", day(n))), None)  # 자료실에 올라온 가장 최근 날
    if not T:
        raise ValueError("바이낸스 자료실에서 비트코인 하루봉을 못 받음")
    if old and old.get("d") == T and old.get("n", 0) >= 30:
        return old
    ends = [T, back(T, 7)]  # 오늘 것과 1주 전 것을 같이 계산
    btc = [(close("f", "BTCUSDT", e), close("f", "BTCUSDT", back(e, ALT_DAYS))) for e in ends]
    if not (btc[0][0] and btc[0][1]):
        raise ValueError("비트코인 90일 전 값을 못 받음")
    syms, src = names(errs)

    def one(sym):
        S = sym.upper()
        for market, name in (("f", S + "USDT"), ("f", "1000" + S + "USDT"), ("s", S + "USDT")):
            a = close(market, name, T)
            if not a:
                continue
            b = close(market, name, back(T, ALT_DAYS))
            if not b:
                continue  # 이 시장에서는 상장 90일이 안 됨 → 다른 시장(현물)에서 찾아봄
            a7, b7 = close(market, name, ends[1]), close(market, name, back(ends[1], ALT_DAYS))
            return a / b, (a7 / b7 if a7 and b7 else None)
        return None

    got = []
    for i in range(0, min(len(syms), 140), 35):  # 순위대로 35개씩 받아서 50개가 차면 멈춤
        with ThreadPoolExecutor(8) as ex:
            got += [r for r in ex.map(lambda s: safe(lambda: one(s), "alt " + s, errs), syms[i:i + 35]) if r]
        if len(got) >= ALT_N:
            break
    got = got[:ALT_N]
    if len(got) < 30:
        raise ValueError(f"알트코인 값을 {len(got)}개밖에 못 받음")
    base = btc[0][0] / btc[0][1]
    k = sum(1 for r, _ in got if r > base)
    out = {"v": round(100 * k / len(got)), "k": k, "n": len(got), "d": T, "src": src}
    if btc[1][0] and btc[1][1]:
        b7 = btc[1][0] / btc[1][1]
        w = [r7 for _, r7 in got if r7]
        if len(w) >= 30:
            out["w1"] = round(100 * sum(1 for r7 in w if r7 > b7) / len(w))
    return out


FG_KO = {"extreme fear": "극단적 공포", "fear": "공포", "neutral": "보통", "greed": "탐욕", "extreme greed": "극단적 탐욕"}
num = lambda s: float(re.sub(r"[^\d.\-]", "", s.replace("(", "-").replace(")", "")) or "nan")


def main(groups_path, out_path):
    groups = json.load(open(groups_path, encoding="utf-8"))
    errs = []
    try:
        old = json.load(open(out_path, encoding="utf-8"))
    except Exception:
        old = {}
    syms = sorted({t for g in groups for t in g.get("t", [])} | {"KRW=X", "^VIX", "^KS11"})
    with ThreadPoolExecutor(6) as ex:
        Y = dict(zip(syms, ex.map(lambda s: safe(lambda: yahoo(s), "yahoo " + s, errs), syms)))
    fx_krw = (Y.get("KRW=X") or {}).get("px") or 0
    fx = 1 / fx_krw if fx_krw else 0

    G = []
    for g in groups:
        last = base = 0.0
        ws, days, live = [], [], False
        if g.get("cg"):
            for c in g["cg"]:
                r = safe(lambda: coingecko(c), "coingecko " + c, errs)
                if r:
                    last, base = last + r[0], base + r[1]
                    ws.append(r[2])
                time.sleep(1.2)
            day, live = datetime.fromtimestamp(NOW, KST).strftime("%Y-%m-%d"), True
        else:
            for t in g["t"]:
                st = Y.get(t) and ticker_stat(Y[t], fx)
                if not st:
                    continue
                last, base = last + st[0], base + st[1]
                if st[2] is not None:
                    ws.append(st[2])
                days.append(st[3])
                live = live or st[4]
            day = max(days) if days else ""
        if not base > 0:
            errs.append("묶음 비어 있음: " + g["k"])
            continue
        e = {"k": g["k"], "n": g["n"], "x": round(last / base, 2), "w": round(sum(ws) / len(ws), 1) if ws else None, "d": day, "live": live}
        if g.get("since"):
            e["since"] = g["since"]
        G.append(e)

    # 순위 변화: 가장 최근의 다른 날 순위와 비교
    today = datetime.fromtimestamp(NOW, KST).strftime("%Y-%m-%d")
    hist = {d: v for d, v in (old.get("h") or {}).items() if d >= (datetime.fromtimestamp(NOW, KST) - timedelta(days=9)).strftime("%Y-%m-%d")}
    hist[today] = {e["k"]: e["x"] for e in G}
    prev = [d for d in sorted(hist) if d < today]
    if prev:
        p = hist[prev[-1]]
        pr = {k: i for i, k in enumerate(sorted(p, key=lambda k: -p[k]))}
        for i, e in enumerate(sorted(G, key=lambda e: -e["x"])):
            if e["k"] in pr:
                e["r"] = pr[e["k"]] - i

    out = {"at": int(NOW * 1000), "g": G, "h": hist}

    # 미국: CNN 공포탐욕지수와 변동성지수(VIX)
    def cnn():
        f = json.loads(get("https://production.dataviz.cnn.io/index/fearandgreed/graphdata", head={"Referer": "https://edition.cnn.com/", "Origin": "https://edition.cnn.com"}))["fear_and_greed"]
        return {"v": round(f["score"]), "l": FG_KO.get(str(f["rating"]).lower(), f["rating"]), "w1": round(f["previous_1_week"])}
    us = {"fg": safe(cnn, "cnn", errs)}
    v = Y.get("^VIX")
    if v and len(v["rows"]) > 1:
        us["vix"] = {"v": round(v["rows"][-1][1], 1), "c": round(v["rows"][-1][1] - v["rows"][-2][1], 1)}
    out["us"] = us

    # 코인: 공포탐욕지수, 스테이블코인 총량, 비트코인 현물 ETF 순유입
    def fng():
        d = json.loads(get("https://api.alternative.me/fng/?limit=8"))["data"]
        return {"v": int(d[0]["value"]), "l": FG_KO.get(d[0]["value_classification"].lower(), d[0]["value_classification"]), "w1": int(d[-1]["value"])}
    def stable():
        j = json.loads(get("https://stablecoins.llama.fi/stablecoincharts/all"))
        a, b = j[-1]["totalCirculatingUSD"]["peggedUSD"], j[-8]["totalCirculatingUSD"]["peggedUSD"]
        return {"v": round((a / b - 1) * 100, 2), "tot": round(a / 1e9, 1)}
    def etf():
        s = get("https://farside.co.uk/btc/")
        R = []
        for r in re.findall(r"<tr[^>]*>(.*?)</tr>", s, re.S):
            c = [re.sub(r"&nbsp;|\s+", " ", re.sub(r"<[^>]+>", "", x)).strip() for x in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", r, re.S)]
            if len(c) > 3 and re.match(r"\d{1,2} \w{3} \d{4}$", c[0]) and re.search(r"\d", c[-1]):
                R.append((datetime.strptime(c[0], "%d %b %Y").strftime("%Y-%m-%d"), num(c[-1])))
        R = [x for x in R if x[1] == x[1]]
        while len(R) > 1 and R[-1][1] == 0:  # 아직 집계가 안 된 마지막 날(0으로 나옴)은 뺌
            R.pop()
        if not R:
            raise ValueError("표를 못 읽음")
        return {"v": round(R[-1][1], 1), "d": R[-1][0], "s5": round(sum(x[1] for x in R[-5:]), 1)}
    out["co"] = {"fg": safe(fng, "fng", errs), "st": safe(stable, "stable", errs), "etf": safe(etf, "farside", errs)}
    old_alt = (old.get("co") or {}).get("alt")
    alt = safe(lambda: alt_season(old_alt, errs), "alt", errs) or old_alt  # 못 구하면 지난번 값을 그대로 둠(기준일이 같이 들어 있음)
    if alt:
        out["co"]["alt"] = alt

    # 한국: 코스피 과열도(RSI), 오늘 거래대금, 개인·외국인·기관 순매수
    kr = {}
    k = Y.get("^KS11")
    if k and len(k["rows"]) > 20:
        kr["rsi"] = round(rsi([c for _, c, _ in k["rows"]]))
    def naver():
        j = json.loads(get("https://m.stock.naver.com/api/index/KOSPI/integration"))
        tv = next((num(x["value"]) for x in j.get("totalInfos", []) if x.get("code") == "accumulatedTradingValue"), None)
        d = j.get("dealTrendInfo") or {}
        return {"tv": round(tv / 1e6, 1) if tv else None, "d": (lambda b: b[:4] + "-" + b[4:6] + "-" + b[6:8] if len(b) == 8 else b)(str(d.get("bizdate") or "")), "p": num(d.get("personalValue", "")), "f": num(d.get("foreignValue", "")), "i": num(d.get("institutionalValue", ""))}
    n = safe(naver, "naver", errs)
    if n:
        kr.update(n)
    out["kr"] = kr

    # 김치 프리미엄: 업비트 비트코인 원화 값 ÷ (코인베이스 달러 값 × 환율) - 1
    def kimp():
        up = json.loads(get("https://api.upbit.com/v1/ticker?markets=KRW-BTC"))[0]["trade_price"]
        cb = float(json.loads(get("https://api.coinbase.com/v2/prices/BTC-USD/spot"))["data"]["amount"])
        if not fx_krw:
            raise ValueError("환율 없음")
        return round((up / (cb * fx_krw) - 1) * 100, 2)
    out["kimp"] = safe(kimp, "kimp", errs)
    if errs:
        out["err"] = errs[:12]
    if len(G) < max(5, len(groups) // 2):
        print("묶음을 절반도 못 받아서 저장하지 않음", errs)
        sys.exit(1)
    json.dump(out, open(out_path, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(json.dumps({k: v for k, v in out.items() if k != "h"}, ensure_ascii=False)[:3000])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
