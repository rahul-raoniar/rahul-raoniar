"""Refresh the live parts of the profile (run daily by .github/workflows/refresh.yml).

Writes, in light and dark:
  assets/{theme}/activity.svg          GitHub activity: metrics, top languages, contribution heatmap
  assets/{theme}/featured/{slug}.svg   featured work cards, with live stars and forks
and rewrites the "Latest writing" list in README.md from the blog and Medium feeds.

Usage:
  GITHUB_TOKEN=... python3 .github/scripts/live.py
"""
import datetime as dt
import email.utils
import json
import os
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

import common
from common import NEON, doc, faces, glyph, octicon, sans, width, wrap, write

USER = "rahul-raoniar"
FEEDS = [("Blog", "https://www.rahulraoniar.com/blog/feed.xml"),
         ("Medium", "https://medium.com/feed/@rahulraoniar")]
POSTS = 4

# slug, kind, repo (or None), kicker, title, description (None = repo description), url, glyph, colour
FEATURED = [
    ("pysustrans", "repo", "pysustrans", "PYTHON LIBRARY", "pysustrans",
     "Transportation data analytics library for Python",
     "https://github.com/rahul-raoniar/pysustrans", "python", "#4B8BFF"),
    ("distfitter", "repo", "distribution_fitter_streamlit_app", "WEB APP", "Distribution Fitter",
     "Fit and compare probability distributions to your data in the browser, built with Streamlit",
     "https://github.com/rahul-raoniar/distribution_fitter_streamlit_app", "streamlit", "#FF2E97"),
    ("blogs", "repo", "Rahul_Raoniar_Blogs", "CODE & DATA", "Tutorial notebooks",
     "Notebooks and data behind 40+ data science and statistics tutorials",
     "https://github.com/rahul-raoniar/Rahul_Raoniar_Blogs", "jupyter", "#FF8A3D"),
    ("youtube", "link", None, "YOUTUBE", "The Researcher's Guide",
     "45+ tutorial videos on data science, statistics and research methods",
     "https://www.youtube.com/c/TheResearchersGuide", "youtube", "#FF3B5C"),
]


# ================================================================ data

def gql(query, variables, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "profile-readme-refresh"})
    with urllib.request.urlopen(req, timeout=60) as r:
        body = json.load(r)
    if body.get("errors"):
        raise RuntimeError(body["errors"])
    return body["data"]


def fetch(token):
    q = """query($login:String!, $cursor:String) { user(login:$login) {
      createdAt
      repositories(first:100, after:$cursor, ownerAffiliations:OWNER, privacy:PUBLIC) {
        totalCount pageInfo { hasNextPage endCursor }
        nodes { name isFork stargazerCount forkCount description primaryLanguage { name color } } } } }"""
    repos, cursor = [], None
    while True:
        u = gql(q, {"login": USER, "cursor": cursor}, token)["user"]
        repos += u["repositories"]["nodes"]
        if not u["repositories"]["pageInfo"]["hasNextPage"]:
            break
        cursor = u["repositories"]["pageInfo"]["endCursor"]
    public = u["repositories"]["totalCount"]

    q_cal = """query($login:String!, $from:DateTime!, $to:DateTime!) { user(login:$login) {
      contributionsCollection(from:$from, to:$to) { contributionCalendar {
        weeks { contributionDays { date contributionCount } } } } } }"""
    start = dt.datetime.fromisoformat(u["createdAt"].replace("Z", "+00:00"))
    now = dt.datetime.now(dt.timezone.utc)
    days = {}
    while start < now:
        end = min(start + dt.timedelta(days=365), now)
        cal = gql(q_cal, {"login": USER, "from": start.isoformat(), "to": end.isoformat()}, token)
        for w in cal["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]:
            for d in w["contributionDays"]:
                days[d["date"]] = d["contributionCount"]
        start = end
    return {"repos": repos, "public": public, "days": days}


def streaks(days):
    dates = sorted(days)
    longest = run = 0
    for d in dates:
        run = run + 1 if days[d] > 0 else 0
        longest = max(longest, run)
    current = 0
    for i, d in enumerate(reversed(dates)):
        if days[d] > 0:
            current += 1
        elif i == 0:
            continue  # today may not have a contribution yet
        else:
            break
    return longest, current


# ================================================================ activity card

def activity(data, css):
    t = NEON
    W, H = 840, 420
    repos = [r for r in data["repos"] if not r["isFork"]]
    stars = sum(r["stargazerCount"] for r in data["repos"])
    today = dt.date.today()
    year_ago = today - dt.timedelta(days=364)
    last_year = sum(c for d, c in data["days"].items() if dt.date.fromisoformat(d) >= year_ago)
    longest, current = streaks(data["days"])

    o = [f'<text x="{W - 24}" y="34" text-anchor="end" font-size="11" font-weight="500" fill="{t["faint"]}">'
         f'Updated {today.strftime("%-d %b %Y")}</text>']

    tiles = [("star", f'{stars:,}', "Stars earned", t["yellow"]),
             ("commit", f'{last_year:,}', "Contributions, past year", t["pink"]),
             ("repo", f'{data["public"]:,}', "Public repositories", t["cyan"]),
             ("flame", f'{max(longest, current):,}', "Day streak, " + ("current" if current and current >= longest else "longest"),
              t["lime"])]
    tw, th = 186, 80
    for i, (ic, num, label, col) in enumerate(tiles):
        x, y = 24 + (i % 2) * (tw + 12), 48 + (i // 2) * (th + 12)
        o.append(f'<g class="in" style="animation-delay:{0.1 * i:.2f}s">'
                 f'<rect x="{x}" y="{y}" width="{tw}" height="{th}" rx="12" fill="{t["panel2"]}" stroke="{t["border"]}"/>'
                 + octicon(ic, x + tw - 30, y + 14, col, 15) +
                 f'<text x="{x + 16}" y="{y + 44}" font-size="30" font-weight="900" letter-spacing="-.5" fill="url(#g)">{num}</text>'
                 f'<text x="{x + 16}" y="{y + 66}" font-size="12" font-weight="500" fill="{t["muted"]}">{escape(label)}</text></g>')

    # top languages by number of repositories
    counts = {}
    for r in repos:
        lang = r["primaryLanguage"]
        if lang:
            counts.setdefault(lang["name"], [0, lang["color"] or "#8B949E"])[0] += 1
    items = sorted(counts.items(), key=lambda kv: (-kv[1][0], kv[0]))[:6]
    total = sum(v[0] for _, v in items) or 1
    lx, ly, lw = 432, 48, 384
    o.append(f'<rect x="{lx}" y="{ly}" width="{lw}" height="172" rx="12" fill="{t["panel2"]}" stroke="{t["border"]}"/>'
             f'<text x="{lx + 18}" y="{ly + 30}" font-size="13" font-weight="700" fill="{t["text"]}">Top languages</text>'
             f'<text x="{lx + lw - 18}" y="{ly + 30}" text-anchor="end" font-size="11.5" font-weight="500" fill="{t["faint"]}">by repository</text>'
             f'<clipPath id="bar"><rect x="{lx + 18}" y="{ly + 44}" width="{lw - 36}" height="10" rx="5"/></clipPath>'
             f'<g clip-path="url(#bar)"><rect x="{lx + 18}" y="{ly + 44}" width="{lw - 36}" height="10" fill="{t["track"]}"/>')
    x = lx + 18
    for i, (name, (n, c)) in enumerate(items):
        w = (lw - 36) * n / total
        o.append(f'<rect x="{x:.2f}" y="{ly + 44}" width="0" height="10" fill="{c}">'
                 f'<animate attributeName="width" from="0" to="{max(w - 2, 1.5):.2f}" dur=".9s" begin="{0.15 * i:.2f}s" fill="freeze" '
                 f'calcMode="spline" keySplines=".2 .8 .2 1"/></rect>')
        x += w
    o.append('</g>')
    for i, (name, (n, c)) in enumerate(items):
        cx, cy = lx + 18 + (i % 2) * 180, ly + 86 + (i // 2) * 28
        o.append(f'<g class="in" style="animation-delay:{0.1 + 0.06 * i:.2f}s"><circle cx="{cx + 5}" cy="{cy - 4}" r="5" fill="{c}" filter="url(#glow)"/>'
                 f'<text x="{cx + 17}" y="{cy}" font-size="12.5" font-weight="500" fill="{t["text"]}">{escape(name)}'
                 f'<tspan fill="{t["muted"]}"> {100 * n / total:.0f}%</tspan></text></g>')

    # contribution heatmap, last 53 weeks ending this week, with a shimmer running across it
    end = today + dt.timedelta(days=(5 - today.weekday()) % 7)  # Saturday of this week
    start = end - dt.timedelta(days=53 * 7 - 1)
    vals = sorted(c for d, c in data["days"].items() if c > 0 and dt.date.fromisoformat(d) >= start)
    qs = [vals[int(len(vals) * q)] for q in (0.25, 0.5, 0.75)] if vals else [1, 2, 3]

    def level(c):
        if c <= 0:
            return 0
        return 1 + sum(c > q for q in qs)

    gx, gy, cell, gap = 62, 292, 11, 3
    o.append(f'<text x="24" y="262" font-size="13" font-weight="700" fill="{t["text"]}">'
             f'{last_year:,} contributions in the last year</text>')
    lg = W - 24 - 5 * 14 - 34
    o.append(f'<text x="{lg - 8}" y="262" text-anchor="end" font-size="11" fill="{t["faint"]}">Less</text>')
    for i in range(5):
        o.append(f'<rect x="{lg + i * 14}" y="252" width="11" height="11" rx="2.5" fill="{t["heat"][i]}"/>')
    o.append(f'<text x="{lg + 5 * 14 + 4}" y="262" font-size="11" fill="{t["faint"]}">More</text>')
    for label, row in (("Mon", 1), ("Wed", 3), ("Fri", 5)):
        o.append(f'<text x="24" y="{gy + row * (cell + gap) + 9}" font-size="10.5" fill="{t["faint"]}">{label}</text>')
    o.append('<style>@keyframes sh{0%,100%{opacity:1}50%{opacity:.45}}.sh{animation:sh 3.5s ease-in-out infinite}</style>')
    d, last_month = start, None
    while d <= end:
        wk = (d - start).days // 7
        row = (d.weekday() + 1) % 7  # Sunday first
        x, y = gx + wk * (cell + gap), gy + row * (cell + gap)
        if row == 0 and d.month != last_month and d.day <= 7:
            o.append(f'<text x="{x}" y="{gy - 8}" font-size="10.5" fill="{t["faint"]}">{d.strftime("%b")}</text>')
            last_month = d.month
        if d <= today:
            c = data["days"].get(d.isoformat(), 0)
            lv = level(c)
            anim = f' class="sh" style="animation-delay:{wk * 0.06 + row * 0.03:.2f}s"' if lv else ""
            o.append(f'<rect{anim} x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2.5" fill="{t["heat"][lv]}">'
                     f'<title>{c} on {d.isoformat()}</title></rect>')
        d += dt.timedelta(days=1)

    return doc(W, H, "GitHub activity", css, "".join(o), "neon",
               desc=f"{stars} stars, {last_year} contributions in the last year, {data['public']} public repositories")


# ================================================================ featured cards

def card(i, item, repo, css):
    slug, kind, _, kicker, title, desc, url, gl, colour = item
    t = NEON
    W, H = 410, 170
    desc = desc or (repo or {}).get("description") or ""
    o = [f'<circle cx="46" cy="46" r="24" fill="{t["panel"]}" stroke="{colour}" stroke-width="1.6" filter="url(#glow)"/>'
         f'<circle cx="46" cy="46" r="24" fill="{t["panel"]}"/>'
         f'<circle cx="46" cy="46" r="24" fill="none" stroke="{colour}" stroke-width="1.6"/>'
         f'<svg x="34" y="34" width="24" height="24" viewBox="0 0 24 24">{glyph(gl, colour, "neon")}</svg>',
         f'<text x="84" y="38" font-size="10.5" font-weight="700" letter-spacing="1.6" fill="{colour}">{escape(kicker)}</text>',
         f'<text x="84" y="60" font-size="18" font-weight="900" letter-spacing="-.2" fill="{t["text"]}">{escape(title)}</text>',
         f'<g>{octicon("arrow", W - 42, 24, colour, 18)}'
         f'<animateTransform attributeName="transform" type="translate" values="0 0;3 -3;0 0" dur="2s" repeatCount="indefinite"/></g>']
    for j, line in enumerate(wrap(desc, sans(400), 13.5, W - 48)):
        o.append(f'<text x="24" y="{100 + j * 19}" font-size="13.5" fill="{t["muted"]}">{escape(line)}</text>')
    y = 150
    if repo:
        x = 24
        lang = repo.get("primaryLanguage")
        if lang:
            o.append(f'<circle cx="{x + 5}" cy="{y - 4}" r="5" fill="{lang["color"] or "#8B949E"}"/>'
                     f'<text x="{x + 15}" y="{y}" font-size="12.5" font-weight="500" fill="{t["text"]}">{escape(lang["name"])}</text>')
            x += 15 + width(sans(500), lang["name"], 12.5) + 16
        for ic, n in (("star", repo["stargazerCount"]), ("fork", repo["forkCount"])):
            if n:
                o.append(octicon(ic, x, y - 12, t["yellow"] if ic == "star" else t["muted"], 14) +
                         f'<text x="{x + 19}" y="{y}" font-size="12.5" font-weight="500" fill="{t["text"]}">{n:,}</text>')
                x += 19 + width(sans(500), f"{n:,}", 12.5) + 16
    else:
        cta = {"youtube": "Watch on YouTube →", "website": "Visit the website →"}.get(slug, "Open →")
        o.append(f'<text x="24" y="{y}" font-size="12.5" font-weight="700" fill="{colour}">{cta}</text>')
    body = "".join(o)
    # per-card border phase so the four borders don't move in lockstep
    svg = doc(W, H, title, css, body, "neon", desc=desc)
    return svg.replace('values="0;-', f'begin="{-i * 2}s" values="0;-', 1)


# ================================================================ latest writing

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (profile-readme-refresh)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def posts():
    out = []
    for source, url in FEEDS:
        try:
            root = ET.fromstring(get(url))
        except Exception as e:  # keep going with whatever feeds answered
            print(f"feed failed: {source}: {e}", file=sys.stderr)
            continue
        atom = "{http://www.w3.org/2005/Atom}"
        for e in root.iter(f"{atom}entry"):
            link = e.find(f"{atom}link").get("href")
            when = dt.datetime.fromisoformat(e.findtext(f"{atom}updated").replace("Z", "+00:00")).date()
            out.append((when, e.findtext(f"{atom}title").strip(), link, source))
        for i in root.iter("item"):
            when = email.utils.parsedate_to_datetime(i.findtext("pubDate")).date()
            link = i.findtext("link").split("?")[0]
            out.append((when, i.findtext("title").strip(), link, source))
    blog_days = {p[0] for p in out if p[3] == "Blog"}
    # a Medium post with a blog post on the same day is the same article republished: show the blog copy
    uniq = [p for p in out if p[3] == "Blog" or p[0] not in blog_days]
    return sorted(uniq, key=lambda p: p[0], reverse=True)[:POSTS]


def update_readme(items):
    if not items:
        return
    lines = [f'- [{title}]({link}) <sub>{source} · {when.strftime("%b %Y")}</sub>' for when, title, link, source in items]
    s = open("README.md").read()
    s = re.sub(r"(<!-- writing:start -->).*?(<!-- writing:end -->)",
               lambda m: m.group(1) + "\n" + "\n".join(lines) + "\n" + m.group(2), s, flags=re.S)
    with open("README.md", "w") as f:
        f.write(s)


# ================================================================ main

def main():
    token = os.environ.get("GITHUB_TOKEN") or sys.exit("GITHUB_TOKEN is not set")
    data = fetch(token)
    by_name = {r["name"]: r for r in data["repos"]}

    langs = "".join({r["primaryLanguage"]["name"] for r in data["repos"] if r["primaryLanguage"]})
    act_css = faces(sans700="GitHub activity Top languages contributions in the last year 0123456789,",
                    sans500="Updated Stars earned Contributions, past year Public repositories Longest streak Current streak "
                            "Day streak, current longest by repository JanFebMarAprMayJunJulAugSepOctNovDec 0123456789" + langs,
                    sans400="LessMore MonWedFri JanFebMarAprMayJunJulAugSepOctNovDec %0123456789",
                    sans900="0123456789,")
    text = "".join(i[3] + i[4] + (i[5] or "") for i in FEATURED) + "".join(
        (r.get("description") or "") + ((r.get("primaryLanguage") or {}).get("name") or "") for r in data["repos"])
    card_css = faces(sans900="".join(i[4] for i in FEATURED),
                     sans700=text + "Watch on YouTube → Visit the website Open", sans500=text + "0123456789,", sans400=text + "…")

    for theme in common.PALETTES:
        common.use(theme)
        write(f"assets/{theme}/activity.svg", activity(data, act_css))
        for i, item in enumerate(FEATURED):
            write(f"assets/{theme}/featured/{item[0]}.svg", card(i, item, by_name.get(item[2]), card_css))
    update_readme(posts())
    common.stamp_readme()
    print(f'public={data["public"]} stars={sum(r["stargazerCount"] for r in data["repos"])} '
          f'longest/current={streaks(data["days"])}')


if __name__ == "__main__":
    main()
