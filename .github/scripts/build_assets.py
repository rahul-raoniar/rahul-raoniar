"""Build the static profile assets (banner, stack icons, Connect buttons) in light and dark.

Run from the repository root:  python3 .github/scripts/build_assets.py
Needs fontTools + brotli (pip install fonttools brotli) to embed the font subsets.
Sources live in .github/scripts/src: DM Sans + Fraunces (SIL OFL), Simple Icons paths (CC0).
"""
import base64
import io
import os
import re
from xml.sax.saxutils import escape

from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

SRC = os.path.join(os.path.dirname(__file__), "src")
OUT = "assets"

THEMES = {
    "light": dict(tile="#F6F8FA", stroke="#D0D7DE", text="#1F2328", dim="#E6EDF3"),
    "dark": dict(tile="#161B22", stroke="#30363D", text="#E6EDF3", dim="#E6EDF3"),
}


# ---------------------------------------------------------------- fonts

def font(name, wght, opsz):
    f = TTFont(os.path.join(SRC, f"{name}-latin.woff2"))
    return instancer.instantiateVariableFont(f, {"wght": wght, "opsz": opsz})


def embed(f, family, text):
    """Subset a font to the characters in text and return an @font-face rule."""
    f = TTFont(io.BytesIO(_save(f)))
    opts = Options()
    opts.flavor = "woff2"
    opts.layout_features = ["kern", "liga"]
    sub = Subsetter(opts)
    sub.populate(text=text + " ")
    sub.subset(f)
    f.flavor = "woff2"
    data = base64.b64encode(_save(f)).decode()
    return f'@font-face{{font-family:"{family}";src:url(data:font/woff2;base64,{data}) format("woff2")}}'


def _save(f):
    b = io.BytesIO()
    f.save(b)
    return b.getvalue()


def width(f, text, size):
    cmap, hmtx = f.getBestCmap(), f["hmtx"]
    upm = f["head"].unitsPerEm
    return sum(hmtx[cmap[ord(c)]][0] for c in text) * size / upm


SANS = font("dm-sans", 600, 14)
SERIF = font("fraunces", 600, 144)
SANS_MED = font("dm-sans", 500, 14)
SANS_FONT = '"DMS",-apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif'


# ---------------------------------------------------------------- icons

def si(slug):
    """Path data and brand colour of a Simple Icons glyph (24x24 viewBox)."""
    s = open(os.path.join(SRC, f"{slug}.svg")).read()
    return re.search(r' d="([^"]+)"', s).group(1)


def lum(hexc):
    r, g, b = (int(hexc[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def tile_icon(title, slug, colour, theme):
    t = THEMES[theme]
    fill = t["dim"] if theme == "dark" and lum(colour) < 0.22 else colour
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 48 48" role="img">'
            f'<title>{escape(title)}</title>'
            f'<rect x="0.5" y="0.5" width="47" height="47" rx="10" fill="{t["tile"]}" stroke="{t["stroke"]}"/>'
            f'<svg x="9" y="9" width="30" height="30" viewBox="0 0 24 24"><g fill="{fill}"><path d="{si(slug)}"/></g></svg></svg>')


ICONS = [  # file, title, simple-icons slug, colour
    ("python", "Python", "python", "#3776AB"),
    ("r", "R", "r", "#276DC3"),
    ("jupyter", "Jupyter", "jupyter", "#F37626"),
    ("pandas", "pandas", "pandas", "#150458"),
    ("numpy", "NumPy", "numpy", "#4DABCF"),
    ("scikitlearn", "scikit-learn", "scikitlearn", "#F7931E"),
    ("scipy", "SciPy", "scipy", "#8CAAE6"),
    ("plotly", "Plotly", "plotly", "#7A76FF"),
    ("streamlit", "Streamlit", "streamlit", "#FF4B4B"),
    ("qgis", "QGIS", "qgis", "#589632"),
    ("latex", "LaTeX", "latex", "#008080"),
    ("swift", "Swift", "swift", "#F05138"),
    ("xcode", "Xcode", "xcode", "#147EFB"),
    ("ios", "iOS", "apple", "#000000"),
    ("fastapi", "FastAPI", "fastapi", "#009688"),
    ("anaconda", "Anaconda", "anaconda", "#44A833"),
    ("googlecolab", "Google Colab", "googlecolab", "#F9AB00"),
    ("github", "GitHub", "github", "#181717"),
]


# ---------------------------------------------------------------- Connect buttons

GLOBE = ('<svg x="{x}" y="9" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="{c}" stroke-width="1.8" '
         'stroke-linecap="round"><circle cx="12" cy="12" r="9.5"/><path d="M2.5 12h19M12 2.5c2.6 2.6 4 6 4 9.5s-1.4 6.9-4 9.5'
         'M12 2.5c-2.6 2.6-4 6-4 9.5s1.4 6.9 4 9.5"/></svg>')

BUTTONS = [  # file, label, glyph source, colour
    ("website", "Website", "globe", "#1D6F9C"),
    ("googlescholar", "Google Scholar", "googlescholar", "#4285F4"),
    ("researchgate", "ResearchGate", "researchgate", "#00CCBB"),
    ("orcid", "ORCID", "orcid", "#A6CE39"),
    ("linkedin", "LinkedIn", "btn", None),
    ("medium", "Medium", "medium", "#000000"),
    ("youtube", "YouTube", "btn", None),
    ("x", "X", "btn", None),
]


def button(name, label, glyph, colour, theme, face):
    t = THEMES[theme]
    tw = width(SANS_MED, label, 14)
    w = round(44 + tw + 14)
    if glyph == "btn":
        inner = open(os.path.join(SRC, f"btn-{name}.{theme}.svg")).read()
    elif glyph == "globe":
        inner = GLOBE.format(x=12.5, c="#58A6FF" if theme == "dark" else colour)
    else:
        fill = t["dim"] if theme == "dark" and lum(colour) < 0.22 else colour
        inner = f'<svg x="13" y="9.5" width="21" height="21" viewBox="0 0 24 24"><path fill="{fill}" d="{si(glyph)}"/></svg>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="40" viewBox="0 0 {w} 40" role="img">'
            f'<title>{escape(label)}</title><style>{face}text{{font-family:{SANS_FONT};font-weight:500;font-size:14px}}</style>'
            f'<rect x="0.5" y="0.5" width="{w - 1}" height="39" rx="10" fill="{t["tile"]}" stroke="{t["stroke"]}"/>'
            f'{inner}<text x="44" y="25" fill="{t["text"]}">{escape(label)}</text></svg>')


# ---------------------------------------------------------------- banner

NAME = "Rahul Raoniar"
EYEBROW = "PH.D. · PROJECT RESEARCH SCIENTIST · IIT BOMBAY"
ROLE = "Road Safety & Active Mobility Researcher"
ROLE2 = "iOS Developer · Data Science Blogger"
PLACE = "Mumbai, India"

PALETTE = {
    "light": dict(
        sky1="#E7F3FB", sky2="#FBFDFF", border="#D0D7DE", name="#1B1624", accent="#1D6F9C", ink2="#4B4555",
        muted="#6E7681", bld1="#D5E6F1", bld2="#C3D9E8", win="#FFFFFF", winop="0.75", lit="#FFFFFF",
        walk="#C9D1D9", road="#4A5563", stripe="#F4F6F8", lane="#F2C14E", orb="#FFD47A", orbop="0.9",
        tree="#3FA877", tree2="#2F8A61", trunk="#8B6B4A", phone="#1B1624", screen="#FFFFFF", bar="#2A8FC4",
        barok="#3FA877", skin="#C68B59", skin2="#8D5A3B", shirt="#2A8FC4", shirt2="#E8735A", pants="#2E3440",
        bike="#1D6F9C", pole="#57606A", sigbox="#1F2328", stars="0", glow="0"),
    "dark": dict(
        sky1="#0B1020", sky2="#161B26", border="#30363D", name="#F5F1EA", accent="#6CC3F0", ink2="#CFC8D6",
        muted="#8B949E", bld1="#1A2230", bld2="#222C3B", win="#F2CC60", winop="0.85", lit="#F2CC60",
        walk="#2A313B", road="#20262F", stripe="#C9D1D9", lane="#C9A23C", orb="#F5F1EA", orbop="0.95",
        tree="#2F8A61", tree2="#236B4B", trunk="#5E4A36", phone="#0B0E14", screen="#1F2530", bar="#6CC3F0",
        barok="#56C98F", skin="#B07A4E", skin2="#7A4E33", shirt="#4AA3D6", shirt2="#E8735A", pants="#11151C",
        bike="#6CC3F0", pole="#8B949E", sigbox="#0B0E14", stars="1", glow="1"),
}

WALKER = ('M0-4.5a2 2 0 1 0 .01 0Zm-2.2 3.6 2.6-.4 2 2.6 2 .9-.5 1-2.5-1-1-1.2-.6 3 2.2 2.4.8 4.6-1.3.2-.8-4-2.3-2.2'
          '-1.2 6.1h-1.4l1.6-8.2-1.2.8-.4 2.6-1.3-.2.6-3.4Z')


def banner(theme, faces):
    p = PALETTE[theme]
    W, H = 1200, 320
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t">',
         f'<title id="t">{escape(NAME)}, {escape(ROLE)} and {escape(ROLE2)}, {escape(PLACE)}. Illustration of a parent and child '
         f'using a zebra crossing, a cyclist, a pedestrian signal and an iPhone showing falling crash numbers.</title>',
         '<defs>',
         f'<clipPath id="panel"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="16"/></clipPath>',
         f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{p["sky1"]}"/>'
         f'<stop offset="1" stop-color="{p["sky2"]}"/></linearGradient>',
         f'<radialGradient id="orbglow"><stop offset="0" stop-color="{p["orb"]}" stop-opacity="0.45"/>'
         f'<stop offset="1" stop-color="{p["orb"]}" stop-opacity="0"/></radialGradient>',
         '<radialGradient id="sigglow"><stop offset="0" stop-color="#3FE08A" stop-opacity="0.55"/>'
         '<stop offset="1" stop-color="#3FE08A" stop-opacity="0"/></radialGradient>',
         '<radialGradient id="lampglow" cx="0.5" cy="0" r="1"><stop offset="0" stop-color="#FFD47A" stop-opacity="0.35"/>'
         '<stop offset="1" stop-color="#FFD47A" stop-opacity="0"/></radialGradient>',
         '<filter id="shadow" x="-30%" y="-20%" width="160%" height="150%"><feDropShadow dx="0" dy="6" stdDeviation="8" '
         f'flood-color="#000" flood-opacity="{0.45 if theme == "dark" else 0.18}"/></filter>',
         '</defs>',
         '<style>', faces,
         f'.name{{font-family:"FRA",Georgia,serif;font-weight:600;font-size:66px;fill:{p["name"]};letter-spacing:-1px}}',
         f'.s{{font-family:{SANS_FONT};font-weight:600}}',
         '@keyframes blink{0%,100%{opacity:1}50%{opacity:.35}}',
         '@keyframes grow{from{transform:scaleY(0)}to{transform:scaleY(1)}}',
         '@keyframes ride{from{transform:translateX(-30px)}to{transform:translateX(0)}}',
         '@keyframes twinkle{0%,100%{opacity:.25}50%{opacity:1}}',
         '.sig{animation:blink 2.4s ease-in-out infinite}',
         '.bar{transform-box:fill-box;transform-origin:bottom;animation:grow .9s cubic-bezier(.2,.8,.2,1) both}',
         '.ride{animation:ride 1.4s cubic-bezier(.2,.8,.2,1) both}',
         '.tw{animation:twinkle 3.2s ease-in-out infinite}',
         '@media (prefers-reduced-motion:reduce){*{animation:none!important}}',
         '</style>',
         '<g clip-path="url(#panel)">',
         f'<rect width="{W}" height="{H}" fill="url(#sky)"/>']

    # sun or moon, stars
    o.append(f'<circle cx="1120" cy="62" r="70" fill="url(#orbglow)"/>')
    if theme == "dark":
        o.append(f'<circle cx="1120" cy="62" r="22" fill="{p["orb"]}" opacity="{p["orbop"]}"/>'
                 f'<circle cx="1130" cy="55" r="20" fill="{p["sky1"]}"/>')
        for i, (x, y, r) in enumerate([(820, 40, 1.4), (870, 82, 1), (930, 30, 1.2), (990, 70, 1.6), (1050, 26, 1),
                                       (1180, 110, 1.2), (760, 120, 1), (1010, 120, 1), (650, 30, 1.2), (580, 70, 1)]):
            o.append(f'<circle class="tw" style="animation-delay:{i * 0.37:.2f}s" cx="{x}" cy="{y}" r="{r}" fill="#FFFFFF"/>')
    else:
        o.append(f'<circle cx="1120" cy="62" r="22" fill="{p["orb"]}" opacity="{p["orbop"]}"/>')
        for cx, cy in ((900, 60), (1010, 100)):
            o.append(f'<g fill="#FFFFFF" opacity="0.9"><ellipse cx="{cx}" cy="{cy}" rx="34" ry="11"/>'
                     f'<ellipse cx="{cx - 14}" cy="{cy - 8}" rx="16" ry="12"/><ellipse cx="{cx + 10}" cy="{cy - 10}" rx="18" ry="14"/></g>')

    # skyline
    blds = [(800, 150, 46), (850, 120, 38), (892, 168, 52), (948, 104, 34), (986, 140, 58), (1048, 160, 40),
            (1092, 128, 46), (1142, 150, 60)]
    for i, (x, top, w) in enumerate(blds):
        fill = p["bld2"] if i % 2 else p["bld1"]
        o.append(f'<rect x="{x}" y="{top}" width="{w}" height="{236 - top}" fill="{fill}"/>')
        for wy in range(top + 10, 222, 16):
            for wx in range(x + 7, x + w - 8, 11):
                on = (wx * 7 + wy * 3 + i) % 5 < (2 if theme == "dark" else 5)
                if on:
                    o.append(f'<rect x="{wx}" y="{wy}" width="5" height="7" rx="1" fill="{p["win"]}" opacity="{p["winop"]}"/>')

    # tree
    o.append(f'<rect x="1158" y="196" width="6" height="42" fill="{p["trunk"]}"/>'
             f'<circle cx="1161" cy="186" r="22" fill="{p["tree"]}"/><circle cx="1148" cy="200" r="14" fill="{p["tree2"]}"/>'
             f'<circle cx="1176" cy="198" r="15" fill="{p["tree2"]}"/>')

    # pavement and road
    o.append(f'<rect x="500" y="234" width="{W}" height="12" fill="{p["walk"]}"/>')
    o.append(f'<rect x="500" y="246" width="{W}" height="80" fill="{p["road"]}"/>')
    for x in range(560, 1200, 46):
        if not 868 <= x <= 1010:
            o.append(f'<rect x="{x}" y="285" width="24" height="3" rx="1.5" fill="{p["lane"]}" opacity="0.8"/>')
    for i in range(7):
        o.append(f'<rect x="{878 + i * 19}" y="250" width="11" height="66" fill="{p["stripe"]}" opacity="0.92"/>')
    # fade road into the panel on the left
    o.append(f'<linearGradient id="fade" x1="0" x2="1"><stop offset="0" stop-color="{p["sky2"]}"/>'
             f'<stop offset="1" stop-color="{p["sky2"]}" stop-opacity="0"/></linearGradient>'
             f'<rect x="499" y="226" width="200" height="100" fill="url(#fade)"/>')

    # street lamp (glow at night)
    o.append(f'<rect x="1088" y="150" width="4" height="86" fill="{p["pole"]}"/>'
             f'<path d="M1090 152 q0 -10 14 -10 h8" fill="none" stroke="{p["pole"]}" stroke-width="4"/>'
             f'<rect x="1106" y="139" width="16" height="6" rx="2" fill="{p["pole"]}"/>')
    if theme == "dark":
        o.append('<path d="M1108 145 L1080 246 L1150 246 L1122 145 Z" fill="url(#lampglow)"/>')

    # pedestrian signal
    o.append(f'<rect x="1030" y="150" width="5" height="86" fill="{p["pole"]}"/>'
             f'<rect x="1018" y="112" width="29" height="50" rx="5" fill="{p["sigbox"]}"/>'
             f'<circle cx="1032.5" cy="125" r="8" fill="#D64545" opacity="0.25"/>')
    if p["glow"] == "1":
        o.append('<circle class="sig" cx="1032.5" cy="148" r="22" fill="url(#sigglow)"/>')
    o.append(f'<g class="sig" transform="translate(1031.6 149) scale(1.25)" fill="#3FE08A"><path d="{WALKER}"/></g>')

    # parent and child on the crossing
    def person(x, foot, h, shirt, skin, stride=1.0):
        s = h / 70
        hy = foot - 64 * s
        return (f'<g transform="translate({x} {foot}) scale({s:.3f})" stroke-linecap="round">'
                f'<path d="M-3 -30 L-9 0 M3 -30 L{7 * stride:.1f} 0" stroke="{p["pants"]}" stroke-width="7" fill="none"/>'
                f'<rect x="-9" y="-56" width="18" height="30" rx="8" fill="{shirt}"/>'
                f'<path d="M-6 -50 L-14 -32" stroke="{shirt}" stroke-width="6" fill="none"/>'
                f'<circle cx="0" cy="-64" r="8" fill="{skin}"/></g>')
    adult = person(945, 302, 74, p["shirt"], p["skin2"])
    child = person(972, 304, 46, p["shirt2"], p["skin"], 0.8)
    o.append(adult + child)
    # held hands
    o.append(f'<path d="M951 268 Q960 280 966 283" stroke="{p["shirt"]}" stroke-width="4.5" fill="none" stroke-linecap="round"/>')

    # cyclist
    o.append('<g class="ride">')
    bx, by = 690, 300
    o.append(f'<g fill="none" stroke="{p["bike"]}" stroke-width="3.5" stroke-linejoin="round" stroke-linecap="round">'
             f'<circle cx="{bx}" cy="{by}" r="16"/><circle cx="{bx + 56}" cy="{by}" r="16"/>'
             f'<path d="M{bx} {by} L{bx + 20} {by - 26} L{bx + 46} {by - 26} L{bx + 56} {by} M{bx + 20} {by - 26} L{bx + 28} {by} '
             f'L{bx + 46} {by - 26} M{bx + 16} {by - 32} h10 M{bx + 44} {by - 32} l4 -6"/></g>')
    o.append(f'<g stroke-linecap="round" fill="none">'
             f'<path d="M{bx + 22} {by - 34} L{bx + 36} {by - 14} L{bx + 28} {by}" stroke="{p["pants"]}" stroke-width="6"/>'
             f'<path d="M{bx + 22} {by - 36} L{bx + 34} {by - 62}" stroke="{p["shirt2"]}" stroke-width="13"/>'
             f'<path d="M{bx + 34} {by - 56} L{bx + 47} {by - 38}" stroke="{p["shirt2"]}" stroke-width="5"/></g>'
             f'<circle cx="{bx + 38}" cy="{by - 72}" r="8" fill="{p["skin"]}"/>'
             f'<path d="M{bx + 29} {by - 74} a10 9 0 0 1 19 -2 z" fill="{p["accent"]}"/>')
    o.append('</g>')

    # iPhone with a falling crash chart
    px, py = 578, 26
    o.append(f'<g filter="url(#shadow)" transform="rotate(-6 {px + 50} {py + 95})">'
             f'<rect x="{px}" y="{py}" width="100" height="190" rx="18" fill="{p["phone"]}"/>'
             f'<rect x="{px + 5}" y="{py + 5}" width="90" height="180" rx="14" fill="{p["screen"]}"/>'
             f'<rect x="{px + 36}" y="{py + 11}" width="28" height="8" rx="4" fill="{p["phone"]}"/>'
             f'<text x="{px + 14}" y="{py + 40}" class="s" font-size="8.5" fill="{p["muted"]}">CRASHES / YR</text>'
             f'<text x="{px + 14}" y="{py + 60}" class="s" font-size="17" fill="{p["name"]}">−38%</text>')
    vals = [62, 56, 48, 40, 31, 24]
    for i, v in enumerate(vals):
        c = p["barok"] if i >= 4 else p["bar"]
        o.append(f'<rect class="bar" style="animation-delay:{0.2 + i * 0.1:.1f}s" x="{px + 14 + i * 12}" y="{py + 150 - v}" '
                 f'width="8" height="{v}" rx="2" fill="{c}"/>')
    o.append(f'<path d="M{px + 14} {py + 154} h72" stroke="{p["muted"]}" stroke-width="1" opacity="0.5"/>'
             f'<rect x="{px + 30}" y="{py + 168}" width="40" height="4" rx="2" fill="{p["muted"]}" opacity="0.6"/></g>')

    # text
    o.append(f'<text x="64" y="94" class="s" font-size="13" letter-spacing="2" fill="{p["muted"]}">{escape(EYEBROW)}</text>')
    o.append(f'<text x="60" y="164" class="name">{NAME}</text>')
    o.append(f'<text x="64" y="208" class="s" font-size="23" fill="{p["accent"]}">{escape(ROLE)}</text>')
    o.append(f'<text x="64" y="240" class="s" font-size="19" fill="{p["ink2"]}" style="font-weight:500">{escape(ROLE2)}</text>')
    o.append(f'<g transform="translate(64 262)"><path d="M6 0a6 6 0 0 0-6 6c0 4.5 6 10 6 10s6-5.5 6-10a6 6 0 0 0-6-6Zm0 8.2a2.2 2.2 0 1 1 0-4.4 2.2 2.2 0 0 1 0 4.4Z" fill="{p["muted"]}"/>'
             f'<text x="20" y="13" class="s" font-size="15" fill="{p["muted"]}" style="font-weight:500">{PLACE}</text></g>')

    o.append('</g>')
    o.append(f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="16.5" fill="none" stroke="{p["border"]}"/>')
    o.append('</svg>')
    return "".join(o)


# ---------------------------------------------------------------- main

def write(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(content)


def main():
    banner_sans = EYEBROW + ROLE + ROLE2 + PLACE + "CRASHES / YR−38%0123456789"
    faces = (embed(SERIF, "FRA", NAME) + embed(SANS, "DMS", banner_sans))
    # DM Sans 500 for the second role line and place: add a second face at weight 500
    faces += embed(SANS_MED, "DMS", ROLE2 + PLACE).replace('font-family:"DMS";', 'font-family:"DMS";font-weight:500;')
    faces = faces.replace('font-family:"DMS";src', 'font-family:"DMS";font-weight:600;src', 1)
    btn_face = embed(SANS_MED, "DMS", "".join(b[1] for b in BUTTONS))
    for theme in THEMES:
        write(f"{OUT}/banner-{theme}.svg", banner(theme, faces))
        for fname, title, slug, colour in ICONS:
            write(f"{OUT}/icons/{theme}/{fname}.svg", tile_icon(title, slug, colour, theme))
        for name, label, glyph, colour in BUTTONS:
            write(f"{OUT}/social/{theme}/{name}.svg", button(name, label, glyph, colour, theme, btn_face))
    print("assets written")


if __name__ == "__main__":
    main()
