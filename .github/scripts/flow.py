"""돈 흐름: 묶음(미국주식, 반도체, 코인, 코스피 등)마다 거래대금이 평소(지난 20거래일 평균)의 몇 배인지와 1주 등락,
공포·환희 지수, 김치 프리미엄을 모아 flow.json으로 저장합니다. (GitHub Actions에서 1시간마다 실행)
쓰는 법: python3 flow.py <묶음 목록 flow-groups.json> <저장할 flow.json>   (저장할 파일이 이미 있으면 어제 순위와 비교하는 데 씀)"""
import json, re, sys, time, urllib.request, urllib.parse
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
