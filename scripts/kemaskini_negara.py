"""Fetch visitor counts by country from GoatCounter and write data/negara.json."""
import json, os, urllib.error, urllib.request

SITE = "https://afandiauthm.goatcounter.com/api/v0"
TOKEN = os.environ["GOATCOUNTER_TOKEN"]


def get(path):
    req = urllib.request.Request(SITE + path, headers={"Authorization": "Bearer " + TOKEN, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        print(f"GET {path} -> HTTP {e.code}: {e.read()[:500]!r}")
        raise


rng = "start=2020-01-01"
loc = get("/stats/locations?limit=50&" + rng).get("stats") or []
rows = [{"code": s.get("id", ""), "name": s.get("name", ""), "count": int(s.get("count") or s.get("count_unique") or 0)} for s in loc]
rows = [r for r in rows if r["code"] and r["count"] > 0]
rows.sort(key=lambda r: -r["count"])
try:
    total = int(get("/stats/total?" + rng).get("total") or 0)
except Exception:
    total = sum(r["count"] for r in rows)
os.makedirs("data", exist_ok=True)
with open("data/negara.json", "w") as f:
    json.dump({"total": total, "countries": rows}, f, ensure_ascii=False, indent=1)
print(f"{len(rows)} countries, total {total}")
