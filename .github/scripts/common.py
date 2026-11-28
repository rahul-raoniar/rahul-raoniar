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

# Two themes that sit on GitHub's own light and dark page colours.
THEMES = {
    "light": dict(card="#F6F8FA", card2="#FFFFFF", border="#D1D9E0", text="#1F2328", muted="#59636E",
                  faint="#818B98", accent="#1D6F9C", accent2="#1A7F5A", warm="#D9623F", track="#E3E8ED",
                  heat=["#EBEFF2", "#BFE0F2", "#7FC0E4", "#3A97CC", "#1D6F9C"]),
    "dark": dict(card="#151B23", card2="#0D1117", border="#3D444D", text="#F0F6FC", muted="#9198A1",
                 faint="#6E7681", accent="#6CC3F0", accent2="#56C98F", warm="#F08A6A", track="#262C36",
                 heat=["#1C222B", "#123A52", "#1B5F86", "#2F8EC2", "#6CC3F0"]),
}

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
    b = io.BytesIO()
    f.save(b)
    return b.getvalue()


def face(family, weight, f, text):
    """@font-face rule for f, subset to the characters in text."""
    f = TTFont(io.BytesIO(_bytes(f)))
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
    if theme == "dark" and lum(colour) < 0.2:
        return THEMES["dark"]["text"]
    return colour


GLOBE = ('<g fill="none" stroke="{c}" stroke-width="1.9" stroke-linecap="round"><circle cx="12" cy="12" r="9.5"/>'
         '<path d="M2.5 12h19M12 2.5c2.6 2.6 4 6 4 9.5s-1.4 6.9-4 9.5M12 2.5c-2.6 2.6-4 6-4 9.5s1.4 6.9 4 9.5"/></g>')


def glyph(slug, colour, theme):
    """Inner markup for a 24x24 glyph."""
    if slug == "globe":
        return GLOBE.format(c=brand(colour, theme))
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


# ---------------------------------------------------------------- document

def doc(w, h, title, css, body, theme, frame=True, desc=None):
    t = THEMES[theme]
    fr = (f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="14" fill="{t["card"]}" '
          f'stroke="{t["border"]}"/>') if frame else ""
    d = f"<desc>{escape(desc)}</desc>" if desc else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img"><title>{escape(title)}</title>{d}<style>{css}'
            f'text{{font-family:{SANS_STACK}}}.serif{{font-family:{SERIF_STACK}}}'
            
            f'@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
            f'{fr}{body}</svg>')


def write(path, content):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w") as f:
        f.write(content)
