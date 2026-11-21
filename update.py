"""Build rate.json for paysonguy.com.

Daily (business days): Optimal Blue Mortgage Market Indices via FRED
  OBMMIC30YF = 30-Year Fixed Rate Conforming Mortgage Index
  OBMMIC15YF = 15-Year Fixed Rate Conforming Mortgage Index
  FRED label: "Copyrighted: Citation required" -> display allowed with
  attribution "Source: Optimal Blue via FRED".
Weekly (kept for anything that still wants it): Freddie Mac PMMS via FRED
  MORTGAGE30US / MORTGAGE15US.

Backward compatible keys: rate, asOf, source, updated keep their ORIGINAL
meaning (weekly PMMS 30-yr). Daily values are in daily30, daily15, dailyAsOf,
dailySource. Fails loudly (exit 1) if the daily fetch fails; a weekly
fetch failure keeps the previous PMMS values and also exits 1 after writing.
"""
import csv, io, json, sys, urllib.request, datetime, os, time

BASE = "https://fred.stlouisfed.org/graph/fredgraph.csv?id="
# FRED (Akamai) tarpits unknown User-Agents: paysonguy-mortgage-rate/1.0 timed out
# on the Nov 5 and Nov 12 scheduled runs, so rate.json stayed at Oct 29. A
# Mozilla-compatible UA is accepted and the same CSV returns immediately.
UA = "Mozilla/5.0 (compatible; paysonguy-mortgage-rate/1.2; +https://www.paysonguy.com)"


def fetch(series):
    start = (datetime.date.today() - datetime.timedelta(days=120)).isoformat()
    url = BASE + series + "&cosd=" + start
    last_err = None
    for attempt in range(1, 4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            txt = urllib.request.urlopen(req, timeout=60).read().decode()
            rows = [r for r in csv.reader(io.StringIO(txt))][1:]
            last = None
            for r in rows:
                if len(r) >= 2 and r[1].strip() not in ("", "."):
                    try:
                        v = float(r[1])
                        datetime.date.fromisoformat(r[0])
                        last = (r[0], v)
                    except ValueError:
                        pass
            if not last:
                raise ValueError("no data for " + series)
            if not (1.0 < last[1] < 20.0):
                raise ValueError("implausible value %s for %s" % (last[1], series))
            return last
        except Exception as e:
            last_err = e
            print(series, "attempt", attempt, "failed:", e)
            if attempt < 3:
                time.sleep(15 * attempt)
    raise last_err


old = {}
if os.path.exists("rate.json"):
    try:
        old = json.load(open("rate.json"))
    except Exception:
        old = {}

try:
    d30 = fetch("OBMMIC30YF")
except Exception as e:
    print("DAILY 30-yr fetch failed, keeping old rate.json:", e)
    sys.exit(1)

failed = []
try:
    d15 = fetch("OBMMIC15YF")
except Exception as e:
    print("daily 15-yr fetch failed:", e); failed.append("OBMMIC15YF"); d15 = None
try:
    w30 = fetch("MORTGAGE30US")
except Exception as e:
    print("weekly PMMS 30-yr fetch failed:", e); failed.append("MORTGAGE30US"); w30 = None
try:
    w15 = fetch("MORTGAGE15US")
except Exception as e:
    print("weekly PMMS 15-yr fetch failed:", e); failed.append("MORTGAGE15US"); w15 = None

out = {
    # ORIGINAL keys, unchanged meaning (weekly Freddie Mac PMMS 30-yr) so the
    # footer/page code already live keeps showing a correctly labeled number.
    "rate": round(w30[1], 2) if w30 else old.get("rate"),
    "asOf": w30[0] if w30 else old.get("asOf"),
    "source": "Freddie Mac PMMS via FRED (MORTGAGE30US)",
    "updated": None,
    # NEW daily keys (Optimal Blue, business days) read by the 2026-11-21 rate-daily code
    "daily30": round(d30[1], 2),
    "daily15": round(d15[1], 2) if d15 else old.get("daily15"),
    "dailyAsOf": d30[0],
    "daily15AsOf": d15[0] if d15 else old.get("daily15AsOf"),
    "dailySource": "Optimal Blue via FRED",
    "dailyCitation": "Optimal Blue, 30-Year Fixed Rate Conforming Mortgage Index [OBMMIC30YF] and 15-Year Fixed Rate Conforming Mortgage Index [OBMMIC15YF], retrieved from FRED, Federal Reserve Bank of St. Louis",
    "dailyUrl": "https://fred.stlouisfed.org/series/OBMMIC30YF",
    "dailyFrequency": "daily (business days)",
    # weekly Freddie Mac PMMS, explicit names
    "pmms_30yr": w30[1] if w30 else old.get("pmms_30yr"),
    "pmms_15yr": w15[1] if w15 else old.get("pmms_15yr"),
    "pmms_date": w30[0] if w30 else old.get("pmms_date"),
}

cmp_old = {k: v for k, v in old.items() if k != "updated"}
cmp_new = {k: v for k, v in out.items() if k != "updated"}
if cmp_old == cmp_new:
    print("unchanged", cmp_new)
else:
    out["updated"] = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    json.dump(out, open("rate.json", "w"), indent=1)
    print("updated", out)

if failed:
    print("FAILED series (old values kept):", failed)
    sys.exit(1)
