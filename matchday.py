#!/usr/bin/env python3
"""Pull settled match results and freeze them as weekly report data.

Reads the public results feed (every settled match with the club's price before and
after) and the club list, then writes:
  reports/<monday>.json   one file per finished week (Monday to Sunday, UTC)
  reports/season.json     totals across every week on file

A week's file is rewritten only while it is recent (late settlements); older weeks are
left alone, so the reports survive if the feed ever shortens its history.
build_pages.py turns these files into /matchday pages. Run:  python3 matchday.py
"""
import datetime as dt, json, os, statistics, sys, urllib.request

FEED = "https://msi-2026.vercel.app/api/expo/settlements"
TEAMS = "https://api.tail.trade/teams"
# feed name -> name used on tail.trade
ALIAS = {
    "Manchester United": "Man United", "Manchester City": "Man City", "Atletico Madrid": "Atletico",
    "Bayern München": "Bayern", "Borussia Dortmund": "Dortmund", "Bayer Leverkusen": "Leverkusen",
    "Paris Saint Germain": "PSG", "VfB Stuttgart": "Stuttgart", "AS Roma": "Roma",
    "Borussia Mönchengladbach": "Gladbach", "FC Schalke 04": "Schalke", "Eintracht Frankfurt": "Frankfurt",
    "Deportivo La Coruna": "Deportivo", "Slavia Praha": "Slavia Prague",
}
# in the feed but not open for new trades (being wound down): shown as opponents only.
# Keep in step with the Markets page.
NOT_OPEN = {"Lazio", "Real Betis"}
# the team list's code -> the symbol the app shows for that club's market (they differ for these six)
APP_SYMBOL = {"SGE": "EIN", "OM": "MAR", "CRY": "CPL", "RBL": "LEI", "OL": "LYO", "ASM": "MON"}
REFRESH_DAYS = 21


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "taildoc-matchday/1.0"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.load(r)


def main():
    feed = get(FEED)["teams"]
    tick = {t["name"]: APP_SYMBOL.get(t["short_name"], t["short_name"]) for t in get(TEAMS) if t.get("sport_type") == "football"}
    show = lambda n: ALIAS.get(n, n)

    fixtures = {}
    for name, v in feed.items():
        club = show(name)
        if club in NOT_OPEN:
            continue
        for s in v["settlements"]:
            f = fixtures.setdefault(s["fixture_id"], {
                "id": s["fixture_id"], "date": s["date"], "league": s["league"], "score": s["score"],
                "home": club if s["is_home"] else show(s["opponent"]),
                "away": show(s["opponent"]) if s["is_home"] else club,
                "sides": [],
            })
            f["sides"].append({
                "club": club, "ticker": tick.get(club) or tick.get(name), "result": s["result"],
                "before": round(s["price_before"], 2), "after": round(s["price_after"], 2),
                "pct": round((s["price_after"] / s["price_before"] - 1) * 100, 2),
                "expected": s.get("e_kr"),
            })

    weeks = {}
    for f in fixtures.values():
        d = dt.date.fromisoformat(f["date"])
        monday = d - dt.timedelta(days=d.weekday())
        weeks.setdefault(monday.isoformat(), []).append(f)

    os.makedirs("reports", exist_ok=True)
    today = dt.datetime.now(dt.timezone.utc).date()
    wrote = 0
    for monday, fx in sorted(weeks.items()):
        start = dt.date.fromisoformat(monday)
        end = start + dt.timedelta(days=6)
        if end >= today:  # week not finished
            continue
        path = f"reports/{monday}.json"
        if os.path.exists(path) and (today - end).days > REFRESH_DAYS:
            continue
        fx.sort(key=lambda f: (f["date"], f["league"], f["home"]))
        for f in fx:
            f["sides"].sort(key=lambda s: s["club"] != f["home"])
        data = {"week": monday, "from": monday, "to": end.isoformat(), "fixtures": fx}
        new = json.dumps(data, ensure_ascii=False, indent=1)
        if not os.path.exists(path) or open(path, encoding="utf-8").read() != new:
            open(path, "w", encoding="utf-8").write(new)
            wrote += 1

    # season totals from everything on file
    sides = []
    for fn in sorted(os.listdir("reports")):
        if fn == "season.json" or not fn.endswith(".json"):
            continue
        for f in json.load(open(f"reports/{fn}", encoding="utf-8"))["fixtures"]:
            for s in f["sides"]:
                sides.append({**s, "date": f["date"], "home": f["home"], "away": f["away"], "score": f["score"], "league": f["league"]})
    if not sides:
        sys.exit("no settled matches on file")
    by = {}
    for r in ("Win", "Draw", "Loss"):
        p = [s["pct"] for s in sides if s["result"] == r]
        by[r] = {"n": len(p), "median": round(statistics.median(p), 2), "min": min(p), "max": max(p),
                 "up": sum(x > 0 for x in p), "down": sum(x < 0 for x in p)} if p else {"n": 0}
    season = {
        "from": min(s["date"] for s in sides), "to": max(s["date"] for s in sides),
        "results": len(sides), "matches": len({(s["date"], s["home"], s["away"]) for s in sides}),
        "by_result": by,
        "biggest_up": sorted(sides, key=lambda s: -s["pct"])[:8],
        "biggest_down": sorted(sides, key=lambda s: s["pct"])[:8],
    }
    new = json.dumps(season, ensure_ascii=False, indent=1)
    if not os.path.exists("reports/season.json") or open("reports/season.json", encoding="utf-8").read() != new:
        open("reports/season.json", "w", encoding="utf-8").write(new)
        wrote += 1
    print(f"{len(fixtures)} matches in the feed, {wrote} report files written")


if __name__ == "__main__":
    main()
