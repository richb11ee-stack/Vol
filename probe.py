"""돈 흐름 숫자를 어디서 받을 수 있는지 하나씩 받아 보고 적어 둠"""
import json, re, time, urllib.request, os
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
def get(url, data=None, head=None, raw=False):
    h = {"User-Agent": UA, "Accept": "*/*", "Accept-Language": "ko,en;q=0.8"}
    h.update(head or {})
    if data is not None and not isinstance(data, bytes): data = data.encode()
    with urllib.request.urlopen(urllib.request.Request(url, data, h), timeout=25) as r:
        b = r.read()
    return b if raw else b.decode("utf-8", "replace")
OUT = {}
def t(name, fn):
    a = time.time()
    try: OUT[name] = {"ok": True, "v": fn(), "s": round(time.time() - a, 2)}
    except Exception as e: OUT[name] = {"ok": False, "e": repr(e)[:300], "s": round(time.time() - a, 2)}
    print(name, json.dumps(OUT[name], ensure_ascii=False)[:400], flush=True)
def ych(sym, rng="3mo"):
    j = json.loads(get("https://query1.finance.yahoo.com/v8/finance/chart/" + urllib.request.quote(sym) + "?range=" + rng + "&interval=1d"))["chart"]["result"][0]
    q = j["indicators"]["quote"][0]; ts = j["timestamp"]
    return {"n": len(ts), "last": [ts[-1], q["close"][-1], q["volume"][-1]], "prev": [ts[-2], q["close"][-2], q["volume"][-2]], "cur": j["meta"].get("currency"), "state": j["meta"].get("marketState"), "rmp": j["meta"].get("regularMarketPrice")}
for s in ["SPY", "QQQ", "SMH", "GLD", "SLV", "USO", "CPER", "TLT", "IWM", "FXI", "URA", "BOTZ", "QTUM", "ITA", "CIBR", "XLE", "XLV", "LIT", "ARKX", "MAGS", "AIQ", "^VIX", "^KS11", "^KQ11", "069500.KS", "BTC-USD", "ETH-USD", "KRW=X", "005930.KS", "IBIT", "NVDA", "IONQ"]:
    t("yahoo " + s, lambda s=s: ych(s))
t("fng coin", lambda: json.loads(get("https://api.alternative.me/fng/?limit=3"))["data"])
def cnn():
    j = json.loads(get("https://production.dataviz.cnn.io/index/fearandgreed/graphdata", head={"Referer": "https://edition.cnn.com/", "Origin": "https://edition.cnn.com"}))
    return {k: (v if not isinstance(v, dict) else {a: b for a, b in v.items() if a != "data"}) for k, v in j.items()} if isinstance(j, dict) else str(j)[:300]
t("fng cnn", cnn)
def llama():
    j = json.loads(get("https://stablecoins.llama.fi/stablecoincharts/all"))
    return [[x["date"], x["totalCirculatingUSD"].get("peggedUSD")] for x in j[-9:]]
t("stable llama", llama)
t("upbit", lambda: json.loads(get("https://api.upbit.com/v1/ticker?markets=KRW-BTC"))[0]["trade_price"])
t("bithumb", lambda: json.loads(get("https://api.bithumb.com/public/ticker/BTC_KRW"))["data"]["closing_price"])
t("coingecko global", lambda: {k: v for k, v in json.loads(get("https://api.coingecko.com/api/v3/global"))["data"].items() if k in ("market_cap_change_percentage_24h_usd",)} )
t("coingecko vol", lambda: [x for x in json.loads(get("https://api.coingecko.com/api/v3/coins/bitcoin/market_chart?vs_currency=usd&days=5&interval=daily"))["total_volumes"]])
t("naver kospi price", lambda: get("https://m.stock.naver.com/api/index/KOSPI/price?pageSize=5&page=1")[:900])
t("naver kospi basic", lambda: get("https://m.stock.naver.com/api/index/KOSPI/basic")[:700])
t("naver vkospi", lambda: get("https://m.stock.naver.com/api/index/VKOSPI/basic")[:500])
def dep():
    h = get("https://finance.naver.com/sise/sise_deposit.naver", raw=True).decode("euc-kr", "replace")
    rows = re.findall(r'<td class="date">\s*([\d.]+)\s*</td>(.*?)</tr>', h, re.S)
    return [[d, re.findall(r'>\s*([\-\d,]+)\s*<', r)[:6]] for d, r in rows[:6]] or h[:300]
t("naver deposit", dep)
def krx(bld, **kw):
    d = "&".join(f"{k}={v}" for k, v in dict(bld=bld, locale="ko_KR", **kw).items())
    return get("http://data.krx.co.kr/comm/bldAttendant/getJsonData.cmd", d, {"Referer": "http://data.krx.co.kr/contents/MDC/MDI/mdiLoader/index.cmd", "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8", "X-Requested-With": "XMLHttpRequest"})[:700]
t("krx index", lambda: krx("dbms/MDC/STAT/standard/MDCSTAT00101", idxIndMidclssCd="02", trdDd=time.strftime("%Y%m%d", time.gmtime(time.time() - 2 * 86400)), share=2, money=3, csvxls_isNo="false"))
t("farside", lambda: re.sub(r"\s+", " ", get("https://farside.co.uk/bitcoin-etf-flow-all-data/"))[:300])
t("farside btc", lambda: re.sub(r"\s+", " ", get("https://farside.co.uk/btc/"))[:300])
t("ici", lambda: get("https://www.ici.org/research/stats/flows")[:200])
t("coinglass etf", lambda: get("https://open-api.coinglass.com/public/v2/bitcoin_etf_flow")[:300] if False else get("https://api.coinglass.com/api/etf/bitcoin/flow-history")[:300])
t("sosovalue", lambda: get("https://api.sosovalue.xyz/openapi/v2/etf/historicalInflowChart", '{"type":"us-btc-spot"}', {"Content-Type": "application/json"})[:300])
os.makedirs("d/flow", exist_ok=True)
json.dump(OUT, open("d/flow/probe.json", "w"), ensure_ascii=False, indent=1)
