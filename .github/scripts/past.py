import json, sys
import results as R
J = [("NFP", "2026-10-02", 9), ("NFP", "2026-11-06", 10), ("CPI", "2026-10-14", 9), ("CPI", "2026-11-10", 10), ("CPI", "2026-12-10", 11), ("PPI", "2026-10-15", 9), ("PPI", "2026-11-13", 10), ("PPI", "2026-12-15", 11),
     ("RETAIL", "2026-10-15", 9), ("RETAIL", "2026-11-17", 10), ("RETAIL", "2026-12-16", 11), ("JOLTS", "2026-11-03", 9), ("JOLTS", "2026-12-01", 10), ("PCE", "2026-10-29", 9), ("PCE", "2026-11-25", 10), ("PCE", "2026-12-23", 11), ("NFP", "2026-12-04", 11)]
get, day = R.get, None
def g(url, data=None):
    if "fredgraph" not in url: raise ValueError("skip")
    return get(url.replace("https://fred.stlouisfed.org/graph/fredgraph.csv", "https://alfred.stlouisfed.org/graph/alfredgraph.csv") + "&vintage_date=" + day)
R.get = g
out = []
for c, d, m in J:
    day = d
    try:
        v = R.stats(c, (2026, m), 1 if R.SERIES[R.NEED[c][0]][1] else 0)
    except Exception as e:
        v = str(e)[:150]
    if c == "PCE":
        try:
            s = R.fred("gdp"); k = max(s); v = (v or []) + [["GDP", str(k), str(s[k])]]
        except Exception as e: v = [v, str(e)[:100]]
    out.append([c, d, v])
for i in range(0, len(out), 3):
    print("::notice title=past%02d::" % i + json.dumps(out[i:i + 3], ensure_ascii=False))
