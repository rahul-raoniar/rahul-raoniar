"""Shared design system for every profile SVG: palette, fonts, text measuring, icons."""
import base64
import functools
import io
import os
import re
from xml.sax.saxutils import escape

from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "src")

# Two professional themes that follow the visitor's GitHub setting, sharing one indigo -> violet -> sky accent.
# Call use("light") or use("dark") before building; NEON, GRAD and BG_STOPS then hold that theme's values.
PALETTES = {
    "light": dict(
        bg="#FFFFFF", panel="#FFFFFF", panel2="#F6F8FC", border="#E2E8F0", text="#0F172A", muted="#475569",
        faint="#94A3B8", pink="#6366F1", violet="#7C3AED", cyan="#0EA5E9", lime="#059669", yellow="#D97706",
        orange="#EA580C", track="#EEF2F7", heat=["#EEF2F7", "#C7D2FE", "#A5B4FC", "#818CF8", "#4F46E5"],
        grad=("#4F46E5", "#7C3AED", "#0EA5E9"),
        bg_stops=(("0", "#FFFFFF"), (".6", "#FBFCFF"), ("1", "#F4F6FF")), shine=(".07", ".06"), glow=".28",
        # banner scene
        sky=("#FAFBFF", "#EEF2FF", "#E0E7FF"), ground=("#E8ECFF", "#F8FAFF"), shade="#FFFFFF", shade_op=(".96", ".85"),
        mtn="#E0E7FF", road="#D4DBFB", sigbox="#FFFFFF", pole="#A5B4FC", pill="#ECFDF5", star="#A5B4FC",
        grid="#818CF8", zebra="#FFFFFF", sun=("#FDBA74", "#F472B6", "#A78BFA"), sunglow="#A78BFA"),
    "dark": dict(
        bg="#0B1020", panel="#111827", panel2="#161F33", border="#263043", text="#F8FAFC", muted="#A3AEC2",
        faint="#64748B", pink="#818CF8", violet="#A78BFA", cyan="#38BDF8", lime="#34D399", yellow="#FBBF24",
        orange="#FB923C", track="#1E293B", heat=["#1A2234", "#283A7A", "#3B4FB8", "#6366F1", "#A5B4FC"],
        grad=("#818CF8", "#A78BFA", "#38BDF8"),
        bg_stops=(("0", "#111827"), (".6", "#121A2E"), ("1", "#161A3A")), shine=(".14", ".10"), glow=".55",
        sky=("#0B1020", "#141A3A", "#2A1E5C"), ground=("#1C1A4A", "#0B1020"), shade="#0B1020", shade_op=(".96", ".85"),
        mtn="#151B3D", road="#121735", sigbox="#0B1020", pole="#3B4270", pill="#0F2A1E", star="#FFFFFF",
        grid="#818CF8", zebra="#E5E7EB", sun=("#FDBA74", "#F472B6", "#A78BFA"), sunglow="#8B5CF6"),
}
NEON = dict(PALETTES["light"])
GRAD = NEON["grad"]
BG_STOPS = NEON["bg_stops"]
THEME = "light"


def use(theme):
    global GRAD, BG_STOPS, THEME
    NEON.clear()
    NEON.update(PALETTES[theme])
    GRAD, BG_STOPS, THEME = NEON["grad"], NEON["bg_stops"], theme


SANS_STACK = '"DMS",-apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif'
SERIF_STACK = '"FRA",Georgia,"Times New Roman",serif'


# ---------------------------------------------------------------- fonts

@functools.lru_cache(None)
def font(name, wght, opsz=14):
    f = TTFont(os.path.join(SRC, f"{name}-latin.woff2"))
    return instancer.instantiateVariableFont(f, {"wght": wght, "opsz": opsz})


def sans(w=500):
    return font("dm-sans", w, 14)


def serif(w=600):
    return font("fraunces", w, 144)


def _bytes(f):
    f.recalcTimestamp = False  # keep output byte-identical between builds
    b = io.BytesIO()
    f.save(b)
    return b.getvalue()


def face(family, weight, f, text):
    """@font-face rule for f, subset to the characters in text."""
    f = TTFont(io.BytesIO(_bytes(f)), recalcTimestamp=False)
    opts = Options()
    opts.flavor = "woff2"
    opts.layout_features = ["kern", "liga", "tnum"]
    sub = Subsetter(opts)
    sub.populate(text="".join(sorted(set(text + " "))))
    sub.subset(f)
    f.flavor = "woff2"
    data = base64.b64encode(_bytes(f)).decode()
    return (f'@font-face{{font-family:"{family}";font-weight:{weight};'
            f'src:url(data:font/woff2;base64,{data}) format("woff2")}}')


def faces(**weights):
    """faces(sans500="text", sans700="text", serif600="text") -> CSS."""
    out = ""
    for key, text in weights.items():
        if not text:
            continue
        kind, w = re.match(r"(sans|serif)(\d+)", key).groups()
        w = int(w)
        out += face("DMS" if kind == "sans" else "FRA", w, sans(w) if kind == "sans" else serif(w), text)
    return out


def width(f, text, size):
    cmap, hmtx = f.getBestCmap(), f["hmtx"]
    upm = f["head"].unitsPerEm
    return sum(hmtx[cmap.get(ord(c), cmap[ord("?")])][0] for c in text) * size / upm


def wrap(text, f, size, maxw, lines=2):
    words, out, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if width(f, t, size) <= maxw:
            cur = t
        else:
            out.append(cur)
            cur = w
    out.append(cur)
    if len(out) > lines:
        out = out[:lines]
        while width(f, out[-1] + "…", size) > maxw:
            out[-1] = out[-1].rsplit(" ", 1)[0]
        out[-1] = out[-1].rstrip(",.;:") + "…"
    return out


# ---------------------------------------------------------------- icons

def si(slug):
    """Path data of a Simple Icons glyph (24x24 viewBox, CC0)."""
    s = open(os.path.join(SRC, f"{slug}.svg")).read()
    return re.search(r' d="([^"]+)"', s).group(1)


def lum(hexc):
    r, g, b = (int(hexc[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def brand(colour, theme):
    """Keep brand colours legible: near-black glyphs turn light on dark cards."""
    if THEME == "light" and lum(colour) > 0.85:
        return NEON["text"]
    if THEME == "dark" and lum(colour) < 0.2:
        return NEON["text"]
    return colour


GLOBE = ('<g fill="none" stroke="{c}" stroke-width="1.9" stroke-linecap="round"><circle cx="12" cy="12" r="9.5"/>'
         '<path d="M2.5 12h19M12 2.5c2.6 2.6 4 6 4 9.5s-1.4 6.9-4 9.5M12 2.5c-2.6 2.6-4 6-4 9.5s1.4 6.9 4 9.5"/></g>')


def glyph(slug, colour, theme):
    """Inner markup for a 24x24 glyph."""
    if slug == "globe":
        return GLOBE.format(c=brand(colour, theme))
    if slug == "medium":  # the current three-ellipse mark reads better than the filled square
        return (f'<g fill="{brand(colour, theme)}"><ellipse cx="6.8" cy="12" rx="6.3" ry="6.6"/>'
                f'<ellipse cx="16.8" cy="12" rx="3.1" ry="6.1"/><ellipse cx="22.2" cy="12" rx="1.2" ry="5.5"/></g>')
    return f'<path fill="{brand(colour, theme)}" d="{si(slug)}"/>'


# Primer Octicons (MIT), 16px
OCT = {
    "repo": "M2 2.5A2.5 2.5 0 0 1 4.5 0h8.75a.75.75 0 0 1 .75.75v12.5a.75.75 0 0 1-.75.75h-2.5a.75.75 0 0 1 0-1.5h1.75v-2h-8a1 1 0 0 0-.714 1.7.75.75 0 1 1-1.072 1.05A2.495 2.495 0 0 1 2 11.5Zm10.5-1h-8a1 1 0 0 0-1 1v6.708A2.486 2.486 0 0 1 4.5 9h8ZM5 12.25a.25.25 0 0 1 .25-.25h3.5a.25.25 0 0 1 .25.25v3.25a.25.25 0 0 1-.4.2l-1.45-1.087a.249.249 0 0 0-.3 0L5.4 15.7a.25.25 0 0 1-.4-.2Z",
    "commit": "M11.93 8.5a4.002 4.002 0 0 1-7.86 0H.75a.75.75 0 0 1 0-1.5h3.32a4.002 4.002 0 0 1 7.86 0h3.32a.75.75 0 0 1 0 1.5Zm-1.43-.75a2.5 2.5 0 1 0-5 0 2.5 2.5 0 0 0 5 0Z",
    "star": "M8 .25a.75.75 0 0 1 .673.418l1.882 3.815 4.21.612a.75.75 0 0 1 .416 1.279l-3.046 2.97.719 4.192a.751.751 0 0 1-1.088.791L8 12.347l-3.766 1.98a.75.75 0 0 1-1.088-.79l.72-4.194L.818 6.374a.75.75 0 0 1 .416-1.28l4.21-.611L7.327.668A.75.75 0 0 1 8 .25Zm0 2.445L6.615 5.5a.75.75 0 0 1-.564.41l-3.097.45 2.24 2.184a.75.75 0 0 1 .216.664l-.528 3.084 2.769-1.456a.75.75 0 0 1 .698 0l2.77 1.456-.53-3.084a.75.75 0 0 1 .216-.664l2.24-2.183-3.096-.45a.75.75 0 0 1-.564-.41L8 2.694Z",
    "fork": "M5 5.372v.878c0 .414.336.75.75.75h4.5a.75.75 0 0 0 .75-.75v-.878a2.25 2.25 0 1 1 1.5 0v.878a2.25 2.25 0 0 1-2.25 2.25h-1.5v2.128a2.251 2.251 0 1 1-1.5 0V8.5h-1.5A2.25 2.25 0 0 1 3.5 6.25v-.878a2.25 2.25 0 1 1 1.5 0ZM5 3.25a.75.75 0 1 0-1.5 0 .75.75 0 0 0 1.5 0Zm6.75.75a.75.75 0 1 0 0-1.5.75.75 0 0 0 0 1.5Zm-3 8.75a.75.75 0 1 0-1.5 0 .75.75 0 0 0 1.5 0Z",
    "arrow": "M4.53 4.75A.75.75 0 0 1 5.28 4h6.01a.75.75 0 0 1 .75.75v6.01a.75.75 0 0 1-1.5 0v-4.2l-5.26 5.261a.749.749 0 0 1-1.275-.326.749.749 0 0 1 .215-.734L9.48 5.5h-4.2a.75.75 0 0 1-.75-.75Z",
    "flame": "M9.533.753V.752c.217 2.385 1.463 3.626 2.653 4.81C13.37 6.74 14.498 7.863 14.498 10c0 3.5-3 6-6.5 6S1.5 13.512 1.5 10c0-1.298.536-2.56 1.425-3.286.376-.308.862 0 1.035.454C4.46 8.487 5.581 8.419 6 8c.282-.282.341-.811-.003-1.5C4.34 3.187 7.035.75 8.77.146c.39-.137.726.194.763.607ZM7.998 14.5c2.832 0 5-1.98 5-4.5 0-1.463-.68-2.19-1.879-3.383l-.036-.037c-1.013-1.008-2.3-2.29-2.834-4.434-.322.256-.63.579-.864.953-.432.696-.621 1.58-.046 2.73.473.947.67 2.284-.278 3.232-.61.61-1.545.84-2.403.633a2.79 2.79 0 0 1-1.436-.874A3.198 3.198 0 0 0 3 10c0 2.53 2.164 4.5 4.998 4.5Z",
}


def octicon(name, x, y, colour, size=14):
    return (f'<g transform="translate({x} {y}) scale({size / 16})" fill="{colour}">'
            f'<path d="{OCT[name]}"/></g>')


# ---------------------------------------------------------------- neon helpers

def grad_defs(gid="g", animate=True, x2=1, dur=6):
    """Pink-violet-cyan gradient that slowly sweeps sideways."""
    a, b, c = GRAD
    anim = (f'<animateTransform attributeName="gradientTransform" type="translate" values="0 0;-1 0" '
            f'dur="{dur}s" repeatCount="indefinite"/>') if animate else ""
    stops = "".join(f'<stop offset="{o}" stop-color="{col}"/>' for o, col in
                    ((0, a), (0.17, b), (0.33, c), (0.5, a), (0.67, b), (0.83, c), (1, a)))
    return (f'<linearGradient id="{gid}" x1="0" y1="0" x2="{2 * x2}" y2="0" gradientUnits="objectBoundingBox" '
            f'spreadMethod="repeat">{stops}{anim}</linearGradient>')


def glow_filter(fid="glow", sd=4, strength=1):
    merges = "".join('<feMergeNode in="b"/>' for _ in range(strength))
    return (f'<filter id="{fid}" x="-50%" y="-50%" width="200%" height="200%">'
            f'<feGaussianBlur stdDeviation="{sd}" result="b0"/>'
            f'<feComponentTransfer in="b0" result="b"><feFuncA type="linear" slope="{NEON["glow"]}"/></feComponentTransfer>'
            f'<feMerge>{merges}'
            f'<feMergeNode in="SourceGraphic"/></feMerge></filter>')


def panel(w, h, rx=18, gid="g", border_anim=True):
    """Dark panel with an animated neon gradient border."""
    t = NEON
    stops = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in BG_STOPS)
    o = (f'<defs><linearGradient id="bgg" x1="0" y1="0" x2="1" y2="1">{stops}</linearGradient>'
         f'<radialGradient id="bgshine" cx=".85" cy="0" r=".9"><stop offset="0" stop-color="{GRAD[1]}" stop-opacity="{NEON["shine"][0]}"/>'
         f'<stop offset="1" stop-color="#FF2E97" stop-opacity="0"/></radialGradient>'
         f'<radialGradient id="bgshine2" cx="0" cy="1" r=".8"><stop offset="0" stop-color="{GRAD[2]}" stop-opacity="{NEON["shine"][1]}"/>'
         f'<stop offset="1" stop-color="#22D3EE" stop-opacity="0"/></radialGradient></defs>'
         f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{rx}" fill="url(#bgg)"/>'
         f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{rx}" fill="url(#bgshine)"/>'
         f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{rx}" fill="url(#bgshine2)"/>'
         f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{rx}" fill="none" stroke="{t["border"]}" stroke-width="1.5"/>')
    if border_anim:
        per = 2 * (w + h)
        o += (f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{rx}" fill="none" stroke="url(#{gid})" '
              f'stroke-width="2" stroke-dasharray="{per * 0.22:.0f} {per * 0.78:.0f}" stroke-linecap="round" filter="url(#glow)">'
              f'<animate attributeName="stroke-dashoffset" values="0;{-per:.0f}" dur="8s" repeatCount="indefinite"/></rect>')
    return o


# ---------------------------------------------------------------- document

def doc(w, h, title, css, body, theme, frame=True, desc=None):
    fr = panel(w, h) if frame else ""
    d = f"<desc>{escape(desc)}</desc>" if desc else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img"><title>{escape(title)}</title>{d}<defs>{grad_defs()}{glow_filter()}</defs><style>{css}'
            f'text{{font-family:{SANS_STACK}}}.serif{{font-family:{SERIF_STACK}}}'
            
            f'@keyframes in{{from{{opacity:0;transform:translateY(8px)}}to{{opacity:1;transform:none}}}}'
            f'.in{{animation:in .8s cubic-bezier(.2,.8,.2,1) both}}'
            f'@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
            f'{fr}{body}</svg>')


def write(path, content):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w") as f:
        f.write(content)


def stamp_readme(path="README.md"):
    """Give every freshly built asset a content-hashed file name (banner.1a2b3c4d.svg) and point the README at it.

    GitHub's raw links redirect to an address without any query string, so ?v= versions get lost and browsers keep
    showing a cached copy. A new file name per change can't be lost. Stale hashed copies are removed.
    """
    import glob
    import hashlib

    def ver(m):
        base = re.sub(r"\.[0-9a-f]{8}$", "", m.group(1)) + ".svg"
        if not os.path.exists(base):  # not rebuilt in this run: keep the current link
            return m.group(0)
        data = open(base, "rb").read()
        h = hashlib.sha1(data).hexdigest()[:8]
        target = base[:-4] + f".{h}.svg"
        for old in glob.glob(base[:-4] + ".????????.svg"):
            if old != target:
                os.remove(old)
        with open(target, "wb") as fh:
            fh.write(data)
        os.remove(base)
        return target

    s = open(path).read()
    s2 = re.sub(r'(assets/[\w/-]+?(?:\.[0-9a-f]{8})?)\.svg(?:\?v=\w+)?', ver, s)
    if s2 != s:
        with open(path, "w") as fh:
            fh.write(s2)
