"""Physiology diagrams, set 3: JVP waveform, apnoeic desaturation, single-breath N2 test, work of breathing."""
import math
from common import *

E = math.exp


def gauss(t, m, a, s):
    return a * E(-((t - m) / s) ** 2 / 2)


def agauss(t, m, a, sl, sr):
    """Asymmetric Gaussian: different widths either side of the peak."""
    s = sl if t < m else sr
    return a * E(-((t - m) / s) ** 2 / 2)


def bisect(f, a, b, n=60):
    fa = f(a)
    for _ in range(n):
        m = (a + b) / 2
        if (f(m) > 0) == (fa > 0):
            a, fa = m, f(m)
        else:
            b = m
    return (a + b) / 2


def dim_v(x, y1, y2, lab, col="#111", size=17, side="R", lh=None):
    """Vertical dimension bar with arrowheads and a label."""
    o = [f'<line x1="{x:.1f}" y1="{y1:.1f}" x2="{x:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="2.2" '
         f'marker-start="url(#ar)" marker-end="url(#ar)"/>']
    ym = (y1 + y2) / 2
    if side == "R":
        o.append(text(x + 10, ym + 6, lab, size=size, fill=col, lh=lh))
    else:
        o.append(text(x - 10, ym + 6, lab, size=size, fill=col, anchor="end", lh=lh))
    return "\n".join(o)


def dim_h(x1, x2, y, lab, col="#111", size=17, below=True, lh=None):
    o = [f'<line x1="{x1:.1f}" y1="{y:.1f}" x2="{x2:.1f}" y2="{y:.1f}" stroke="{col}" stroke-width="2.2" '
         f'marker-start="url(#ar)" marker-end="url(#ar)"/>',
         text((x1 + x2) / 2, y + (24 if below else -10), lab, size=size, fill=col, anchor="middle", lh=lh)]
    return "\n".join(o)


# ------------------------------------------------------------------ JVP waveform
PERIOD = 0.8


def ecg_v(t):
    t = t % PERIOD
    return (gauss(t, 0.08, 0.15, 0.02) + gauss(t, 0.178, -0.10, 0.006) + gauss(t, 0.200, 1.1, 0.009)
            + gauss(t, 0.222, -0.25, 0.008) + gauss(t, 0.42, 0.30, 0.036) * (1 + 0.25 * math.tanh((t - 0.42) / 0.03)))


def jvp_v(t, a=4.2, c=2.0, v=3.4, x=1.6, y=1.7, a_t=0.15, v_t=0.50):
    t = t % PERIOD
    u = (t - 0.62) % PERIOD                      # time since the y trough: slow diastolic filling
    rise = min(u / 0.3, 1.0)
    fall = 1 / (1 + E(-(u - 0.52) / 0.03))       # store released during the a wave / x descent
    p = 3.0 + 0.9 * rise * (1 - fall)
    p += gauss(t, a_t, a, 0.028) + gauss(t + PERIOD, a_t, a, 0.028)
    p += gauss(t, 0.245, c, 0.014)
    p -= gauss(t, 0.355, x, 0.04)
    p += agauss(t, v_t, v, 0.065, 0.028)
    p -= gauss(t, 0.605, y, 0.035)
    return p


def mini_jvp(gx, gy, w, h, fn, t1, ecg_fn=None):
    """Small waveform trace inside a box; returns svg."""
    n = 600
    pts = []
    for i in range(n + 1):
        t = t1 * i / n
        pts.append((gx + w * t / t1, gy - fn(t) / 10 * h))
    o = [pathd("M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in pts), BLUE, 3)]
    if ecg_fn:
        pts = [(gx + w * (t1 * i / n) / t1, gy + 52 - ecg_fn(t1 * i / n) * 38) for i in range(n + 1)]
        o.append(pathd("M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in pts), "#111", 2))
    return "\n".join(o)


def jvp_waveform():
    W, H = 1500, 1240
    o = [title(W, "THE JUGULAR VENOUS PRESSURE (CVP) WAVEFORM",
               "Right atrial pressure through one cardiac cycle, timed against the ECG")]
    t1 = 1.05
    X0, PW = 150, 900
    X = lambda t: X0 + t / t1 * PW
    # ---- ECG strip
    ey = 250
    n = 1200
    pts = [(X(t1 * i / n), ey - ecg_v(t1 * i / n) * 95) for i in range(n + 1)]
    o.append(text(X0 - 20, ey + 6, "ECG", size=20, anchor="end"))
    o.append(pathd("M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in pts), "#111", 3))
    for t, v, s in ((0.08, 0.15, "P"), (0.200, 1.1, "R"), (0.43, 0.32, "T"), (0.88, 0.15, "P")):
        o.append(text(X(t), ey - v * 95 - 12, s, size=19, fill="#555", anchor="middle"))
    # ---- phase bar
    by = 320
    phases = ((0.0, 0.10, "Diastole", "#f1f5f9"), (0.10, 0.20, "Atrial systole", "#fde2e2"),
              (0.20, 0.50, "Ventricular systole", "#dbeafe"), (0.50, 0.90, "Ventricular diastole", "#f1f5f9"),
              (0.90, 1.0, "Atrial systole", "#fde2e2"), (1.0, t1, "", "#dbeafe"))
    for a, b, lab, fill in phases:
        o.append(rect(X(a), by, X(b) - X(a), 40, fill=fill, stroke="#111", sw=1.5))
        if lab:
            sm = X(b) - X(a) < 120
            o.append(text((X(a) + X(b)) / 2, by + (17 if sm else 26), lab.split() if sm else lab, size=14 if sm else 17,
                          anchor="middle", lh=16))
    # ---- JVP trace
    g = Graph(X0, 760, PW, 340, (0, t1), (0, 10))
    for tv, lab in ((0.215, "Tricuspid valve closes"), (0.50, "Tricuspid valve opens")):
        o.append(line(X(tv), 230 if tv < 0.3 else 260, X(tv), g.y0, col="#888", w=1.6, dash="6 5"))
    o.append(text(X(0.215) - 6, 410, "TV closes", size=15, fill="#666", anchor="end"))
    o.append(text(X(0.50) + 6, 410, "TV opens", size=15, fill="#666"))
    o.append(g.axes("Time (one cardiac cycle ≈ 0.8 s at 75 /min)", "RA pressure (mmHg)", yticks=[0, 5, 10]))
    o.append(g.curve(jvp_v, 0, t1, BLUE, w=4.5, n=800))
    # wave labels
    for t, lab, dy in ((0.15, "a", -16), (0.245, "c", -14), (0.50, "v", -16)):
        o.append(g.label(t, jvp_v(t), lab, col=RED, size=30, anchor="middle", dy=dy))
    for t, lab in ((0.355, "x"), (0.605, "y")):
        o.append(g.label(t, jvp_v(t), lab, col=GREEN, size=30, anchor="middle", dy=40))
    o.append(g.label(0.95, jvp_v(0.95), "a", col=RED, size=26, anchor="middle", dy=-16))
    # ---- causes panel
    px, py = 1095, 230
    o.append(rect(px, py, 380, 560, fill="#f8fafc", stroke="#94a3b8", sw=2, rx=12))
    o.append(text(px + 190, py + 34, "What causes each part", size=20, fill=TITLE, anchor="middle"))
    items = (("a", RED, "Atrial contraction", ["Follows the P wave;", "precedes S1 / carotid pulse"]),
             ("c", RED, "Tricuspid valve bulges", ["into the RA in isovolumetric", "ventricular contraction", "(+ carotid artefact)"]),
             ("x", GREEN, "x descent", ["Atrial relaxation, then the", "valve ring pulled down as the", "RV contracts and empties"]),
             ("v", RED, "Venous filling of the RA", ["against a closed tricuspid", "valve; peaks as it opens"]),
             ("y", GREEN, "y descent", ["Tricuspid valve opens:", "RA empties into the RV"]))
    yy = py + 76
    for s, col, h1, ls in items:
        o.append(text(px + 30, yy + 2, s, size=28, fill=col, anchor="middle"))
        o.append(text(px + 58, yy, h1, size=17))
        o.append(text(px + 58, yy + 22, ls, size=15, weight="600", fill="#444", lh=19))
        yy += 34 + 19 * len(ls) + 6
    # ---- abnormal waveforms
    o.append(text(W / 2, 880, "Abnormal waveforms", size=22, fill=TITLE, anchor="middle"))
    iw, ih, gap = 400, 120, 50
    ix0 = (W - 3 * iw - 2 * gap) / 2
    t2 = 1.6

    def ecg_chb(t):  # complete heart block: P waves (0.55 s) dissociated from QRS (1.5 s)
        return sum(gauss(t, m, 0.15, 0.02) for m in (0.09, 0.64, 1.19)) + gauss(t, 0.66, 1.0, 0.012) + \
            gauss(t, 0.66 + 0.022, -0.25, 0.008) + gauss(t, 0.92, 0.25, 0.04)

    def cannon(t):
        p = 3.0 + gauss(t, 0.15, 2.3, 0.028) + gauss(t, 1.25, 2.3, 0.028)
        p += gauss(t, 0.71, 5.6, 0.032)               # atrium contracts against a closed valve
        p -= gauss(t, 0.82, 1.2, 0.04)
        p += agauss(t, 0.98, 2.2, 0.07, 0.03) - gauss(t, 1.08, 1.2, 0.035)
        return p

    def af_ecg(t):
        f = 0.04 * math.sin(2 * math.pi * t * 7.3) + 0.03 * math.sin(2 * math.pi * t * 11.1 + 1)
        return f + sum(gauss(t, m, 1.0, 0.012) for m in (0.22, 0.86, 1.36)) + \
            sum(gauss(t, m, 0.25, 0.04) for m in (0.45, 1.09))

    def af_jvp(t):
        p = 3.2
        for m in (0.22, 0.86, 1.36):
            p += gauss(t, m + 0.045, 1.2, 0.015) - gauss(t, m + 0.14, 1.0, 0.04)
            p += agauss(t, m + 0.29, 2.6, 0.06, 0.028) - gauss(t, m + 0.39, 1.3, 0.035)
        return p

    def tr_jvp(t):
        p = 3.0
        for k in range(3):
            m = k * PERIOD
            p += gauss(t, m + 0.15, 1.6, 0.028)
            p += agauss(t, m + 0.42, 5.2, 0.13, 0.04)     # giant cv wave fills systole
            p -= gauss(t, m + 0.56, 2.0, 0.035)           # steep y descent
        return p

    panels = (("Cannon a waves", ["RA contracts against a closed TV:", "complete heart block, VT (irregular),", "junctional rhythm (regular)"],
               cannon, ecg_chb, [(0.71, "cannon a")]),
              ("Absent a waves", ["Atrial fibrillation: no organised", "atrial contraction, so no a wave", "(and a smaller x descent)"],
               af_jvp, af_ecg, [(0.75, "no a")]),
              ("Giant v (cv) waves", ["Tricuspid regurgitation: RV", "ejects into the RA; x descent lost,", "steep y descent"],
               tr_jvp, lambda t: ecg_v(t), [(0.42, "giant cv")]))
    for k, (nm, ls, fn, efn, marks) in enumerate(panels):
        bx = ix0 + k * (iw + gap)
        o.append(rect(bx, 900, iw, 330, fill="#fff", stroke="#94a3b8", sw=2, rx=12))
        o.append(text(bx + iw / 2, 930, nm, size=19, anchor="middle"))
        gx, gy = bx + 20, 1075
        o.append(mini_jvp(gx, gy, iw - 40, ih, fn, t2, efn))
        for tm, lab in marks:
            Xm = gx + (iw - 40) * tm / t2
            o.append(text(Xm, gy - fn(tm) / 10 * ih - 10, lab, size=15, fill=RED, anchor="middle"))
        o.append(text(bx + 18, 1165, ls, size=14, weight="600", fill="#444", lh=19))
    return W, H, "\n".join(o)


# ------------------------------------------------------------------ apnoeic desaturation
def sev_s(p):
    """Severinghaus SO2 (fraction) from PO2 in mmHg."""
    p = max(p, 0.01)
    return 1 / (23400 / (p ** 3 + 150 * p) + 1)


def desat_curve(frc, vo2, blood, tmax, p0=580.0):
    """O2 store model: lung O2 (frc x P/713) + blood O2 (blood x S) falls at VO2. Returns [(t, SpO2%)]."""
    store0 = frc * p0 / 713 + blood * sev_s(p0)
    out = []
    n = 400
    for i in range(n + 1):
        t = tmax * i / n
        s_left = store0 - vo2 * t
        if s_left <= 0:
            out.append((t, 0.0))
            break
        p = bisect(lambda q: frc * q / 713 + blood * sev_s(q) - s_left, 0.001, p0 + 1)
        out.append((t, 100 * sev_s(p)))
    return out


def t_to(curve, level=90):
    for (t1, s1), (t2, s2) in zip(curve, curve[1:]):
        if s1 >= level > s2:
            return t1 + (t2 - t1) * (s1 - level) / (s1 - s2)
    return None


def calibrate(target, vo2, blood):
    """FRC (ml O2 store) that gives SpO2 90% at the target time."""
    def f(frc):
        t = t_to(desat_curve(frc, vo2, blood, 14), 90)
        return (99 if t is None else t) - target
    return bisect(f, 50, 6000, 40)


def apnoeic_desaturation():
    W, H = 1400, 930
    o = [title(W, "APNOEIC DESATURATION: SpO₂ vs TIME",
               "After full preoxygenation (FAO₂ ≈ 0.87), apnoea with an open airway · after Benumof (1997)")]
    g = Graph(160, 760, 860, 560, (0, 10), (0, 100))
    o.append(g.axes("Time of apnoea (min)", "SpO₂ (%)", xticks=list(range(0, 11)), yticks=[0, 20, 40, 60, 80, 90, 100]))
    o.append(g.hline(90, col="#888", w=2))
    profiles = (("Healthy adult (70 kg)", 8.0, 250, 900, BLUE),
                ("Moderately ill adult", 5.0, 300, 700, PURPLE),
                ("10 kg child", 3.7, 70, 160, GREEN),
                ("Obese adult (127 kg)", 3.0, 320, 1100, RED))
    lab_pos = {BLUE: (7.85, 62, "end", ["Healthy adult", "(70 kg)"]),
               PURPLE: (5.85, 74, "start", ["Moderately", "ill adult"]),
               GREEN: (4.33, 79, "start", ["10 kg", "child"]),
               RED: (2.85, 82, "end", ["Obese adult", "(127 kg)"])}
    for nm, tgt, vo2, blood, col in profiles:
        frc = calibrate(tgt, vo2, blood)
        cur = [p for p in desat_curve(frc, vo2, blood, 10) if p[1] >= 8]
        o.append(g.pts(cur, col, w=4.5))
        t90 = t_to(cur, 90)
        o.append(g.vline(t90, 0, 90, col=col, w=1.8, dash="5 5"))
        o.append(g.dot(t90, 90, col, 6))
        lx, ly, anc, ls = lab_pos[col]
        o.append(g.label(lx, ly, ls, col=col, size=18, anchor=anc, lh=21))
    # right-hand panel
    px, py = 1060, 160
    o.append(rect(px, py, 320, 300, fill="#f8fafc", stroke="#94a3b8", sw=2, rx=12))
    o.append(text(px + 160, py + 32, "Time to SpO₂ 90%", size=19, fill=TITLE, anchor="middle"))
    rows = (("Healthy adult", "≈ 8 min", BLUE), ("Moderately ill adult", "≈ 5 min", PURPLE),
            ("10 kg child", "≈ 3.5–4 min", GREEN), ("Obese adult", "≈ 3 min", RED))
    for k, (a, b, col) in enumerate(rows):
        y = py + 74 + k * 36
        o.append(line(px + 18, y - 6, px + 44, y - 6, col=col, w=5))
        o.append(text(px + 54, y, a, size=16, fill=col))
        o.append(text(px + 304, y, b, size=16, anchor="end"))
    o.append(text(px + 18, py + 230, ["Below 90% SpO₂ falls fast: the", "smaller the O₂ store and the higher", "the VO₂, the steeper the fall."],
                  size=14, weight="600", fill="#444", lh=19))
    o.append(rect(px, py + 320, 320, 290, fill="#fff7ed", stroke="#fdba74", sw=2, rx=12))
    o.append(text(px + 160, py + 352, "The O₂ store is the FRC", size=19, fill="#c2410c", anchor="middle"))
    o.append(text(px + 18, py + 382, ["Preoxygenation replaces FRC N₂ with",
                                      "O₂: ≈ 2.5 L × 0.87 ≈ 2 L of O₂ vs",
                                      "VO₂ ≈ 250 ml/min.", "",
                                      ("Safe apnoea time is shortened by:", {"weight": "bold", "fill": "#111", "size": 15}),
                                      "• ↓ FRC: obesity, pregnancy,",
                                      "   supine position, GA, children",
                                      "• ↑ VO₂: sepsis, fever, pregnancy,",
                                      "   children",
                                      "• Poor preoxygenation, anaemia,",
                                      "   shunt / lung disease"], size=14, weight="600", fill="#444", lh=20))
    o.append(note(160, 850, ["Curves from an O₂-store model scaled to Benumof's times to 90%. Benumof's point: after 1 mg/kg suxamethonium,",
                             "critical desaturation can occur before spontaneous breathing returns, so 'waking up' is not a reliable rescue.",
                             "Apnoeic oxygenation (e.g. high-flow nasal O₂) and head-up preoxygenation prolong the safe apnoea time."], size=15))
    return W, H, "\n".join(o)


# ------------------------------------------------------------------ single-breath nitrogen washout
def single_breath_n2():
    W, H = 1400, 1020
    o = [title(W, "SINGLE-BREATH NITROGEN WASHOUT: CLOSING VOLUME",
               "Fowler's method: vital-capacity breath of 100% O₂ from RV to TLC, then slow full expiration to RV")]
    VC, RV = 6.0, 1.6                      # schematic units (dead space exaggerated for clarity)
    g = Graph(160, 680, 880, 460, (0, VC + RV), (0, 50))
    p1, p2, cv_on = 0.32, 1.15, 5.0         # end of phase I, end of phase II, onset of phase IV
    plat = lambda v: 26 + 1.3 * v          # phase III, gently upsloping

    def n2(v):
        s = 1 / (1 + E(-(v - 0.72) / 0.1))
        iv = 0 if v < cv_on else 9 * (1 - E(-(v - cv_on) / 0.3)) + 2.5 * (v - cv_on)
        return s * plat(v) + iv

    def area_diff(xd):
        n, a, b, top = 600, 0.0, 0.0, 1.6
        dv = top / n
        for i in range(n):
            v = (i + 0.5) * dv
            if v < xd:
                a += n2(v) * dv
            else:
                b += (plat(v) - n2(v)) * dv
        return a - b
    vd = bisect(area_diff, 0.3, 1.2)
    # residual volume (not expired)
    xa, xb = g.px(VC, 0)[0], g.px(VC + RV, 0)[0]
    o.append('<pattern id="hatch" width="12" height="12" patternTransform="rotate(45)" patternUnits="userSpaceOnUse">'
             '<line x1="0" y1="0" x2="0" y2="12" stroke="#cbd5e1" stroke-width="5"/></pattern>')
    o.append(rect(xa, g.y0 - g.h, xb - xa, g.h, fill="url(#hatch)", stroke="none", sw=0))
    o.append(text((xa + xb) / 2, g.y0 - 120, ["Residual", "volume", "(never", "expired)"], size=17, fill="#475569",
                  anchor="middle", lh=22))
    # Fowler equal areas
    n = 200
    pa = [g.px(0, 0)] + [g.px(v, n2(v)) for v in [vd * i / n for i in range(n + 1)]] + [g.px(vd, 0)]
    o.append(poly(pa, fill="#fde68a", stroke="none", sw=0))
    top = 1.7
    pb = [g.px(v, n2(v)) for v in [vd + (top - vd) * i / n for i in range(n + 1)]] + \
         [g.px(v, plat(v)) for v in [top - (top - vd) * i / n for i in range(n + 1)]]
    o.append(poly(pb, fill="#fde68a", stroke="none", sw=0))
    o.append(g.pts([(0, plat(0)), (1.8, plat(1.8))], col="#888", w=1.6, dash="5 5"))
    o.append(g.axes("Volume expired", "Expired N₂ concentration (%)"))
    # phase boundaries and labels
    ty = g.y0 - g.h - 22
    for a, b, lab in ((0, p1, "I"), (p1, p2, "II"), (p2, cv_on, "III"), (cv_on, VC, "IV")):
        X1, X2 = g.px(a, 0)[0], g.px(b, 0)[0]
        o.append(line(X2, g.y0 - g.h - 4, X2, g.y0, col="#cbd5e1", w=1.3, dash="3 5"))
        o.append(text((X1 + X2) / 2, ty, lab, size=26, fill=TITLE, anchor="middle"))
    o.append(g.curve(n2, 0, VC, BLUE, w=4.5, n=800))
    o.append(g.vline(vd, 0, 42, col=RED, w=3, dash=None))
    o.append(g.label(vd - 0.12, 2.5, "A", size=20, anchor="middle"))
    o.append(g.label(vd + 0.15, plat(0.9) - 3.2, "B", size=20, anchor="middle"))
    # annotations
    o.append(text(g.px(1.4, 0)[0], g.px(0, 15)[1], ["Anatomical dead space (Fowler): vertical line", "through phase II placed so that area A = area B",
                                                       "(≈ 150 ml in an adult; ≈ 2 ml/kg)"], size=16, fill=RED, lh=20))
    o.append(arrow(g.px(1.4, 0)[0] - 8, g.px(0, 15)[1] - 6, g.px(vd, 12)[0] + 4, g.px(vd, 12)[1]))
    o.append(text(g.px(1.4, 0)[0], g.px(0, 6)[1], "Phase I: pure O₂ from the anatomical dead space, no N₂", size=15, weight="600", fill="#444"))
    o.append(arrow(g.px(1.4, 0)[0] - 8, g.px(0, 6)[1] - 5, g.px(0.1, 1.2)[0], g.px(0.1, 1.2)[1], curve=-0.35, width=1.4))
    o.append(text(g.px(1.4, 0)[0], g.px(0, 22)[1], "Phase II: dead-space gas mixing with alveolar gas", size=15, weight="600", fill="#444"))
    o.append(arrow(g.px(1.4, 0)[0] - 8, g.px(0, 22)[1] - 5, g.px(0.85, n2(0.85))[0] + 5, g.px(0.85, n2(0.85))[1] + 3, width=1.4))
    o.append(text(g.px(2.0, 0)[0], g.px(0, plat(2.0) + 7)[1], ["Phase III: alveolar plateau", "(mixed alveolar gas, slight upslope)"],
                  size=16, fill=BLUE, lh=20))
    o.append(text(g.px(4.85, 0)[0], g.px(0, 47)[1], ["Phase IV: abrupt rise =", "onset of small-airway closure"], size=16,
                  fill=BLUE, anchor="end", lh=20))
    o.append(arrow(g.px(4.88, 0)[0], g.px(0, 46.5)[1], g.px(cv_on, n2(cv_on))[0] - 2, g.px(cv_on, n2(cv_on))[1] - 6))
    # volume brackets below the axis
    Xon = g.px(cv_on, 0)[0]
    for x, yb in ((g.x0, 790), (Xon, 920), (xa, 840), (xb, 920)):
        o.append(line(x, g.y0, x, yb, col="#888", w=1.5, dash="5 5"))
    o.append(text(g.x0, g.y0 + 30, "TLC", size=17, anchor="middle"))
    o.append(text(xa, g.y0 + 30, "RV", size=17, anchor="middle"))
    o.append(text(g.x0 + g.w / 2, g.y0 + 52, "", size=16))
    o.append(dim_h(g.x0, xa, 775, "Vital capacity", size=17, below=False))
    o.append(dim_h(Xon, xa, 830, "Closing volume", col=RED, size=17, below=True))
    o.append(dim_h(Xon, xb, 905, "Closing capacity = closing volume + residual volume", col=PURPLE, size=17, below=True))
    # explanation panel
    px, py = 1100, 160
    o.append(rect(px, py, 280, 520, fill="#f8fafc", stroke="#94a3b8", sw=2, rx=12))
    o.append(text(px + 140, py + 32, "Why phase IV?", size=19, fill=TITLE, anchor="middle"))
    o.append(text(px + 16, py + 64, ["At RV, apical alveoli are", "more expanded than basal",
                                     "ones (gravity).", "",
                                     "During the O₂ breath the",
                                     "bases expand most, so their",
                                     "N₂ is diluted more:",
                                     "apex N₂ > base N₂.", "",
                                     "Near RV, dependent (basal)",
                                     "small airways close; only",
                                     "N₂-rich apical gas is still",
                                     "expired, so N₂ rises.", "",
                                     "Closing volume ↑ with age,",
                                     "smoking and small-airways",
                                     "disease."], size=15, weight="600", fill="#444", lh=20))
    o.append(note(160, 975, ["Schematic: dead space exaggerated for clarity. Closing volume is usually expressed as a % of VC (≈ 10% in young adults).",
                             "Closing capacity is the absolute lung volume at which closure begins: compare it with FRC (see closing capacity and age)."],
                  size=15))
    return W, H, "\n".join(o)


# ------------------------------------------------------------------ work of breathing vs rate
def work_of_breathing_rate():
    W, H = 1500, 900
    o = [title(W, "WORK OF BREATHING vs RESPIRATORY RATE",
               "Same alveolar ventilation at every rate: the breathing pattern chosen minimises total work (Otis)")]
    A = 315.0                                    # elastic ∝ 1/f; resistive rises with f; minimum at 15 /min
    el = lambda f: A / f
    rs = lambda f: 0.6 * f + 0.0267 * f * f
    YMAX = 98

    def span(fn, lo=2.0, hi=40.0):
        """Rate range over which fn stays on the plot."""
        fs = [lo + (hi - lo) * i / 760 for i in range(761)]
        ok = [f for f in fs if fn(f) <= YMAX]
        return ok[0], ok[-1]

    def draw(g, fn, col, w):
        a, b = span(fn)
        return g.curve(fn, a, b, col, w=w)

    def fmin(fn):
        return min((3 + 37 * i / 3700 for i in range(3701)), key=fn)
    # left panel: components
    g = Graph(130, 720, 560, 480, (0, 40), (0, 100))
    o.append(g.axes("Respiratory rate (breaths/min)", "Work of breathing (per minute)", xticks=[0, 10, 20, 30, 40]))
    o.append(text(410, 180, "Normal lung", size=21, fill=TITLE, anchor="middle"))
    tot = lambda f: el(f) + rs(f)
    o.append(draw(g, el, ORANGE, 4))
    o.append(draw(g, rs, TEAL, 4))
    o.append(draw(g, tot, "#111", 5))
    o.append(g.vline(15, 0, tot(15), col="#111", w=2))
    o.append(g.dot(15, tot(15), "#111", 7))
    o.append(g.label(15, 2, "≈ 15 /min", size=17, dx=8, dy=-6))
    o.append(g.label(15, tot(15) - 6, "Optimal rate", size=17, dx=10))
    o.append(g.label(17, 46, "Total work", size=19))
    o.append(g.label(27, 22, ["Elastic work", "(falls as rate rises)"], col=ORANGE, size=17, lh=20))
    o.append(g.label(31.5, 37, ["Resistive work", "(rises with rate)"], col=TEAL, size=17, lh=20))
    # right panel: disease shifts
    h = Graph(860, 720, 560, 480, (0, 40), (0, 100))
    o.append(h.axes("Respiratory rate (breaths/min)", "Total work of breathing", xticks=[0, 10, 20, 30, 40]))
    o.append(text(1140, 180, "Effect of disease on the optimum", size=21, fill=TITLE, anchor="middle"))
    k = 2.5
    curves = (("n", lambda f: el(f) + rs(f), "#111"),
              ("r", lambda f: k * el(f) + rs(f), RED),
              ("o", lambda f: el(f) + k * rs(f), BLUE))
    for nm, fn, col in curves:
        fo = fmin(fn)
        o.append(draw(h, fn, col, 4.5))
        o.append(h.vline(fo, 0, fn(fo), col=col, w=2))
        o.append(h.dot(fo, fn(fo), col, 7))
        if nm == "r":
            o.append(h.label(fo, 2, "rapid, shallow", col=RED, size=16, dx=8, dy=-6))
        if nm == "o":
            o.append(h.label(fo, 2, "slow, deep", col=BLUE, size=16, dx=-8, dy=-6, anchor="end"))
    o.append(h.label(31, 47, "Normal", size=18))
    o.append(h.label(27, 92, ["Restrictive", "(↑ elastic work)"], col=RED, size=17, lh=20))
    o.append(h.label(21, 92, ["Obstructive", "(↑ resistive work)"], col=BLUE, size=17, lh=20, anchor="end"))
    o.append(note(130, 815, ["Elastic work per minute ∝ VT² × f, so at a fixed ventilation it falls as rate rises (smaller VT); resistive work rises with rate (higher flows, more turbulence).",
                             "Restrictive disease (fibrosis, obesity, ↓ compliance): optimum shifts to higher rates → rapid shallow breathing.",
                             "Obstructive disease (asthma, COPD, ↑ airway resistance): optimum shifts to lower rates → slow deep breathing with a long expiration."],
                  size=15))
    return W, H, "\n".join(o)


DIAGRAMS = {
    "jvp_waveform": jvp_waveform,
    "apnoeic_desaturation": apnoeic_desaturation,
    "single_breath_n2": single_breath_n2,
    "work_of_breathing_rate": work_of_breathing_rate,
}
