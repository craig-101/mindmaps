"""Physics and clinical measurement diagrams."""
import math
from common import *

E = math.exp


def sig(x, k=1.0):
    return 1 / (1 + E(-x / k))


# ---------------------------------------------------------- capnography
def _breath(e, base=0.0, et=5.3, rise=0.07, slope=0.5, down=2.6, dwidth=0.05, period=4.0):
    """One normal capnogram breath; e = time within breath (s)."""
    up = sig(e - 0.5, rise)
    plateau = et - slope + slope * min(max((e - 0.6) / (down - 0.6), 0), 1)
    fall = 1 - sig(e - down, dwidth)
    return base + (plateau - base) * up * fall


def capnography():
    W, H = 1400, 1200
    o = [title(W, "CAPNOGRAPHY", "Time capnogram: normal trace and common abnormalities")]
    # main trace
    g = Graph(150, 520, 900, 350, (0, 8), (0, 7))
    o.append(g.axes("Time (s)", "PCO₂ (kPa)", yticks=[0, 2, 4, 6], xticks=[0, 2, 4, 6, 8]))
    o.append(g.curve(lambda t: _breath(t % 4), 0, 8, BLUE, w=4.5, n=1600))
    # phase labels on second breath
    for t, y, lab in ((4.18, 0.45, "I"), (4.5, 2.8, "II"), (5.6, 5.45, "III"), (6.65, 2.8, "0")):
        o.append(g.label(t, y, lab, size=22, col=RED, anchor="middle"))
    o.append(g.dot(6.37, 5.2, "#111", 7))
    o.append(g.label(6.37, 5.2, "ETCO₂", size=18, dx=12, dy=-14))
    o.append(g.label(5.05, 4.2, "α", size=20, col=PURPLE))
    o.append(g.label(6.48, 4.25, "β", size=20, col=PURPLE, anchor="end"))
    o.append(note(1110, 175, ["I: dead-space gas (no CO₂)", "II: mixing of dead-space", "    and alveolar gas",
                              "III: alveolar plateau", "0: inspiration", "", "α angle ≈ 100–110°", "β angle ≈ 90°",
                              "Normal ETCO₂ 4.5–5.5 kPa", "PaCO₂ − ETCO₂ ≈ 0.5 kPa"], size=15.5, col="#333"))

    def ab_curve(fn):
        return lambda t: fn(t % 4, int(t // 4))
    panels = [
        ("Bronchospasm / COPD", "'Shark fin': slow upstroke, no plateau",
         lambda e, n: 5.8 * (1 - E(-max(e - 0.35, 0) / 0.8)) * (1 - sig(e - 2.6, 0.05))),
        ("Rebreathing", "Raised baseline: exhausted soda lime, faulty valve",
         lambda e, n: _breath(e, base=1.1, et=6.0)),
        ("Curare cleft", "Spontaneous breath as block wears off",
         lambda e, n: _breath(e) - 1.6 * E(-((e - 1.7) / 0.12) ** 2)),
        ("Oesophageal intubation", "Small, decaying traces then none",
         lambda e, n: 2.4 * 0.45 ** n * math.sin(math.pi * min(max((e - 0.3) / 2.4, 0), 1)) ** 1.5),
        ("Sudden fall in CO₂ delivery", "Cardiac arrest, massive PE, profound hypotension",
         lambda e, n: _breath(e, et=5.3 * (0.55 ** max(n - 0, 0)) if n else 5.3)),
        ("Cardiogenic oscillations", "Heartbeat moves gas at the end of expiration",
         lambda e, n: _breath(e, down=3.1, dwidth=0.25) + (0.35 * math.sin(2 * math.pi * e * 2.2)
                                                            * E(-((e - 3.0) / 0.35) ** 2))),
    ]
    for i, (name, desc, fn) in enumerate(panels):
        cx = 110 + (i % 3) * 440
        cy = 700 + (i // 3) * 250
        g2 = Graph(cx, cy + 130, 360, 120, (0, 12), (0, 7))
        o.append(text(cx, cy, name, size=20, fill=RED))
        o.append(note(cx, cy + 22, desc, size=14.5, col="#444"))
        o.append(line(cx, cy + 130, cx + 370, cy + 130, w=2.5, marker="ar", cap="butt"))
        o.append(line(cx, cy + 130, cx, cy + 30, w=2.5, marker="ar", cap="butt"))
        o.append(g2.curve(ab_curve(fn), 0, 12, BLUE, w=3.5, n=1500))
    return W, H, "\n".join(o)


# ------------------------------------------------------------- damping
def damping():
    W, H = 1200, 900
    g = Graph(150, 680, 900, 500, (0, 14), (0, 1.8))
    o = [title(W, "DAMPING", "Response of a second-order system (e.g. arterial line) to a step change")]
    o.append(g.axes("Time", "Displacement / measured pressure", yticks=[(0, "0"), (1, "True")]))

    def step(D):
        if D < 1:
            wd = math.sqrt(1 - D * D)
            return lambda t: 1 - E(-D * t) * (math.cos(wd * t) + D / wd * math.sin(wd * t))
        if D == 1:
            return lambda t: 1 - (1 + t) * E(-t)
        r1, r2 = -D + math.sqrt(D * D - 1), -D - math.sqrt(D * D - 1)
        return lambda t: 1 + (r2 * E(r1 * t) - r1 * E(r2 * t)) / (r1 - r2)
    o.append(g.hline(1, 0, 14, col="#999", dash="6 6"))
    cs = [(0.1, RED, "Underdamped (D = 0.1)", (3.7, 1.66)), (0.64, GREEN, "Optimal (D = 0.64)", (6.2, 1.06)),
          (1.0, BLUE, "Critical (D = 1)", (5.6, 0.86)), (2.5, PURPLE, "Overdamped (D = 2.5)", (9.6, 0.7))]
    for D, col, lab, (lx, ly) in cs:
        o.append(g.curve(step(D), 0, 14, col, n=600))
        o.append(g.label(lx, ly, lab, col=col, size=18))
    o.append(note(150, 760, ["Optimal damping (D ≈ 0.64): fastest response with ~7% overshoot; reproduces 98% of the true waveform.",
                             "Overdamped (air bubbles, clots, kinks, compliant tubing): systolic under-read, diastolic over-read; MAP unchanged.",
                             "Underdamped (stiff, long or resonant tubing): systolic over-read. Natural frequency should be well above",
                             "the 8th–10th harmonic of the heart rate (> ~40 Hz). Check with a fast-flush (square-wave) test."]))
    return W, H, "\n".join(o)


# --------------------------------------------------------- exponentials
def exponentials():
    W, H = 1400, 860
    o = [title(W, "EXPONENTIAL PROCESSES AND TIME CONSTANTS", "τ = time the process would take if it continued at its initial rate")]
    for i, (name, fn, col, marks, eq) in enumerate((
            ("Wash-out (exponential decay)", lambda t: 100 * E(-t), BLUE, ((1, 37), (2, 13.5), (3, 5)), "y = y₀·e^(−t/τ)"),
            ("Wash-in (exponential rise)", lambda t: 100 * (1 - E(-t)), RED, ((1, 63), (2, 86.5), (3, 95)), "y = y∞·(1 − e^(−t/τ))"))):
        g = Graph(130 + i * 680, 640, 520, 460, (0, 4.2), (0, 100))
        o.append(text(g.x0 + 260, 140, name, size=22, fill=col, anchor="middle"))
        o.append(g.axes("Time (time constants, τ)", "% of change", xticks=[(1, "1τ"), (2, "2τ"), (3, "3τ"), (4, "4τ")],
                        yticks=[0, 25, 50, 75, 100]))
        o.append(g.curve(fn, 0, 4.2, col))
        for t, v in marks:
            o.append(g.hline(v, 0, t))
            o.append(g.vline(t, 0, v))
            o.append(g.dot(t, v, col))
            o.append(g.label(t, v, f"{v:g}%", size=17, dx=10, dy=-10 if i else -8))
        # initial-rate tangent
        if i == 0:
            o.append(g.curve(lambda t: 100 * (1 - t), 0, 1, "#111", w=2.2, dash="8 6"))
        else:
            o.append(g.curve(lambda t: 100 * t, 0, 1, "#111", w=2.2, dash="8 6"))
        o.append(g.label(2.4, 70 if i == 0 else 35, eq, size=19))
    o.append(note(W / 2, 760, ["τ = 1 / k;  t½ = 0.693 τ.  After 3τ the process is 95% complete; after 5τ, > 99%.",
                               "For a container: τ = volume / flow (e.g. FRC / alveolar ventilation for preoxygenation or N₂ wash-out).",
                               "Other examples: drug elimination, capacitor discharge (τ = RC), volatile wash-in to a breathing system."],
                  anchor="middle"))
    return W, H, "\n".join(o)


# ------------------------------------------------------ Wheatstone bridge
def resistor(x1, y1, x2, y2, n=6, amp=12, col="#111", w=3):
    """Zig-zag resistor between two points (with leads)."""
    dx, dy = x2 - x1, y2 - y1
    Ln = math.hypot(dx, dy)
    ux, uy = dx / Ln, dy / Ln
    px_, py_ = -uy, ux
    a, b = 0.32, 0.68
    pts = [(x1, y1), (x1 + dx * a, y1 + dy * a)]
    for k in range(1, 2 * n):
        f = a + (b - a) * k / (2 * n)
        s = amp if k % 2 else -amp
        pts.append((x1 + dx * f + px_ * s, y1 + dy * f + py_ * s))
    pts += [(x1 + dx * b, y1 + dy * b), (x2, y2)]
    return pathd("M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts), col, w)


def wheatstone():
    W, H = 1200, 900
    o = [title(W, "WHEATSTONE BRIDGE", "Measures an unknown resistance: basis of strain-gauge transducers")]
    T, Lf, R, B = (600, 170), (330, 440), (870, 440), (600, 710)
    o.append(resistor(*Lf, *T))
    o.append(resistor(*T, *R))
    o.append(resistor(*Lf, *B))
    o.append(resistor(*B, *R, col=RED, w=3.5))
    o.append(line(B[0] + 60, 590, B[0] + 215, 560, col=RED, w=2.5, marker="ar"))  # variable-resistor arrow
    for p in (T, Lf, R, B):
        o.append(circle(*p, 7, fill="#111", stroke="#111", sw=1))
    o.append(text(430, 280, "R1", size=24, anchor="middle"))
    o.append(text(770, 280, "R2", size=24, anchor="middle"))
    o.append(text(430, 625, "R3", size=24, anchor="middle"))
    o.append(text(800, 625, "Rx", size=24, fill=RED, anchor="middle"))
    o.append(note(800, 650, ["unknown / sensing", "(strain gauge, thermistor)"], size=16, col=RED))
    # galvanometer across T-B
    o.append(line(T[0], T[1], T[0], 395, w=3))
    o.append(line(B[0], B[1], B[0], 485, w=3))
    o.append(circle(600, 440, 44, fill="#fff", stroke="#111", sw=3))
    o.append(text(600, 450, "G", size=30, anchor="middle"))
    o.append(line(575, 465, 628, 410, col=BLUE, w=2.5, marker="ar"))
    o.append(text(665, 448, "Galvanometer", size=17, weight="600"))
    # battery
    o.append(pathd(f"M{Lf[0]},{Lf[1]} L180,440 L180,800 L560,800", "#111", 3))
    o.append(pathd(f"M{R[0]},{R[1]} L1020,440 L1020,800 L640,800", "#111", 3))
    o.append(line(585, 770, 585, 830, w=4))
    o.append(line(615, 782, 615, 818, w=7))
    o.append(line(560, 800, 585, 800, w=3))
    o.append(line(615, 800, 640, 800, w=3))
    o.append(text(600, 860, "Power supply (DC)", size=18, anchor="middle"))
    o.append(boxlabel(1010, 200, 330, 120, ["Balanced (G reads zero) when", "R1 / R2 = R3 / Rx"], fill="#eef2ff",
                      size=19))
    o.append(note(40, 160, ["Pressure transducer: the diaphragm", "stretches strain gauges, changing", "their resistance → bridge",
                            "imbalance ∝ pressure.", "", "Using 4 active gauges increases", "sensitivity and compensates", "for temperature."],
                  size=16, col="#333"))
    return W, H, "\n".join(o)


# ---------------------------------------------------- plenum vaporiser
def vaporiser():
    W, H = 1300, 900
    o = [title(W, "PLENUM VAPORISER", "Variable-bypass, temperature-compensated (e.g. Tec 5)")]
    o.append(rect(200, 170, 900, 560, fill="#f8fafc", stroke="#111", sw=4, rx=16))
    # inlet / outlet
    o.append(line(60, 260, 200, 260, w=6, col=BLUE, marker="ars"))
    o.append(text(60, 240, "Fresh gas in", size=19))
    o.append(line(1100, 260, 1250, 260, w=6, col=PURPLE, marker="ars"))
    o.append(text(1110, 240, "Gas + vapour out", size=19))
    # splitting point and bypass channel
    o.append(pathd("M200,260 L420,260", BLUE, 6))
    o.append(pathd("M420,260 L1100,260", BLUE, 5, marker=None))
    o.append(text(640, 245, "Bypass channel (most of the gas)", size=17, fill=BLUE, anchor="middle"))
    # bimetallic strip on bypass
    o.append(rect(860, 230, 70, 60, fill="#fde68a", stroke="#111", sw=2))
    o.append(note(895, 320, ["Bimetallic strip /", "expansion valve"], size=14.5, anchor="middle", col="#7c5a00"))
    # vaporising chamber
    o.append(rect(300, 380, 700, 300, fill="#fff", stroke="#111", sw=3, rx=8))
    o.append(rect(303, 560, 694, 117, fill="#bfdbfe", stroke="none", sw=0, rx=6))
    o.append(text(650, 650, "Liquid anaesthetic agent", size=19, fill="#1e3a8a", anchor="middle"))
    for x in range(360, 1000, 70):
        o.append(rect(x, 466, 14, 160, fill="#e5e7eb", stroke="#6b7280", sw=1.5))
    o.append(text(650, 435, "Wicks: large surface area → fully saturated vapour (SVP)", size=17, anchor="middle"))
    o.append(rect(305, 470, 690, 60, fill="#f5d0fe", stroke="none", sw=0))
    o.append(text(650, 508, "Saturated vapour", size=19, fill=PURPLE, anchor="middle"))
    # flow into chamber and out via control dial
    o.append(pathd("M420,260 L420,376", BLUE, 5, marker="ars"))
    o.append(text(410, 335, "Splitting valve", size=16, anchor="end"))
    o.append(pathd("M1060,300 L1060,268", PURPLE, 5, marker="ars"))
    o.append(pathd("M980,420 L1060,420 L1060,380", PURPLE, 5))
    o.append(circle(1060, 330, 28, fill="#fff", stroke="#111", sw=3))
    o.append(text(1060, 338, "%", size=22, anchor="middle"))
    o.append(note(1110, 360, ["Control dial:", "variable orifice", "sets splitting ratio"], size=15, col="#333"))
    o.append(note(200, 770, ["Output concentration depends on the splitting ratio and the agent's SVP (agent-specific calibration).",
                             "Temperature compensation: as the agent cools (latent heat of vaporisation), the bimetallic strip narrows the bypass",
                             "so more gas passes through the chamber. Heat sink (copper/metal mass) limits cooling. Out-of-circuit, high resistance.",
                             "Desflurane (SVP 89 kPa, boils at 22.8 °C) needs a heated, pressurised vaporiser (Tec 6) instead."], size=16))
    return W, H, "\n".join(o)


# ----------------------------------------------------------- rotameter
def rotameter():
    W, H = 1200, 1030
    o = [title(W, "ROTAMETER (VARIABLE-ORIFICE FLOWMETER)", "Constant pressure drop, variable orifice")]
    cx, top, bot = 420, 150, 800
    o.append(poly([(cx - 30, bot), (cx + 30, bot), (cx + 62, top), (cx - 62, top)], fill="#f0f9ff", stroke="#111", sw=3))
    for i in range(11):
        y = bot - 40 - i * 58
        o.append(line(cx + 70, y, cx + 90, y, w=2))
        o.append(text(cx + 100, y + 6, f"{i}", size=16, weight="600"))
    o.append(text(cx + 130, top - 10, "L/min", size=16, weight="600"))
    # bobbin
    by = 470
    o.append(poly([(cx - 40, by), (cx + 40, by), (cx + 16, by + 50), (cx - 16, by + 50)], fill="#fbbf24", stroke="#111", sw=2.5))
    for dx in (-22, -6, 10, 26):
        o.append(line(cx + dx, by + 2, cx + dx - 8, by + 14, col="#7c5a00", w=2))
    o.append(circle(cx, by + 22, 4, fill="#111", stroke="#111", sw=1))
    o.append(line(cx - 120, by, cx - 45, by, col=RED, w=2.5, marker="ar"))
    o.append(text(cx - 125, by + 6, "Read at top of bobbin", size=17, fill=RED, anchor="end"))
    o.append(text(cx - 125, by + 28, "(ball: read at centre)", size=15, weight="600", fill=RED, anchor="end"))
    # gas flow arrows
    for y in (720, 600):
        o.append(line(cx, y + 40, cx, y, col=BLUE, w=3, marker="ar"))
    o.append(line(cx - 50, 420, cx - 56, 330, col=BLUE, w=3, marker="ar"))
    o.append(line(cx + 50, 420, cx + 56, 330, col=BLUE, w=3, marker="ar"))
    # needle valve
    o.append(rect(cx - 50, bot, 100, 60, fill="#e5e7eb", stroke="#111", sw=3))
    o.append(line(cx - 160, bot + 30, cx - 50, bot + 30, w=8, col="#555"))
    o.append(circle(cx - 175, bot + 30, 26, fill="#fff", stroke="#111", sw=3))
    o.append(text(cx - 175, bot + 100, "Needle valve", size=17, anchor="middle"))
    o.append(line(cx, 940, cx, bot + 64, col=BLUE, w=5, marker="ar"))
    o.append(text(cx + 14, 940, "Gas from regulator", size=17, fill=BLUE))
    # annotations
    o.append(label(820, 170, "Tapered glass tube", ["Wider at the top: the annular gap", "(orifice) grows as bobbin rises"],
                   (cx + 60, 207), "R", "#333"))
    o.append(label(820, 460, "Bobbin (rotating)", ["Flutes make it spin: shows it", "is not sticking; stays central"],
                   (cx + 40, by + 8), "R", "#333"))
    o.append(label(820, 700, "LOW flow", ["Gap long and narrow (tube-like)", "→ laminar → depends on VISCOSITY"],
                   (cx + 32, 740), "R", BLUE))
    o.append(label(820, 300, "HIGH flow", ["Gap short and wide (orifice)", "→ turbulent → depends on DENSITY"],
                   (cx + 57, 270), "R", RED))
    o.append(note(60, 985, ["Pressure across the bobbin is constant (= bobbin weight / area). Calibrated for one gas at 20 °C and 101.3 kPa.",
                            "Errors: static, dirt, tube not vertical. O₂ enters last (downstream) on the manifold."], size=15))
    return W, H, "\n".join(o)


# ------------------------------------------------------------- Venturi
def venturi():
    W, H = 1300, 860
    o = [title(W, "BERNOULLI PRINCIPLE AND THE VENTURI EFFECT", "P + ½ρv² = constant along a streamline")]
    tube_t = "M100,360 L470,360 C560,360 580,440 650,440 C720,440 760,360 860,360 L1200,360"
    tube_b = "M100,620 L470,620 C560,620 580,540 650,540 C720,540 760,620 860,620 L1200,620"
    fill = ("M100,360 L470,360 C560,360 580,440 650,440 C720,440 760,360 860,360 L1200,360 L1200,620 "
            "L860,620 C760,620 720,540 650,540 C580,540 560,620 470,620 L100,620 Z")
    o.append(pathd(fill, "none", 0, fill="#e0f2fe"))
    o.append(pathd(tube_t, "#111", 5))
    o.append(pathd(tube_b, "#111", 5))
    # flow arrows: short at wide parts, long at throat
    for x, l in ((150, 70), (300, 70), (590, 130), (950, 90), (1080, 70)):
        o.append(line(x, 490, x + l, 490, col=BLUE, w=4, marker="ars"))
    o.append(text(220, 470, "Low velocity", size=17, fill=BLUE, anchor="middle"))
    o.append(text(655, 470, "High velocity", size=17, fill=BLUE, anchor="middle"))
    # manometer tubes
    for x, h, lab in ((260, 190, "High P"), (650, 60, "Low P"), (1030, 160, "P recovers")):
        base = 360 if x != 650 else 440
        o.append(rect(x - 14, base - 230, 28, 230, fill="#fff", stroke="#111", sw=2.5))
        o.append(rect(x - 12, base - h, 24, h, fill="#60a5fa", stroke="none", sw=0))
        o.append(text(x, base - 245, lab, size=17, anchor="middle"))
    # entrainment port
    o.append(pathd("M630,540 L630,720 M670,540 L670,720", "#111", 4))
    o.append(rect(633, 540, 34, 182, fill="#e0f2fe", stroke="none", sw=0))
    for x in (590, 650, 710):
        o.append(line(x, 790, 650 + (x - 650) * 0.25, 680, col=GREEN, w=3.5, marker="ars"))
    o.append(text(650, 815, "Entrained gas (e.g. room air)", size=18, fill=GREEN, anchor="middle"))
    o.append(note(60, 690, ["At the constriction, velocity rises", "so pressure falls (energy conserved):", "gas is drawn in through", "a side port."], size=16, col="#333"))
    o.append(note(900, 690, ["Uses: fixed-performance (Venturi) O₂", "masks, nebulisers, suction,", "Sanders jet injector."], size=16, col="#333"))
    return W, H, "\n".join(o)


# --------------------------------------------------- Severinghaus electrode
def severinghaus():
    W, H = 1300, 960
    o = [title(W, "SEVERINGHAUS CO₂ ELECTRODE", "A pH electrode measuring the pH change that CO₂ causes in a bicarbonate solution")]
    cx = 560
    o.append(rect(cx - 230, 140, 460, 560, fill="#f1f5f9", stroke="#111", sw=4, rx=20))   # outer housing
    o.append(rect(cx - 200, 170, 400, 520, fill="#dbeafe", stroke="#111", sw=2, rx=14))  # electrolyte
    o.append(text(cx - 120, 300, ["NaHCO₃", "electrolyte"], size=17, fill="#1e3a8a", anchor="middle", lh=20))
    # glass pH electrode
    o.append(pathd(f"M{cx - 50},150 L{cx - 50},600 C{cx - 50},660 {cx + 50},660 {cx + 50},600 L{cx + 50},150",
                   "#111", 3, fill="#fff"))
    o.append(pathd(f"M{cx - 50},590 C{cx - 50},660 {cx + 50},660 {cx + 50},590", PURPLE, 6))
    o.append(line(cx, 120, cx, 600, col="#9ca3af", w=5))
    o.append(text(cx, 112, "pH-sensitive glass electrode", size=17, anchor="middle"))
    # reference electrode
    o.append(line(cx + 130, 120, cx + 130, 560, col="#9ca3af", w=8))
    o.append(rect(cx + 118, 520, 24, 60, fill="#cbd5e1", stroke="#111", sw=2))
    # membrane + spacer
    o.append(rect(cx - 200, 690, 400, 10, fill="#fbbf24", stroke="#111", sw=1.5))
    o.append(rect(cx - 200, 676, 400, 12, fill="#e5e7eb", stroke="#999", sw=1, extra=' stroke-dasharray="4 3"'))
    # sample chamber
    o.append(rect(cx - 230, 705, 460, 70, fill="#fecaca", stroke="#111", sw=3, rx=6))
    o.append(text(cx, 748, "Blood sample", size=19, fill="#991b1b", anchor="middle"))
    for x in (cx - 120, cx, cx + 120):
        o.append(line(x, 735, x, 698, col=RED, w=3, marker="ar"))
    # water jacket
    o.append(text(cx, 805, "Maintained at 37 °C (water jacket)", size=17, weight="600", anchor="middle"))
    L, R = 280, 840
    o.append(label(R, 250, "Ag/AgCl reference electrode", [], (cx + 140, 300), "R", "#333"))
    o.append(label(R, 380, "Glass bulb", ["Senses [H⁺] in the thin", "electrolyte film"], (cx + 46, 628), "R", PURPLE))
    o.append(label(R, 520, "Nylon spacer", ["Holds a thin film of", "electrolyte against the glass"], (cx + 190, 682), "R", "#333"))
    o.append(label(R, 650, "CO₂-permeable membrane", ["PTFE (Teflon) or silicone:", "CO₂ passes, H⁺ does not"], (cx + 205, 695), "R", "#a16207"))
    o.append(boxlabel(cx, 880, 760, 80, ["CO₂ + H₂O ⇌ H₂CO₃ ⇌ H⁺ + HCO₃⁻",
                                         "ΔpH ∝ log PCO₂ · slow response (2–3 min) · calibrate with 2 known CO₂ mixtures"],
                      fill="#eef2ff", size=17))
    return W, H, "\n".join(o)


# ------------------------------------------------- infrared gas analyser
def infrared():
    W, H = 1300, 820
    o = [title(W, "INFRARED GAS ANALYSER", "CO₂ absorbs infrared light at 4.26 μm (Beer–Lambert law)")]
    y = 380
    # source
    o.append(rect(70, y - 60, 120, 120, fill="#fee2e2", stroke="#111", sw=3, rx=10))
    o.append(text(130, y + 6, "IR source", size=18, anchor="middle"))
    o.append(note(130, y + 90, ["Heated", "filament"], size=15, anchor="middle"))
    # chopper wheel
    o.append(circle(290, y, 75, fill="#e5e7eb", stroke="#111", sw=3))
    for a in range(0, 360, 90):
        r = math.radians(a)
        o.append(pathd(f"M290,{y} L{290 + 75 * math.cos(r):.1f},{y + 75 * math.sin(r):.1f} "
                       f"A75,75 0 0,1 {290 + 75 * math.cos(r + math.pi / 4):.1f},{y + 75 * math.sin(r + math.pi / 4):.1f} Z",
                       "#111", 1.5, fill="#6b7280"))
    o.append(text(290, y + 105, "Chopper wheel", size=17, anchor="middle"))
    # cells
    o.append(rect(420, y - 130, 360, 100, fill="#fef9c3", stroke="#111", sw=3, rx=8))
    o.append(text(600, y - 72, "Sample chamber", size=19, anchor="middle"))
    o.append(rect(420, y + 30, 360, 100, fill="#f1f5f9", stroke="#111", sw=3, rx=8))
    o.append(text(600, y + 88, "Reference chamber (CO₂-free)", size=18, anchor="middle"))
    o.append(line(470, y - 190, 470, y - 135, col=GREEN, w=3.5, marker="ar"))
    o.append(line(730, y - 135, 730, y - 190, col=GREEN, w=3.5, marker="ar"))
    o.append(text(600, y - 168, "Sampled gas in → out", size=17, fill=GREEN, anchor="middle"))
    # beams
    for yy in (y - 80, y + 80):
        o.append(line(190, y, 400, yy, col=RED, w=3, dash="10 6"))
        o.append(line(780, yy, 900, y, col=RED, w=3, dash="10 6"))
    # filter + detector
    o.append(rect(900, y - 70, 24, 140, fill="#c4b5fd", stroke="#111", sw=2))
    o.append(note(912, y + 100, ["4.26 μm", "filter"], size=15, anchor="middle"))
    o.append(rect(950, y - 60, 120, 120, fill="#dcfce7", stroke="#111", sw=3, rx=10))
    o.append(text(1010, y + 6, "Detector", size=18, anchor="middle"))
    o.append(note(1010, y + 90, ["Photodetector", "(lead selenide)"], size=15, anchor="middle"))
    o.append(line(1070, y, 1140, y, w=3, marker="ar"))
    o.append(rect(1145, y - 40, 110, 80, fill="#fff", stroke="#111", sw=3, rx=8))
    o.append(text(1200, y + 6, "Display", size=17, anchor="middle"))
    o.append(note(70, 640, ["More CO₂ in the sample → more IR absorbed → less reaches the detector. The chopper alternates sample, reference",
                            "and dark signals so drift can be corrected. Response time < 100 ms (main-stream) to ~200 ms plus transit (side-stream).",
                            "Collision broadening: N₂O and O₂ widen CO₂'s absorption band, so the reading needs correction.",
                            "Side-stream: ~150–200 ml/min sampled (return to circuit or scavenge). Main-stream: sensor at the airway, heavier, no delay.",
                            "Other agents absorb at different wavelengths (volatiles ~3.3 or 8–12 μm, N₂O 3.9 μm); O₂ does not absorb IR."], size=15.5))
    return W, H, "\n".join(o)


# ------------------------------------------------------ pneumotachograph
def pneumotach():
    W, H = 1200, 780
    o = [title(W, "PNEUMOTACHOGRAPH (FLEISCH)", "Flow measured from the pressure drop across a known laminar resistance")]
    y1, y2 = 380, 540
    o.append(rect(80, y1, 1040, y2 - y1, fill="#f0f9ff", stroke="#111", sw=4, rx=6))
    # resistance element: bundle of fine tubes
    o.append(rect(480, y1 + 4, 240, y2 - y1 - 8, fill="#fff", stroke="#111", sw=2))
    for k in range(1, 12):
        yy = y1 + k * (y2 - y1) / 12
        o.append(line(484, yy, 716, yy, col="#6b7280", w=2))
    o.append(text(600, y2 + 32, "Resistance: parallel fine tubes (or mesh)", size=17, anchor="middle"))
    o.append(text(600, y2 + 54, "keeps flow LAMINAR → ΔP ∝ flow (Hagen–Poiseuille)", size=17, fill=BLUE, anchor="middle"))
    for x in (160, 300, 820, 960):
        o.append(line(x, (y1 + y2) / 2, x + 80, (y1 + y2) / 2, col=BLUE, w=4, marker="ar"))
    o.append(text(110, y1 - 14, "Gas flow →", size=18, fill=BLUE))
    # pressure ports
    for x in (420, 780):
        o.append(rect(x - 10, 230, 20, y1 - 230, fill="#fff", stroke="#111", sw=2.5))
    o.append(pathd("M420,230 L420,190 L540,190", "#111", 3))
    o.append(pathd("M780,230 L780,190 L660,190", "#111", 3))
    o.append(boxlabel(600, 175, 160, 80, ["Differential", "transducer"], fill="#fef3c7", size=17))
    o.append(text(405, 300, "P1", size=20, anchor="end", fill=RED))
    o.append(text(800, 300, "P2", size=20, fill=RED))
    o.append(line(690, 175, 860, 175, w=3, marker="ar"))
    o.append(text(870, 182, "Flow = ΔP / R", size=20))
    o.append(note(80, 640, ["Integrating flow over time gives volume (spirometry, ventilator loops).",
                            "Heated to prevent condensation (water droplets would change resistance).",
                            "Calibrated for gas viscosity; accuracy falls if flow becomes turbulent at high flows."], size=16))
    return W, H, "\n".join(o)


# ------------------------------------------------------ Nitrous oxide isotherms
def _vdw(v, T):
    """Reduced van der Waals equation: P/Pc as a function of V/Vc and T/Tc."""
    return 8 * T / (3 * v - 1) - 3 / v ** 2


def _vdw_sat(T):
    """Maxwell equal-area construction: (Psat, v_liquid, v_vapour) in reduced units."""
    grid = [0.34 + 0.0005 * i for i in range(3320)]
    while grid[-1] < 300:
        grid.append(grid[-1] * 1.002)

    def roots(P):
        r, prev = [], _vdw(grid[0], T) - P
        for v in grid[1:]:
            cur = _vdw(v, T) - P
            if prev * cur < 0:
                r.append(v)
            prev = cur
        return r
    lo, hi = 1e-4, 1.0
    for _ in range(40):
        P = (lo + hi) / 2
        r = roots(P)
        if len(r) < 3:
            if r and r[0] < 1:
                hi = P
            else:
                lo = P
            continue
        a, b = r[0], r[-1]
        n = 2000
        h = (b - a) / n
        area = sum((_vdw(a + h * (i + .5), T) - P) * h for i in range(n))
        lo, hi = (P, hi) if area > 0 else (lo, P)
    return P, r[0], r[-1]


def n2o_isotherms():
    W, H = 1400, 960
    PC = 72.5                       # critical pressure, bar
    T20 = 0.922                     # reduced temperature whose van der Waals SVP is 52 bar (schematic 20 °C)
    XMIN, XMAX, YMAX = 0.36, 4.6, 110
    g = Graph(150, 780, 930, 620, (XMIN, XMAX), (0, YMAX))
    o = [title(W, "NITROUS OXIDE ISOTHERMS", "Critical temperature 36.5 °C  ·  critical pressure 72.5 bar")]

    def iso(T):
        """Isotherm points (V, bar), with the flat Maxwell line below Tc, clipped to the plot."""
        flat = _vdw_sat(T) if T < 1 else None
        pts = []
        for i in range(900):
            v = XMIN + 0.01 + (XMAX - XMIN - 0.01) * i / 899
            P = flat[0] if flat and flat[1] < v < flat[2] else _vdw(v, T)
            if P * PC <= YMAX:
                pts.append((v, P * PC))
        return pts

    # saturation dome (stop the vapour side where it leaves the plot)
    temps = sorted({0.5 + 0.4999 * (i / 70) ** 0.5 for i in range(71)} | {T20})
    sat = [_vdw_sat(T) for T in temps]
    left = [(vl, P * PC) for P, vl, vv in sat]
    right = [(vv, P * PC) for P, vl, vv in sat if vv <= XMAX]
    crit = (1.0, PC)
    dome = left + [crit] + right[::-1]
    tc = iso(1.0)

    # regions: vapour is the background; then liquid, gas and the two-phase dome
    o.append(g.pts([(XMIN, 0), (XMAX, 0), (XMAX, YMAX), (XMIN, YMAX)], col="none", w=0, fill="#fdf3c4", close=True))
    liq = [(XMIN, 0), (left[0][0], 0)] + left + [crit] + [q for q in tc if q[0] <= 1.0][::-1] + [(tc[0][0], YMAX), (XMIN, YMAX)]
    o.append(g.pts(liq, col="none", w=0, fill="#cfe0ff", close=True))
    o.append(g.pts([(tc[0][0], YMAX)] + tc + [(XMAX, YMAX)], col="none", w=0, fill="#e6e6ea", close=True))
    o.append(g.pts([(left[0][0], 0)] + dome + [(XMAX, right[0][1]), (XMAX, 0)], col="none", w=0, fill="#d4f0d0", close=True))
    o.append(g.pts([(left[0][0], 0)] + dome, col="#555", w=3, dash="10 7"))

    # isotherms
    iso_set = ((1.044, "50 °C: gas, never liquefies", RED), (1.0, "36.5 °C: critical isotherm", ORANGE),
               (T20, "20 °C: liquid + vapour (cylinder)", BLUE))
    for T, _lab, col in iso_set:
        o.append(g.pts(iso(T), col=col, w=5))

    # critical point and 20 °C SVP
    P20, vl20, vv20 = _vdw_sat(T20)
    o.append(g.hline(PC, XMIN, 1.0, col="#111", w=2))
    o.append(g.hline(P20 * PC, XMIN, vl20, col="#111", w=2))
    o.append(g.dot(*crit, col=ORANGE, r=9))
    o.append(g.dot(vl20, P20 * PC, col=BLUE, r=7))
    o.append(g.dot(vv20, P20 * PC, col=BLUE, r=7))
    o.append(g.label(XMIN, PC, "72.5", size=17, anchor="end", dx=-14, dy=6))
    o.append(g.label(XMIN, P20 * PC, "52", size=17, anchor="end", dx=-14, dy=6))

    # region names
    o.append(g.label(2.75, 101, "GAS", size=30, anchor="middle"))
    o.append(g.label(2.75, 94, "above the critical temperature: cannot be liquefied by pressure", size=17,
                     weight="600", anchor="middle", col="#444"))
    o.append(g.label(0.7, 47, ["Flat line = SVP: liquid and vapour in", "equilibrium, so pressure is set by", "temperature, not by volume"],
                     size=16, weight="700", anchor="start", col=BLUE, lh=19))
    X, Y = g.px(0.45, 30)
    o.append(f'<g transform="rotate(-90 {X:.1f} {Y:.1f})">' + text(X, Y + 9, "LIQUID", size=26, anchor="middle") + "</g>")
    o.append(g.label(2.0, 14, ["LIQUID + VAPOUR"], size=26, anchor="middle"))
    o.append(g.label(2.95, 48, "VAPOUR", size=22, anchor="middle"))

    # legend (right margin)
    lx, ly = 1130, 170
    o.append(text(lx, ly, "Isotherms", size=21))
    for i, (_T, lab, col) in enumerate(iso_set):
        y = ly + 34 + i * 34
        o.append(line(lx, y - 7, lx + 40, y - 7, col=col, w=5))
        o.append(text(lx + 52, y, lab.split(":")[0] + (" (critical)" if col == ORANGE else ""), size=19, fill=col))

    # callouts
    o.append(label(1130, 330, "Critical point", ["Liquid and vapour", "become identical"],
                   g.px(*crit), "R", ORANGE, curve=0.04))

    o.append(g.axes("Volume", "Pressure (bar)", yticks=[0, 20, 40, 60, 80, 100], arrows=True))
    o.append(note(150, 872, [
        "A N₂O cylinder at room temperature is below 36.5 °C, so it holds liquid + vapour: the gauge reads SVP (≈ 52 bar at 20 °C), not contents.",
        "Pressure stays constant until the liquid is used up, so contents are judged by weight. Filling ratio 0.75 (0.67 in hot climates).",
        "O₂ (critical temperature −118 °C) is a gas in its cylinder, so its pressure falls in proportion to the contents."], size=17))
    return W, H, "\n".join(o)


DIAGRAMS = {
    "capnography": capnography,
    "damping": damping,
    "exponentials": exponentials,
    "wheatstone_bridge": wheatstone,
    "plenum_vaporiser": vaporiser,
    "rotameter": rotameter,
    "venturi_bernoulli": venturi,
    "severinghaus_electrode": severinghaus,
    "infrared_analyser": infrared,
    "pneumotachograph": pneumotach,
    "n2o_isotherms": n2o_isotherms,
}
