"""미국 경제지표가 발표되면 공식 자료에서 숫자를 읽어 results.json에 저장합니다. (GitHub Actions에서 실행)"""
import csv, io, json, re, subprocess, sys, time, urllib.request
from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
from html import unescape
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York")
AUTO = ("CPI", "PPI", "PCE", "NFP", "JOLTS", "RETAIL", "ISMM", "ISMS", "FOMC")
MONTHS = "january february march april may june july august september october november december".split()
# 이름: (세인트루이스 연은 코드, 노동부 코드)
SERIES = {"cpi": ("CPIAUCNS", "CUUR0000SA0"), "cpi_m": ("CPIAUCSL", "CUSR0000SA0"), "core": ("CPILFENS", "CUUR0000SA0L1E"),
          "ppi": ("PPIFID", "WPUFD4"), "ppi_m": ("PPIFIS", "WPSFD4"), "jobs": ("PAYEMS", "CES0000000001"),
          "unemp": ("UNRATE", "LNS14000000"), "jolts": ("JTSJOL", "JTS000000000000000JOL"), "retail": ("RSAFS", None),
          "pce": ("PCEPI", None), "pce_core": ("PCEPILFE", None), "gdp": ("A191RL1Q225SBEA", None)}
NEED = {"CPI": ("cpi", "cpi_m", "core"), "PPI": ("ppi", "ppi_m"), "NFP": ("jobs", "unemp"), "JOLTS": ("jolts",),
        "RETAIL": ("retail",), "PCE": ("pce", "pce_core")}


def get(url, data=None):
    head = {"User-Agent": "Mozilla/5.0 (compatible; vol-results/1.0; +https://github.com/richb11ee-stack/Vol)"}
    if data:
        data, head["Content-Type"] = json.dumps(data).encode(), "application/json"
    with urllib.request.urlopen(urllib.request.Request(url, data, head), timeout=25) as r:
        return r.read().decode("utf-8", "replace")


def text(url):
    s = re.sub(r"(?s)<(script|style).*?</\1>", " ", get(url))
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", s))).replace("\u2011", "-").replace("\u2013", "-")


def fred(name):
    """{(년, 월): 값}"""
    rows = list(csv.reader(io.StringIO(get("https://fred.stlouisfed.org/graph/fredgraph.csv?id=" + SERIES[name][0]))))
    if len(rows) < 3 or len(rows[0]) != 2:
        raise ValueError("FRED 형식이 다름")
    return {(int(d[:4]), int(d[5:7])): Decimal(v) for d, v in rows[1:] if v not in ("", ".")}


def bls(names):
    year = datetime.now(NY).year
    j = json.loads(get("https://api.bls.gov/publicAPI/v1/timeseries/data/",
                       {"seriesid": [SERIES[n][1] for n in names], "startyear": str(year - 2), "endyear": str(year)}))
    if j.get("status") != "REQUEST_SUCCEEDED":
        raise ValueError("노동부: " + "; ".join(j.get("message", []))[:120])
    got = {}
    for s in j["Results"]["series"]:
        name = next(n for n in names if SERIES[n][1] == s["seriesID"])
        got[name] = {(int(d["year"]), int(d["period"][1:])): Decimal(d["value"].replace(",", ""))
                     for d in s["data"] if re.fullmatch(r"M(0\d|1[0-2])", d["period"]) and re.fullmatch(r"-?[\d.,]+", d["value"])}
    return got


back = lambda ym, n: divmod(ym[0] * 12 + ym[1] - 1 - n, 12)
back = (lambda f: lambda ym, n: (f(ym, n)[0], f(ym, n)[1] + 1))(back)
r1 = lambda x: Decimal(x).quantize(Decimal("0.1"), ROUND_HALF_UP) + 0
way = lambda a, b: 0 if b is None else (a > b) - (a < b)


def pct(s, ym, n):
    a, b = s.get(ym), s.get(back(ym, n))
    return r1((a / b - 1) * 100) if a and b else None


def row(label, a, b, fmt):
    return [label, fmt(a), None if b is None else fmt(b), way(a, b)]


plain = lambda x: f"{x}%"
signed = lambda x: f"{'+' if x > 0 else ''}{x}%"


def people(k):
    """천 명 단위를 '+14만 4천 명'처럼"""
    n = abs(int(k))
    t = " ".join(p for p in (f"{n // 10}만" if n >= 10 else "", f"{n % 10}천" if n % 10 else "") if p)
    return f"{'-' if k < 0 else '+'}{t} 명" if n else "변화 없음"


def stats(code, ym, only=None):
    """정부 통계. 아직 이번 달 숫자가 없으면 None"""
    names, s, errs = NEED[code], None, []
    ways = ([lambda: bls(names)] if SERIES[names[0]][1] else []) + [lambda: {n: fred(n) for n in names}]
    for i, f in enumerate(ways):
        if only is not None and i != only:
            continue
        try:
            got = f()
            if all(ym in got.get(n, {}) for n in names):
                s = got
                break
        except Exception as e:
            errs.append(str(e)[:120])
    if not s:
        if errs:
            print("  ", code, errs)
        return None
    p = back(ym, 1)
    if code in ("CPI", "PPI"):
        a, m = code.lower(), code.lower() + "_m"
        out = [row("1년 전보다", pct(s[a], ym, 12), pct(s[a], p, 12), plain), row("지난달보다", pct(s[m], ym, 1), pct(s[m], p, 1), signed)]
        if code == "CPI":
            out.append(row("근원 (1년 전보다)", pct(s["core"], ym, 12), pct(s["core"], p, 12), plain))
        return out
    if code == "PCE":
        return [row(l, pct(s[n], ym, 12), pct(s[n], p, 12), plain) for l, n in (("PCE 물가", "pce"), ("근원 PCE", "pce_core"))]
    if code == "RETAIL":
        return [row("지난달보다", pct(s["retail"], ym, 1), pct(s["retail"], p, 1), signed)]
    if code == "JOLTS":
        return [row("구인 건수", s["jolts"][ym], s["jolts"].get(p), lambda x: f"{(x / 10).quantize(Decimal(1), ROUND_HALF_UP)}만 건")]
    j = s["jobs"]
    return [row("일자리", j[ym] - j[p], j[p] - j[back(p, 1)], people), row("실업률", s["unemp"][ym], s["unemp"].get(p), lambda x: f"{r1(x)}%")]


def gdp(old):
    """GDP가 새로 나왔거나 바뀌었을 때만 한 줄"""
    s = fred("gdp")
    ym = max(s)
    label, val = f"{(ym[1] + 2) // 3}분기 GDP", r1(s[ym])
    last = next((v for r in old for v in r[3] if r[1] == "PCE" and "GDP" in v[0]), None)
    if last and last[0] == label:
        prev = Decimal(last[1].rstrip("%"))
        return None if prev == val else row(label, val, prev, plain)
    q = s.get(back(ym, 3))
    return row(label, val, r1(q) if q is not None else None, plain)


def ism(code, ym):
    kind, path = ("Manufacturing", "pmi") if code == "ISMM" else ("Services", "services")
    month = MONTHS[ym[1] - 1]
    title = rf"{kind} PMI\W{{0,6}}at (\d\d(?:\.\d)?)\s?%"
    issue = rf"{month} {ym[0]} ISM"
    try:
        t = text(f"https://www.ismworld.org/supply-management-news-and-reports/reports/ism-pmi-reports/{path}/{month}/")
        if re.search(issue, t, re.I):
            m = re.search(title, t) or re.search(rf"{kind} PMI\W{{0,6}}registered (\d\d(?:\.\d)?) percent", t)
            q = re.search(rf"{kind} PMI\W{{1,8}}(\d\d\.\d) (\d\d\.\d) [-+]?\d", t)
            if m and (not q or q[1] == m[1]):
                a = Decimal(m[1])
                return [row("지수", a, Decimal(q[2]) if q else None, str)]
    except Exception as e:
        print("  ", code, "ISM", str(e)[:120])
    try:
        t = text("https://www.prnewswire.com/news/institute-for-supply-management/")
        m = re.search(title + rf"\W{{1,4}}{issue}", t, re.I)
        if m:
            return [row("지수", Decimal(m[1]), None, str)]
    except Exception as e:
        print("  ", code, "PRN", str(e)[:120])
    return None


def frac(s):
    """'4-1/4' -> 4.25"""
    m = re.fullmatch(r"(\d+)(?:-(\d)/(\d))?", s)
    return Decimal(m[1]) + (Decimal(m[2]) / Decimal(m[3]) if m[2] else 0)


def fomc(day):
    t = text(f"https://www.federalreserve.gov/newsevents/pressreleases/monetary{day:%Y%m%d}a.htm")
    n, step = r"(\d+(?:-\d/\d)?)", r"(\d/\d|\d+(?:-\d/\d)?)"
    m = re.search(rf"(raise|lower|maintain|keep)[^.]{{0,40}}?target range for the federal funds rate (?:at |by {step} percentage points?,? to |to ){n} to {n} percent", t)
    if not m:
        return None
    lo, hi = frac(m[3]), frac(m[4])
    d = {"raise": 1, "lower": -1}.get(m[1], 0)
    step = Decimal(0)
    if d and m[2]:
        step = Decimal(m[2][0]) / Decimal(m[2][2]) if re.fullmatch(r"\d/\d", m[2]) else frac(m[2])
    f = lambda a, b: f"{a:.2f}~{b:.2f}%"
    return [["기준금리", f(lo, hi), f(lo - d * step, hi - d * step), d]], (f"{step.normalize()}%p " + ("올림" if d > 0 else "내림")) if d else "그대로"


def fomc_safe(day):
    try:
        return fomc(day)
    except Exception as e:
        print("   FOMC", str(e)[:120])
        return None


def months(note, day):
    """'12월치' -> 자료의 (년, 월)"""
    m = int(re.match(r"(\d+)월치", note)[1])
    return day.year - (m > day.month), m


def read(code, note, ms, old):
    """[기간, 값들] 또는 None"""
    day = datetime.fromtimestamp(ms / 1000, NY)
    if code == "FOMC":
        r = fomc_safe(day)
        return r and [r[1], r[0]]
    ym = months(note, day)
    v = ism(code, ym) if code.startswith("ISM") else stats(code, ym)
    if not v or any(x[1] is None or "None" in x[1] for x in v):
        return None
    if code.startswith("ISM") and v[0][2] is None:  # 지난번 값을 못 읽으면 저장된 직전 결과로 채움
        last = next((r[3][0][1] for r in old if r[1] == code), None)
        v = [row("지수", Decimal(v[0][1]), Decimal(last) if last else None, str)]
    if code == "PCE":
        try:
            g = gdp(old)
            v += [g] if g else []
        except Exception as e:
            print("   GDP", str(e)[:120])
    return [note, v]


def load():
    return json.load(open("events.json", encoding="utf-8")), json.load(open("results.json", encoding="utf-8"))


def pending(now):
    ev, res = load()
    done = {(r[0], r[1]) for r in res["results"]}
    return [e for e in ev["events"] if e[1] in AUTO and len(e) == 3 and (e[0], e[1]) not in done and now - 3 * 864e5 < e[0] < now + 75 * 6e4]


def git(*a):
    return subprocess.run(["git", "-c", "user.name=github-actions[bot]", "-c", "user.email=41898282+github-actions[bot]@users.noreply.github.com", *a],
                          capture_output=True, text=True)


def add(new):
    """최신 파일에 새 결과만 더해서 올림. 다른 변경과 겹치면 다시 받아서 시도"""
    for _ in range(5):
        git("fetch", "-q", "origin", "main"); git("reset", "-q", "--hard", "origin/main")
        res = load()[1]
        have = {(r[0], r[1]) for r in res["results"]}
        res["results"] = sorted([r for r in new if (r[0], r[1]) not in have] + res["results"], key=lambda r: -r[0])[:40]
        res["updated"] = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        body = json.dumps(res, ensure_ascii=False, separators=(",", ":")).replace("]]],[", "]]],\n[")
        json.loads(body)
        open("results.json", "w", encoding="utf-8").write(body)
        git("add", "results.json")
        if not git("diff", "--cached", "--quiet").returncode:
            return
        git("commit", "-qm", "결과: " + ", ".join(r[1] for r in new))
        p = git("push", "-q", "origin", "HEAD:main")
        if not p.returncode:
            print("올림", new)
            return
        print(p.stderr[-300:]); time.sleep(4)
    sys.exit("올리지 못함")


def run():
    end = time.time() + 105 * 60
    while time.time() < end:
        now = time.time() * 1000
        todo = pending(now)
        if not todo:
            return print("기다릴 발표 없음")
        first = min(e[0] for e in todo)
        if first > now:
            print("발표까지", round((first - now) / 6e4), "분 대기", flush=True)
            time.sleep((first - now) / 1000 + 8)
            continue
        old, new = load()[1]["results"], []
        for t, code, note in [e for e in todo if e[0] <= now]:
            v = read(code, note, t, old)
            print(datetime.now(timezone.utc).strftime("%H:%M:%S"), code, v, flush=True)
            if v:
                new.append([t, code, *v])
        if new:
            add(new)
            continue
        late = (now - max(e[0] for e in todo if e[0] <= now)) / 6e4
        if late > 70 and not any(e[0] > now for e in todo):
            return print("아직 자료가 없음. 다음 실행에서 다시 확인")
        time.sleep(40 if late < 15 else 120)


def check():
    """이미 저장된 결과를 자료에서 다시 읽어 비교하고, 출처마다 되는지 알림으로 남김"""
    old, out = load()[1]["results"], {}
    for r in old:
        if r[1] not in AUTO or r[1] in out:
            continue
        day = datetime.fromtimestamp(r[0] / 1000, NY)
        if r[1] in NEED:
            two = SERIES[NEED[r[1]][0]][1]
            out[r[1]] = {src: stats(r[1], months(r[2], day), i) for i, src in enumerate(("BLS", "FRED") if two else ("FRED",))}
        else:
            out[r[1]] = fomc_safe(day) if r[1] == "FOMC" else ism(r[1], months(r[2], day))
    try:
        out["GDP"] = gdp([])
    except Exception as e:
        out["GDP"] = str(e)
    diag = []
    for u in ("https://www.ismworld.org/supply-management-news-and-reports/reports/ism-pmi-reports/pmi/november/", "https://www.ismworld.org/supply-management-news-and-reports/reports/ism-pmi-reports/services/november/", "https://www.prnewswire.com/news/institute-for-supply-management/", "https://www.prnewswire.com/rss/news-releases-list.rss"):
        try:
            t = text(u); k = [m.start() for m in re.finditer("PMI", t)]
            diag.append(f"{u[-40:]} {len(t)} {len(k)} | " + " || ".join(t[max(0, x - 60):x + 90] for x in k[:5]))
        except Exception as e:
            diag.append(f"{u[-40:]} {e}")
    print("::warning title=diag::" + " ##### ".join(diag)[:3500])
    for code, v in out.items():  # 알림은 한 번에 10개까지만 남음
        print(f"::notice title={code}::{json.dumps(v, ensure_ascii=False)}", flush=True)


if __name__ == "__main__":
    check() if "check" in sys.argv else run()
