"""Shared drawing helpers for the diagram generator.
Style matches the rescued must-know diagrams: white background, bold Helvetica labels,
black leader arrows, pastel fills with black outlines.
"""
import os
import subprocess
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
FONT = "'Helvetica Neue', Helvetica, Arial, sans-serif"


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def svg_doc(w, h, body):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="{FONT}">
<defs>
<marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" orient="auto-start-reverse">
<path d="M0,1 L10,5 L0,9 Z" fill="#111"/></marker>
<marker id="ars" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="4" markerHeight="4" orient="auto-start-reverse">
<path d="M0,0 L10,5 L0,10 Z" fill="#111"/></marker>
</defs>
<rect width="{w}" height="{h}" fill="#fff"/>
{body}
</svg>"""


def text(x, y, lines, size=20, weight="bold", fill="#111", anchor="start", lh=None, italic=False):
    """Multi-line text. lines: str or list of str (or (str, dict) for per-line overrides)."""
    if isinstance(lines, str):
        lines = [lines]
    lh = lh or size * 1.2
    out = []
    for i, ln in enumerate(lines):
        sz, wt, fl = size, weight, fill
        if isinstance(ln, tuple):
            ln, o = ln
            sz, wt, fl = o.get("size", sz), o.get("weight", wt), o.get("fill", fl)
        st = ' font-style="italic"' if italic else ""
        out.append(f'<text x="{x}" y="{y + i * lh:.1f}" font-size="{sz}" font-weight="{wt}" fill="{fl}" '
                   f'text-anchor="{anchor}"{st}>{esc(ln)}</text>')
    return "\n".join(out)


def arrow(x1, y1, x2, y2, curve=0, width=1.8):
    """Leader arrow pointing at (x2, y2); curve bends it sideways."""
    if curve:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        dx, dy = x2 - x1, y2 - y1
        cx, cy = mx - dy * curve, my + dx * curve
        d = f"M{x1},{y1} Q{cx:.1f},{cy:.1f} {x2},{y2}"
    else:
        d = f"M{x1},{y1} L{x2},{y2}"
    return f'<path d="{d}" fill="none" stroke="#111" stroke-width="{width}" marker-end="url(#ar)"/>'


def label(x, y, name, contents, target, side, colour="#1d4ed8", curve=0):
    """A bold name with coloured content lines; leader from the name to target.
    side='L': text right-aligned ending at x; side='R': text left-aligned starting at x."""
    anchor = "end" if side == "L" else "start"
    lines = [name] + [(c, {"size": 17, "weight": "600", "fill": colour}) for c in contents]
    t = text(x, y, lines, size=21, anchor=anchor, lh=21)
    ax = x + 8 if side == "L" else x - 8
    return t + "\n" + arrow(ax, y - 7, target[0], target[1], curve=curve)


def mirror_x(pts, axis):
    return [(2 * axis - x, y) for x, y in pts]



def render(name, w, h, svg):
    sp = os.path.join(HERE, name + ".svg")
    with open(sp, "w") as f:
        f.write(svg)
    html = f'<!DOCTYPE html><html><body style="margin:0">{svg}</body></html>'
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False) as f:
        f.write(html)
        hp = f.name
    png = os.path.join(OUT, name + ".png")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--window-size={w},{h}",
                    "--force-device-scale-factor=1", f"--screenshot={png}", "file://" + hp],
                   check=True, capture_output=True)
    os.unlink(hp)
    print("wrote", png)




# ---------------------------------------------------------------- palette
BLUE, RED, GREEN, PURPLE, ORANGE, PINK, TEAL, GREY = (
    "#2563eb", "#dc2626", "#059669", "#9333ea", "#ea580c", "#db2777", "#0891b2", "#6b7280")
TITLE = "#2b3fd6"


def title(W, t, sub=None, y=52):
    out = [text(W / 2, y, t, size=30, fill=TITLE, anchor="middle")]
    if sub:
        out.append(text(W / 2, y + 32, sub, size=18, weight="600", fill="#555", anchor="middle"))
    return "\n".join(out)


def line(x1, y1, x2, y2, col="#111", w=2, dash=None, marker=None, cap="round"):
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    mk = f' marker-end="url(#{marker})"' if marker else ""
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="{w}" '
            f'stroke-linecap="{cap}"{ds}{mk}/>')


def pathd(d, col="#111", w=3, fill="none", dash=None, marker=None, extra=""):
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    mk = f' marker-end="url(#{marker})"' if marker else ""
    return (f'<path d="{d}" fill="{fill}" stroke="{col}" stroke-width="{w}" stroke-linejoin="round" '
            f'stroke-linecap="round"{ds}{mk} {extra}/>')


def rect(x, y, w, h, fill="#fff", stroke="#111", sw=2.5, rx=0, extra=""):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" '
            f'stroke-width="{sw}" {extra}/>')


def circle(cx, cy, r, fill="#fff", stroke="#111", sw=2.5):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'


def ellipse(cx, cy, rx, ry, fill="#fff", stroke="#111", sw=2.5, extra=""):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>'


def poly(pts, fill="#fff", stroke="#111", sw=2.5, close=True):
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + (" Z" if close else "")
    return pathd(d, stroke, sw, fill)


def boxlabel(cx, cy, w, h, lines, fill="#fff", stroke="#111", size=19, col="#111", rx=10, weight="bold"):
    """Rounded box with centred multi-line text."""
    if isinstance(lines, str):
        lines = [lines]
    lh = size * 1.18
    ty = cy - (len(lines) - 1) * lh / 2 + size * 0.35
    return rect(cx - w / 2, cy - h / 2, w, h, fill, stroke, 2.5, rx) + text(cx, ty, lines, size=size, weight=weight,
                                                                           fill=col, anchor="middle", lh=lh)


def note(x, y, lines, size=16, col="#555", anchor="start", weight="600"):
    return text(x, y, lines, size=size, weight=weight, fill=col, anchor=anchor, lh=size * 1.25)


class Graph:
    """Maps data coordinates to pixels inside a plot box with origin at bottom-left."""

    def __init__(self, x0, y0, w, h, xr, yr):
        self.x0, self.y0, self.w, self.h = x0, y0, w, h   # (x0, y0) = pixel position of origin (bottom-left)
        self.xr, self.yr = xr, yr

    def px(self, x, y):
        X = self.x0 + (x - self.xr[0]) / (self.xr[1] - self.xr[0]) * self.w
        Y = self.y0 - (y - self.yr[0]) / (self.yr[1] - self.yr[0]) * self.h
        return X, Y

    def axes(self, xlabel, ylabel, xticks=(), yticks=(), arrows=True, ylabel_rot=True, origin_label=None):
        o = []
        mk = "ar" if arrows else None
        o.append(line(self.x0, self.y0, self.x0 + self.w + 20, self.y0, w=3, marker=mk, cap="butt"))
        o.append(line(self.x0, self.y0, self.x0, self.y0 - self.h - 20, w=3, marker=mk, cap="butt"))
        o.append(text(self.x0 + self.w / 2, self.y0 + (62 if xticks else 44), xlabel, size=20, anchor="middle"))
        if ylabel_rot:
            yl = self.y0 - self.h / 2
            xl = self.x0 - (78 if yticks else 40)
            o.append(f'<g transform="rotate(-90 {xl} {yl})">' + text(xl, yl, ylabel, size=20, anchor="middle") + "</g>")
        else:
            o.append(text(self.x0 - 12, self.y0 - self.h - 30, ylabel, size=20, anchor="start"))
        for t in xticks:
            v, lab = (t, str(t)) if not isinstance(t, tuple) else t
            X, _ = self.px(v, self.yr[0])
            o.append(line(X, self.y0, X, self.y0 + 8, w=2))
            o.append(text(X, self.y0 + 30, lab, size=17, weight="600", anchor="middle"))
        for t in yticks:
            v, lab = (t, str(t)) if not isinstance(t, tuple) else t
            _, Y = self.px(self.xr[0], v)
            o.append(line(self.x0 - 8, Y, self.x0, Y, w=2))
            o.append(text(self.x0 - 14, Y + 6, lab, size=17, weight="600", anchor="end"))
        if origin_label:
            o.append(text(self.x0 - 10, self.y0 + 26, origin_label, size=17, weight="600", anchor="end"))
        return "\n".join(o)

    def d(self, pts):
        return "M" + " L".join("%.1f,%.1f" % self.px(x, y) for x, y in pts)

    def curve(self, fn, x1, x2, col=BLUE, w=4, dash=None, n=200, marker=None):
        pts = [(x1 + (x2 - x1) * i / n, fn(x1 + (x2 - x1) * i / n)) for i in range(n + 1)]
        return pathd(self.d(pts), col, w, dash=dash, marker=marker)

    def pts(self, pts, col=BLUE, w=4, dash=None, fill="none", close=False, marker=None):
        d = self.d(pts) + (" Z" if close else "")
        return pathd(d, col, w, fill=fill, dash=dash, marker=marker)

    def hline(self, y, x1=None, x2=None, col=GREY, w=2, dash="8 6"):
        a = self.px(self.xr[0] if x1 is None else x1, y)
        b = self.px(self.xr[1] if x2 is None else x2, y)
        return line(*a, *b, col=col, w=w, dash=dash)

    def vline(self, x, y1=None, y2=None, col=GREY, w=2, dash="8 6"):
        a = self.px(x, self.yr[0] if y1 is None else y1)
        b = self.px(x, self.yr[1] if y2 is None else y2)
        return line(*a, *b, col=col, w=w, dash=dash)

    def label(self, x, y, s, col="#111", size=19, anchor="start", weight="bold", dx=0, dy=0, lh=None):
        X, Y = self.px(x, y)
        return text(X + dx, Y + dy, s, size=size, weight=weight, fill=col, anchor=anchor, lh=lh)

    def dot(self, x, y, col="#111", r=6):
        X, Y = self.px(x, y)
        return circle(X, Y, r, col, "#111", 1.5)
