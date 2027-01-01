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
    try: OUT[name] = {"ok": True, "v": fn()}
    except Exception as e: OUT[name] = {"ok": False, "e": repr(e)[:300]}
    print(name, json.dumps(OUT[name], ensure_ascii=False)[:300], flush=True)
t("naver kospi price full", lambda: json.loads(get("https://m.stock.naver.com/api/index/KOSPI/price?pageSize=3&page=1")))
t("naver kospi basic full", lambda: json.loads(get("https://m.stock.naver.com/api/index/KOSPI/basic")))
t("naver kospi integration", lambda: get("https://m.stock.naver.com/api/index/KOSPI/integration")[:1500])
t("naver api.stock index price", lambda: get("https://api.stock.naver.com/index/KOSPI/price?pageSize=3&page=1")[:1200])
t("naver sise_index_day", lambda: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", get("https://finance.naver.com/sise/sise_index_day.naver?code=KOSPI&page=1", raw=True).decode("euc-kr", "replace")))[:900])
def dep():
    h = get("https://finance.naver.com/sise/sise_deposit.naver", raw=True)
    s = h.decode("utf-8", "replace")
    i = s.find("예탁금"); apis = sorted(set(re.findall(r'https?://[a-zA-Z0-9./_-]*(?:api|deposit)[a-zA-Z0-9./_?=&-]*', s)))[:25]
    nd = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', s, re.S)
    return {"len": len(s), "idx": i, "around": re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s[max(0, i - 200):i + 1500])) if i >= 0 else "", "apis": apis, "next": (nd.group(1)[:1500] if nd else None), "scripts": re.findall(r'src="([^"]+\.js[^"]*)"', s)[:12]}
t("naver deposit page", dep)
for u in ["https://m.stock.naver.com/api/domestic/market/deposit", "https://m.stock.naver.com/api/market/deposit", "https://api.stock.naver.com/domestic/market/deposit?pageSize=10&page=1", "https://m.stock.naver.com/front-api/domestic/market/trend/deposit?pageSize=10&page=1", "https://finance.naver.com/sise/sise_deposit.nhn"]:
    t("try " + u, lambda u=u: get(u)[:500])
for s in ["^VKOSPI", "^KSVKOSPI", "VKOSPI.KS", "^KS200"]:
    t("yahoo " + s, lambda s=s: json.loads(get("https://query1.finance.yahoo.com/v8/finance/chart/" + urllib.request.quote(s) + "?range=1mo&interval=1d"))["chart"]["result"][0]["meta"].get("regularMarketPrice"))
t("investing vkospi", lambda: get("https://api.investing.com/api/financialdata/historical/1020990?start-date=2026-12-01&end-date=2026-12-31&time-frame=Daily&add-missing-rows=false", head={"domain-id": "kr"})[:400])
def far(u):
    s = get(u); rows = re.findall(r"<tr[^>]*>(.*?)</tr>", s, re.S); cl = lambda r: [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", c)).strip() for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", r, re.S)]
    R = [cl(r) for r in rows]; R = [r for r in R if r]
    return {"len": len(s), "title": re.findall(r"<title>(.*?)</title>", s)[:1], "rows": len(R), "head": R[:2], "tail": R[-6:]}
t("farside btc parsed", lambda: far("https://farside.co.uk/btc/"))
t("yahoo meta SPY", lambda: {k: v for k, v in json.loads(get("https://query1.finance.yahoo.com/v8/finance/chart/SPY?range=5d&interval=1d"))["chart"]["result"][0]["meta"].items() if k in ("currentTradingPeriod", "regularMarketTime", "exchangeTimezoneName", "regularMarketVolume", "gmtoffset")})
t("yahoo meta KS", lambda: {k: v for k, v in json.loads(get("https://query1.finance.yahoo.com/v8/finance/chart/069500.KS?range=5d&interval=1d"))["chart"]["result"][0]["meta"].items() if k in ("currentTradingPeriod", "regularMarketTime", "exchangeTimezoneName", "regularMarketVolume", "gmtoffset")})
t("kofia", lambda: get("https://freesis.kofia.or.kr/meta/getMetaDataList.do", '{"dmSearch":{"tmpV40":"1000000","tmpV41":"1","tmpV1":"D","tmpV45":"20261201","tmpV46":"20261231","OBJ_NM":"STATSCU0100000060BO"}}', {"Content-Type": "application/json; charset=UTF-8", "Referer": "https://freesis.kofia.or.kr/stat/FreeSIS.do?parentDivId=MSIS10000000000000&serviceId=STATSCU0100000060"})[:900])
os.makedirs("d/flow", exist_ok=True)
json.dump(OUT, open("d/flow/probe2.json", "w"), ensure_ascii=False, indent=1)
