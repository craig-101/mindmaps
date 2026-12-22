"""Physics and equipment diagrams, set 3: paramagnetic analyser, Bourdon gauge, thermocouple, NIBP, electrical safety."""
import math
from common import *


def flow(pts, col="#111", w=4, dash=None, head=True):
    d = "M" + " L".join("%.0f,%.0f" % p for p in pts)
    return pathd(d, col, w, dash=dash, marker="ars" if head else None)


def box(cx, cy, w, h, lines, fill="#fff", size=18, col="#111", stroke="#111"):
    return boxlabel(cx, cy, w, h, lines, fill=fill, stroke=stroke, size=size, col=col)


def sm(s, fill="#444"):
    return (s, {"size": 14, "weight": "600", "fill": fill})


def panel(x, y, w, h, head, lines, size=15, lh=22):
    return (rect(x, y, w, h, fill="#f8fafc", stroke="#94a3b8", sw=2, rx=12) +
            text(x + 20, y + 34, head, size=19, fill=TITLE) +
            text(x + 20, y + 64, lines, size=size, weight="600", fill="#333", lh=lh))


def lab(x, y, s, tx, ty, anchor="start", sub=None, size=16):
    r = text(x, y, s, size=size, anchor=anchor)
    if sub:
        subs = sub if isinstance(sub, list) else [sub]
        r += text(x, y + 18, subs, size=13, weight="600", fill="#555", anchor=anchor, lh=16)
    ax = x - 6 if anchor == "start" else x + 6
    return r + line(ax, y - 6, tx, ty, col="#111", w=1.8)


# ------------------------------------------------------------------ paramagnetic analyser
def paramagnetic_analyser():
    W, H = 1600, 1030
    o = [title(W, "PARAMAGNETIC OXYGEN ANALYSER",
               "O₂ is attracted into a magnetic field (unpaired outer electrons); most other gases are weakly repelled")]
    for x0, nm in ((40, "DUMB-BELL (NULL-DEFLECTION) TYPE"), (820, "DIFFERENTIAL PRESSURE TYPE")):
        o.append(rect(x0, 120, 740, 600, fill="#f8fafc", stroke="#94a3b8", sw=2, rx=14))
        o.append(text(x0 + 370, 156, nm, size=20, fill=TITLE, anchor="middle"))

    # ---- dumb-bell type
    cx, cy = 400, 420
    o.append(rect(200, 220, 400, 400, fill="#fff", stroke="#111", sw=3, rx=16))   # sample chamber
    o.append(text(214, 244, "Sample chamber", size=14, weight="600", fill="#555"))
    # wedge pole pieces above and below each sphere (non-uniform field)
    for sx in (cx - 110, cx + 110):
        o.append(poly([(sx - 50, 270), (sx + 50, 270), (sx + 12, 368), (sx - 12, 368)], fill="#fca5a5", stroke="#111", sw=2.5))
        o.append(poly([(sx - 50, 570), (sx + 50, 570), (sx + 12, 472), (sx - 12, 472)], fill="#93c5fd", stroke="#111", sw=2.5))
        o.append(text(sx, 300, "N", size=20, anchor="middle"))
        o.append(text(sx, 556, "S", size=20, anchor="middle"))
    # quartz suspension
    o.append(line(cx, 222, cx, 618, col="#64748b", w=2))
    # dumb-bell (spheres sit just off the strongest field)
    o.append(line(cx - 130, cy + 8, cx + 130, cy - 8, col="#111", w=4))
    o.append(circle(cx - 135, cy + 8, 26, fill="#e0f2fe", stroke="#111", sw=2.5))
    o.append(circle(cx + 135, cy - 8, 26, fill="#e0f2fe", stroke="#111", sw=2.5))
    o.append(text(cx - 135, cy + 14, "N₂", size=14, anchor="middle"))
    o.append(text(cx + 135, cy - 2, "N₂", size=14, anchor="middle"))
    # feedback coil (wire loop round the dumb-bell)
    o.append(ellipse(cx, cy, 175, 46, fill="none", stroke="#ea580c", sw=2.5, extra='stroke-dasharray="7 5"'))
    # mirror
    o.append(rect(cx - 14, cy - 5, 28, 10, fill="#cbd5e1", stroke="#111", sw=2))
    # light source, beam, photocell
    o.append(circle(300, 680, 20, fill="#fde68a", stroke="#111", sw=2.5))
    o.append(text(272, 686, "Light source", size=14, anchor="end"))
    o.append(line(308, 662, cx - 4, cy + 6, col="#ca8a04", w=2.5, dash="8 5"))
    o.append(line(cx + 4, cy + 6, 492, 662, col="#ca8a04", w=2.5, dash="8 5"))
    o.append(rect(478, 664, 50, 30, fill="#1e293b", stroke="#111", sw=2, rx=4))
    o.append(text(540, 686, "Photocell", size=14))
    # feedback loop: photocell -> amplifier -> coil, with meter
    o.append(box(690, 270, 130, 56, ["Amplifier"], fill="#fef3c7", size=16))
    o.append(flow([(503, 694), (503, 706), (693, 706), (693, 300)], "#ea580c", 3))
    o.append(flow([(625, 270), (560, 270), (560, 390)], "#ea580c", 3))
    o.append(circle(690, 470, 36, fill="#fff", stroke="#111", sw=2.5))
    o.append(line(690, 478, 712, 452, col="#dc2626", w=2.5))
    o.append(text(690, 500, "% O₂", size=11, anchor="middle"))
    o.append(text(690, 214, "Restoring current", size=14, fill="#ea580c", anchor="middle"))
    o.append(text(690, 231, "proportional to PO₂", size=14, fill="#ea580c", anchor="middle"))
    # gas in/out
    o.append(flow([(130, 380), (198, 380)], GREEN, 4))
    o.append(text(60, 372, "Sample in", size=15, fill=GREEN))
    o.append(flow([(198, 590), (130, 590)], GREEN, 4))
    o.append(text(60, 574, "Sample out", size=15, fill=GREEN))
    # labels
    o.append(text(cx, 200, "Quartz suspension (torsion thread)", size=14, anchor="middle"))
    o.append(text(120, 470, ["Glass spheres", "filled with N₂"], size=14, anchor="middle", lh=17))
    o.append(line(175, 470, 238, 434, col="#111", w=1.5))
    o.append(text(cx + 10, cy + 70, "Mirror", size=14, anchor="start"))
    o.append(line(cx + 8, cy + 56, cx + 4, cy + 8, col="#111", w=1.5))
    o.append(text(120, 290, "Feedback coil", size=14, fill="#ea580c", anchor="middle"))
    o.append(line(150, 298, 232, 404, col="#ea580c", w=1.5))

    # ---- differential pressure type
    X = 820
    o.append(flow([(X + 40, 300), (X + 230, 300)], GREEN, 5, head=False))
    o.append(flow([(X + 40, 540), (X + 230, 540)], BLUE, 5, head=False))
    o.append(text(X + 40, 288, "Sample gas", size=16, fill=GREEN))
    o.append(text(X + 40, 568, "Reference gas (air)", size=16, fill=BLUE))
    # transducer between lines
    o.append(line(X + 160, 300, X + 160, 380, col="#111", w=2.5))
    o.append(line(X + 160, 460, X + 160, 540, col="#111", w=2.5))
    o.append(box(X + 160, 420, 170, 80, ["Differential", "pressure", "transducer"], fill="#fef3c7", size=15))
    o.append(flow([(X + 230, 300), (X + 380, 300), (X + 450, 400)], GREEN, 5))
    o.append(flow([(X + 230, 540), (X + 380, 540), (X + 450, 440)], BLUE, 5))
    # electromagnet with gap where the gases meet
    o.append(rect(X + 445, 250, 90, 120, fill="#fca5a5", stroke="#111", sw=2.5, rx=6))
    o.append(rect(X + 445, 470, 90, 120, fill="#93c5fd", stroke="#111", sw=2.5, rx=6))
    for k in range(5):
        o.append(line(X + 440, 270 + k * 18, X + 540, 278 + k * 18, col="#b45309", w=2))
        o.append(line(X + 440, 490 + k * 18, X + 540, 498 + k * 18, col="#b45309", w=2))
    o.append(rect(X + 445, 380, 90, 80, fill="#ecfdf5", stroke="#111", sw=2, rx=4))
    o.append(text(X + 490, 425, "gap", size=14, anchor="middle"))
    o.append(flow([(X + 535, 420), (X + 640, 420)], "#111", 5))
    o.append(text(X + 650, 414, "Mixed", size=15))
    o.append(text(X + 650, 432, "gas out", size=15))
    o.append(text(X + 490, 230, "Electromagnet", size=16, anchor="middle"))
    o.append(text(X + 490, 616, "switched rapidly on and off", size=14, weight="600", fill="#555", anchor="middle"))
    o.append(text(X + 370, 660, ["When the field is on, O₂ is drawn into the gap: back-pressure rises in",
                                 "each line in proportion to its O₂ content. The transducer sees an",
                                 "alternating pressure difference proportional to (sample PO₂ − reference PO₂)."],
                  size=14, weight="600", fill="#333", anchor="middle", lh=18))

    o.append(panel(40, 740, 1520, 270, "Key points", [
        "Dumb-bell: O₂ in the sample is drawn into the strongest part of the non-uniform field and pushes the N₂-filled spheres out,",
        "so the dumb-bell tends to rotate. A photocell senses the reflected light beam and drives a current through the feedback coil",
        "that holds the dumb-bell in the null position: the current needed is proportional to the O₂ partial pressure.",
        "Differential pressure type: no moving parts in the gas path; responds within milliseconds, fast enough for breath-by-breath",
        "(inspired and end-tidal) O₂ measurement in modern multigas monitors.",
        "Measures partial pressure, displayed as %: water vapour must be removed (water trap) or it dilutes and contaminates the sample.",
        "Accurate and stable; calibrated with room air (21%) and 100% O₂. Compare: fuel cell and Clark electrode are slower."],
        size=15, lh=29))
    return W, H, "\n".join(o)


# ------------------------------------------------------------------ Bourdon gauge
def bourdon_gauge():
    W, H = 1500, 1060
    o = [title(W, "THE BOURDON PRESSURE GAUGE", "An aneroid gauge: a coiled, flattened tube straightens as the pressure inside it rises")]
    cx, cy, R = 480, 500, 300
    o.append(circle(cx, cy, R + 18, fill="#e2e8f0", stroke="#111", sw=4))
    o.append(circle(cx, cy, R, fill="#fff", stroke="#111", sw=2.5))
    # scale 0..250 bar from 135 deg to 405 deg (SVG angles, clockwise)
    a0, a1, vmax = 135, 405, 250
    for v in range(0, 251, 10):
        a = math.radians(a0 + (a1 - a0) * v / vmax)
        r1 = R - (34 if v % 50 == 0 else 20)
        o.append(line(cx + r1 * math.cos(a), cy + r1 * math.sin(a), cx + (R - 6) * math.cos(a), cy + (R - 6) * math.sin(a),
                      w=3 if v % 50 == 0 else 1.5))
        if v % 50 == 0:
            o.append(text(cx + (R - 62) * math.cos(a), cy + (R - 62) * math.sin(a) + 7, str(v), size=20, anchor="middle"))
    o.append(text(cx - 70, cy + 105, "bar (gauge)", size=17, anchor="middle"))
    # Bourdon tube: fixed end at 100 deg, sweeping clockwise to free end at 400 deg
    r = 170
    pts = [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in range(100, 401, 3)]
    d = "M" + " L".join("%.1f,%.1f" % p for p in pts)
    o.append(pathd(d, "#111", 20))
    o.append(pathd(d, "#fde68a", 14))
    fx, fy = pts[-1]
    o.append(circle(fx, fy, 12, fill="#92400e", stroke="#111", sw=2))   # sealed free end
    sx, sy = pts[0]
    # socket and inlet
    o.append(rect(sx - 30, sy - 6, 60, 170, fill="#94a3b8", stroke="#111", sw=3, rx=4))
    o.append(rect(sx - 18, sy + 164, 36, 110, fill="#cbd5e1", stroke="#111", sw=3))
    o.append(flow([(sx, sy + 340), (sx, sy + 290)], RED, 5))
    o.append(text(sx + 24, sy + 318, "High-pressure gas in", size=17, fill=RED))
    o.append(text(sx + 24, sy + 338, "(cylinder or pipeline)", size=14, weight="600", fill="#555"))
    # linkage, quadrant gear and pinion
    gx, gy = cx + 40, cy + 60

    def pg(a, rr):
        return gx + rr * math.cos(math.radians(a)), gy + rr * math.sin(math.radians(a))
    tail = pg(31, 58)
    o.append(line(fx, fy, *tail, col="#334155", w=5))
    o.append(circle(fx, fy, 5, fill="#111", stroke="#111", sw=1))
    o.append(line(gx, gy, *tail, col="#334155", w=7))
    p1, p2 = pg(200, 58), pg(268, 58)
    o.append(pathd(f"M{gx},{gy} L{p1[0]:.1f},{p1[1]:.1f} A58,58 0 0,1 {p2[0]:.1f},{p2[1]:.1f} Z", "#111", 2.5, fill="#cbd5e1"))
    for k in range(11):
        a = 204 + k * 6
        o.append(line(*pg(a, 56), *pg(a, 64), w=2.5))
    o.append(circle(gx, gy, 6, fill="#111", stroke="#111", sw=1))
    o.append(circle(cx, cy, 16, fill="#e2e8f0", stroke="#111", sw=2.5))
    # pointer at 137 bar (full O2 cylinder)
    pa = math.radians(a0 + (a1 - a0) * 137 / vmax)
    o.append(line(cx - 40 * math.cos(pa), cy - 40 * math.sin(pa), cx + (R - 40) * math.cos(pa), cy + (R - 40) * math.sin(pa),
                  col=RED, w=6))
    o.append(circle(cx, cy, 9, fill="#111", stroke="#111", sw=1))
    # labels (right)
    L = 860
    o.append(lab(L, 175, "Pointer", cx + 230 * math.cos(pa), cy + 230 * math.sin(pa),
                 sub="here 137 bar = 13 700 kPa (full O₂ cylinder)"))
    o.append(lab(L, 265, "Dial", cx + R * math.cos(math.radians(318)), cy + R * math.sin(math.radians(318)), sub="calibrated in kPa or bar above atmospheric"))
    o.append(lab(L, 355, "Bourdon tube", cx + r * math.cos(math.radians(330)) + 8, cy + r * math.sin(math.radians(330)),
                 sub="coiled, flattened (oval) metal tube"))
    o.append(lab(L, 482, "Pinion on pointer spindle", cx + 14, cy + 6))
    o.append(lab(L, 545, "Quadrant gear", *pg(240, 40), sub="magnifies the small movement"))
    o.append(lab(L, 610, "Link from sealed free end", (fx + tail[0]) / 2, (fy + tail[1]) / 2 + 2))
    o.append(lab(L, 670, "Fixed end, open to the gas", sx + 30, sy + 40))
    # inset: cross-section
    ix, iy = 1110, 770
    o.append(text(ix, iy - 50, "Tube cross-section", size=16, anchor="middle"))
    o.append(ellipse(ix - 110, iy, 46, 16, fill="#fde68a", stroke="#111", sw=3))
    o.append(ellipse(ix + 110, iy, 38, 26, fill="#fde68a", stroke="#111", sw=3))
    o.append(line(ix - 50, iy, ix + 60, iy, w=3, marker="ars"))
    o.append(text(ix - 110, iy + 44, "low pressure", size=14, weight="600", fill="#555", anchor="middle"))
    o.append(text(ix + 110, iy + 50, "high pressure: rounder,", size=14, weight="600", fill="#555", anchor="middle"))
    o.append(text(ix + 110, iy + 67, "so the coil uncurls", size=14, weight="600", fill="#555", anchor="middle"))
    o.append(panel(860, 880, 600, 150, "Points", [
        "Measures gauge pressure (absolute − atmospheric):",
        "reads zero when open to air. Aneroid: no liquid. Robust;",
        "used on cylinders, pipelines and regulators. Must be",
        "oil- and grease-free in O₂ service (fire risk)."], size=15, lh=22))
    return W, H, "\n".join(o)


# ------------------------------------------------------------------ thermocouple
def thermocouple():
    W, H = 1500, 1060
    o = [title(W, "THE THERMOCOUPLE (SEEBECK EFFECT)",
               "Two junctions of dissimilar metals at different temperatures generate a small voltage")]
    CU, CN = "#c2410c", "#64748b"
    # measuring junction (left), reference junction (right), voltmeter (top)
    j1, j2 = (170, 520), (640, 520)
    vm = (405, 250)
    # probe region and reference bath
    o.append(rect(90, 440, 160, 220, fill="#fee2e2", stroke="#b91c1c", sw=2, rx=14, extra='stroke-dasharray="7 5"'))
    o.append(text(170, 690, "Measuring junction", size=16, anchor="middle"))
    o.append(text(170, 710, "(in the probe) at T₁", size=14, weight="600", fill="#555", anchor="middle"))
    o.append(rect(560, 440, 160, 220, fill="#dbeafe", stroke="#1d4ed8", sw=2, rx=14))
    o.append(text(640, 690, "Reference junction", size=16, anchor="middle"))
    o.append(text(640, 710, "held at constant T₂", size=14, weight="600", fill="#555", anchor="middle"))
    o.append(text(640, 728, "(ice or electronic", size=14, weight="600", fill="#555", anchor="middle"))
    o.append(text(640, 746, "compensation)", size=14, weight="600", fill="#555", anchor="middle"))
    o.append(flow([j1, (j1[0], 330), (vm[0] - 80, 330), (vm[0] - 80, vm[1] + 20), (vm[0] - 62, vm[1] + 20)], CU, 6, head=False))
    o.append(flow([j2, (j2[0], 330), (vm[0] + 80, 330), (vm[0] + 80, vm[1] + 20), (vm[0] + 62, vm[1] + 20)], CU, 6, head=False))
    o.append(flow([j1, (j1[0], 600), (j2[0], 600), j2], CN, 6, head=False))
    o.append(circle(vm[0], vm[1], 62, fill="#fff", stroke="#111", sw=3))
    o.append(text(vm[0], vm[1] + 12, "V", size=34, anchor="middle"))
    o.append(text(vm[0], vm[1] - 80, "Voltmeter / amplifier (µV)", size=17, anchor="middle"))
    for j in (j1, j2):
        o.append(circle(*j, 11, fill="#111", stroke="#111", sw=1))
    # wire labels
    o.append(text(245, 318, "Copper", size=17, fill=CU, anchor="middle"))
    o.append(text(565, 318, "Copper", size=17, fill=CU, anchor="middle"))
    o.append(text(405, 630, "Constantan (Cu–Ni alloy)", size=17, fill=CN, anchor="middle"))
    o.append(text(405, 790, "V ≈ k (T₁ − T₂)", size=24, anchor="middle"))
    o.append(text(405, 818, "k ≈ 40 µV per °C for copper–constantan", size=15, weight="600", fill="#555", anchor="middle"))

    # graph
    g = Graph(900, 620, 480, 380, (0, 100), (0, 4.5))
    o.append(g.axes("Temperature difference T₁ − T₂ (°C)", "Output voltage (mV)",
                    xticks=[0, 20, 40, 60, 80, 100], yticks=[0, 1, 2, 3, 4]))
    o.append(g.curve(lambda t: 0.0387 * t + 0.0000415 * t * t, 0, 100, BLUE, w=4))
    o.append(g.curve(lambda t: 0.0387 * t, 0, 100, GREY, w=2, dash="7 5"))
    o.append(g.label(6, 4.1, "Nearly linear", col=BLUE, size=17))
    o.append(g.label(6, 4.1, "slight curvature (dashed line is", col="#555", size=14, weight="600", dy=20))
    o.append(g.label(6, 4.1, "perfectly linear for comparison)", col="#555", size=14, weight="600", dy=37))

    o.append(panel(40, 860, 1420, 180, "Compared with other electrical thermometers", [
        "Thermocouple: tiny, robust, cheap, fast; generates its own voltage (no excitation current); small signal needs amplification.",
        "Thermistor: metal-oxide semiconductor bead; resistance falls steeply and non-linearly with temperature (NTC); very sensitive,",
        "small and fast, but calibration drifts with age.",
        "Platinum resistance thermometer: resistance rises almost linearly with temperature; accurate and stable; bulkier, slower;",
        "read with a Wheatstone bridge."], size=15, lh=22))
    return W, H, "\n".join(o)


# ------------------------------------------------------------------ NIBP oscillometry
def nibp_oscillometry():
    W, H = 1600, 1000
    o = [title(W, "OSCILLOMETRIC NON-INVASIVE BLOOD PRESSURE",
               "Cuff deflates in steps; the size of the cuff pressure oscillations at each step is measured")]
    SBP, MAP, DBP = 120, 96, 80

    def env(p):
        w = 35.0 if p >= MAP else 24.0
        return math.exp(-((p - MAP) / w) ** 2)
    steps = list(range(176, 39, -8))
    t_inf, step_t = 3.0, 1.6
    t_end = t_inf + len(steps) * step_t

    def cuff(t):
        if t < t_inf:
            return 184 * t / t_inf
        if t >= t_end:
            return max(0, steps[-1] - (t - t_end) * 40)
        k = int((t - t_inf) / step_t)
        p = steps[k]
        ph = (t - t_inf) - k * step_t
        beat = max(0.0, math.sin(2 * math.pi * ph / 0.8)) ** 1.5
        return p + 9 * env(p) * beat
    g = Graph(150, 520, 900, 330, (0, 36), (0, 200))
    o.append(g.axes("", "Cuff pressure (mmHg)", yticks=[0, 40, 80, 120, 160, 200]))
    o.append(g.curve(cuff, 0, 35, BLUE, w=3, n=3000))
    o.append(g.label(3.4, 188, "Rapid inflation above systolic", size=15, col="#333"))
    o.append(g.label(31, 52, "Final deflation", size=15, col="#333"))
    o.append(g.label(18, 165, "Stepwise deflation; oscillations (exaggerated)", size=15, col=BLUE))
    o.append(g.label(18, 165, "appear as arterial pulsation is transmitted to the cuff", size=15, col=BLUE, dy=19))

    def tstep(p):
        return t_inf + (steps.index(p) + 0.5) * step_t
    h = Graph(150, 900, 900, 260, (0, 36), (0, 1.15))
    o.append(h.axes("Time (s)", "Oscillation amplitude", xticks=[0, 10, 20, 30]))
    for p in steps:
        t = tstep(p)
        col = RED if p == MAP else (PURPLE if p in (SBP, DBP) else "#94a3b8")
        X, Y = h.px(t, env(p))
        X0, Y0 = h.px(t, 0)
        o.append(rect(X - 9, Y, 18, Y0 - Y, fill=col, stroke="#111", sw=1.2))
    o.append(h.curve(lambda t: env(steps[0] - (t - tstep(steps[0])) / step_t * 8), tstep(steps[0]), tstep(steps[-1]),
                     "#111", w=2, dash="6 5", n=300))
    for p, nm, col in ((SBP, "Systolic", PURPLE), (MAP, "MAP", RED), (DBP, "Diastolic", PURPLE)):
        t = tstep(p)
        Xa, Ya = g.px(t, p)
        Xb, Yb = h.px(t, 1.13 if p == MAP else env(p))
        o.append(line(Xa, Ya - 4, Xb, Yb, col=col, w=2, dash="7 5"))
        o.append(text(Xa, Ya - 40 if p != MAP else Ya - 64, nm, size=16, fill=col, anchor="middle"))
        o.append(text(Xa, (Ya - 22) if p != MAP else Ya - 46, f"{p}", size=14, fill=col, anchor="middle"))
    o.append(h.label(tstep(MAP), 1.04, "Maximum oscillation = MAP", col=RED, size=16, anchor="middle"))
    o.append(h.label(tstep(SBP), 0.72, "rapid increase", col=PURPLE, size=14, anchor="end", dx=-14))
    o.append(h.label(tstep(DBP), 0.72, "rapid decrease", col=PURPLE, size=14, dx=14))

    o.append(panel(1100, 140, 470, 340, "Principle", [
        "MAP is measured directly: it is the cuff",
        "pressure at which oscillations are largest.",
        "Systolic and diastolic are calculated by",
        "the manufacturer's algorithm (points of",
        "rapid increase and rapid decrease, or fixed",
        "fractions of the peak amplitude).",
        "Two similar oscillations at each step",
        "reject artefact.",
        "Tends to over-read low pressures and",
        "under-read high pressures."], size=15, lh=27))
    o.append(panel(1100, 500, 470, 460, "Cuff size and errors", [
        "Bladder width ≈ 40% of arm circumference",
        "(≈ 20% wider than the arm diameter);",
        "bladder length ≥ 80% of circumference.",
        "",
        "Cuff too small → over-reads",
        "Cuff too large → under-reads (less so)",
        "",
        "Errors: arrhythmia (AF), movement,",
        "shivering, external compression, very low",
        "or rapidly changing pressures.",
        "Cuff below heart level over-reads",
        "(≈ 7.4 mmHg per 10 cm).",
        "Harm: ulnar nerve injury, bruising,",
        "skin damage with frequent cycling."], size=15, lh=27))
    return W, H, "\n".join(o)


# ------------------------------------------------------------------ electrical safety
def _person(x, y, s=1.0, col="#111"):
    return (circle(x, y - 34 * s, 9 * s, fill=col, stroke=col, sw=1) +
            line(x, y - 24 * s, x, y + 6 * s, col=col, w=5 * s) +
            line(x - 18 * s, y - 14 * s, x + 18 * s, y - 14 * s, col=col, w=5 * s) +
            line(x, y + 6 * s, x - 13 * s, y + 30 * s, col=col, w=5 * s) +
            line(x, y + 6 * s, x + 13 * s, y + 30 * s, col=col, w=5 * s))


def _heart(x, y, s=1.0, col="#111"):
    d = (f"M{x},{y + 22 * s} C{x - 34 * s},{y - 2 * s} {x - 22 * s},{y - 30 * s} {x},{y - 14 * s} "
         f"C{x + 22 * s},{y - 30 * s} {x + 34 * s},{y - 2 * s} {x},{y + 22 * s} Z")
    return pathd(d, col, 1, fill=col)


def _coil(x, y1, y2, n=6, side=1, col="#111"):
    h = (y2 - y1) / n
    d = f"M{x},{y1} " + " ".join(f"A{h / 2:.1f},{h / 2:.1f} 0 0,{1 if side > 0 else 0} {x},{y1 + h * (k + 1):.1f}" for k in range(n))
    return pathd(d, col, 3)


def _earth(x, y):
    return (line(x, y, x, y + 14, w=2.5) + line(x - 18, y + 14, x + 18, y + 14, w=2.5) +
            line(x - 12, y + 21, x + 12, y + 21, w=2.5) + line(x - 6, y + 28, x + 6, y + 28, w=2.5))


def electrical_safety():
    W, H = 1640, 1240
    o = [title(W, "ELECTRICAL SAFETY", "Equipment classes, the isolating transformer, the RCD and applied-part types")]
    L_, N_, E_ = "#92400e", "#1d4ed8", "#16a34a"

    # ---- row 1: equipment classes
    pw, ph, py = 510, 330, 120
    heads = ("CLASS I", "CLASS II", "CLASS III")
    for k in range(3):
        o.append(rect(40 + k * (pw + 25), py, pw, ph, fill="#f8fafc", stroke="#94a3b8", sw=2, rx=14))
        o.append(text(40 + k * (pw + 25) + pw / 2, py + 34, heads[k], size=20, fill=TITLE, anchor="middle"))
    # Class I
    x0 = 40
    o.append(rect(x0 + 250, py + 70, 220, 150, fill="#e5e7eb", stroke="#111", sw=4, rx=8))
    o.append(text(x0 + 360, py + 100, "Metal casing", size=15, anchor="middle"))
    for i, (nm, col, yy) in enumerate((("L", L_, py + 130), ("N", N_, py + 165), ("E", E_, py + 200))):
        o.append(line(x0 + 50, yy, x0 + 250 if nm == "E" else x0 + 290, yy, col=col, w=4))
        o.append(text(x0 + 36, yy + 6, nm, size=17, fill=col, anchor="end"))
    for yy in (py + 130, py + 165):
        o.append(rect(x0 + 150, yy - 9, 44, 18, fill="#fff", stroke="#111", sw=2, rx=3))
    o.append(text(x0 + 172, py + 116, "fuses", size=13, weight="600", fill="#555", anchor="middle"))
    o.append(circle(x0 + 250, py + 200, 6, fill=E_, stroke="#111", sw=1))
    o.append(rect(x0 + 300, py + 120, 120, 56, fill="#fff", stroke="#111", sw=2, rx=6))
    o.append(text(x0 + 360, py + 154, "circuit", size=14, anchor="middle"))
    o.append(text(x0 + 255, py + 248, ["Accessible metal earthed; a fault to the casing", "blows the fuse instead of live-ing the case.",
                                     "Fuses in both live and neutral."], size=14, weight="600", fill="#333", anchor="middle", lh=19))
    # Class II
    x0 = 40 + pw + 25
    o.append(rect(x0 + 250, py + 70, 220, 150, fill="#fff", stroke="#111", sw=3, rx=10))
    o.append(rect(x0 + 262, py + 82, 196, 126, fill="#fef9c3", stroke="#111", sw=3, rx=8))
    o.append(rect(x0 + 310, py + 120, 100, 56, fill="#fff", stroke="#111", sw=2, rx=6))
    o.append(text(x0 + 360, py + 154, "circuit", size=14, anchor="middle"))
    for nm, col, yy in (("L", L_, py + 135), ("N", N_, py + 160)):
        o.append(line(x0 + 50, yy, x0 + 310, yy, col=col, w=4))
        o.append(text(x0 + 36, yy + 6, nm, size=17, fill=col, anchor="end"))
    o.append(rect(x0 + 110, py + 70, 40, 40, fill="#fff", stroke="#111", sw=3))
    o.append(rect(x0 + 120, py + 80, 20, 20, fill="#fff", stroke="#111", sw=3))
    o.append(text(x0 + 130, py + 64, "symbol", size=13, weight="600", fill="#555", anchor="middle"))
    o.append(text(x0 + 255, py + 248, ["Double (or reinforced) insulation of all", "accessible parts. Two-core cable,",
                                     "no protective earth."], size=14, weight="600", fill="#333", anchor="middle", lh=19))
    # Class III
    x0 = 40 + 2 * (pw + 25)
    o.append(rect(x0 + 60, py + 100, 120, 90, fill="#dcfce7", stroke="#111", sw=3, rx=8))
    o.append(text(x0 + 120, py + 140, "SELV", size=18, anchor="middle"))
    o.append(text(x0 + 120, py + 162, "supply", size=14, weight="600", anchor="middle"))
    o.append(line(x0 + 180, py + 130, x0 + 300, py + 130, w=4))
    o.append(line(x0 + 180, py + 160, x0 + 300, py + 160, w=4))
    o.append(rect(x0 + 300, py + 100, 150, 90, fill="#fff", stroke="#111", sw=3, rx=8))
    o.append(text(x0 + 375, py + 152, "device", size=15, anchor="middle"))
    o.append(text(x0 + 255, py + 248, ["Safety extra-low voltage, e.g. battery or", "SELV transformer (≤ 24 V AC / 50 V DC).",
                                     "Can still cause microshock if applied to the heart."],
                  size=14, weight="600", fill="#333", anchor="middle", lh=19))

    # ---- row 2: isolating transformer and RCD
    ry = 475
    o.append(rect(40, ry, 790, 390, fill="#f8fafc", stroke="#94a3b8", sw=2, rx=14))
    o.append(text(435, ry + 34, "ISOLATING TRANSFORMER (FLOATING OUTPUT)", size=20, fill=TITLE, anchor="middle"))
    # primary
    o.append(text(110, ry + 90, "Mains", size=16, anchor="middle"))
    o.append(text(110, ry + 108, "(earthed at substation)", size=12, weight="600", fill="#555", anchor="middle"))
    o.append(flow([(110, ry + 130), (260, ry + 130), (260, ry + 160)], L_, 4, head=False))
    o.append(flow([(110, ry + 290), (260, ry + 290), (260, ry + 260)], N_, 4, head=False))
    o.append(text(96, ry + 136, "L", size=16, fill=L_, anchor="end"))
    o.append(text(96, ry + 296, "N", size=16, fill=N_, anchor="end"))
    o.append(line(150, ry + 290, 150, ry + 312, w=2.5))
    o.append(_earth(150, ry + 312))
    o.append(_coil(260, ry + 160, ry + 260, 6, side=1))
    o.append(line(300, ry + 150, 300, ry + 270, w=3))
    o.append(line(312, ry + 150, 312, ry + 270, w=3))
    o.append(_coil(352, ry + 160, ry + 260, 6, side=-1))
    o.append(text(306, ry + 296, "iron core", size=13, weight="600", fill="#555", anchor="middle"))
    # secondary floating
    o.append(flow([(352, ry + 160), (352, ry + 130), (560, ry + 130)], "#111", 4, head=False))
    o.append(flow([(352, ry + 260), (352, ry + 290), (560, ry + 290)], "#111", 4, head=False))
    o.append(box(600, ry + 210, 120, 200, ["Theatre", "equipment"], fill="#fff", size=15))
    o.append(line(540, ry + 130, 540, ry + 110, w=3))
    o.append(circle(540, ry + 106, 5, fill="#111", stroke="#111", sw=1))
    o.append(_person(470, ry + 120 - 40 + 70, 0.9, col="#9a3412"))
    o.append(line(486, ry + 136, 536, ry + 112, col="#9a3412", w=4))
    o.append(line(470, ry + 177, 470, ry + 318, col="#9a3412", w=2, dash="5 5"))
    o.append(_earth(470, ry + 318))
    o.append(text(490, ry + 210, "✗", size=40, fill=RED))
    o.append(text(672, ry + 120, ["Secondary is not", "connected to earth:", "touching one side", "gives no return",
                                 "path to earth, so", "no shock."], size=14, weight="600", fill="#333", lh=18))
    o.append(text(435, ry + 372, "Line isolation monitor alarms if the floating circuit becomes earthed by a fault.",
                  size=14, weight="600", fill="#555", anchor="middle"))

    # RCD
    o.append(rect(855, ry, 765, 390, fill="#f8fafc", stroke="#94a3b8", sw=2, rx=14))
    o.append(text(1237, ry + 34, "RESIDUAL CURRENT DEVICE (EARTH LEAKAGE BREAKER)", size=20, fill=TITLE, anchor="middle"))
    o.append(ellipse(1130, ry + 200, 50, 95, fill="none", stroke="#475569", sw=14))
    for yy, col in ((ry + 170, L_), (ry + 230, N_)):
        o.append(flow([(900, yy), (1000, yy)], col, 4, head=False))
        o.append(flow([(1032, yy), (1335, yy)], col, 4, head=False))
        o.append(circle(1000, yy, 4, fill="#111", stroke="#111", sw=1))
        o.append(circle(1032, yy, 4, fill="#111", stroke="#111", sw=1))
    o.append(text(892, ry + 176, "L", size=16, fill=L_, anchor="end"))
    o.append(text(892, ry + 236, "N", size=16, fill=N_, anchor="end"))
    o.append(line(1000, ry + 170, 1030, ry + 156, w=3))
    o.append(line(1000, ry + 230, 1030, ry + 216, w=3))
    o.append(line(1015, ry + 136, 1015, ry + 222, col="#111", w=1.5, dash="4 4"))
    o.append(rect(980, ry + 100, 70, 36, fill="#fef3c7", stroke="#111", sw=2, rx=6))
    o.append(text(1015, ry + 124, "relay", size=13, anchor="middle"))
    o.append(_coil(1180, ry + 140, ry + 200, 4, side=1, col="#ea580c"))
    o.append(flow([(1180, ry + 140), (1180, ry + 84), (1015, ry + 84), (1015, ry + 100)], "#ea580c", 2.5))
    o.append(text(1195, ry + 120, "sensing coil", size=13, fill="#ea580c"))
    o.append(box(1420, ry + 200, 130, 110, ["Equipment"], fill="#fff", size=15))
    o.append(text(1130, ry + 316, "toroidal core", size=13, weight="600", fill="#555", anchor="middle"))
    o.append(text(1237, ry + 346, ["Normally I(live) = I(neutral) and the fluxes cancel. If current leaks to earth (e.g. through a",
                                  "person) the imbalance induces a current in the sensing coil, which trips the supply (e.g. 30 mA)."],
                  size=14, weight="600", fill="#333", anchor="middle", lh=18))

    # ---- row 3: applied parts and shock thresholds
    by = 890
    o.append(rect(40, by, 790, 330, fill="#f8fafc", stroke="#94a3b8", sw=2, rx=14))
    o.append(text(435, by + 34, "APPLIED PART TYPES (PATIENT CONNECTION)", size=20, fill=TITLE, anchor="middle"))
    cols = ((170, "B", "Body", ["Applied part may be", "earthed", "leakage ≤ 100 µA"]),
            (435, "BF", "Body Floating", ["Isolated (floating)", "patient circuit", "leakage ≤ 100 µA"]),
            (700, "CF", "Cardiac Floating", ["Floating; safe for direct", "cardiac connection", "leakage ≤ 10 µA"]))
    for x, nm, full, desc in cols:
        if nm == "B":
            o.append(_person(x, by + 115, 1.4))
        elif nm == "BF":
            o.append(rect(x - 45, by + 50, 90, 100, fill="#fff", stroke="#111", sw=3))
            o.append(_person(x, by + 108, 1.25))
        else:
            o.append(rect(x - 45, by + 50, 90, 100, fill="#fff", stroke="#111", sw=3))
            o.append(_heart(x, by + 104, 1.25, col="#dc2626"))
        o.append(text(x, by + 186, f"Type {nm}", size=18, anchor="middle"))
        o.append(text(x, by + 206, f"({full})", size=13, weight="600", fill="#555", anchor="middle"))
        o.append(text(x, by + 236, desc, size=14, weight="600", fill="#333", anchor="middle", lh=19))

    o.append(panel(855, by, 765, 330, "Macroshock and microshock (50 Hz mains, hand to hand)", [
        "Macroshock: current through intact skin",
        "• 1 mA  tingling (threshold of perception)",
        "• 5 mA  pain",
        "• 15 mA  tonic muscle contraction: cannot let go",
        "• 50 mA  respiratory muscle spasm",
        "• 100 mA  ventricular fibrillation",
        "Microshock: current applied directly to the heart (CVC,",
        "pacing wires, saline-filled catheters): ≈ 100 µA can",
        "cause VF, hence the CF limit of 10 µA."], size=15, lh=27))
    return W, H, "\n".join(o)


DIAGRAMS = {
    "paramagnetic_analyser": paramagnetic_analyser,
    "bourdon_gauge": bourdon_gauge,
    "thermocouple": thermocouple,
    "nibp_oscillometry": nibp_oscillometry,
    "electrical_safety": electrical_safety,
}
