"""Physiology diagrams."""
import math
from common import *

E = math.exp


def dim(x1, x2, y, lab, col="#111", size=17, below=True):
    """Horizontal dimension bar with arrowheads at both ends and a label."""
    o = [f'<line x1="{x1:.1f}" y1="{y:.1f}" x2="{x2:.1f}" y2="{y:.1f}" stroke="{col}" stroke-width="2" '
         f'marker-start="url(#ar)" marker-end="url(#ar)"/>',
         text((x1 + x2) / 2, y + (24 if below else -10), lab, size=size, fill=col, anchor="middle")]
    return "\n".join(o)


def solve(f, a, b, n=60):
    """Bisection root of f on [a, b]."""
    fa = f(a)
    for _ in range(n):
        m = (a + b) / 2
        if (f(m) > 0) == (fa > 0):
            a, fa = m, f(m)
        else:
            b = m
    return (a + b) / 2


# ------------------------------------------------------------ Frank-Starling
def frank_starling():
    W, H = 1200, 900
    g = Graph(150, 760, 900, 580, (0, 30), (0, 130))
    o = [title(W, "FRANK–STARLING CURVES", "Ventricular function: stroke volume vs preload")]
    o.append(g.axes("Preload (LVEDP, mmHg  ∝ end-diastolic fibre length)", "Stroke volume (ml)",
                    xticks=[0, 5, 10, 15, 20, 25, 30], yticks=[0, 20, 40, 60, 80, 100, 120]))
    ino = lambda x: 118 * (1 - E(-x / 5))
    nor = lambda x: 88 * (1 - E(-x / 6.5))
    hf = lambda x: 52 * (1 - E(-x / 9))
    o.append(g.vline(20, 0, 125, col=RED))
    o.append(g.label(19.6, 127, ["Pulmonary oedema", "above ~20 mmHg"], col=RED, size=16, weight="700", lh=19, anchor="end"))
    o.append(g.curve(ino, 0, 30, GREEN))
    o.append(g.curve(nor, 0, 30, BLUE))
    o.append(g.curve(hf, 0, 30, PURPLE))
    o.append(g.label(23.5, ino(23.5) - 9, ["↑ Contractility", "(sympathetic, inotropes)"], col=GREEN, size=17, lh=20))
    o.append(g.label(25.5, nor(25.5) - 10, "Normal", col=BLUE))
    o.append(g.label(25.5, hf(25.5) - 9, ["Heart failure", "(↓ contractility)"], col=PURPLE, size=17, lh=20))
    # operating points
    A, B = (8, nor(8)), (23, hf(23))
    o.append(g.dot(*A, BLUE))
    o.append(g.label(*A, "A", dx=-26, dy=-8))
    o.append(g.dot(*B, PURPLE))
    o.append(g.label(*B, "B", dx=10, dy=24))
    C = (14, hf(14))
    o.append(g.pts([(B[0] - 0.4, B[1] - 1), (C[0] + 0.6, C[1] - 0.5)], ORANGE, 3, marker="ar"))
    o.append(g.label(17.5, hf(17.5) - 12, "Diuretic / venodilator", col=ORANGE, size=16, anchor="middle"))
    o.append(g.pts([(B[0], B[1] + 2), (B[0], ino(B[0]) - 32)], GREEN, 3, dash="7 5", marker="ar"))
    o.append(g.label(B[0] - 0.4, 78, "Inotrope", col=GREEN, size=16, anchor="end"))
    o.append(note(150, 840, ["A: normal operating point.  B: failing ventricle, high filling pressure and low stroke volume.",
                             "Starling's law: within limits, the energy of contraction is proportional to the initial fibre length."]))
    return W, H, "\n".join(o)


# ---------------------------------------------------- Guyton venous return
def guyton():
    W, H = 1200, 900
    g = Graph(170, 740, 860, 560, (-4, 12), (0, 14))
    o = [title(W, "CARDIAC OUTPUT AND VENOUS RETURN CURVES", "Guyton's analysis: the circulation settles where the two curves cross")]
    o.append(g.axes("Right atrial pressure (mmHg)", "Cardiac output / venous return (L/min)",
                    xticks=[-4, 0, 4, 8, 12], yticks=[0, 2, 4, 6, 8, 10, 12, 14]))
    o.append(g.vline(0, 0, 14, col="#bbb", dash="4 5"))

    def vr(msfp, rvr=7 / 5):
        return lambda x: max(0, (msfp - max(x, -2)) / rvr)
    co = lambda x: 11 * (1 - E(-(x + 3) / 3.2))
    co_hi = lambda x: 13.4 * (1 - E(-(x + 3) / 2.6))
    v1, v2 = vr(7), vr(10)
    o.append(g.curve(v2, -4, 10, BLUE, w=3, dash="10 7"))
    o.append(g.curve(v1, -4, 7, BLUE))
    o.append(g.curve(co_hi, -3, 12, RED, w=3, dash="10 7"))
    o.append(g.curve(co, -3, 12, RED))
    x0 = solve(lambda x: co(x) - v1(x), -1, 7)
    o.append(g.dot(x0, co(x0), "#111", 8))
    o.append(g.label(x0 + 0.3, co(x0) - 0.35, "Equilibrium", size=17))
    x1 = solve(lambda x: co(x) - v2(x), -1, 9)
    o.append(g.dot(x1, co(x1), "#555", 6))
    o.append(g.label(7, 0.35, "MSFP ≈ 7", col=BLUE, size=17, anchor="middle", dy=-6))
    o.append(g.label(10, 0.35, "↑ MSFP", col=BLUE, size=17, anchor="middle", dy=-6))
    o.append(g.label(-3.9, 7.75, ["Veins collapse:", "no further rise"], col=BLUE, size=16, weight="700", lh=19))
    o.append(g.label(10.2, co(10.2) + 0.5, "Cardiac function curve", col=RED, size=18, anchor="end"))
    o.append(g.label(11.9, co_hi(11.9) - 0.75, "↑ Contractility", col=RED, size=17, anchor="end"))
    o.append(g.label(3.4, v1(3.4) + 0.6, "Venous return curve", col=BLUE, size=18, dx=10))
    o.append(g.label(8.6, v2(8.6) + 1.1, ["↑ Volume / venoconstriction", "(parallel shift right)"], col=BLUE, size=16, lh=19))
    o.append(note(170, 820, ["VR = (MSFP − RAP) / resistance to venous return.  MSFP = mean systemic filling pressure (RAP at which VR = 0).",
                             "↓ Resistance to VR rotates the VR curve clockwise (steeper) about MSFP; ↑ resistance flattens it."]))
    return W, H, "\n".join(o)


# --------------------------------------------------------- flow-volume loops
def flow_volume():
    W, H = 1400, 1075
    o = [title(W, "FLOW–VOLUME LOOPS", "Expiration above the axis, inspiration below · grey dashed = normal")]

    def normal_exp(v, tlc=0, rv=5, pef=9):
        if v < tlc or v > rv:
            return 0
        return pef * (1 - E(-(v - tlc) / 0.16)) * (rv - v) / (rv - tlc - 0.35)

    def normal_insp(v, tlc=0, rv=5, pif=6):
        if v < tlc or v > rv:
            return 0
        return -pif * math.sin(math.pi * (v - tlc) / (rv - tlc))

    def loop(g, fe, fi, a, b, col):
        n = 160
        top = [(a + (b - a) * i / n, fe(a + (b - a) * i / n)) for i in range(n + 1)]
        bot = [(b - (b - a) * i / n, fi(b - (b - a) * i / n)) for i in range(n + 1)]
        return g.pts(top + bot, col, 4, fill=col + "22", close=True)

    panels = [
        ("Normal", BLUE, lambda v: normal_exp(v), lambda v: normal_insp(v), 0, 5,
         ["Rapid rise to PEF, then", "near-linear fall to RV"]),
        ("Obstructive (asthma, COPD)", RED,
         lambda v: 6.5 * (1 - E(-(v + 0.8) / 0.12)) * ((5.8 - v) / 6.6) ** 2.6, lambda v: normal_insp(v, -0.8, 5.8, 5),
         -0.8, 5.8, ["Scooped (concave) expiration;", "↑ TLC and RV: gas trapping"]),
        ("Restrictive (fibrosis)", GREEN,
         lambda v: normal_exp(v, 1.6, 4.4, 7.5), lambda v: normal_insp(v, 1.6, 4.4, 5), 1.6, 4.4,
         ["Small, narrow loop; normal shape;", "flow high for the lung volume"]),
        ("Fixed upper airway obstruction", PURPLE,
         lambda v: min(normal_exp(v), 3.2), lambda v: max(normal_insp(v), -3.2), 0, 5,
         ["Both limbs flattened", "(tracheal stenosis, goitre)"]),
        ("Variable extrathoracic", ORANGE,
         lambda v: normal_exp(v), lambda v: max(normal_insp(v), -2.6), 0, 5,
         ["Inspiratory limb flattened", "(vocal cord palsy, OSA)"]),
        ("Variable intrathoracic", PINK,
         lambda v: min(normal_exp(v), 3.4), lambda v: normal_insp(v), 0, 5,
         ["Expiratory limb flattened", "(tracheomalacia, lower tracheal tumour)"]),
    ]
    for i, (name, col, fe, fi, a, b, desc) in enumerate(panels):
        cx = 100 + (i % 3) * 445
        cy = 150 + (i // 3) * 450
        g = Graph(cx, cy + 360, 340, 340, (-1, 6.2), (-8, 11))
        o.append(text(cx + 170, cy - 10, name, size=21, fill=col, anchor="middle"))
        # axes: volume axis at flow 0, flow axis at left
        X0, Y0 = g.px(-1, 0)
        o.append(line(X0, Y0, X0 + 350, Y0, w=2.5, marker="ar", cap="butt"))
        o.append(line(X0, cy + 360, X0, cy + 10, w=2.5, marker="ar", cap="butt"))
        o.append(text(X0 + 345, Y0 - 10, "Volume", size=15, weight="600", anchor="end"))
        o.append(f'<g transform="rotate(-90 {X0 - 14} {cy + 120})">' + text(X0 - 14, cy + 120, "Flow (L/s)", size=15,
                                                                         weight="600", anchor="middle") + "</g>")
        if i:
            n = 120
            ref = [(5 * k / n, normal_exp(5 * k / n)) for k in range(n + 1)] + \
                  [(5 - 5 * k / n, normal_insp(5 - 5 * k / n)) for k in range(n + 1)]
            o.append(g.pts(ref, "#9ca3af", 2.5, dash="7 6", close=True))
        o.append(loop(g, fe, fi, a, b, col))
        if i == 0:
            tl, _ = g.px(0, 0)
            rv, _ = g.px(5, 0)
            o.append(text(tl, Y0 + 22, "TLC", size=15, weight="700", anchor="middle"))
            o.append(text(rv, Y0 + 22, "RV", size=15, weight="700", anchor="middle"))
            px, py = g.px(0.55, normal_exp(0.55))
            o.append(text(px + 14, py - 2, "PEF", size=15, weight="700"))
            o.append(text(X0 + 300, cy + 30, "Expiration", size=14, weight="600", fill="#666", anchor="end"))
            o.append(text(X0 + 300, cy + 345, "Inspiration", size=14, weight="600", fill="#666", anchor="end"))
        o.append(note(cx + 170, cy + 395, desc, size=16, col="#333", anchor="middle"))
    o.append(note(W / 2, 1058, "Convention: volume falls from TLC (left) to RV (right). Width of the loop = vital capacity.",
                  anchor="middle"))
    return W, H, "\n".join(o)


# ---------------------------------------------------- CO2 response curve
def co2_response():
    W, H = 1200, 900
    g = Graph(150, 740, 880, 560, (4, 10), (0, 40))
    o = [title(W, "VENTILATORY RESPONSE TO CO₂", "Central chemoreceptors (medulla) respond to CSF [H⁺]")]
    o.append(g.axes("PaCO₂ (kPa)", "Minute ventilation (L/min)", xticks=[4, 5, 6, 7, 8, 9, 10],
                    yticks=[0, 10, 20, 30, 40]))
    lines_ = [
        (lambda x: 24 * (x - 4.6), 4.6, 6.27, GREEN, "Hypoxia / metabolic acidosis", "(steeper, shifted left)"),
        (lambda x: 15 * (x - 4.9), 4.9, 7.57, BLUE, "Normal", "(≈ 15 L/min per kPa)"),
        (lambda x: 6 * (x - 5.6), 5.6, 10, RED, "Opioids, volatile agents,", "sleep (flatter, shifted right)"),
    ]
    for fn, a, b, col, l1, l2 in lines_:
        o.append(g.curve(fn, a, b, col))
    o.append(g.label(6.3, 39, ["Hypoxia / metabolic", "acidosis: steeper,", "shifted left"], col=GREEN, size=17, lh=20, dx=8))
    o.append(g.label(7.62, 38.6, ["Normal", "≈ 15 L/min/kPa"], col=BLUE, size=17, lh=20, dx=8))
    o.append(g.label(8.2, 9.5, ["Opioids, volatiles, sleep:", "flatter, shifted right"], col=RED, size=17, lh=20, dy=40))
    o.append(g.dot(5.3, 15 * 0.4, BLUE))
    o.append(g.label(5.3, 6, "Resting point", size=16, dx=12, dy=8))
    o.append(g.pts([(4.9, 0)], BLUE))
    o.append(g.label(4.05, 7, ["Apnoeic", "threshold"], col=BLUE, size=16, lh=19))
    o.append(g.pts([(4.4, 4.6), (4.87, 0.5)], BLUE, 2, marker="ar"))
    o.append(note(150, 830, ["The slope is the sensitivity to CO₂. Hypoxia increases the slope (synergy of peripheral and central drives).",
                             "Very high PaCO₂ (> ~12 kPa) depresses ventilation (CO₂ narcosis)."]))
    return W, H, "\n".join(o)


# ---------------------------------------------- hypoxic ventilatory response
def hypoxic_response():
    W, H = 1200, 900
    g = Graph(150, 740, 880, 560, (0, 20), (0, 40))
    o = [title(W, "HYPOXIC VENTILATORY RESPONSE", "Peripheral chemoreceptors (carotid > aortic bodies)")]
    o.append(g.axes("PaO₂ (kPa)", "Minute ventilation (L/min)", xticks=[0, 4, 8, 12, 16, 20],
                    yticks=[0, 10, 20, 30, 40]))
    nor = lambda x: 6 + 30 * E(-(x - 4) / 2.0)
    hic = lambda x: 12 + 45 * E(-(x - 4) / 2.0)
    o.append(g.vline(8, 0, 40))
    o.append(g.curve(hic, 4.9, 20, RED, w=3, dash="10 7"))
    o.append(g.curve(nor, 4.1, 20, BLUE))
    o.append(g.label(15, nor(15) + 1.3, "Normal PaCO₂", col=BLUE, size=18))
    o.append(g.label(15, hic(15) + 1.3, "Raised PaCO₂ (synergy)", col=RED, size=18))
    o.append(g.label(8.2, 37, ["Little response until", "PaO₂ < ~8 kPa"], size=17, lh=20))
    o.append(g.label(13.3, 2.5, "Normal PaO₂ ≈ 13", size=16, col="#555", anchor="middle"))
    o.append(g.vline(13.3, 0, 1.8, col="#555", dash=None))
    o.append(note(150, 830, ["Response is roughly hyperbolic in PaO₂ (linear against SpO₂). Glomus type I cells: O₂-sensitive K⁺ channels close → Ca²⁺ entry.",
                             "Volatile agents depress the response even at 0.1 MAC; it is lost after bilateral carotid endarterectomy."]))
    return W, H, "\n".join(o)


# ---------------------------------------------------------- West zones
def west_zones():
    W, H = 1200, 960
    o = [title(W, "WEST ZONES OF THE LUNG", "Upright lung: alveolar (PA), arterial (Pa) and venous (Pv) pressures")]
    top, bot = 140, 860
    lung = ("M330,140 C250,150 200,260 180,400 C160,540 150,700 150,830 C150,862 175,872 210,866 "
            "C300,850 410,860 470,870 C500,872 510,850 505,800 C495,700 480,560 460,420 "
            "C440,280 410,150 330,140 Z")
    o.append('<defs><clipPath id="lc"><path d="' + lung + '"/></clipPath></defs>')
    zones = [(140, 330, "#fde2e2", "1"), (330, 640, "#fef3c7", "2"), (640, 880, "#dcfce7", "3")]
    for y1, y2, c, _ in zones:
        o.append(f'<rect x="100" y="{y1}" width="450" height="{y2 - y1}" fill="{c}" clip-path="url(#lc)"/>')
    o.append(pathd(lung, "#111", 4))
    for y in (330, 640):
        o.append(line(120, y, 1150, y, col="#666", w=2, dash="9 7"))
    texts = [
        (235, "ZONE 1", "PA > Pa > Pv", ["No flow: capillaries collapsed (alveolar dead space).",
                                       "Not seen normally; occurs with ↓ Pa (haemorrhage)", "or ↑ PA (positive pressure ventilation)."]),
        (485, "ZONE 2", "Pa > PA > Pv", ["Flow ∝ Pa − PA (Starling resistor / waterfall).",
                                       "Venous pressure does not affect flow."]),
        (760, "ZONE 3", "Pa > Pv > PA", ["Flow ∝ Pa − Pv: capillaries fully distended.",
                                       "Flow greatest at the base (gravity)."]),
    ]
    for y, z, eq, desc in texts:
        o.append(text(330, y + 8, z, size=26, anchor="middle"))
        o.append(text(560, y - 50, eq, size=26, fill=TITLE))
        o.append(note(560, y - 16, desc, size=17, col="#333"))
    # inset flow graph at right
    g = Graph(960, 860, 180, 720, (0, 10), (0, 10))
    o.append(line(960, 860, 960, 128, w=2.5, marker="ar", cap="butt"))
    o.append(line(960, 860, 1160, 860, w=2.5, marker="ar", cap="butt"))
    o.append(text(1060, 900, "Blood flow", size=17, anchor="middle"))
    o.append(f'<g transform="rotate(-90 940 500)">' + text(940, 500, "Height up the lung", size=17, anchor="middle") + "</g>")
    flow = lambda h: 0 if h > 7.36 else (7.36 - h) * 1.5 if h > 3.06 else 6.45 + (3.06 - h) * 0.9 - (0.9 if h < 0.6 else 0) * (0.6 - h) * 2.5
    pts = [(flow(10 - 10 * i / 200), 10 - 10 * i / 200) for i in range(201)]
    o.append(g.pts(pts, BLUE, 4))
    o.append(g.label(7.6, 0.5, "Zone 4", size=14, col="#666", anchor="end"))
    o.append(note(W / 2, 935, "Zone 4 (extreme base): flow falls again as interstitial pressure compresses extra-alveolar vessels at low lung volume.",
                  anchor="middle", size=15.5))
    return W, H, "\n".join(o)


# --------------------------------------------------- closing capacity vs FRC
def closing_capacity():
    W, H = 1200, 900
    g = Graph(150, 740, 880, 560, (0, 80), (0, 4))
    o = [title(W, "CLOSING CAPACITY AND FRC WITH AGE", "Airway closure during tidal breathing once CC exceeds FRC")]
    o.append(g.axes("Age (years)", "Lung volume (L)", xticks=[0, 20, 40, 60, 80], yticks=[0, 1, 2, 3, 4]))
    up = lambda a: 2.6 + 0.004 * a
    sup = lambda a: 2.1 + 0.004 * a
    cc = lambda a: 1.1 + 0.027 * a
    o.append(g.curve(up, 8, 80, BLUE))
    o.append(g.curve(sup, 8, 80, GREEN))
    o.append(g.curve(cc, 8, 80, RED))
    a1 = solve(lambda a: cc(a) - sup(a), 10, 80)
    a2 = solve(lambda a: cc(a) - up(a), 10, 80)
    for a, f in ((a1, sup), (a2, up)):
        o.append(g.vline(a, 0, f(a)))
        o.append(g.dot(a, f(a), "#111", 7))
    o.append(g.label(a1, 0.12, "≈ 44", anchor="middle", size=17, dy=-6))
    o.append(g.label(a2, 0.12, "≈ 66", anchor="middle", size=17, dy=-6))
    o.append(g.label(10, up(10) + 0.12, "FRC (upright)", col=BLUE))
    o.append(g.label(10, sup(10) + 0.12, "FRC (supine)", col=GREEN))
    o.append(g.label(12, cc(12) - 0.3, "Closing capacity", col=RED))
    o.append(g.label(a1 + 1, sup(a1) - 0.2, "CC = supine FRC", size=16))
    o.append(g.label(a2 + 1.5, up(a2) - 0.22, "CC = upright FRC", size=16))
    o.append(note(150, 830, ["CC rises with age (loss of elastic recoil). FRC falls ~0.5–1 L supine and a further ~20% under general anaesthesia.",
                             "When CC > FRC, dependent airways close in tidal breathing → V/Q mismatch, shunt and ↓ PaO₂. CC also ↑ in smokers and obesity."]))
    return W, H, "\n".join(o)


# ----------------------------------------------------- Starling forces
def starling_forces():
    W, H = 1200, 960
    o = [title(W, "STARLING FORCES IN THE CAPILLARY", "Jv = Kf [ (Pc − Pi) − σ (πc − πi) ]")]
    # capillary drawing
    y1, y2 = 170, 290
    o.append(rect(170, 140, 860, 180, fill="#fef9e7", stroke="none"))
    o.append(text(600, 310, "INTERSTITIUM   (Pi ≈ 0 mmHg,  πi ≈ 3 mmHg)", size=16, weight="700", fill="#8a6d1c", anchor="middle"))
    o.append(f'<defs><linearGradient id="cg" x1="0" x2="1"><stop offset="0" stop-color="#fca5a5"/>'
             f'<stop offset="1" stop-color="#a5b4fc"/></linearGradient></defs>')
    o.append(rect(170, 190, 860, 90, fill="url(#cg)", stroke="#111", sw=3, rx=45))
    o.append(text(200, 243, "Arteriole", size=18, anchor="start"))
    o.append(text(1000, 243, "Venule", size=18, anchor="end"))
    for x in (330, 420, 510):
        o.append(line(x, 200, x, 145, col=RED, w=3, marker="ar"))
    for x in (720, 810, 900):
        o.append(line(x, 145, x, 198, col=BLUE, w=3, marker="ar"))
    o.append(text(420, 128, "Filtration", size=18, fill=RED, anchor="middle"))
    o.append(text(810, 128, "(Reabsorption)", size=18, fill=BLUE, anchor="middle"))
    o.append(line(1030, 300, 1100, 326, col=GREEN, w=3, marker="ar"))
    o.append(text(1120, 350, "Lymph", size=18, fill=GREEN, anchor="middle"))

    g = Graph(170, 760, 860, 380, (0, 1), (0, 40))
    o.append(g.axes("Distance along capillary", "Pressure (mmHg)", yticks=[0, 10, 20, 30, 40],
                    xticks=[(0, "Arterial end"), (1, "Venous end")]))
    pc = lambda x: 35 - 20 * x
    xc = 0.5
    filt = [(0, 25)] + [(x / 100 * xc, pc(x / 100 * xc)) for x in range(101)]
    reab = [(xc, 25)] + [(xc + (1 - xc) * x / 100, pc(xc + (1 - xc) * x / 100)) for x in range(101)] + [(1, 25)]
    o.append(g.pts(filt + [(xc, 25)], "none", 0, fill="#fecaca", close=True))
    o.append(g.pts(reab, "none", 0, fill="#c7d2fe", close=True))
    o.append(g.curve(pc, 0, 1, RED))
    o.append(g.hline(25, col=BLUE, w=4, dash=None))
    o.append(g.label(0.02, 37, "Capillary hydrostatic pressure (Pc) 35 → 15", col=RED, size=18))
    o.append(g.label(0.98, 26.5, "Plasma oncotic pressure (πc) ≈ 25", col=BLUE, size=18, anchor="end"))
    o.append(g.label(0.17, 28, "Net filtration", size=17, anchor="middle", dy=2))
    o.append(g.label(0.83, 21, "Net absorption", size=17, anchor="middle", dy=2))
    o.append(note(170, 840, ["Classic model: filtration at the arterial end, reabsorption at the venous end; the excess (~2–4 L/day) returns via lymph.",
                             "Revised Starling principle: the oncotic gradient acts across the endothelial glycocalyx, so most capillaries",
                             "filter along their whole length with little venous reabsorption; lymph returns the filtrate."]))
    return W, H, "\n".join(o)


# ---------------------------------------------------- renal autoregulation
def renal_autoreg():
    W, H = 1200, 900
    g = Graph(160, 740, 820, 560, (0, 200), (0, 1800))
    o = [title(W, "RENAL AUTOREGULATION", "Renal blood flow and GFR are held constant across MAP ≈ 75–160 mmHg")]
    o.append(g.axes("Mean arterial pressure (mmHg)", "Renal blood flow (ml/min)",
                    xticks=[0, 50, 100, 150, 200], yticks=[0, 400, 800, 1200, 1600]))

    def sig(x, lo, hi, plateau):
        if x <= lo:
            return plateau * (x / lo) ** 1.3
        if x <= hi:
            return plateau * (1 + 0.04 * (x - lo) / (hi - lo))
        return plateau * 1.04 + (x - hi) * plateau / 110
    rbf = lambda x: sig(x, 75, 160, 1150)
    gfr = lambda x: sig(x, 75, 160, 125) * 1600 / 160  # scaled to right axis 0-160
    o.append(f'<rect x="{g.px(75, 0)[0]:.0f}" y="{g.y0 - g.h}" width="{g.px(160, 0)[0] - g.px(75, 0)[0]:.0f}" '
             f'height="{g.h}" fill="#eef2ff"/>')
    o.append(g.axes("", "", arrows=True))
    o.append(g.label(117.5, 1720, "Autoregulatory range", size=18, anchor="middle", col=TITLE))
    o.append(g.curve(rbf, 0, 200, RED))
    o.append(g.curve(gfr, 0, 200, BLUE, dash="12 7"))
    o.append(g.label(117.5, 1060, "RBF ≈ 1200 ml/min (~20% of CO)", col=RED, anchor="middle", size=18))
    o.append(g.label(117.5, 1340, "GFR ≈ 125 ml/min", col=BLUE, anchor="middle", size=18))
    # right axis for GFR
    xr = g.x0 + g.w + 40
    o.append(line(xr, g.y0, xr, g.y0 - g.h - 20, w=3, col=BLUE, marker="ar", cap="butt"))
    for v in (0, 40, 80, 120, 160):  # right axis: GFR = RBF axis / 10
        _, Y = g.px(0, v * 10)
        o.append(line(xr, Y, xr + 8, Y, w=2, col=BLUE))
        o.append(text(xr + 14, Y + 6, str(v), size=17, weight="600", fill=BLUE))
    o.append(f'<g transform="rotate(90 {xr + 70} {g.y0 - g.h / 2})">' + text(xr + 70, g.y0 - g.h / 2, "GFR (ml/min)", size=20,
                                                                         fill=BLUE, anchor="middle") + "</g>")
    o.append(note(160, 830, ["Mechanisms: myogenic response of the afferent arteriole + tubuloglomerular feedback (macula densa).",
                             "Below ~75 mmHg flow becomes pressure-dependent. Chronic hypertension shifts the plateau to the right."]))
    return W, H, "\n".join(o)


# ------------------------------------------- respiratory pressure–volume
def respiratory_pv():
    W, H = 1200, 940
    g = Graph(150, 760, 880, 580, (-40, 60), (0, 100))
    o = [title(W, "RELAXATION PRESSURE–VOLUME CURVES", "Lung, chest wall and total respiratory system (Rahn)")]
    o.append(g.axes("Relaxation (transmural) pressure (cmH₂O)", "Lung volume (% vital capacity)",
                    xticks=[-40, -20, 0, 20, 40, 60], yticks=[0, 20, 40, 60, 80, 100]))
    o.append(g.vline(0, 0, 100, col="#999", dash="5 5"))
    pl = lambda v: 1.5 + 9 * (v / 100) + 26 * (v / 100) ** 4
    pcw = lambda v: (v - 72) / 8 - 14 * E(-v / 9) + (18 * ((v - 72) / 28) ** 3 if v > 72 else 0)
    prs = lambda v: pl(v) + pcw(v)
    vs = [i / 2 for i in range(0, 201)]
    o.append(g.pts([(pl(v), v) for v in vs if v >= 3], BLUE))
    o.append(g.pts([(pcw(v), v) for v in vs if pcw(v) > -40 and v >= 2], GREEN))
    o.append(g.pts([(prs(v), v) for v in vs if -40 < prs(v) < 60 and v >= 2], RED))
    frc = solve(prs, 5, 90)
    vcw = solve(pcw, 30, 99)
    o.append(g.hline(frc, -40, 0, col="#111", w=2))
    o.append(g.dot(0, frc, "#111", 8))
    o.append(g.label(-39, frc + 2, "FRC (≈ 35–40% VC)", size=18))
    o.append(g.dot(0, vcw, GREEN, 7))
    o.append(g.label(0, vcw + 3, "Chest wall resting volume (~70% VC)", size=16, col=GREEN, anchor="end", dx=-10))
    o.append(g.label(pl(55) + 3, 52, "Lung", col=BLUE, size=20))
    o.append(g.label(-37, 14, "Chest wall", col=GREEN, size=20))
    o.append(g.label(prs(94) - 2, 97, "Total respiratory system", col=RED, size=20, anchor="end"))
    o.append(note(150, 850, ["At FRC the inward recoil of the lung exactly balances the outward recoil of the chest wall (total pressure = 0).",
                             "Compliances add as reciprocals: 1/C(total) = 1/C(lung) + 1/C(chest wall); each ≈ 200 ml/cmH₂O, total ≈ 100.",
                             "The total curve is steepest (most compliant) around FRC."]))
    return W, H, "\n".join(o)


# ------------------------------------------------- temperature under GA
def temp_ga():
    W, H = 1200, 900
    g = Graph(150, 720, 880, 540, (0, 5), (34.5, 37.2))
    o = [title(W, "CORE TEMPERATURE DURING GENERAL ANAESTHESIA", "Three phases of inadvertent perioperative hypothermia")]
    sp = lambda z: math.log(1 + E(z))
    T = lambda t: 36.8 - 1.1 * (1 - E(-t / 0.3)) - 0.38 * (sp((t - 1) * 3) - sp((t - 3) * 3)) / 3 * 3 / 2
    for a, b, c in ((0, 1, "#fde2e2"), (1, 3, "#fef3c7"), (3, 5, "#dcfce7")):
        x1, _ = g.px(a, 0)
        x2, _ = g.px(b, 0)
        o.append(f'<rect x="{x1:.0f}" y="{g.y0 - g.h}" width="{x2 - x1:.0f}" height="{g.h}" fill="{c}"/>')
    o.append(g.axes("Time from induction (hours)", "Core temperature (°C)", xticks=[0, 1, 2, 3, 4, 5],
                    yticks=[(35, "35"), (36, "36"), (37, "37")], origin_label=""))
    o.append(g.curve(T, 0, 5, BLUE, w=5))
    o.append(g.label(0.5, 37.08, "Phase 1", size=20, anchor="middle"))
    o.append(g.label(0.5, 36.95, ["Redistribution", "core → periphery", "(vasodilatation)", "↓ 1–1.5 °C"], size=16,
                     anchor="middle", weight="600", lh=19, dy=10))
    o.append(g.label(2, 37.08, "Phase 2", size=20, anchor="middle"))
    o.append(g.label(2, 36.95, ["Linear decline:", "heat loss > production"], size=16, anchor="middle", weight="600",
                     lh=19, dy=10))
    o.append(g.label(4, 37.08, "Phase 3", size=20, anchor="middle"))
    o.append(g.label(4, 36.95, ["Plateau: thermoregulatory", "vasoconstriction or", "heat loss = production"],
                     size=16, anchor="middle", weight="600", lh=19, dy=10))
    o.append(note(150, 800, ["Heat loss: radiation ~40%, convection ~30%, evaporation ~15–25%, conduction ~5%.",
                             "GA widens the interthreshold range (normally ~0.2 °C) to ~4 °C. Prevention: prewarming, forced-air warming,",
                             "warmed fluids. Hypothermia (< 36 °C): wound infection, bleeding, cardiac events, delayed drug clearance."]))
    return W, H, "\n".join(o)


# --------------------------------------------------------------- ECG
def ecg():
    W, H = 1400, 860
    o = [title(W, "THE NORMAL ECG COMPLEX", "Paper speed 25 mm/s · 1 small square = 0.04 s and 0.1 mV")]
    x0, y0, px_s, px_mv = 90, 520, 1400, 300     # px per second, px per mV
    t0, t1 = 0.0, 0.68
    gw, gh = (t1 - t0) * px_s, 1.7 * px_mv
    top = y0 - 1.3 * px_mv
    o.append(rect(x0, top, gw, gh, fill="#fff5f5", stroke="none", sw=0))
    k = 0
    t = 0.0
    while t <= t1 + 1e-9:
        X = x0 + t * px_s
        big = k % 5 == 0
        o.append(line(X, top, X, top + gh, col="#f3a5a5" if big else "#fbd5d5", w=2 if big else 1, cap="butt"))
        t += 0.04
        k += 1
    v, k = -0.4, 0
    while v <= 1.3 + 1e-9:
        Y = y0 - v * px_mv
        big = k % 5 == 0
        o.append(line(x0, Y, x0 + gw, Y, col="#f3a5a5" if big else "#fbd5d5", w=2 if big else 1, cap="butt"))
        v += 0.1
        k += 1

    def gauss(t, m, a, s):
        return a * E(-((t - m) / s) ** 2 / 2)

    def ecgv(t):
        return (gauss(t, 0.10, 0.15, 0.022) + gauss(t, 0.218, -0.10, 0.007) + gauss(t, 0.243, 1.15, 0.0095)
                + gauss(t, 0.268, -0.25, 0.009) + gauss(t, 0.48, 0.30, 0.040) * (1 + 0.25 * math.tanh((t - 0.48) / 0.03))
                + gauss(t, 0.64, 0.05, 0.018))
    n = 1400
    pts = [(x0 + (t0 + (t1 - t0) * i / n) * px_s, y0 - ecgv(t0 + (t1 - t0) * i / n) * px_mv) for i in range(n + 1)]
    o.append(pathd("M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in pts), "#111", 3.5))
    X = lambda t: x0 + t * px_s
    Yv = lambda v: y0 - v * px_mv
    for t, v, s in ((0.10, 0.15, "P"), (0.218, -0.12, "Q"), (0.243, 1.17, "R"), (0.268, -0.28, "S"),
                    (0.49, 0.33, "T"), (0.64, 0.07, "U")):
        o.append(text(X(t), Yv(v) + (-14 if v > 0 else 30), s, size=24, fill=TITLE, anchor="middle"))
    # intervals
    on_p, on_q, end_s, end_t = 0.045, 0.205, 0.285, 0.585
    ys = y0 + 150
    o.append(dim(X(on_p), X(on_q), ys, "PR interval 0.12–0.20 s", col=BLUE))
    o.append(dim(X(on_q), X(end_s), ys + 60, "QRS < 0.12 s", col=RED))
    o.append(dim(X(end_s), X(0.40), ys, "ST segment", col=GREEN))
    o.append(dim(X(on_q), X(end_t), ys + 120, "QT interval (QTc < 0.44 s ♂, < 0.46 s ♀)", col=PURPLE))
    for t in (on_p, on_q, end_s, end_t, 0.40):
        o.append(line(X(t), Yv(0) + 10, X(t), ys + (120 if t in (on_q, end_t) else 60 if t == end_s else 0), col="#888",
                      w=1.3, dash="4 4"))
    o.append(note(X(0.69) - 5, 210, ["P: atrial depolarisation", "QRS: ventricular depolarisation",
                                    "T: ventricular repolarisation", "U: late repolarisation", "",
                                    "Bazett: QTc = QT / √RR (s)", "Rate = 300 / large squares", "  between R waves"],
                  size=17, col="#333"))
    return W, H, "\n".join(o)


# ------------------------------------------------------ loop of Henle
def loop_of_henle():
    W, H = 1620, 1120
    o = [title(W, "LOOP OF HENLE: THE COUNTERCURRENT MULTIPLIER", "Numbers are osmolality (mOsm/kg) of tubular fluid (white) and interstitium (grey)")]
    o.append('<defs><linearGradient id="medg" x1="0" x2="0" y1="0" y2="1">'
             '<stop offset="0" stop-color="#fffaf0"/><stop offset="1" stop-color="#f6ad6b"/></linearGradient></defs>')
    XL, XR = 200, 1050                      # tissue extent
    CT, OM, IM, BOT = 150, 330, 620, 980    # cortex top, outer-medulla top, inner-medulla top, bottom
    o.append(rect(XL, CT, XR - XL, OM - CT, fill="#fffaf0", stroke="none", sw=0))
    o.append(rect(XL, OM, XR - XL, BOT - OM, fill="url(#medg)", stroke="none", sw=0))
    for y in (OM, IM):
        o.append(line(XL, y, XR, y, col="#9a6b3c", w=2, dash="10 8"))
    for y, nm in (((CT + OM) / 2, "CORTEX"), ((OM + IM) / 2, "OUTER MEDULLA"), ((IM + BOT) / 2, "INNER MEDULLA")):
        o.append(f'<g transform="rotate(-90 {XL - 22} {y})">' + text(XL - 22, y, nm, size=17, fill="#9a6b3c", anchor="middle") + "</g>")
    # osmolality scale bar
    o.append(rect(70, OM, 34, BOT - OM, fill="url(#medg)", stroke="#9a6b3c", sw=2))
    o.append(rect(70, CT, 34, OM - CT, fill="#fffaf0", stroke="#9a6b3c", sw=2))
    for y, v in zip((CT + 80, OM + 110, IM + 30, BOT - 80), (300, 600, 900, 1200)):
        o.append(line(104, y, 114, y, w=2))
        o.append(text(62, y + 6, str(v), size=16, anchor="end"))
    o.append(text(87, CT - 14, "mOsm/kg", size=15, anchor="middle"))

    levels = (CT + 80, OM + 110, IM + 30, BOT - 80)   # rows where values are shown

    def tube(d, col, w):
        return pathd(d, "#333", w + 6) + pathd(d, col, w)

    # vasa recta
    o.append(tube("M260,%d L260,%d C260,%d 330,%d 330,%d L330,%d" % (CT + 20, BOT - 60, BOT - 10, BOT - 10, BOT - 60, CT + 20), "#fca5a5", 14))
    o.append(line(260, CT + 60, 260, CT + 110, col="#b91c1c", w=3, marker="ars"))
    o.append(line(330, CT + 110, 330, CT + 60, col="#1d4ed8", w=3, marker="ars"))
    # loop: descending (x 560) and ascending (thin below IM, thick above) at x 700
    D, A, CDX = 560, 700, 960
    o.append(tube("M%d,%d L%d,%d C%d,%d %d,%d %d,%d L%d,%d" % (D, CT + 10, D, BOT - 70, D, BOT - 5, A, BOT - 5, A, BOT - 70, A, IM),
                  "#fff", 26))
    o.append(tube("M%d,%d L%d,%d" % (A, IM + 2, A, CT + 60), "#fde68a", 40))           # thick ascending limb
    o.append(tube("M%d,%d C%d,%d %d,%d %d,%d L%d,%d" % (A, CT + 62, A, CT + 20, A + 40, CT + 10, A + 90, CT + 10, CDX - 40, CT + 10),
                  "#fff", 24))                                                         # DCT
    o.append(tube("M%d,%d C%d,%d %d,%d %d,%d L%d,%d" % (CDX - 42, CT + 10, CDX - 10, CT + 10, CDX, CT + 20, CDX, CT + 50, CDX, BOT + 30),
                  "#e0f2fe", 30))                                                      # collecting duct
    # flow arrows inside tubes
    for x, y1, y2 in ((D, CT + 30, CT + 70), (A, CT + 260, CT + 220), (CDX, BOT - 40, BOT + 10)):
        o.append(line(x, y1, x, y2, col="#111", w=3, marker="ars"))

    def badge(x, y, v, grey=False):
        return rect(x - 30, y - 15, 60, 28, fill="#d4d4d8" if grey else "#fff", stroke="#111", sw=1.5, rx=6) + \
            text(x, y + 6, str(v), size=16, anchor="middle")
    for y, iv, dv, av, cv in zip(levels, (300, 600, 900, 1200), (300, 600, 900, 1200), (100, 400, 700, 1000), (300, 600, 900, 1200)):
        o.append(badge(430, y, iv, True))
        o.append(badge(D, y, dv))
        o.append(badge(A, y, av))
        o.append(badge(CDX, y, cv))
    o.append(text(430, CT - 10, "Interstitium", size=15, anchor="middle"))
    o.append(text(D, CT - 10, "from PCT", size=15, anchor="middle"))

    # movements
    for y in (levels[0] + 75, levels[1] + 75, levels[2] + 75):
        o.append(line(D - 22, y, D - 78, y, col=BLUE, w=4, marker="ars"))
        o.append(text(D - 82, y - 8, "H₂O", size=15, fill=BLUE, anchor="end"))
    for y in (levels[0] + 70, levels[1] + 70):
        o.append(line(A + 26, y, A + 96, y, col=RED, w=4, marker="ars"))
        o.append(text(A + 100, y + 6, "Na⁺ K⁺ 2Cl⁻", size=15, fill=RED))
    o.append(line(A + 18, levels[2] + 75, A + 80, levels[2] + 75, col=RED, w=3, dash="6 5", marker="ars"))
    o.append(text(A + 86, levels[2] + 81, "NaCl (passive)", size=15, fill=RED))
    for y in (levels[0] + 135, levels[1] + 135, levels[2] + 135):
        o.append(line(CDX - 20, y, CDX - 70, y, col=BLUE, w=4, marker="ars"))
        o.append(text(CDX - 74, y - 8, "H₂O (ADH)", size=15, fill=BLUE, anchor="end"))
    o.append(line(CDX - 20, levels[3] + 36, CDX - 70, levels[3] + 36, col=PURPLE, w=4, marker="ars"))
    o.append(text(CDX - 74, levels[3] + 42, "Urea", size=15, fill=PURPLE, anchor="end"))
    o.append(text(CDX, BOT + 60, "Urine: up to 1200 (ADH) or ≈ 50 (no ADH)", size=16, anchor="middle"))

    # numbered markers
    marks = ((1, D - 50, IM + 160), (2, A + 50, BOT - 120), (3, A - 52, OM + 30), (4, CDX + 48, IM + 160), (5, 295, IM + 200))
    for nmb, x, y in marks:
        o.append(circle(x, y, 17, fill="#111", stroke="#111", sw=1))
        o.append(text(x, y + 7, str(nmb), size=19, fill="#fff", anchor="middle"))

    # key
    key = ((1, "Thin descending limb", ["Permeable to water, not solute", "Fluid concentrates as water", "leaves into the hypertonic medulla"]),
           (2, "Thin ascending limb", ["Impermeable to water", "NaCl leaves passively"]),
           (3, "Thick ascending limb", ["NKCC2 pumps Na⁺ K⁺ 2Cl⁻ out (active)", "Impermeable to water: 'diluting segment'",
                                        "≈ 200 mOsm/kg gradient at each level", "Loop diuretics block NKCC2"]),
           (4, "Collecting duct", ["ADH inserts aquaporin-2: water leaves", "Inner medulla: urea leaves (UT-A),",
                                   "adding to the gradient (urea recycling)"]),
           (5, "Vasa recta", ["Countercurrent exchanger: slow flow", "removes water and solute without", "washing out the gradient"]))
    ky = 180
    for nmb, nm, lines in key:
        o.append(circle(1110, ky - 7, 15, fill="#111", stroke="#111", sw=1))
        o.append(text(1110, ky - 1, str(nmb), size=17, fill="#fff", anchor="middle"))
        o.append(text(1136, ky, nm, size=20))
        o.append(text(1136, ky + 24, lines, size=16, weight="600", fill="#444", lh=20))
        ky += 50 + 20 * len(lines) + 14
    o.append(note(1100, ky + 10, ["Longer loops (desert mammals) build", "steeper gradients and more concentrated urine."], size=15))
    return W, H, "\n".join(o)


# ------------------------------------------------------ nephron
def nephron():
    W, H = 1640, 1100
    o = [title(W, "THE NEPHRON", "Segment functions, share of filtered Na⁺ reabsorbed, and where diuretics act")]
    XL, XR, CT, CM, BOT = 140, 1080, 130, 500, 990
    o.append(rect(XL, CT, XR - XL, CM - CT, fill="#fffaf0", stroke="none", sw=0))
    o.append(rect(XL, CM, XR - XL, BOT - CM, fill="#fde7cf", stroke="none", sw=0))
    o.append(line(XL, CM, XR, CM, col="#9a6b3c", w=2, dash="10 8"))
    o.append(text(430, CM - 14, "CORTEX", size=17, fill="#9a6b3c"))
    o.append(text(430, CM + 28, "MEDULLA", size=17, fill="#9a6b3c"))

    def tube(d, col, w=24):
        return pathd(d, "#333", w + 6) + pathd(d, col, w)
    PCT, THIN, TAL, DCT, CD = "#bbf7d0", "#ffffff", "#fde68a", "#fbcfe8", "#bae6fd"
    # arterioles (drawn first, glomerulus on top)
    o.append(tube("M840,170 C760,190 700,220 640,248", "#f87171", 18))
    o.append(tube("M640,292 C700,310 760,330 860,330 L920,330", "#b91c1c", 14))
    o.append(text(712, 160, "Afferent arteriole", size=16, fill="#b91c1c", anchor="middle"))
    o.append(text(780, 302, "Efferent arteriole", size=16, fill="#7f1d1d", anchor="middle"))
    # loop and PCT
    pct = ("M492,275 C440,240 420,320 380,290 S320,230 300,290 S240,340 260,270 S200,240 210,320 L210,%d" % 560)
    o.append(tube(pct, PCT, 26))
    o.append(tube("M210,558 L210,880 C210,950 330,950 330,880 L330,740", THIN, 20))
    o.append(tube("M330,742 L330,420 C330,380 360,370 420,372 L560,372 C610,372 630,350 640,318", TAL, 30))
    # macula densa
    for k in range(6):
        o.append(circle(600 + k * 7, 366 - k * 7, 4, fill="#7c2d12", stroke="none", sw=0))
    # DCT to collecting duct
    o.append(tube("M640,318 C700,380 720,430 760,410 S820,360 840,420 S900,470 920,410 S980,360 1000,300", DCT, 24))
    o.append(tube("M1000,140 L1000,1040", CD, 34))
    o.append(line(1000, 950, 1000, 1010, col="#111", w=3, marker="ars"))
    o.append(text(1000, 1088, "to renal pelvis", size=15, anchor="middle"))
    # glomerulus: Bowman's capsule + capillary tuft
    o.append(circle(565, 270, 78, fill="#e5e7eb", stroke="#333", sw=4))
    o.append(circle(575, 270, 58, fill="#fff", stroke="#9ca3af", sw=1.5))
    for dx, dy in ((-20, -22), (8, -30), (32, -10), (26, 18), (-2, 30), (-30, 10), (2, 0), (-12, -4), (18, 4)):
        o.append(circle(580 + dx, 270 + dy, 15, fill="#fca5a5", stroke="#b91c1c", sw=2))
    # flow arrows
    o.append(line(210, 600, 210, 660, col="#111", w=3, marker="ars"))
    o.append(line(330, 660, 330, 600, col="#111", w=3, marker="ars"))

    # numbered markers
    marks = ((1, 565, 182), (2, 160, 300), (3, 170, 760), (4, 375, 560), (5, 572, 410), (6, 700, 455), (7, 1050, 700))
    for nmb, x, y in marks:
        o.append(circle(x, y, 17, fill="#111", stroke="#111", sw=1))
        o.append(text(x, y + 7, str(nmb), size=19, fill="#fff", anchor="middle"))

    # diuretic tags
    def tag(x, y, s, col):
        w = 11 * len(s) + 24
        return rect(x - w / 2, y - 17, w, 32, fill=col, stroke="#111", sw=2, rx=16) + text(x, y + 6, s, size=16, anchor="middle")
    o.append(tag(330, 170, "Acetazolamide · mannitol", "#dcfce7"))
    o.append(tag(500, 640, "Loop diuretics", "#fef3c7"))
    o.append(tag(790, 520, "Thiazides", "#fce7f3"))
    o.append(tag(830, 820, "Amiloride · spironolactone", "#e0f2fe"))

    # key
    key = ((1, "Glomerulus", "#e5e7eb", ["GFR ≈ 125 ml/min (180 L/day)", "Filtrate = plasma minus protein",
                                         "Afferent dilation / efferent", "constriction ↑ GFR"]),
           (2, "Proximal tubule", PCT, ["≈ 65% of Na⁺ and water (iso-osmotic)", "All glucose and amino acids",
                                         "≈ 80–90% of HCO₃⁻; secretes drugs"]),
           (3, "Thin descending limb", THIN, ["Water out; impermeable to solute"]),
           (4, "Thick ascending limb", TAL, ["≈ 25% of Na⁺ via NKCC2", "Ca²⁺ and Mg²⁺ paracellular",
                                              "Impermeable to water"]),
           (5, "Macula densa (JGA)", "#fed7aa", ["Senses NaCl: tubuloglomerular", "feedback; renin from granular cells"]),
           (6, "Distal convoluted tubule", DCT, ["≈ 5–8% of Na⁺ via NCC", "Ca²⁺ reabsorption (PTH)"]),
           (7, "Collecting duct", CD, ["≈ 2–5% of Na⁺ via ENaC (aldosterone)", "K⁺ and H⁺ secretion",
                                         "Water via aquaporin-2 (ADH)"]))
    ky = 140
    for nmb, nm, col, lines in key:
        o.append(rect(1112, ky - 26, 500, 30 + 20 * len(lines) + 12, fill=col, stroke="#999", sw=1.5, rx=10))
        o.append(circle(1136, ky - 8, 14, fill="#111", stroke="#111", sw=1))
        o.append(text(1136, ky - 2, str(nmb), size=16, fill="#fff", anchor="middle"))
        o.append(text(1160, ky, nm, size=19))
        o.append(text(1160, ky + 23, lines, size=15, weight="600", fill="#333", lh=20))
        ky += 30 + 20 * len(lines) + 26
    return W, H, "\n".join(o)


# ------------------------------------------------------ glomerulus
def glomerulus():
    import math
    W, H = 1720, 1120
    o = [title(W, "THE GLOMERULUS AND FILTRATION BARRIER", "Renal corpuscle, the three-layer barrier and the Starling forces that drive filtration")]

    def tube(d, col, w):
        return pathd(d, "#333", w + 6) + pathd(d, col, w)
    cx, cy, R = 470, 600, 235
    # PCT leaving the urinary pole
    a = math.radians(50)
    ux, uy = cx + R * math.cos(a), cy + R * math.sin(a)
    o.append(tube("M%.0f,%.0f C%.0f,%.0f %.0f,%.0f %.0f,%.0f" % (ux - 10, uy - 10, ux + 60, uy + 50, ux + 40, uy + 140, ux + 120, uy + 190),
                  "#bbf7d0", 46))
    # Bowman's capsule: parietal layer with gaps at the poles
    o.append(circle(cx, cy, R, fill="#fef9c3", stroke="#333", sw=10))
    o.append(rect(cx - 70, cy - R - 12, 140, 30, fill="#fef9c3", stroke="none", sw=0))
    o.append(circle(ux - 6, uy - 6, 26, fill="#fef9c3", stroke="none", sw=0))
    # arterioles
    o.append(tube("M250,170 C320,230 380,300 432,%d" % (cy - R + 40), "#f87171", 40))
    o.append(tube("M508,%d C560,300 610,230 670,150" % (cy - R + 40), "#b91c1c", 26))
    # granular (JG) cells on afferent wall
    for t in range(5):
        o.append(circle(318 + t * 22, 225 + t * 22, 7, fill="#7c2d12", stroke="none", sw=0))
    # macula densa (DCT in cross-section between the arterioles)
    o.append(ellipse(470, 205, 62, 34, fill="#fbcfe8", stroke="#333", sw=3))
    for k in range(7):
        o.append(circle(424 + k * 15, 230, 5, fill="#7c2d12", stroke="none", sw=0))
    # capillary tuft
    loops = ((-90, -90), (0, -120), (90, -85), (-120, 10), (-40, -10), (50, -20), (120, 30), (-90, 100), (0, 90), (90, 110))
    for dx, dy in loops:
        o.append(f'<circle cx="{cx + dx}" cy="{cy + dy}" r="57" fill="none" stroke="#7c3aed" stroke-width="7" stroke-dasharray="5 4"/>')
    for dx, dy in loops:
        o.append(circle(cx + dx, cy + dy, 52, fill="#fecaca", stroke="#b91c1c", sw=3))
    for dx, dy in loops:
        o.append(circle(cx + dx, cy + dy, 30, fill="#fca5a5", stroke="none", sw=0))
    # mesangial cells (between loops)
    for dx, dy in ((-45, -60), (45, -55), (-80, 50), (40, 45), (0, 30)):
        o.append(ellipse(cx + dx, cy + dy, 20, 12, fill="#86efac", stroke="#166534", sw=2))
    # podocytes on the outside of loops
    for dx, dy in ((-150, -120), (40, -185), (175, -80), (-185, 40), (180, 90), (-110, 175), (60, 180)):
        x, y = cx + dx, cy + dy
        o.append(ellipse(x, y, 24, 15, fill="#c4b5fd", stroke="#4c1d95", sw=2.5))
        o.append(circle(x, y, 6, fill="#4c1d95", stroke="none", sw=0))

    def lab(x, y, name, contents, target, colour, anchor="start"):
        lines = [name] + [(c, {"size": 16, "weight": "600", "fill": colour}) for c in contents]
        t = text(x, y, lines, size=19, lh=20, anchor=anchor)
        wdt = 10.6 * len(name)
        ax = x + wdt + 8 if anchor == "start" else x - wdt - 8
        return t + "\n" + arrow(ax, y - 6, target[0], target[1])
    o.append(lab(30, 300, "Afferent arteriole", ["Wider; JG (granular) cells", "secrete renin"], (352, 262), "#b91c1c"))
    o.append(lab(930, 160, "Efferent arteriole", ["Narrower: keeps P(GC) high"], (628, 205), "#7f1d1d", anchor="end"))
    o.append(lab(930, 300, "Macula densa", ["Senses distal NaCl:", "tubuloglomerular feedback"], (530, 225), "#9d174d", anchor="end"))
    o.append(lab(30, 420, "Bowman's capsule", ["Parietal epithelium"], (cx - R + 8, cy - 140), "#333"))
    o.append(lab(30, 560, "Bowman's space", ["Receives filtrate"], (cx - R + 28, cy - 40), "#a16207"))
    o.append(lab(30, 700, "Podocytes", ["Visceral epithelium; foot", "processes (dashed) wrap loops"], (cx - 207, cy + 38), PURPLE))
    o.append(lab(30, 860, "Mesangial cells", ["Support, phagocytosis,", "contract to alter surface area"], (cx - 80, cy + 50), GREEN))
    o.append(lab(930, 470, "Glomerular capillaries", ["≈ 50 parallel loops between", "two arterioles"], (cx + 140, cy + 30), "#b91c1c", anchor="end"))
    o.append(lab(930, 960, "Proximal tubule", ["Urinary pole"], (ux + 70, uy + 150), "#166534", anchor="end"))

    # ---- filtration barrier (top right)
    X0, X1 = 1020, 1680
    o.append(text((X0 + X1) / 2, 140, "THE FILTRATION BARRIER", size=21, fill=TITLE, anchor="middle"))
    o.append(rect(X0, 160, X1 - X0, 80, fill="#fecaca", stroke="none", sw=0))
    o.append(text(X0 + 14, 190, "Capillary lumen", size=17, fill="#7f1d1d"))
    for x in (1280, 1400, 1520):
        o.append(ellipse(x, 205, 22, 11, fill="#dc2626", stroke="#7f1d1d", sw=1))
    # endothelium with fenestrae
    for k in range(8):
        x = X0 + k * 82
        o.append(rect(x + 4, 240, 64, 22, fill="#fda4af", stroke="#9f1239", sw=2, rx=6))
    o.append(rect(X0, 262, X1 - X0, 36, fill="#9ca3af", stroke="#4b5563", sw=2))
    for k in range(10):
        o.append(text(X0 + 30 + k * 66, 286, "−", size=22, fill="#111", anchor="middle"))
    # podocyte foot processes with slit diaphragms
    for k in range(15):
        x = X0 + 14 + k * 44
        o.append(pathd("M%d,298 C%d,330 %d,330 %d,298 Z" % (x, x, x + 34, x + 34), "#4c1d95", 2, fill="#c4b5fd"))
        if k < 14:
            o.append(line(x + 36, 300, x + 42, 300, col="#111", w=2))
    o.append(rect(X0, 334, X1 - X0, 60, fill="#fef9c3", stroke="none", sw=0))
    o.append(text(X0 + 14, 372, "Bowman's space", size=17, fill="#a16207"))
    o.append(line(1600, 210, 1600, 380, col=BLUE, w=4, marker="ars"))
    o.append(text(1592, 200, "Filtrate", size=16, fill=BLUE, anchor="end"))
    bar = (("Fenestrated endothelium", "70–100 nm pores: stops cells", 251),
           ("Basement membrane", "Negatively charged (heparan sulfate): repels albumin", 280),
           ("Podocyte slit diaphragms", "Nephrin: final size barrier", 316))
    yy = 432
    for nm, d, ty in bar:
        o.append(text(X0, yy, nm, size=18))
        o.append(text(X0, yy + 20, d, size=15, weight="600", fill="#444"))
        yy += 52
    o.append(note(X0, yy + 2, ["Freely filtered < 7 kDa; albumin (69 kDa, anionic) barely filtered.",
                               "Cations pass more easily than anions of the same size."], size=15))

    # ---- Starling forces (bottom right)
    g = Graph(1100, 980, 420, 260, (0, 1), (0, 60))
    o.append(text((X0 + X1) / 2, 668, "PRESSURES ALONG THE GLOMERULAR CAPILLARY", size=19, fill=TITLE, anchor="middle"))
    o.append(g.axes("Afferent  →  efferent end", "mmHg", yticks=[0, 15, 30, 45, 60]))
    o.append(g.curve(lambda t: 55 - 2 * t, 0, 1, RED, w=4))
    o.append(g.curve(lambda t: 15, 0, 1, GREEN, w=4))
    o.append(g.curve(lambda t: 25 + 10 * t, 0, 1, BLUE, w=4))
    o.append(g.curve(lambda t: 15 - 12 * t, 0, 1, "#111", w=3, dash="9 6"))
    o.append(g.label(1, 53, "P(GC) ≈ 55", col=RED, size=16, dx=8, dy=6))
    o.append(g.label(1, 35, "π(GC) 25 → 35", col=BLUE, size=16, dx=8, dy=6))
    o.append(g.label(1, 15, "P(BS) ≈ 15", col=GREEN, size=16, dx=8, dy=6))
    o.append(g.label(1, 3, "Net ≈ 15 → 3", col="#111", size=16, dx=8, dy=6))
    o.append(note(1020, 1068, ["Net filtration = P(GC) − P(BS) − π(GC); oncotic pressure rises as",
                               "protein-free fluid is filtered. GFR ≈ 125 ml/min; FF ≈ 0.2."], size=15))
    return W, H, "\n".join(o)


DIAGRAMS = {
    "frank_starling": frank_starling,
    "guyton_curves": guyton,
    "flow_volume_loops": flow_volume,
    "co2_response": co2_response,
    "hypoxic_response": hypoxic_response,
    "west_zones": west_zones,
    "closing_capacity": closing_capacity,
    "starling_forces": starling_forces,
    "renal_autoregulation": renal_autoreg,
    "respiratory_pv_curves": respiratory_pv,
    "temperature_under_ga": temp_ga,
    "ecg_complex": ecg,
    "loop_of_henle": loop_of_henle,
    "nephron": nephron,
    "glomerulus": glomerulus,
}
