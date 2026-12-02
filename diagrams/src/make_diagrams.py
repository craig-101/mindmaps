#!/usr/bin/env python3
"""Generate hand-drawn-style SVG diagrams and render them to PNG with headless Chrome.

Usage: python3 diagrams/src/make_diagrams.py
Writes diagrams/src/<id>.svg and diagrams/<id>.png for every diagram below.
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


# ---------------------------------------------------------------- skull base
def skull_base():
    W, H = 1400, 1010
    X = 700          # midline
    dy = -235         # shift everything up
    Y = lambda y: y + dy
    bone, bone2, ridge, hole = "#fbf1cc", "#f0dc9c", "#222", "#3f3f46"
    b = []
    b.append(text(X, 52, "BASE OF SKULL: INTERNAL VIEW", size=30, fill="#2b3fd6", anchor="middle"))
    b.append(text(X, 84, "Foramina and their contents (drawn on both sides, labelled once)", size=18,
                  weight="600", fill="#555", anchor="middle"))

    # outline of cranial floor
    b.append(f'<ellipse cx="{X}" cy="{Y(760)}" rx="330" ry="420" fill="{bone}" stroke="{ridge}" stroke-width="4"/>')

    # middle cranial fossae: deeper, shade darker (butterfly)
    for s in (1, -1):
        p = [(X - s * 10, Y(655)), (X - s * 60, Y(640)), (X - s * 120, Y(600)), (X - s * 220, Y(575)),
             (X - s * 285, Y(585))]
        mf = (f'M{X - s * 52},{Y(655)} C{X - s * 120},{Y(610)} {X - s * 220},{Y(572)} {X - s * 292},{Y(582)} '
              f'C{X - s * 330},{Y(680)} {X - s * 320},{Y(840)} {X - s * 298},{Y(918)} '
              f'L{X - s * 60},{Y(785)} C{X - s * 48},{Y(740)} {X - s * 45},{Y(690)} {X - s * 52},{Y(655)} Z')
        b.append(f'<path d="{mf}" fill="{bone2}" stroke="none"/>')

    # clivus
    b.append(f'<path d="M{X - 32},{Y(738)} L{X + 32},{Y(738)} L{X + 48},{Y(935)} L{X - 48},{Y(935)} Z" fill="{bone2}"/>')

    # grooves for venous sinuses (faint, dashed blue as in the venous sinus diagram)
    for s in (1, -1):
        g = (f'M{X},{Y(1150)} C{X - s * 120},{Y(1150)} {X - s * 215},{Y(1110)} {X - s * 235},{Y(1040)} '
             f'C{X - s * 245},{Y(990)} {X - s * 175},{Y(970)} {X - s * 128},{Y(935)}')
        b.append(f'<path d="{g}" fill="none" stroke="#7b8fe0" stroke-width="10" stroke-linecap="round" opacity=".35"/>')
    b.append(f'<line x1="{X}" y1="{Y(1095)}" x2="{X}" y2="{Y(1170)}" stroke="#b9a462" stroke-width="5"/>')
    b.append(f'<circle cx="{X}" cy="{Y(1150)}" r="9" fill="#e5cf88" stroke="{ridge}" stroke-width="2"/>')

    # petrous ridges (wedges)
    for s in (1, -1):
        pts = [(X - s * 300, Y(905)), (X - s * 60, Y(780)), (X - s * 55, Y(800)), (X - s * 280, Y(985))]
        d = "M" + " L".join(f"{x},{y}" for x, y in pts) + " Z"
        b.append(f'<path d="{d}" fill="#e9d28a" stroke="{ridge}" stroke-width="3" stroke-linejoin="round"/>')

    # lesser wings of sphenoid (anterior/middle fossa border) ending at anterior clinoid
    for s in (1, -1):
        d = (f'M{X - s * 292},{Y(575)} C{X - s * 200},{Y(560)} {X - s * 110},{Y(580)} {X - s * 40},{Y(632)} '
             f'L{X - s * 30},{Y(655)} L{X - s * 52},{Y(650)} C{X - s * 110},{Y(605)} {X - s * 200},{Y(585)} '
             f'{X - s * 292},{Y(590)} Z')
        b.append(f'<path d="{d}" fill="#e9d28a" stroke="{ridge}" stroke-width="3" stroke-linejoin="round"/>')

    # sella turcica + dorsum sellae
    b.append(f'<ellipse cx="{X}" cy="{Y(690)}" rx="34" ry="27" fill="#e0c472" stroke="{ridge}" stroke-width="2.5"/>')
    b.append(f'<path d="M{X - 36},{Y(735)} Q{X},{Y(722)} {X + 36},{Y(735)}" fill="none" stroke="{ridge}" stroke-width="5" stroke-linecap="round"/>')
    b.append(text(X, Y(696), "Sella", size=14, weight="700", fill="#5b4a12", anchor="middle"))

    # crista galli and cribriform plates
    for s in (1, -1):
        b.append(f'<ellipse cx="{X - s * 17}" cy="{Y(470)}" rx="11" ry="48" fill="#e9d28a" stroke="{ridge}" stroke-width="2"/>')
        for i in range(7):
            b.append(f'<circle cx="{X - s * (14 + (i % 2) * 6)}" cy="{Y(430 + i * 13)}" r="2.6" fill="{hole}"/>')
    b.append(f'<path d="M{X},{Y(408)} L{X + 6},{Y(500)} L{X - 6},{Y(500)} Z" fill="#e0c472" stroke="{ridge}" stroke-width="2"/>')

    # foramen magnum
    b.append(f'<ellipse cx="{X}" cy="{Y(1012)}" rx="64" ry="80" fill="{hole}" stroke="{ridge}" stroke-width="3"/>')

    # paired foramina (left coords; mirrored)
    def both(fn):
        for s in (1, -1):
            b.append(fn(s))

    both(lambda s: f'<circle cx="{X - s * 40}" cy="{Y(612)}" r="8" fill="{hole}"/>')                       # optic canal
    both(lambda s: f'<path d="M{X - s * 56},{Y(650)} Q{X - s * 100},{Y(630)} {X - s * 140},{Y(615)} '
                   f'Q{X - s * 100},{Y(642)} {X - s * 62},{Y(664)} Z" fill="{hole}"/>')                      # SOF
    both(lambda s: f'<circle cx="{X - s * 78}" cy="{Y(690)}" r="7" fill="{hole}"/>')                       # rotundum
    both(lambda s: f'<ellipse cx="{X - s * 100}" cy="{Y(740)}" rx="9" ry="14" transform="rotate({s * -25} {X - s * 100} {Y(740)})" fill="{hole}"/>')  # ovale
    both(lambda s: f'<circle cx="{X - s * 124}" cy="{Y(768)}" r="5" fill="{hole}"/>')                      # spinosum
    both(lambda s: f'<path d="M{X - s * 36},{Y(786)} l{-s * 10},-8 l{-s * 10},6 l{-s * 6},12 l{s * 8},10 l{s * 14},-4 Z" fill="{hole}"/>')  # lacerum
    both(lambda s: f'<ellipse cx="{X - s * 140}" cy="{Y(852)}" rx="10" ry="8" fill="{hole}"/>')           # IAM
    both(lambda s: f'<ellipse cx="{X - s * 112}" cy="{Y(918)}" rx="20" ry="9" transform="rotate({s * 35} {X - s * 112} {Y(918)})" fill="{hole}"/>')  # jugular
    both(lambda s: f'<ellipse cx="{X - s * 82}" cy="{Y(975)}" rx="6" ry="9" fill="{hole}"/>')             # hypoglossal

    # fossa names
    b.append(text(X, Y(545), ["ANTERIOR", "FOSSA"], size=17, fill="#2b3fd6", anchor="middle", lh=19))
    b.append(text(X - 235, Y(632), ["MIDDLE", "FOSSA"], size=17, fill="#2b3fd6", anchor="middle", lh=19))
    b.append(text(X + 235, Y(632), ["MIDDLE", "FOSSA"], size=17, fill="#2b3fd6", anchor="middle", lh=19))
    b.append(text(X, Y(1118), "POSTERIOR FOSSA", size=17, fill="#2b3fd6", anchor="middle"))
    b.append(text(X + 150, Y(1040), ["Groove for", "transverse →", "sigmoid sinus"], size=14, weight="600",
                  fill="#5b6fc0", anchor="middle", lh=16))

    # labels. Left column targets left-side foramina, right column targets right-side
    L, R = 330, 1070
    col = "#1d4ed8"
    b.append(label(L, Y(440), "Cribriform plate", ["Olfactory nerves (CN I)", "Anterior ethmoidal n. & vessels"],
                   (X - 26, Y(462)), "L", col))
    b.append(label(L, Y(575), "Superior orbital fissure",
                   ["CN III, IV, VI", "V1: lacrimal, frontal, nasociliary", "Superior ophthalmic vein"],
                   (X - 118, Y(628)), "L", col))
    b.append(label(L, Y(712), "Foramen rotundum", ["Maxillary nerve (V2)"], (X - 86, Y(692)), "L", col))
    b.append(label(L, Y(800), "Foramen spinosum", ["Middle meningeal artery & vein", "Meningeal branch of V3"],
                   (X - 130, Y(770)), "L", col))
    b.append(label(L, Y(905), "Internal acoustic meatus",
                   ["Facial nerve (CN VII)", "Vestibulocochlear nerve (CN VIII)", "Labyrinthine artery"],
                   (X - 150, Y(856)), "L", col))
    b.append(label(L, Y(1040), "Hypoglossal canal", ["Hypoglossal nerve (CN XII)"], (X - 88, Y(980)), "L", col))

    b.append(label(R, Y(505), "Optic canal", ["Optic nerve (CN II)", "Ophthalmic artery"], (X + 46, Y(608)), "R", col))
    b.append(label(R, Y(640), "Foramen ovale",
                   ["Mandibular nerve (V3)", "Accessory meningeal artery", "Lesser petrosal nerve",
                    "Emissary veins       (mnemonic: OVALE)"],
                   (X + 108, Y(736)), "R", col))
    b.append(label(R, Y(800), "Foramen lacerum",
                   ["Filled with cartilage in life", "ICA runs across its upper surface", "Greater petrosal nerve"],
                   (X + 48, Y(788)), "R", col))
    b.append(label(R, Y(925), "Jugular foramen",
                   ["CN IX, X, XI", "Internal jugular vein", "(sigmoid + inferior petrosal sinuses)"],
                   (X + 128, Y(920)), "R", col))
    b.append(label(R, Y(1070), "Foramen magnum",
                   ["Medulla / spinal cord + meninges", "Vertebral arteries", "Anterior & posterior spinal arteries",
                    "Spinal roots of CN XI"],
                   (X + 58, Y(1040)), "R", col))

    # orientation
    b.append(text(X, Y(1215), "Anterior at the top · viewed from above with the brain removed", size=16,
                  weight="600", fill="#666", anchor="middle"))
    return W, H, "\n".join(b)


DIAGRAMS = {
    "skull_base": skull_base,
}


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


if __name__ == "__main__":
    import sys
    names = sys.argv[1:] or list(DIAGRAMS)
    for n in names:
        w, h, body = DIAGRAMS[n]()
        render(n, w, h, svg_doc(w, h, body))
