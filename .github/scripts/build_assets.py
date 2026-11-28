"""Build the static profile assets in light and dark: banner, research impact, stack chips, Connect buttons.

Run from the repository root:  python3 .github/scripts/build_assets.py
Needs fontTools + brotli (pip install fonttools brotli).
Edit the settings in the CONTENT section, then run it again.
"""
from xml.sax.saxutils import escape

from common import THEMES, brand, doc, faces, glyph, sans, wrap, width, write

# ================================================================ CONTENT

NAME = "Rahul Raoniar"
EYEBROW = "PH.D. · PROJECT RESEARCH SCIENTIST · IIT BOMBAY"
ROLE = "Road Safety & Active Mobility Researcher"
ROLE2 = "iOS Developer · Data Science Blogger"
PLACE = "Mumbai, India"
PILL = "Open to collaborations"

IMPACT_NOTE = "Google Scholar · Nov 2026"
IMPACT = [("531", "Citations"), ("8", "h-index"), ("12", "Journal articles"),
          ("20", "Conference papers & talks"), ("15", "Journals I peer-review for")]

STACK = {  # file, label, simple-icons slug, brand colour
    "research": [("python", "Python", "python", "#3776AB"), ("r", "R", "r", "#276DC3"),
                 ("jupyter", "Jupyter", "jupyter", "#F37626"), ("pandas", "pandas", "pandas", "#150458"),
                 ("numpy", "NumPy", "numpy", "#4DABCF"), ("scikitlearn", "scikit-learn", "scikitlearn", "#F7931E"),
                 ("scipy", "SciPy", "scipy", "#8CAAE6"), ("plotly", "Plotly", "plotly", "#7A76FF")],
    "data": [("qgis", "QGIS", "qgis", "#589632"), ("mysql", "MySQL", "mysql", "#4479A1"),
             ("latex", "LaTeX", "latex", "#008080")],
    "ios": [("swift", "Swift", "swift", "#F05138"), ("swiftui", "SwiftUI", "swift", "#0A84FF"),
            ("xcode", "Xcode", "xcode", "#147EFB"), ("ios", "iOS", "apple", "#000000")],
    "tools": [("streamlit", "Streamlit", "streamlit", "#FF4B4B"), ("fastapi", "FastAPI", "fastapi", "#009688"),
              ("docker", "Docker", "docker", "#2496ED"), ("anaconda", "Anaconda", "anaconda", "#44A833"),
              ("googlecolab", "Google Colab", "googlecolab", "#F9AB00"), ("git", "Git", "git", "#F05032"),
              ("github", "GitHub", "github", "#181717"), ("claudecode", "Claude Code", "claude", "#D97757")],
}

BUTTONS = [  # file, label, glyph, colour
    ("website", "rahulraoniar.com", "globe", "#1D6F9C"),
    ("googlescholar", "Google Scholar", "googlescholar", "#4285F4"),
    ("researchgate", "ResearchGate", "researchgate", "#00CCBB"),
    ("orcid", "ORCID", "orcid", "#A6CE39"),
    ("linkedin", "LinkedIn", "linkedin", "#0A66C2"),
    ("medium", "Medium", "medium", "#000000"),
    ("youtube", "YouTube", "youtube", "#FF0000"),
    ("x", "X", "x", "#000000"),
]


# ================================================================ stack chips

def chip(label, slug, colour, theme, css):
    t = THEMES[theme]
    w = round(38 + width(sans(500), label, 13.5) + 14)
    body = (f'<rect x="0.5" y="0.5" width="{w - 1}" height="35" rx="10" fill="{t["card"]}" stroke="{t["border"]}"/>'
            f'<svg x="11" y="9" width="18" height="18" viewBox="0 0 24 24">{glyph(slug, colour, theme)}</svg>'
            f'<text x="37" y="23" font-size="13.5" font-weight="500" fill="{t["text"]}">{escape(label)}</text>')
    return doc(w, 36, label, css, body, theme, frame=False)


# ================================================================ Connect buttons

def button(label, slug, colour, theme, css):
    t = THEMES[theme]
    w = round(44 + width(sans(500), label, 14) + 16)
    body = (f'<rect x="0.5" y="0.5" width="{w - 1}" height="39" rx="11" fill="{t["card"]}" stroke="{t["border"]}"/>'
            f'<svg x="13" y="9.5" width="21" height="21" viewBox="0 0 24 24">{glyph(slug, colour, theme)}</svg>'
            f'<text x="44" y="25" font-size="14" font-weight="500" fill="{t["text"]}">{escape(label)}</text>')
    return doc(w, 40, label, css, body, theme, frame=False)


# ================================================================ research impact

def impact(theme, css):
    t = THEMES[theme]
    W, H = 840, 178
    o = [f'<text x="28" y="38" font-size="15" font-weight="700" fill="{t["text"]}">Research impact</text>',
         f'<text x="812" y="38" text-anchor="end" font-size="12.5" font-weight="500" fill="{t["muted"]}">'
         f'{escape(IMPACT_NOTE)}</text>']
    gap, n = 12, len(IMPACT)
    tw = (W - 56 - gap * (n - 1)) / n
    for i, (num, label) in enumerate(IMPACT):
        x = 28 + i * (tw + gap)
        o.append(f'<g class="in" style="animation-delay:{0.08 * i:.2f}s">'
                 f'<rect x="{x:.1f}" y="56" width="{tw:.1f}" height="98" rx="11" fill="{t["card2"]}" stroke="{t["border"]}"/>'
                 f'<text x="{x + 16:.1f}" y="100" class="serif" font-size="36" font-weight="600" fill="{t["accent"]}">{num}</text>')
        for j, line in enumerate(wrap(label, sans(500), 12.5, tw - 30)):
            o.append(f'<text x="{x + 16:.1f}" y="{124 + j * 15}" font-size="12.5" font-weight="500" fill="{t["muted"]}">'
                     f'{escape(line)}</text>')
        o.append('</g>')
    return doc(W, H, "Research impact", css, "".join(o), theme,
               desc=", ".join(f"{n} {l}" for n, l in IMPACT))


# ================================================================ banner

PALETTE = {
    "light": dict(
        sky1="#E4F1FA", sky2="#FBFDFF", border="#D1D9E0", name="#1B1624", accent="#1D6F9C", ink2="#4B4555",
        muted="#6E7681", dots="#1D6F9C", dotsop="0.10", glow="#7FC0E4", glowop="0.30",
        bld1="#D5E6F1", bld2="#C3D9E8", win="#FFFFFF", winop="0.75",
        walk="#CDD5DC", road="#46505C", stripe="#F4F6F8", lane="#F2C14E", orb="#FFD47A", orbop="0.95",
        tree="#3FA877", tree2="#2F8A61", trunk="#8B6B4A", phone="#1B1624", screen="#FFFFFF", bar="#2A8FC4",
        barok="#3FA877", skin="#C68B59", skin2="#8D5A3B", shirt="#2A8FC4", shirt2="#E8735A", pants="#2E3440",
        bike="#1D6F9C", pole="#57606A", sigbox="#1F2328", car="#F2C14E", car2="#D9A93A", glass="#BFE0F2",
        shadow="#000000", shadowop="0.18", pill="#FFFFFF", pillb="#D1D9E0", green="#1A7F5A"),
    "dark": dict(
        sky1="#0A0F1C", sky2="#121826", border="#3D444D", name="#F5F1EA", accent="#6CC3F0", ink2="#CFC8D6",
        muted="#9198A1", dots="#6CC3F0", dotsop="0.10", glow="#1D6F9C", glowop="0.35",
        bld1="#18202D", bld2="#1F2938", win="#F2CC60", winop="0.85",
        walk="#272E39", road="#1C222B", stripe="#C9D1D9", lane="#C9A23C", orb="#F5F1EA", orbop="0.95",
        tree="#2F8A61", tree2="#236B4B", trunk="#5E4A36", phone="#05070B", screen="#1A202B", bar="#6CC3F0",
        barok="#56C98F", skin="#B07A4E", skin2="#7A4E33", shirt="#4AA3D6", shirt2="#E8735A", pants="#0B0E14",
        bike="#6CC3F0", pole="#8B949E", sigbox="#05070B", car="#E0B34A", car2="#B88E2E", glass="#2B3A4C",
        shadow="#000000", shadowop="0.5", pill="#151B23", pillb="#3D444D", green="#56C98F"),
}

WALKER = ('M0-4.5a2 2 0 1 0 .01 0Zm-2.2 3.6 2.6-.4 2 2.6 2 .9-.5 1-2.5-1-1-1.2-.6 3 2.2 2.4.8 4.6-1.3.2-.8-4-2.3-2.2'
          '-1.2 6.1h-1.4l1.6-8.2-1.2.8-.4 2.6-1.3-.2.6-3.4Z')


def banner(theme, css):
    p = PALETTE[theme]
    W, H = 1200, 320
    night = theme == "dark"
    o = ['<defs>',
         f'<clipPath id="panel"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18"/></clipPath>',
         f'<linearGradient id="sky" x1="0" y1="0" x2="0.35" y2="1"><stop offset="0" stop-color="{p["sky1"]}"/>'
         f'<stop offset="1" stop-color="{p["sky2"]}"/></linearGradient>',
         f'<radialGradient id="orbglow"><stop offset="0" stop-color="{p["orb"]}" stop-opacity="0.45"/>'
         f'<stop offset="1" stop-color="{p["orb"]}" stop-opacity="0"/></radialGradient>',
         f'<radialGradient id="textglow"><stop offset="0" stop-color="{p["glow"]}" stop-opacity="{p["glowop"]}"/>'
         f'<stop offset="1" stop-color="{p["glow"]}" stop-opacity="0"/></radialGradient>',
         '<radialGradient id="sigglow"><stop offset="0" stop-color="#3FE08A" stop-opacity="0.6"/>'
         '<stop offset="1" stop-color="#3FE08A" stop-opacity="0"/></radialGradient>',
         '<linearGradient id="beam" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#FFE7A3" stop-opacity="0"/>'
         '<stop offset="1" stop-color="#FFE7A3" stop-opacity="0.45"/></linearGradient>',
         '<radialGradient id="lampglow" cx="0.5" cy="0" r="1"><stop offset="0" stop-color="#FFD47A" stop-opacity="0.35"/>'
         '<stop offset="1" stop-color="#FFD47A" stop-opacity="0"/></radialGradient>',
         f'<pattern id="dots" width="18" height="18" patternUnits="userSpaceOnUse">'
         f'<circle cx="2" cy="2" r="1.1" fill="{p["dots"]}" fill-opacity="{p["dotsop"]}"/></pattern>',
         '<linearGradient id="dotfade" x1="0" x2="1"><stop offset="0" stop-color="#fff"/>'
         '<stop offset="0.55" stop-color="#fff" stop-opacity="0.6"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>',
         '<mask id="dotmask"><rect width="700" height="320" fill="url(#dotfade)"/></mask>',
         f'<linearGradient id="fade" x1="0" x2="1"><stop offset="0" stop-color="{p["sky2"]}"/>'
         f'<stop offset="1" stop-color="{p["sky2"]}" stop-opacity="0"/></linearGradient>',
         '<filter id="shadow" x="-30%" y="-20%" width="160%" height="150%"><feDropShadow dx="0" dy="8" stdDeviation="10" '
         f'flood-color="#000" flood-opacity="{0.5 if night else 0.18}"/></filter>',
         '</defs>',
         '<style>', css,
         f'.name{{font-family:"FRA",Georgia,serif;font-weight:600;font-size:68px;fill:{p["name"]};letter-spacing:-1.2px}}',
         '@keyframes blink{0%,100%{opacity:1}50%{opacity:.35}}',
         '@keyframes ride{from{transform:translateX(-36px)}to{transform:translateX(0)}}',
         '@keyframes twinkle{0%,100%{opacity:.25}50%{opacity:1}}',
         '@keyframes float{0%,100%{transform:translateY(0)}50%{transform:translateY(-4px)}}',
         '@keyframes pulse{0%{r:4;opacity:.7}100%{r:11;opacity:0}}',
         '.sig{animation:blink 2.4s ease-in-out infinite}',
         '.ride{animation:ride 1.6s cubic-bezier(.2,.8,.2,1) both}',
         '.tw{animation:twinkle 3.2s ease-in-out infinite}',
         '.float{animation:float 6s ease-in-out infinite}',
         '.pulse{animation:pulse 2s ease-out infinite}',
         '@media (prefers-reduced-motion:reduce){*{animation:none!important}}',
         '</style>',
         '<g clip-path="url(#panel)">',
         f'<rect width="{W}" height="{H}" fill="url(#sky)"/>',
         '<rect width="700" height="320" fill="url(#dots)" mask="url(#dotmask)"/>',
         '<ellipse cx="260" cy="170" rx="330" ry="150" fill="url(#textglow)"/>']

    # sun or moon, stars, clouds
    o.append('<circle cx="1120" cy="62" r="76" fill="url(#orbglow)"/>')
    if night:
        o.append(f'<circle cx="1120" cy="62" r="22" fill="{p["orb"]}" opacity="{p["orbop"]}"/>'
                 f'<circle cx="1130" cy="55" r="20" fill="{p["sky1"]}"/>')
        for i, (x, y, r) in enumerate([(820, 40, 1.4), (870, 82, 1), (930, 30, 1.2), (990, 70, 1.6), (1050, 26, 1),
                                       (1180, 110, 1.2), (760, 120, 1), (1010, 120, 1), (690, 22, 1.2), (560, 40, 1),
                                       (610, 110, 1.1), (1170, 20, 1)]):
            o.append(f'<circle class="tw" style="animation-delay:{i * 0.37:.2f}s" cx="{x}" cy="{y}" r="{r}" fill="#FFFFFF"/>')
    else:
        o.append(f'<circle cx="1120" cy="62" r="22" fill="{p["orb"]}" opacity="{p["orbop"]}"/>')
        for cx, cy in ((900, 60), (1010, 100)):
            o.append(f'<g fill="#FFFFFF" opacity="0.92"><ellipse cx="{cx}" cy="{cy}" rx="34" ry="11"/>'
                     f'<ellipse cx="{cx - 14}" cy="{cy - 8}" rx="16" ry="12"/><ellipse cx="{cx + 10}" cy="{cy - 10}" rx="18" ry="14"/></g>')

    # skyline
    blds = [(800, 150, 46), (850, 120, 38), (892, 168, 52), (948, 104, 34), (986, 140, 58), (1048, 160, 40),
            (1092, 128, 46), (1142, 150, 60)]
    for i, (x, top, w) in enumerate(blds):
        fill = p["bld2"] if i % 2 else p["bld1"]
        o.append(f'<rect x="{x}" y="{top}" width="{w}" height="{236 - top}" fill="{fill}"/>')
        for wy in range(top + 10, 222, 16):
            for wx in range(x + 7, x + w - 8, 11):
                if (wx * 7 + wy * 3 + i) % 5 < (2 if night else 5):
                    o.append(f'<rect x="{wx}" y="{wy}" width="5" height="7" rx="1" fill="{p["win"]}" opacity="{p["winop"]}"/>')

    # tree
    o.append(f'<rect x="1158" y="196" width="6" height="42" fill="{p["trunk"]}"/>'
             f'<circle cx="1161" cy="186" r="22" fill="{p["tree"]}"/><circle cx="1148" cy="200" r="14" fill="{p["tree2"]}"/>'
             f'<circle cx="1176" cy="198" r="15" fill="{p["tree2"]}"/>')

    # pavement, road, markings
    o.append(f'<rect x="500" y="234" width="{W}" height="12" fill="{p["walk"]}"/>'
             f'<rect x="500" y="246" width="{W}" height="80" fill="{p["road"]}"/>')
    for x in range(560, 1200, 46):
        if not 860 <= x <= 1020:
            o.append(f'<rect x="{x}" y="285" width="24" height="3" rx="1.5" fill="{p["lane"]}" opacity="0.8"/>')
    for i in range(6):  # zebra bars run parallel to the road, stacked across it
        o.append(f'<rect x="882" y="{251 + i * 11}" width="118" height="6" rx="1" fill="{p["stripe"]}" opacity="0.92"/>')
    o.append(f'<rect x="1018" y="250" width="4" height="66" fill="{p["stripe"]}" opacity="0.7"/>')  # stop line
    o.append('<rect x="499" y="226" width="200" height="100" fill="url(#fade)"/>')

    # street lamp
    o.append(f'<rect x="1088" y="150" width="4" height="86" fill="{p["pole"]}"/>'
             f'<path d="M1090 152 q0 -10 14 -10 h8" fill="none" stroke="{p["pole"]}" stroke-width="4"/>'
             f'<rect x="1106" y="139" width="16" height="6" rx="2" fill="{p["pole"]}"/>')
    if night:
        o.append('<path d="M1108 145 L1080 246 L1150 246 L1122 145 Z" fill="url(#lampglow)"/>')

    # pedestrian signal
    o.append(f'<rect x="1030" y="150" width="5" height="86" fill="{p["pole"]}"/>'
             f'<rect x="1018" y="112" width="29" height="50" rx="5" fill="{p["sigbox"]}"/>'
             f'<circle cx="1032.5" cy="125" r="8" fill="#D64545" opacity="0.25"/>')
    if night:
        o.append('<circle class="sig" cx="1032.5" cy="148" r="24" fill="url(#sigglow)"/>')
    o.append(f'<g class="sig" transform="translate(1031.6 149) scale(1.25)" fill="#3FE08A"><path d="{WALKER}"/></g>')

    # car waiting behind the stop line
    cx, cy = 1030, 300
    o.append(f'<ellipse cx="{cx + 52}" cy="{cy + 2}" rx="54" ry="5" fill="{p["shadow"]}" opacity="{p["shadowop"]}"/>'
             f'<path d="M{cx + 4} {cy - 8} q0 -14 14 -16 l14 -2 l14 -16 q4 -4 10 -4 h28 q6 0 10 5 l12 15 '
             f'q16 2 16 14 v10 h-118 z" fill="{p["car"]}"/>'
             f'<path d="M{cx + 36} {cy - 25} l11 -13 q2 -2 5 -2 h12 v15 z M{cx + 69} {cy - 25} v-15 h12 q3 0 5 3 l9 12 z" '
             f'fill="{p["glass"]}"/>'
             f'<rect x="{cx + 4}" y="{cy - 14}" width="7" height="5" rx="2" fill="#FFF3C4"/>'
             f'<circle cx="{cx + 28}" cy="{cy - 2}" r="10" fill="#1B1F24"/><circle cx="{cx + 28}" cy="{cy - 2}" r="4" fill="#8B949E"/>'
             f'<circle cx="{cx + 92}" cy="{cy - 2}" r="10" fill="#1B1F24"/><circle cx="{cx + 92}" cy="{cy - 2}" r="4" fill="#8B949E"/>'
             f'<rect x="{cx + 50}" y="{cy - 20}" width="2" height="18" fill="{p["car2"]}"/>')
    if night:
        o.append(f'<path d="M{cx + 5} {cy - 12} L{cx - 22} {cy - 20} L{cx - 22} {cy - 2} Z" fill="url(#beam)" transform="scale(-1 1) translate({-2 * cx - 10} 0)"/>')

    # parent and child on the crossing
    def person(x, foot, h, shirt, skin, stride=1.0):
        s = h / 70
        return (f'<ellipse cx="{x}" cy="{foot + 1}" rx="{12 * s:.1f}" ry="2.5" fill="{p["shadow"]}" opacity="{p["shadowop"]}"/>'
                f'<g transform="translate({x} {foot}) scale({s:.3f})" stroke-linecap="round">'
                f'<path d="M-3 -30 L-9 0 M3 -30 L{7 * stride:.1f} 0" stroke="{p["pants"]}" stroke-width="7" fill="none"/>'
                f'<rect x="-9" y="-56" width="18" height="30" rx="8" fill="{shirt}"/>'
                f'<path d="M-6 -50 L-14 -32" stroke="{shirt}" stroke-width="6" fill="none"/>'
                f'<circle cx="0" cy="-64" r="8" fill="{skin}"/></g>')
    o.append(person(945, 302, 74, p["shirt"], p["skin2"]) + person(972, 304, 46, p["shirt2"], p["skin"], 0.8))
    o.append(f'<path d="M951 268 Q960 280 966 283" stroke="{p["shirt"]}" stroke-width="4.5" fill="none" stroke-linecap="round"/>')

    # cyclist
    bx, by = 690, 300
    o.append('<g class="ride">'
             f'<ellipse cx="{bx + 28}" cy="{by + 17}" rx="40" ry="3" fill="{p["shadow"]}" opacity="{p["shadowop"]}"/>'
             f'<g fill="none" stroke="{p["bike"]}" stroke-width="3.5" stroke-linejoin="round" stroke-linecap="round">'
             f'<circle cx="{bx}" cy="{by}" r="16"/><circle cx="{bx + 56}" cy="{by}" r="16"/>'
             f'<path d="M{bx} {by} L{bx + 20} {by - 26} L{bx + 46} {by - 26} L{bx + 56} {by} M{bx + 20} {by - 26} L{bx + 28} {by} '
             f'L{bx + 46} {by - 26} M{bx + 16} {by - 32} h10 M{bx + 44} {by - 32} l4 -6"/></g>'
             f'<g stroke-linecap="round" fill="none">'
             f'<path d="M{bx + 22} {by - 34} L{bx + 36} {by - 14} L{bx + 28} {by}" stroke="{p["pants"]}" stroke-width="6"/>'
             f'<path d="M{bx + 22} {by - 36} L{bx + 34} {by - 62}" stroke="{p["shirt2"]}" stroke-width="13"/>'
             f'<path d="M{bx + 34} {by - 56} L{bx + 47} {by - 38}" stroke="{p["shirt2"]}" stroke-width="5"/></g>'
             f'<circle cx="{bx + 38}" cy="{by - 72}" r="8" fill="{p["skin"]}"/>'
             f'<path d="M{bx + 29} {by - 74} a10 9 0 0 1 19 -2 z" fill="{p["accent"]}"/></g>')

    # iPhone with a falling crash chart
    px, py = 578, 26
    o.append(f'<g class="float"><g filter="url(#shadow)" transform="rotate(-6 {px + 50} {py + 95})">'
             f'<rect x="{px}" y="{py}" width="100" height="190" rx="18" fill="{p["phone"]}"/>'
             f'<rect x="{px + 5}" y="{py + 5}" width="90" height="180" rx="14" fill="{p["screen"]}"/>'
             f'<rect x="{px + 36}" y="{py + 11}" width="28" height="8" rx="4" fill="{p["phone"]}"/>'
             f'<text x="{px + 14}" y="{py + 40}" font-size="8.5" font-weight="700" letter-spacing=".6" fill="{p["muted"]}">CRASHES / YR</text>'
             f'<text x="{px + 14}" y="{py + 61}" font-size="18" font-weight="700" fill="{p["name"]}">−38%</text>')
    for i, v in enumerate([62, 56, 48, 40, 31, 24]):
        c = p["barok"] if i >= 4 else p["bar"]
        o.append(f'<rect x="{px + 14 + i * 12}" y="{py + 150 - v}" '
                 f'width="8" height="{v}" rx="2" fill="{c}"/>')
    o.append(f'<path d="M{px + 14} {py + 154} h72" stroke="{p["muted"]}" stroke-width="1" opacity="0.5"/>'
             f'<rect x="{px + 30}" y="{py + 168}" width="40" height="4" rx="2" fill="{p["muted"]}" opacity="0.6"/></g></g>')

    # text
    o.append(f'<text x="64" y="94" font-size="13" font-weight="700" letter-spacing="2.2" fill="{p["muted"]}">{escape(EYEBROW)}</text>')
    o.append(f'<text x="60" y="166" class="name">{NAME}</text>')
    o.append(f'<text x="64" y="208" font-size="23" font-weight="700" fill="{p["accent"]}">{escape(ROLE)}</text>')
    o.append(f'<text x="64" y="238" font-size="19" font-weight="500" fill="{p["ink2"]}">{escape(ROLE2)}</text>')
    pw = width(sans(500), PLACE, 15)
    o.append(f'<g transform="translate(64 258)">'
             f'<path d="M7 3a6 6 0 0 0-6 6c0 4.5 6 10 6 10s6-5.5 6-10a6 6 0 0 0-6-6Zm0 8.2a2.2 2.2 0 1 1 0-4.4 2.2 2.2 0 0 1 0 4.4Z" fill="{p["muted"]}"/>'
             f'<text x="20" y="16" font-size="15" font-weight="500" fill="{p["muted"]}">{PLACE}</text></g>')
    px0 = 64 + 20 + pw + 18
    pill_w = 34 + width(sans(500), PILL, 13.5) + 14
    o.append(f'<g transform="translate({px0:.1f} 255)">'
             f'<rect x="0.5" y="0.5" width="{pill_w:.1f}" height="26" rx="13" fill="{p["pill"]}" stroke="{p["pillb"]}"/>'
             f'<circle class="pulse" cx="16" cy="13.5" r="4" fill="{p["green"]}"/>'
             f'<circle cx="16" cy="13.5" r="4" fill="{p["green"]}"/>'
             f'<text x="28" y="18" font-size="13.5" font-weight="500" fill="{p["ink2"]}">{escape(PILL)}</text></g>')

    o.append('</g>')
    o.append(f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="18.5" fill="none" stroke="{p["border"]}"/>')
    title = (f'{NAME}, {ROLE} and {ROLE2}, {PLACE}. Illustration of a parent and child on a zebra crossing '
             f'while a car waits, a cyclist, a pedestrian signal and an iPhone showing falling crash numbers.')
    return doc(W, H, title, "", "".join(o), theme, frame=False)


# ================================================================ main

def main():
    banner_css = faces(serif600=NAME, sans700=EYEBROW + ROLE + "CRASHES / YR−38%",
                       sans500=ROLE2 + PLACE + PILL)
    impact_css = faces(serif600="".join(n for n, _ in IMPACT), sans700="Research impact",
                       sans500=IMPACT_NOTE + "".join(l for _, l in IMPACT) + "…")
    chip_css = faces(sans500="".join(c[1] for g in STACK.values() for c in g))
    btn_css = faces(sans500="".join(b[1] for b in BUTTONS))
    for theme in THEMES:
        write(f"assets/banner-{theme}.svg", banner(theme, banner_css))
        write(f"assets/impact/{theme}.svg", impact(theme, impact_css))
        for group in STACK.values():
            for fname, label, slug, colour in group:
                write(f"assets/stack/{theme}/{fname}.svg", chip(label, slug, colour, theme, chip_css))
        for fname, label, slug, colour in BUTTONS:
            write(f"assets/social/{theme}/{fname}.svg", button(label, slug, colour, theme, btn_css))
    print("static assets written")


if __name__ == "__main__":
    main()
