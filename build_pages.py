#!/usr/bin/env python3
"""Build docs.tail.trade from source.html and the weekly report data.

source.html is the single source of truth for hand-written pages: every
<div class="page" id="..."> in it is one page. This script writes, for each page:
  pages/<path>.html   that page ONLY (plus the shared header and menu), with its own
                      title, description, canonical link, dates and structured data
  pages/<path>.md     the same page as plain Markdown, for AI readers
and also index.html (the Welcome page), the /matchday pages from reports/*.json,
sitemap.xml, search.json, llms.txt, llms-full.txt and vercel.json.

Run after editing source.html or after matchday.py:  python3 build_pages.py
"""
import datetime as dt, html, json, os, re, subprocess

BASE = "https://docs.tail.trade"
APP = "https://tail.trade"
SITE = "Tail.Trade Docs"
HOME_TITLE = "Tail.Trade Docs — Sports Perpetual Futures"
OG_IMAGE = f"{BASE}/og-team-markets.jpg"
ORG = {"@type": "Organization", "name": "Tail.Trade", "url": APP, "logo": f"{BASE}/logo-icon.svg",
       "sameAs": ["https://x.com/tailtradex", "https://t.me/tailtradex"]}
LEARN_ORDER = [
    "what-are-team-markets", "trade-football-clubs-like-stocks", "sports-perpetual-futures",
    "how-a-goal-moves-the-price", "how-much-does-a-match-move-a-price", "what-happens-when-my-club-loses",
    "how-30x-leverage-works", "how-to-short-a-football-club", "team-markets-vs-fan-tokens",
    "team-markets-vs-prediction-markets", "team-markets-vs-football-club-shares", "perps-vs-sports-betting",
]

src = open("source.html", encoding="utf-8").read()


def esc(t):
    return html.escape(t, quote=True)


def text_of(h):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h))).strip()


def long_date(iso):
    d = dt.date.fromisoformat(iso)
    return f"{d.day} {d.strftime('%B %Y')}"


def short_date(iso):
    d = dt.date.fromisoformat(iso)
    return f"{d.day} {d.strftime('%b')}"


def pct(x, digits=2):
    return f"{'+' if x > 0 else '−' if x < 0 else ''}{abs(x):.{digits}f}%"


def money(x):
    return f"${x:,.2f}"


def source_date():
    try:
        out = subprocess.run(["git", "log", "-1", "--format=%cs", "--", "source.html"], capture_output=True, text=True).stdout.strip()
        if out and not subprocess.run(["git", "status", "--porcelain", "--", "source.html"], capture_output=True, text=True).stdout.strip():
            return out
    except OSError:
        pass
    return dt.datetime.now(dt.timezone.utc).date().isoformat()


SOURCE_DATE = source_date()

# ───────────────────────── split the source ─────────────────────────
starts = list(re.finditer(r'<div class="page(?: active)?" id="([^"]+)"([^>]*)>', src))
end = src.index("</div></main>")
PREFIX = src[: starts[0].start()]
SUFFIX = src[end:]

season = json.load(open("reports/season.json", encoding="utf-8")) if os.path.exists("reports/season.json") else None


def tokens(block):
    """Fill {{NAME}} placeholders with this season's real numbers."""
    if "{{" not in block:
        return block
    assert season, "reports/season.json missing: run matchday.py"
    w, l = season["by_result"]["Win"], season["by_result"]["Loss"]
    vals = {
        "RESULTS": f"{season['results']:,}", "WINS": str(w["n"]), "LOSSES": str(l["n"]),
        "FROM": long_date(season["from"]).rsplit(" ", 1)[0] if season["from"][:4] == season["to"][:4] else long_date(season["from"]),
        "TO": long_date(season["to"]),
        "WIN_MED": pct(w["median"], 1), "LOSS_MED": pct(l["median"], 1),
        "LOSS_MED_ABS": f"{abs(l['median']):.1f}%", "LOSS_MIN_ABS": f"{abs(l['max']):.1f}%", "LOSS_MAX_ABS": f"{abs(l['min']):.1f}%",
    }
    out = re.sub(r"\{\{([A-Z_]+)\}\}", lambda m: esc(vals[m.group(1)]), block)
    return out


pages = []  # dicts: path, nav, kind, h1, desc, body (inner html of the page div), published, updated
for i, m in enumerate(starts):
    pid, attrs = m.group(1), m.group(2)
    stop = starts[i + 1].start() if i + 1 < len(starts) else end
    block = src[m.end(): stop]
    block = re.sub(r"\s*<!--\s*═.*?-->\s*$", "", block, flags=re.S).rstrip()
    assert block.endswith("</div>"), pid
    body = block[: -len("</div>")].rstrip()
    kind = (re.search(r'data-kind="([^"]+)"', attrs) or [None, "home" if pid == "welcome" else "doc"])[1]
    pub = (re.search(r'data-published="([^"]+)"', attrs) or [None, None])[1]
    pages.append({"path": "" if pid == "welcome" else pid, "nav": pid, "kind": kind, "body": body,
                  "published": pub, "updated": max(pub, SOURCE_DATE) if pub else SOURCE_DATE})

# ───────────────────────── matchday reports ─────────────────────────
def club_tag(side):
    return f"${side['ticker']}" if side.get("ticker") else side["club"]


# ticker -> the club's page on tail.trade (clubs.json; a club not in it is shown without a link)
CLUB_PAGES = json.load(open("clubs.json", encoding="utf-8")) if os.path.exists("clubs.json") else {}


def club_cell(side):
    """'$ARS Arsenal', linked to the club's page when it has one."""
    label = f'{esc(club_tag(side))} {esc(side["club"])}'
    cid = CLUB_PAGES.get(side.get("ticker") or "")
    return f'<a href="{APP}/analytics/{cid}">{label}</a>' if cid else label


def move_html(side):
    cls = "up" if side["pct"] > 0 else "down" if side["pct"] < 0 else ""
    return f'{esc(club_tag(side))} <span class="{cls}">{pct(side["pct"])}</span> ({money(side["before"])} &rarr; {money(side["after"])})'


def match_line(f):
    h, a = f["score"].split("-")
    return f'{esc(f["home"])} {h}&ndash;{a} {esc(f["away"])}'


def beat_phrase(side, f):
    hs, as_ = [int(x) for x in f["score"].split("-")]
    home = side["club"] == f["home"]
    mine, theirs = (hs, as_) if home else (as_, hs)
    other = f["away"] if home else f["home"]
    where = "at home" if home else "away"
    if side["result"] == "Win":
        return f"beat {other} {mine}–{theirs} {where}"
    if side["result"] == "Loss":
        return f"lost {mine}–{theirs} {where} to {other}"
    return f"drew {mine}–{theirs} {where} with {other}"


def week_range(a, b):
    da, db = dt.date.fromisoformat(a), dt.date.fromisoformat(b)
    if da.month == db.month:
        return f"{da.day}–{db.day} {db.strftime('%B %Y')}"
    if da.year == db.year:
        return f"{da.day} {da.strftime('%B')} – {db.day} {db.strftime('%B %Y')}"
    return f"{long_date(a)} – {long_date(b)}"


reports = []
if os.path.isdir("reports"):
    for fn in sorted(os.listdir("reports"), reverse=True):
        if fn == "season.json" or not fn.endswith(".json"):
            continue
        r = json.load(open(f"reports/{fn}", encoding="utf-8"))
        sides = [(s, f) for f in r["fixtures"] for s in f["sides"]]
        if not sides:
            continue
        rng = week_range(r["from"], r["to"])
        up = max(sides, key=lambda x: x[0]["pct"])
        down = min(sides, key=lambda x: x[0]["pct"])
        n = len(r["fixtures"])
        lead = (f"{n} matches with a listed club were settled on tail.trade in the week of {rng}. "
                f"The biggest rise was {club_tag(up[0])} ({up[0]['club']}), up {abs(up[0]['pct']):.2f}% after they {beat_phrase(*up)}. "
                f"The biggest fall was {club_tag(down[0])} ({down[0]['club']}), down {abs(down[0]['pct']):.2f}% after they {beat_phrase(*down)}.")
        b = [f'  <div class="page-header">\n    <h1>Club Prices After the Matches of {esc(rng)}</h1>\n'
             f'    <p class="page-desc">What every result did to each club\'s price on tail.trade.</p>\n  </div>',
             f"  <p>{esc(lead)}</p>"]
        b.append("  <h2>Biggest moves of the week</h2>\n  <div class=\"tbl\"><table>\n    <tr><th>Club</th><th>Match</th><th>Price before</th><th>Price after</th><th>Move</th></tr>")
        ranked = sorted(sides, key=lambda x: -x[0]["pct"])
        picks = ranked[:5] + [x for x in ranked[-5:] if x not in ranked[:5]]
        for s, f in picks:
            cls = "up" if s["pct"] > 0 else "down"
            b.append(f'    <tr><td>{club_cell(s)}</td><td>{match_line(f)}</td><td>{money(s["before"])}</td><td>{money(s["after"])}</td><td class="{cls}">{pct(s["pct"])}</td></tr>')
        b.append("  </table></div>")
        gain = 500 * up[0]["pct"] / 100
        b.append(f"  <h2>What that meant for a trade</h2>\n  <p>$50 at 10&times; is a $500 trade. Long on {esc(club_tag(up[0]))} before kick-off, it made about ${gain:,.2f} before fees. "
                 f"The same trade long on {esc(club_tag(down[0]))} lost about ${abs(500 * down[0]['pct'] / 100):,.2f}"
                 + (", and a move that size is more than a 10&times; trade with nothing else in the account can take." if abs(down[0]["pct"]) >= 7.5 else ".")
                 + ' Leverage cuts both ways: see <a href="#" data-page="how-30x-leverage-works">How 30&times; Leverage Works</a>.</p>')
        b.append("  <h2>Every result</h2>")
        leagues = []
        for f in r["fixtures"]:
            if f["league"] not in leagues:
                leagues.append(f["league"])
        for lg in leagues:
            b.append(f"  <h3>{esc(lg)}</h3>\n  <div class=\"tbl\"><table>\n    <tr><th>Date</th><th>Match</th><th>Price moves</th></tr>")
            for f in [x for x in r["fixtures"] if x["league"] == lg]:
                b.append(f'    <tr><td>{short_date(f["date"])}</td><td>{match_line(f)}</td><td>{"<br>".join(move_html(s) for s in f["sides"])}</td></tr>')
            b.append("  </table></div>")
        b.append('  <h2>How to read this</h2>\n  <p>Each club on tail.trade has one live price. A win lifts it above where it stood before the match and a loss takes it below. '
                 'The bigger the upset, the bigger the move. Prices are the settled price before kick-off and after full time, in US dollars. '
                 'Only clubs listed on tail.trade have a price, so some matches show one club. More in <a href="#" data-page="how-much-does-a-match-move-a-price">How Much Does a Match Move a Club\'s Price?</a></p>')
        updated = max(r["to"], min(SOURCE_DATE, (dt.date.fromisoformat(r["to"]) + dt.timedelta(days=1)).isoformat()))
        reports.append({"path": f"matchday/{r['week']}", "nav": "matchday", "kind": "report", "body": "\n".join(b),
                        "published": (dt.date.fromisoformat(r["to"]) + dt.timedelta(days=1)).isoformat(), "updated": updated,
                        "summary": f"{n} matches. Biggest rise {club_tag(up[0])} {pct(up[0]['pct'])}, biggest fall {club_tag(down[0])} {pct(down[0]['pct'])}.",
                        "range": rng})

if reports:
    items = "\n".join(f'    <a href="/{r["path"]}"><b>{esc(r["range"])}</b><span>{esc(r["summary"])}</span></a>' for r in reports)
    body = ('  <div class="page-header">\n    <h1>Matchday Price Reports</h1>\n'
            '    <p class="page-desc">Every week: each result and what it did to the club\'s price.</p>\n  </div>\n'
            '  <p>After each week of matches we publish what every result did to each club\'s price on tail.trade: the price before kick-off, the price after full time and the move. '
            f'There are {len(reports)} reports so far, newest first.</p>\n  <div class="art-list">\n{items}\n  </div>\n'
            '  <p>For the season as a whole, see <a href="#" data-page="how-much-does-a-match-move-a-price">How Much Does a Match Move a Club\'s Price?</a></p>')
    pages.append({"path": "matchday", "nav": "matchday", "kind": "index", "body": body, "published": None,
                  "updated": max(r["updated"] for r in reports)})
pages += reports


# ───────────────────────── generated blocks ─────────────────────────
def season_block():
    assert season, "run matchday.py first"
    by = season["by_result"]
    rng = week_range(season["from"], season["to"])
    rows = ""
    for r, label in (("Win", "Win"), ("Draw", "Draw"), ("Loss", "Loss")):
        v = by[r]
        rows += (f'    <tr><td>{label}</td><td>{v["n"]}</td><td>{pct(v["median"])}</td><td>{pct(v["min"])} to {pct(v["max"])}</td>'
                 f'<td>{v["up"]} up, {v["down"]} down</td></tr>\n')
    def big(lst):
        out = ""
        for s in lst[:5]:
            f = {"home": s["home"], "away": s["away"], "score": s["score"]}
            cls = "up" if s["pct"] > 0 else "down"
            out += f'    <tr><td>{short_date(s["date"])}</td><td>{club_cell(s)}</td><td>{match_line(f)}</td><td class="{cls}">{pct(s["pct"])}</td></tr>\n'
        return out
    w, l = by["Win"], by["Loss"]
    return (f'  <p>A win typically moves a club\'s price on tail.trade up by about {abs(w["median"]):.1f}% and a loss moves it down by about {abs(l["median"]):.1f}%. '
            f'That is the middle value across {season["results"]:,} club results from {season["matches"]:,} matches settled from {esc(long_date(season["from"]))} to {esc(long_date(season["to"]))}. '
            f'The biggest single move was {pct(max(abs(l["min"]), w["max"]) * (-1 if abs(l["min"]) > w["max"] else 1))}.</p>\n'
            f'  <h2>By result</h2>\n  <div class="tbl"><table>\n    <tr><th>Result</th><th>Club results</th><th>Typical move</th><th>Range</th><th>Direction</th></tr>\n{rows}  </table></div>\n'
            f'  <p>Every win moved the price up and every loss moved it down. Draws went both ways. "Typical" is the median. Updated {long_date(season["to"])}.</p>\n'
            f'  <h2>Biggest rises</h2>\n  <div class="tbl"><table>\n    <tr><th>Date</th><th>Club</th><th>Match</th><th>Move</th></tr>\n{big(season["biggest_up"])}  </table></div>\n'
            f'  <h2>Biggest falls</h2>\n  <div class="tbl"><table>\n    <tr><th>Date</th><th>Club</th><th>Match</th><th>Move</th></tr>\n{big(season["biggest_down"])}  </table></div>')


def meta(p):
    h1 = re.search(r"<h1>(.*?)</h1>", p["body"], re.S)
    p["h1"] = html.unescape(re.sub(r"<[^>]+>", "", h1.group(1))).strip()
    d = re.search(r'<p class="page-desc">(.*?)</p>', p["body"], re.S)
    p["desc"] = text_of(d.group(1)) if d else ""


for p in pages:
    p["body"] = tokens(p["body"])
    if "<!--SEASON_STATS-->" in p["body"]:
        p["body"] = p["body"].replace("  <!--SEASON_STATS-->", season_block())
        p["updated"] = max(p["updated"], season["to"])
    meta(p)
by_path = {p["path"]: p for p in pages}
by_nav = {p["nav"]: p for p in pages if p["kind"] != "report"}

learn = by_path.get("learn")
if learn:
    arts = [by_path[a] for a in LEARN_ORDER if a in by_path]
    missing = [p["path"] for p in pages if p["kind"] == "article" and p not in arts]
    assert not missing, f"add to LEARN_ORDER: {missing}"
    items = "\n".join(f'    <a href="/{a["path"]}"><b>{esc(a["h1"])}</b><span>{esc(a["desc"])}</span></a>' for a in arts)
    extra = '\n    <a href="/matchday"><b>Matchday Price Reports</b><span>Every week: each result and what it did to the club\'s price.</span></a>' if reports else ""
    learn["body"] = learn["body"].replace("  <!--LEARN_INDEX-->", f'  <div class="art-list">\n{items}{extra}\n  </div>')
    learn["updated"] = max(a["updated"] for a in arts)


# ───────────────────────── links ─────────────────────────
def href_for(pid, scroll=None):
    path = "/" if pid == "welcome" else f"/{pid}"
    return path + (f"#{scroll}" if scroll else "")


def fix_links(doc, active):
    def one(m):
        tag = m.group(0)
        pid = re.search(r'data-page="([^"]+)"', tag).group(1)
        assert pid in by_nav, f"link to unknown page: {pid}"
        sc = re.search(r'data-scroll="([^"]+)"', tag)
        tag = re.sub(r'\s+href="[^"]*"', "", tag)
        tag = re.sub(r'\s+data-(?:page|scroll)="[^"]*"', "", tag)
        if "s-link" in tag:
            tag = tag.replace(" active", "")
            if pid == active and not sc:
                tag = tag.replace('class="s-link', 'class="s-link active')
        return tag.replace("<a", f'<a href="{href_for(pid, sc.group(1) if sc else None)}"', 1)
    return re.sub(r'<a\b[^>]*\bdata-page="[^"]+"[^>]*>', one, doc)


# ───────────────────────── markdown ─────────────────────────
def to_md(p):
    h = p["body"]
    h = re.sub(r'<div class="page-nav">.*?</div>\s*$', "", h, flags=re.S)
    h = re.sub(r"<!--.*?-->", "", h, flags=re.S)

    def link(m):
        tag, inner = m.group(1), m.group(2)
        dp = re.search(r'data-page="([^"]+)"', tag)
        hr = re.search(r'href="([^"]*)"', tag)
        if dp:
            sc = re.search(r'data-scroll="([^"]+)"', tag)
            url = BASE + href_for(dp.group(1), sc.group(1) if sc else None)
        elif hr and hr.group(1) not in ("#", ""):
            url = hr.group(1) if re.match(r"https?:|mailto:", hr.group(1)) else BASE + hr.group(1)
        else:
            return inner
        return f"[{text_of(inner)}]({url})"

    def table(m):
        rows = re.findall(r"<tr[^>]*>(.*?)</tr>", m.group(0), re.S)
        out = []
        for i, r in enumerate(rows):
            cells = [text_of(re.sub(r"<br\s*/?>", "; ", c)).replace("|", "\\|") for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", r, re.S)]
            out.append("| " + " | ".join(cells) + " |")
            if i == 0:
                out.append("|" + " --- |" * len(cells))
        return "\n\n" + "\n".join(out) + "\n\n"

    h = re.sub(r"<a\b([^>]*)>(.*?)</a>", link, h, flags=re.S)
    h = re.sub(r"<table.*?</table>", table, h, flags=re.S)
    h = re.sub(r'<figure[^>]*>\s*<img[^>]*src="([^"]+)"[^>]*alt="([^"]*)"[^>]*>(?:\s*<figcaption>(.*?)</figcaption>)?\s*</figure>',
               lambda m: f"\n\n![{m.group(2)}]({BASE}{m.group(1)})\n\n" + (f"*{text_of(m.group(3))}*\n\n" if m.group(3) else ""), h, flags=re.S)
    h = re.sub(r"<(strong|b)>(.*?)</\1>", r"**\2**", h, flags=re.S)
    h = re.sub(r"<(em|i)>(.*?)</\1>", r"*\2*", h, flags=re.S)
    h = re.sub(r"<code>(.*?)</code>", r"`\1`", h, flags=re.S)
    for n in (1, 2, 3, 4):
        h = re.sub(rf"<h{n}[^>]*>(.*?)</h{n}>", lambda m, n=n: f"\n\n{'#' * n} {text_of(m.group(1))}\n\n", h, flags=re.S)
    h = re.sub(r'<p class="page-desc">(.*?)</p>', lambda m: f"\n\n> {text_of(m.group(1))}\n\n", h, flags=re.S)

    def lists(m):
        ordered = m.group(1) == "ol"
        items = re.findall(r"<li[^>]*>(.*?)</li>", m.group(2), re.S)
        return "\n\n" + "\n".join(f"{i + 1}. {re.sub(chr(10) + '+', ' ', x).strip()}" if ordered else f"- {re.sub(chr(10) + '+', ' ', x).strip()}" for i, x in enumerate(items)) + "\n\n"
    h = re.sub(r"<(ul|ol)[^>]*>(.*?)</\1>", lists, h, flags=re.S)
    h = re.sub(r"<br\s*/?>", "\n", h)
    h = re.sub(r"</(p|div|section)>", "\n\n", h)
    h = re.sub(r"<[^>]+>", "", h)
    h = html.unescape(h)
    h = "\n".join(l.strip() for l in h.split("\n"))
    h = re.sub(r"[ \t]+", " ", h)
    h = re.sub(r"\n{3,}", "\n\n", h).strip()
    foot = f"\n\n---\nSource: {BASE}/{p['path']}"
    if p["kind"] != "home":
        foot += f" · Updated {long_date(p['updated'])}"
    return h + foot + "\n"


# ───────────────────────── html pages ─────────────────────────
def set_meta(doc, attr, key, value):
    pat = re.compile(rf'<meta {attr}="{re.escape(key)}" content="[^"]*">')
    assert pat.search(doc), key
    return pat.sub(lambda _: f'<meta {attr}="{key}" content="{esc(value)}">', doc, count=1)


def crumbs(p):
    trail = [("Docs", BASE + "/")]
    if p["kind"] == "article":
        trail.append(("Learn", BASE + "/learn"))
    if p["kind"] == "report":
        trail.append(("Matchday", BASE + "/matchday"))
    if p["kind"] != "home":
        trail.append((p["h1"], f"{BASE}/{p['path']}"))
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(trail)]}


def json_ld(p):
    url = f"{BASE}/{p['path']}"
    graph = []
    if p["kind"] == "home":
        graph += [{"@type": "WebSite", "name": SITE, "url": BASE + "/", "publisher": {"@id": APP + "/#org"}}, {**ORG, "@id": APP + "/#org"}]
    else:
        art = {"@type": "Article" if p["kind"] in ("article", "report") else "TechArticle", "headline": p["h1"], "description": p["desc"],
               "url": url, "mainEntityOfPage": url, "image": OG_IMAGE, "inLanguage": "en", "dateModified": p["updated"],
               "author": ORG, "publisher": ORG, "isPartOf": {"@type": "WebSite", "name": SITE, "url": BASE + "/"}}
        if p["published"]:
            art["datePublished"] = p["published"]
        graph.append(art)
        graph.append(crumbs(p))
    if p["path"] == "faq":
        qa = re.findall(r"<h3>(.*?)</h3>\s*<p>(.*?)</p>", p["body"], re.S)
        graph.append({"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": text_of(q), "acceptedAnswer": {"@type": "Answer", "text": text_of(a)}} for q, a in qa]})
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("</", "<\\/")


def render(p):
    url = f"{BASE}/{p['path']}"
    title = HOME_TITLE if p["kind"] == "home" else f"{p['h1']} · {SITE}"
    body = p["body"]
    if p["kind"] in ("article", "report"):
        line = f"Updated {long_date(p['updated'])}" + (" · Tail.Trade" if p["kind"] == "article" else " · from settled match prices")
        body = body.replace("</p>\n  </div>", f'</p>\n    <p class="page-meta"><time datetime="{p["updated"]}">{line}</time></p>\n  </div>', 1)
    d = PREFIX + f'<div class="page active" id="{p["nav"] if p["kind"] != "report" else "report"}">\n{body}\n</div>\n\n' + SUFFIX
    d = fix_links(d, p["nav"])
    d = re.sub(r"<title>[^<]*</title>", lambda _: f"<title>{esc(title)}</title>", d, count=1)
    if p["kind"] != "home":
        d = set_meta(d, "name", "description", p["desc"])
        d = set_meta(d, "property", "og:description", p["desc"])
        d = set_meta(d, "name", "twitter:description", p["desc"])
    d = set_meta(d, "property", "og:url", url)
    d = set_meta(d, "property", "og:title", title)
    d = set_meta(d, "name", "twitter:title", title)
    if p["kind"] in ("article", "report"):
        d = set_meta(d, "property", "og:type", "article")
    extra = f'<link rel="canonical" href="{url}">\n<link rel="alternate" type="text/markdown" href="{url if p["path"] else BASE + "/index"}.md">\n'
    if p["kind"] in ("article", "report"):
        extra += f'<meta property="article:published_time" content="{p["published"]}">\n<meta property="article:modified_time" content="{p["updated"]}">\n'
    extra += f'<script type="application/ld+json">{json_ld(p)}</script>\n'
    assert '<link rel="canonical" href="https://docs.tail.trade/">\n' in d
    d = d.replace('<link rel="canonical" href="https://docs.tail.trade/">\n', extra, 1)
    assert "data-page=" not in d and "{{" not in d and "<!--LEARN" not in d and "<!--SEASON" not in d, p["path"]
    return d


for root, _, files in os.walk("pages"):
    for f in files:
        os.remove(os.path.join(root, f))
os.makedirs("pages/matchday", exist_ok=True)

search, full = [], []
for p in pages:
    out, md = render(p), to_md(p)
    name = p["path"] or "index"
    open(f"pages/{name}.html", "w", encoding="utf-8").write(out)
    open(f"pages/{name}.md", "w", encoding="utf-8").write(md)
    if p["kind"] == "home":
        open("index.html", "w", encoding="utf-8").write(out)
    search.append({"path": "/" + p["path"], "title": p["h1"], "desc": p["desc"], "text": text_of(p["body"]).lower()})
    full.append(md)

json.dump(search, open("search.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))

# ───────────────────────── sitemap ─────────────────────────
with open("sitemap.xml", "w", encoding="utf-8") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
    for p in pages:
        pri = "1.0" if p["kind"] == "home" else "0.8" if p["kind"] in ("article", "index") else "0.6" if p["kind"] == "report" else "0.7"
        f.write(f"  <url><loc>{BASE}/{p['path']}</loc><lastmod>{p['updated']}</lastmod><priority>{pri}</priority></url>\n")
    for u in ("privacy/", "terms_of_use/"):
        f.write(f"  <url><loc>{BASE}/{u}</loc><priority>0.3</priority></url>\n")
    f.write("</urlset>\n")

# ───────────────────────── llms.txt ─────────────────────────
def md_url(p):
    return f"{BASE}/{p['path'] or 'index'}.md"


CLUBS = re.search(r"(\d+) football clubs", text_of(by_path["markets"]["body"])).group(1)
groups = [
    ("Learn", [p for p in (by_path.get(a) for a in LEARN_ORDER) if p]),
    ("Docs", [p for p in pages if p["kind"] == "doc"]),
    ("Matchday price reports", [by_path["matchday"]] + reports[:12] if reports else []),
]
lines = ["# Tail.Trade", "",
         "> Tail.Trade is where you trade Team Markets: every football club has one live price, and you go long or short on it with 1× to 30× leverage. "
         "Goals and results move the price, a trade has no expiry, and everything is in USDC on Solana. "
         f"{CLUBS} clubs from the Premier League, La Liga, Bundesliga, Serie A and Ligue 1 are listed.", "",
         "Key facts:",
         "- Category: Team Markets, also called sports perpetual futures or sports perps. It is trading, with long and short positions that stay open after the match.",
         "- Price: a team strength index from the KOPS oracle. A win lifts it above the pre-match price, a loss takes it below, and the bigger the upset, the bigger the move.",
         "- Tickers are cashtags such as $ARS (Arsenal), $RMA (Real Madrid) and $PSG.",
         "- App: https://tail.trade · Docs: https://docs.tail.trade · X: https://x.com/tailtradex · Telegram: https://t.me/tailtradex",
         "- You must be 18 or over and trading isn't open in every country. Leveraged trades can be liquidated.",
         f"- Every page below is also plain Markdown at the same address with .md added. Everything in one file: {BASE}/llms-full.txt", ""]
for name, ps in groups:
    if not ps:
        continue
    lines += [f"## {name}", ""] + [f"- [{p['h1']}]({md_url(p)}): {p['desc']}" for p in ps] + [""]
open("llms.txt", "w", encoding="utf-8").write("\n".join(lines))
open("llms-full.txt", "w", encoding="utf-8").write("\n".join(lines[:lines.index("Key facts:") + 7]) + "\n\n---\n\n" + "\n\n---\n\n".join(full))

# ───────────────────────── vercel.json ─────────────────────────
flat = "|".join(re.escape(p["path"]) for p in pages if p["path"] and "/" not in p["path"])
vercel = {
    "rewrites": [
        {"source": "/index\\.md", "destination": "/pages/index.md"},
        {"source": f"/({flat})\\.md", "destination": "/pages/$1.md"},
        {"source": "/matchday/([0-9-]+)\\.md", "destination": "/pages/matchday/$1.md"},
        {"source": f"/({flat})", "destination": "/pages/$1.html"},
        {"source": "/matchday/([0-9-]+)", "destination": "/pages/matchday/$1.html"},
    ],
    "redirects": [{"source": "/welcome", "destination": "/", "permanent": True}],
    "headers": [
        {"source": "/(.*)\\.md", "headers": [{"key": "Content-Type", "value": "text/markdown; charset=utf-8"}]},
        {"source": "/(llms|llms-full)\\.txt", "headers": [{"key": "Content-Type", "value": "text/plain; charset=utf-8"}]},
    ],
}
json.dump(vercel, open("vercel.json", "w", encoding="utf-8"), indent=2)
open("vercel.json", "a").write("\n")
print(f"{len(pages)} pages ({sum(p['kind'] == 'article' for p in pages)} articles, {len(reports)} reports), built {SOURCE_DATE}")
