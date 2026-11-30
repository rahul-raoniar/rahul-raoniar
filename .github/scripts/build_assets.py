"""Build the static neon profile assets: banner, social buttons, research impact, section headers, stack panel.

Run from the repository root:  python3 .github/scripts/build_assets.py
Needs fontTools + brotli (pip install fonttools brotli).
Edit the settings in the CONTENT section, then run it again.
"""
from xml.sax.saxutils import escape

import common
from common import NEON, brand, doc, faces, glyph, sans, wrap, width, write

# ================================================================ CONTENT

NAME = "Rahul Raoniar"
ROLES = ["Road Safety & Active Mobility Researcher", "iOS Developer · Swift x AI",
         "Data Science Blogger & YouTuber"]
EYEBROW = "PH.D. · ACTIVE MOBILITY RESEARCHER"
PLACE = "Mumbai, India"
PILL = "OPEN TO COLLABORATIONS"

IMPACT_NOTE = "Google Scholar · Nov 2026"
IMPACT = [("531", "Citations"), ("8", "h-index"), ("12", "Journal articles"),
          ("20", "Conference papers & talks"), ("15", "Journals I peer-review for")]

HEADERS = {"featured": "Featured work", "stack": "Tech stack", "activity": "GitHub activity",
           "writing": "Latest writing"}

STACK = [  # row label, [(label, simple-icons slug, colour)]
    ("Research & data", [("Python", "python", "#3776AB"), ("R", "r", "#276DC3"), ("Jupyter", "jupyter", "#FF8A3D"),
                         ("pandas", "pandas", "#B794FF"), ("NumPy", "numpy", "#4DD0FF"),
                         ("scikit-learn", "scikitlearn", "#FFA53D"), ("SciPy", "scipy", "#8CAAE6"),
                         ("Plotly", "plotly", "#8F8BFF")]),
    ("Maps & writing", [("QGIS", "qgis", "#589632"), ("MySQL", "mysql", "#5AA9E6"), ("LaTeX", "latex", "#2DD4BF")]),
    ("iOS", [("Swift", "swift", "#FF6A3D"), ("SwiftUI", "swift", "#3B9BFF"), ("Xcode", "xcode", "#3BA0FF"),
             ("iOS", "apple", "#1E1033")]),
    ("Ship & tools", [("Streamlit", "streamlit", "#FF4B6B"), ("FastAPI", "fastapi", "#22D3B4"),
                      ("Docker", "docker", "#3BAFFF"), ("Anaconda", "anaconda", "#44A833"),
                      ("Colab", "googlecolab", "#F9AB00"), ("Git", "git", "#FF6A4D"),
                      ("GitHub", "github", "#1E1033"), ("Claude Code", "claude", "#FF8F6B")]),
]

SOCIAL = [  # file, label, glyph, neon colour
    ("website", "Website", "globe", "#06B6D4"),
    ("googlescholar", "Google Scholar", "googlescholar", "#4D9BFF"),
    ("researchgate", "ResearchGate", "researchgate", "#00E5CC"),
    ("orcid", "ORCID", "orcid", "#7CB518"),
    ("linkedin", "LinkedIn", "linkedin", "#3BA7FF"),
    ("medium", "Medium", "medium", "#1E1033"),
    ("youtube", "YouTube", "youtube", "#FF3B5C"),
    ("x", "X", "x", "#1E1033"),
]


def accents():
    return [NEON["pink"], NEON["violet"], NEON["cyan"], NEON["lime"], NEON["yellow"]]


# ================================================================ social buttons

def social(i, label, slug, colour, css):
    S = 56
    c = S / 2
    colour = brand(colour, "")
    body = (f'<style>@keyframes ring{{0%{{r:20;opacity:.8}}100%{{r:27;opacity:0}}}}'
            f'.ring{{animation:ring 2.6s ease-out infinite;animation-delay:{i * 0.32:.2f}s}}</style>'
            f'<circle class="ring" cx="{c}" cy="{c}" r="20" fill="none" stroke="{colour}" stroke-width="2"/>'
            f'<circle cx="{c}" cy="{c}" r="21" fill="{NEON["panel"]}" stroke="{colour}" stroke-width="2" filter="url(#glow)"/>'
            f'<circle cx="{c}" cy="{c}" r="21" fill="{NEON["panel"]}"/>'
            f'<circle cx="{c}" cy="{c}" r="21" fill="none" stroke="{colour}" stroke-opacity=".9" stroke-width="1.6"/>'
            f'<svg x="{c - 11}" y="{c - 11}" width="22" height="22" viewBox="0 0 24 24">{glyph(slug, colour, "neon")}</svg>')
    return doc(S, S, label, css, body, "neon", frame=False)


# ================================================================ research impact

def impact(css):
    t = NEON
    W, H = 840, 168
    n = len(IMPACT)
    cw = (W - 40) / n
    o = []
    for i, (num, label) in enumerate(IMPACT):
        x = 20 + i * cw
        col = "url(#g)"
        o.append(f'<g class="in" style="animation-delay:{0.12 * i:.2f}s">'
                 f'<text x="{x + cw / 2:.1f}" y="80" text-anchor="middle" font-size="48" font-weight="900" '
                 f'letter-spacing="-1" fill="{col}" filter="url(#glow)">{num}'
                 f'<animate attributeName="opacity" values="1;.75;1" dur="3s" begin="{i * 0.6:.1f}s" repeatCount="indefinite"/></text>')
        for j, line in enumerate(wrap(label, sans(500), 13, cw - 24)):
            o.append(f'<text x="{x + cw / 2:.1f}" y="{110 + j * 17}" text-anchor="middle" font-size="13" '
                     f'font-weight="500" fill="{t["muted"]}">{escape(line)}</text>')
        o.append('</g>')
        if i:
            o.append(f'<path d="M{x:.1f} 44 v70" stroke="{t["border"]}" stroke-width="1"/>')
    o.append(f'<text x="{W - 22}" y="{H - 16}" text-anchor="end" font-size="11" font-weight="500" '
             f'fill="{t["faint"]}">{escape(IMPACT_NOTE)}</text>')
    return doc(W, H, "Research impact", css, "".join(o), "neon",
               desc=", ".join(f"{n} {l}" for n, l in IMPACT))


# ================================================================ section headers

def header(title, css):
    W, H = 840, 56
    tw = width(sans(900), title, 26) - 0.4 * len(title)
    x0 = 30
    lx = x0 + tw + 18
    body = (f'<g transform="translate(10 28)"><g>'
            f'<rect x="-6" y="-6" width="12" height="12" rx="2" fill="{NEON["pink"]}" filter="url(#glow)"/>'
            f'<animateTransform attributeName="transform" type="rotate" values="45;225" dur="4s" repeatCount="indefinite"/></g></g>'
            f'<text x="{x0}" y="37" font-size="26" font-weight="900" letter-spacing="-.4" fill="url(#g)">{escape(title)}</text>'
            f'<defs><linearGradient id="ln" x1="0" x2="1"><stop offset="0" stop-color="{NEON["violet"]}" stop-opacity=".9"/>'
            f'<stop offset="1" stop-color="{NEON["cyan"]}" stop-opacity="0"/></linearGradient></defs>'
            f'<rect x="{lx:.1f}" y="28" width="{W - lx:.1f}" height="2" rx="1" fill="url(#ln)"/>'
            f'<circle cy="29" r="3.5" fill="{NEON["cyan"]}" filter="url(#glow)">'
            f'<animate attributeName="cx" values="{lx:.1f};{W - 60}" dur="3.2s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.1;.7;1" dur="3.2s" repeatCount="indefinite"/></circle>')
    return doc(W, H, title, css, body, "neon", frame=False)


# ================================================================ stack panel

def stack(css):
    t = NEON
    W = 840
    lx, cx0, cx1 = 28, 186, W - 24
    o, y, k = [], 28, 0
    for r, (row, chips) in enumerate(STACK):
        col = accents()[r % 5]
        o.append(f'<text x="{lx}" y="{y + 22}" font-size="12" font-weight="700" letter-spacing="1.4" fill="{col}">'
                 f'{escape(row.upper())}</text>')
        x = cx0
        for label, slug, colour in chips:
            w = round(36 + width(sans(500), label, 13) + 12)
            if x + w > cx1:
                x, y = cx0, y + 44
            c = brand(colour, "neon")
            o.append(f'<g class="in" style="animation-delay:{0.04 * k:.2f}s">'
                     f'<rect x="{x}" y="{y}" width="{w}" height="34" rx="10" fill="{t["panel2"]}" stroke="{c}" stroke-opacity=".45">'
                     f'<animate attributeName="stroke-opacity" values=".35;1;.35" dur="4s" begin="{0.18 * k:.2f}s" repeatCount="indefinite"/></rect>'
                     f'<svg x="{x + 11}" y="{y + 9}" width="16" height="16" viewBox="0 0 24 24">{glyph(slug, c, "neon")}</svg>'
                     f'<text x="{x + 35}" y="{y + 22}" font-size="13" font-weight="500" fill="{t["text"]}">{escape(label)}</text></g>')
            x += w + 8
            k += 1
        y += 44 + (14 if r < len(STACK) - 1 else 0)
        if r < len(STACK) - 1:
            o.append(f'<path d="M{lx} {y - 8} H{W - lx}" stroke="{t["border"]}" stroke-dasharray="2 6"/>')
    H = y + 14
    labels = ", ".join(c[0] for _, g in STACK for c in g)
    return doc(W, H, "Tech stack", css, "".join(o), "neon", desc=labels)


# ================================================================ banner

WALKER = ('M0-4.5a2 2 0 1 0 .01 0Zm-2.2 3.6 2.6-.4 2 2.6 2 .9-.5 1-2.5-1-1-1.2-.6 3 2.2 2.4.8 4.6-1.3.2-.8-4-2.3-2.2'
          '-1.2 6.1h-1.4l1.6-8.2-1.2.8-.4 2.6-1.3-.2.6-3.4Z')


def banner(css):
    t = NEON
    W, H = 1200, 380
    HZ = 236            # horizon
    VX = 880            # vanishing point x
    o = ['<defs>',
         f'<clipPath id="frame"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="22"/></clipPath>',
         f'<clipPath id="floor"><rect x="0" y="{HZ}" width="{W}" height="{H - HZ}"/></clipPath>',
         f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t["sky"][0]}"/>'
         f'<stop offset=".55" stop-color="{t["sky"][1]}"/><stop offset="1" stop-color="{t["sky"][2]}"/></linearGradient>',
         f'<linearGradient id="ground" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t["ground"][0]}"/>'
         f'<stop offset="1" stop-color="{t["ground"][1]}"/></linearGradient>',
         f'<linearGradient id="sun" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t["sun"][0]}"/>'
         f'<stop offset=".5" stop-color="{t["sun"][1]}"/><stop offset="1" stop-color="{t["sun"][2]}"/></linearGradient>',
         f'<radialGradient id="sunglow"><stop offset="0" stop-color="{t["sunglow"]}" stop-opacity=".4"/>'
         f'<stop offset="1" stop-color="{t["sunglow"]}" stop-opacity="0"/></radialGradient>',
         f'<linearGradient id="shade" x1="0" x2="1"><stop offset="0" stop-color="{t["shade"]}" stop-opacity="{t["shade_op"][0]}"/>'
         f'<stop offset=".38" stop-color="{t["shade"]}" stop-opacity="{t["shade_op"][1]}"/>'
         f'<stop offset=".6" stop-color="{t["shade"]}" stop-opacity="0"/></linearGradient>',
         '<linearGradient id="fadeup" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
         '<stop offset=".35" stop-color="#fff"/></linearGradient>',
         f'<mask id="floorfade"><rect x="0" y="{HZ}" width="{W}" height="{H - HZ}" fill="url(#fadeup)"/></mask>',
         '<mask id="sunmask"><rect x="0" y="0" width="1200" height="380" fill="#fff"/>']
    # stripes cut through the lower half of the sun, thicker toward the horizon
    for i, (yy, hh) in enumerate([(168, 3), (182, 5), (198, 7), (215, 9)]):
        o.append(f'<rect x="700" y="{yy}" width="360" height="{hh}" fill="#000">'
                 f'<animate attributeName="y" values="{yy};{yy - 6};{yy}" dur="5s" begin="{i * .3:.1f}s" repeatCount="indefinite"/></rect>')
    o += ['</mask>', '</defs>',
          '<style>', css,
          '@keyframes tw{0%,100%{opacity:.2}50%{opacity:1}}',
          '.tw{animation:tw 3s ease-in-out infinite}',
          f'@keyframes hl{{from{{transform:translateY(0);opacity:0}}15%{{opacity:1}}to{{transform:translateY({H - HZ}px);opacity:1}}}}',
          '.hl{animation:hl 3.2s cubic-bezier(.55,0,1,.45) infinite}',
          '@keyframes blink{0%,100%{opacity:1}50%{opacity:.25}}',
          '.blink{animation:blink 1.6s steps(1) infinite}',
          '@keyframes pulse{0%{r:5;opacity:.9}100%{r:14;opacity:0}}',
          '.pulse{animation:pulse 1.8s ease-out infinite}',
          '@media (prefers-reduced-motion:reduce){*{animation:none!important}}',
          '</style>',
          '<g clip-path="url(#frame)">',
          f'<rect width="{W}" height="{H}" fill="url(#sky)"/>']

    # stars
    stars = [(560, 40), (610, 96), (660, 28), (720, 70), (780, 34), (990, 44), (1050, 90), (1100, 30), (1160, 70),
             (1180, 140), (620, 160), (1130, 180), (700, 130), (1040, 150), (840, 24), (930, 72)]
    for i, (x, y) in enumerate(stars):
        o.append(f'<circle class="tw" style="animation-delay:{i * .31:.2f}s" cx="{x}" cy="{y}" r="{1.2 + (i % 3) * .5:.1f}" fill="{t["star"]}"/>')

    # sun
    o.append(f'<circle cx="{VX}" cy="{HZ - 40}" r="190" fill="url(#sunglow)"/>'
             f'<circle cx="{VX}" cy="{HZ - 40}" r="104" fill="url(#sun)" mask="url(#sunmask)"/>')

    # mountains with neon ridgelines
    ridge_l = f"M560 {HZ} L640 {HZ - 46} L690 {HZ - 22} L760 {HZ - 78} L820 {HZ - 30} L860 {HZ}"
    ridge_r = f"M900 {HZ} L960 {HZ - 40} L1010 {HZ - 18} L1080 {HZ - 70} L1140 {HZ - 34} L1200 {HZ - 56} L1200 {HZ}"
    for d in (ridge_l, ridge_r):
        o.append(f'<path d="{d} Z" fill="{t["mtn"]}"/>'
                 f'<path d="{d}" fill="none" stroke="{t["violet"]}" stroke-width="2" filter="url(#glow)"/>')

    # floor and perspective grid
    o.append(f'<rect x="0" y="{HZ}" width="{W}" height="{H - HZ}" fill="url(#ground)"/>')
    o.append(f'<g clip-path="url(#floor)" mask="url(#floorfade)" stroke="{t["grid"]}" stroke-width="1.2" opacity=".55">')
    for k in range(-14, 15):
        bx = VX + k * 120
        o.append(f'<path d="M{VX} {HZ} L{bx} {H}"/>')
    for i in range(8):
        o.append(f'<path class="hl" style="animation-delay:{-i * 0.4:.1f}s" d="M0 {HZ} H{W}"/>')
    o.append('</g>')
    o.append(f'<path d="M0 {HZ} H{W}" stroke="{t["grid"]}" stroke-width="2" filter="url(#glow)"/>')

    # road with glowing edges, moving centre line and light trails
    L, R = VX - 360, VX + 360
    o.append(f'<path d="M{VX - 6} {HZ} L{L} {H} L{R} {H} L{VX + 6} {HZ} Z" fill="{t["road"]}"/>'
             f'<g fill="none" stroke-width="2.5" filter="url(#glow)">'
             f'<path d="M{VX - 6} {HZ} L{L} {H}" stroke="{t["cyan"]}"/>'
             f'<path d="M{VX + 6} {HZ} L{R} {H}" stroke="{t["cyan"]}"/></g>'
             f'<path d="M{VX} {HZ} L{VX} {H}" stroke="{t["yellow"]}" stroke-width="3" stroke-dasharray="14 16" filter="url(#glow)">'
             f'<animate attributeName="stroke-dashoffset" values="0;-60" dur=".7s" repeatCount="indefinite"/></path>')
    trails = [(f"M{VX - 3} {HZ} L{VX - 200} {H}", t["pink"], "0s"),
              (f"M{VX + 3} {HZ} L{VX + 200} {H}", t["lime"], "-.9s"),
              (f"M{VX - 4} {HZ} L{VX - 120} {H}", t["yellow"], "-.5s")]
    for d, c, b in trails:
        o.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="3" stroke-linecap="round" '
                 f'stroke-dasharray="26 220" filter="url(#glow)">'
                 f'<animate attributeName="stroke-dashoffset" values="0;-246" dur="1.4s" begin="{b}" repeatCount="indefinite"/></path>')

    # zebra crossing near the viewer
    zy0, zy1 = 318, 344
    def at(y):  # road half-width at height y
        return 6 + (360 - 6) * (y - HZ) / (H - HZ)
    hw0, hw1 = at(zy0), at(zy1)
    for i in range(9):
        f0, f1 = (i + .2) / 9, (i + .75) / 9
        xa0, xb0 = VX - hw0 + 2 * hw0 * f0, VX - hw0 + 2 * hw0 * f1
        xa1, xb1 = VX - hw1 + 2 * hw1 * f0, VX - hw1 + 2 * hw1 * f1
        o.append(f'<path d="M{xa0:.1f} {zy0} L{xb0:.1f} {zy0} L{xb1:.1f} {zy1} L{xa1:.1f} {zy1} Z" fill="{t["zebra"]}" opacity=".95"/>')

    # pedestrian signal glowing by the road
    sx, sy = 1150, 210
    o.append(f'<rect x="{sx - 2}" y="{sy + 40}" width="4" height="{H - sy - 40}" fill="{t["pole"]}"/>'
             f'<rect x="{sx - 20}" y="{sy - 34}" width="40" height="78" rx="8" fill="{t["sigbox"]}" stroke="{t["violet"]}" stroke-width="1.5"/>'
             f'<circle cx="{sx}" cy="{sy - 14}" r="9" fill="#FF2E4D" opacity=".18"/>'
             f'<g class="blink" filter="url(#glow)" transform="translate({sx - 1} {sy + 20}) scale(1.6)" fill="{t["lime"]}">'
             f'<path d="{WALKER}"/></g>')

    # shade so the text reads on the left
    o.append(f'<rect width="{W}" height="{H}" fill="url(#shade)"/>')

    # ---- text
    X = 64
    pill_w = 36 + width(sans(700), PILL, 11.5) + 1.4 * len(PILL) + 14
    o.append(f'<g transform="translate({X} 62)">'
             f'<rect x="0.5" y="0.5" width="{pill_w:.1f}" height="28" rx="14" fill="{t["pill"]}" stroke="{t["lime"]}" stroke-opacity=".6"/>'
             f'<circle class="pulse" cx="17" cy="14.5" r="5" fill="{t["lime"]}"/>'
             f'<circle cx="17" cy="14.5" r="4.5" fill="{t["lime"]}" filter="url(#glow)"/>'
             f'<text x="31" y="19" font-size="11.5" font-weight="700" letter-spacing="1.4" fill="{t["lime"]}">{escape(PILL)}</text></g>')
    o.append(f'<text x="{X - 4}" y="168" font-size="78" font-weight="900" letter-spacing="-2.4" fill="url(#g)" filter="url(#glow)">{NAME}</text>')

    # roles typed out one after another, all on one shared timeline (no staggered `begin`), and every
    # role but the first is hidden by its own opacity, so viewers that skip SMIL or clip paths never
    # stack the roles on top of each other
    rs, ry, n = 26, 214, len(ROLES)
    dur = 4.0 * n

    def track(pairs):  # [(time, value)] -> keyTimes, values; drops repeated times
        kt, vs = [], []
        for k, v in pairs:
            if kt and abs(k - kt[-1]) < 1e-9:
                vs[-1] = v
                continue
            kt.append(k)
            vs.append(v)
        return ";".join(f"{k:.4f}" for k in kt), ";".join(str(v) for v in vs)

    for i, role in enumerate(ROLES):
        rw = width(sans(700), role, rs) + 4
        a, f = i / n, 1 / n
        b = a + f
        kt, vals = track([(0, 0), (a, 0), (a + f * .32, f"{rw:.0f}"), (a + f * .82, f"{rw:.0f}"),
                          (a + f * .96, 0), (1, 0)])
        _, cx = track([(0, X + 2), (a, X + 2), (a + f * .32, f"{X + rw + 2:.0f}"),
                       (a + f * .82, f"{X + rw + 2:.0f}"), (a + f * .96, X + 2), (1, X + 2)])
        okt, ovs = track([(0, 1 if i == 0 else 0), (a, 1), (b, 0)] if b < 1 else
                         [(0, 1 if i == 0 else 0), (a, 1)])
        anim = f'dur="{dur:g}s" repeatCount="indefinite"'
        o.append(f'<g opacity="{1 if i == 0 else 0}">'
                 f'<animate attributeName="opacity" values="{ovs}" keyTimes="{okt}" calcMode="discrete" {anim}/>'
                 f'<clipPath id="r{i}"><rect x="{X}" y="{ry - 30}" width="{rw:.0f}" height="40">'
                 f'<animate attributeName="width" values="{vals}" keyTimes="{kt}" {anim}/></rect></clipPath>'
                 f'<text x="{X}" y="{ry}" clip-path="url(#r{i})" font-size="{rs}" font-weight="700" fill="{t["text"]}">'
                 f'{escape(role)}</text>'
                 f'<rect x="{X + 2}" y="{ry - 24}" width="3" height="30" fill="{t["cyan"]}" filter="url(#glow)">'
                 f'<animate attributeName="x" values="{cx}" keyTimes="{kt}" {anim}/></rect></g>')

    o.append(f'<text x="{X}" y="262" font-size="12.5" font-weight="700" letter-spacing="2.2" fill="{t["muted"]}">{escape(EYEBROW)}</text>')
    o.append(f'<g transform="translate({X - 1} 284)">'
             f'<path d="M7 3a6 6 0 0 0-6 6c0 4.5 6 10 6 10s6-5.5 6-10a6 6 0 0 0-6-6Zm0 8.2a2.2 2.2 0 1 1 0-4.4 2.2 2.2 0 0 1 0 4.4Z" fill="{t["pink"]}"/>'
             f'<text x="21" y="16" font-size="15" font-weight="500" fill="{t["text"]}">{PLACE}</text></g>')

    o.append('</g>')
    o.append(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="22" fill="none" stroke="url(#g)" stroke-width="2" opacity=".8"/>')
    title = (f'{NAME}: {", ".join(ROLES)}. {EYEBROW.title()}, {PLACE}. Animated neon road at dusk with a '
             f'zebra crossing, light trails and a glowing walk signal.')
    return doc(W, H, title, "", "".join(o), "neon", frame=False)


# ================================================================ main

def main():
    banner_css = faces(sans900=NAME, sans700="".join(ROLES) + EYEBROW + PILL, sans500=PLACE)
    impact_css = faces(sans900="".join(n for n, _ in IMPACT),
                       sans500=IMPACT_NOTE + "".join(l for _, l in IMPACT) + "…")
    head_css = faces(sans900="".join(HEADERS.values()))
    stack_css = faces(sans700="".join(r.upper() for r, _ in STACK), sans500="".join(c[0] for _, g in STACK for c in g))

    for theme in common.PALETTES:
        common.use(theme)
        d = f"assets/{theme}"
        write(f"{d}/banner.svg", banner(banner_css))
        write(f"{d}/impact.svg", impact(impact_css))
        write(f"{d}/stack.svg", stack(stack_css))
        for key, title in HEADERS.items():
            write(f"{d}/headers/{key}.svg", header(title, head_css))
        for i, (fname, label, slug, colour) in enumerate(SOCIAL):
            write(f"{d}/social/{fname}.svg", social(i, label, slug, colour, ""))
    common.stamp_readme()
    print("static assets written")


if __name__ == "__main__":
    main()
