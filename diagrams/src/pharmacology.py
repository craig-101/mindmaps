"""Pharmacology diagrams."""
import math
from common import *

E = math.exp
L10 = math.log10


# ---------------------------------------------------- IV bolus decay
def iv_bolus():
    W, H = 1400, 880
    o = [title(W, "PLASMA CONCENTRATION AFTER AN IV BOLUS", "First-order (exponential) elimination: linear and semi-log plots")]
    # left: mono-exponential with half-lives
    g = Graph(120, 700, 500, 500, (0, 10), (0, 100))
    o.append(g.axes("", "Plasma concentration (%)", yticks=[0, 25, 50, 75, 100]))
    o.append(text(g.x0 + g.w + 20, g.y0 + 32, "Time", size=20, anchor="end"))
    k = math.log(2) / 2.0
    o.append(g.curve(lambda t: 100 * E(-k * t), 0, 10, BLUE))
    for i, c in enumerate((50, 25, 12.5)):
        t = 2.0 * (i + 1)
        o.append(g.hline(c, 0, t))
        o.append(g.vline(t, 0, c))
        o.append(g.dot(t, c, BLUE))
    for i in range(3):
        a, b = g.px(2.0 * i, 0)[0], g.px(2.0 * (i + 1), 0)[0]
        o.append(f'<line x1="{a + 3}" y1="725" x2="{b - 3}" y2="725" stroke="#111" stroke-width="1.8" '
                 f'marker-start="url(#ar)" marker-end="url(#ar)"/>')
        o.append(text((a + b) / 2, 750, "t½", size=17, anchor="middle")) if i < 2 else o.append(text((a + b) / 2 - 20, 750, "t½", size=17, anchor="middle"))
    o.append(g.label(4.6, 82, ["C = C₀·e^(−kt)", "Equal fractions lost", "in equal times"], size=18, lh=22))
    o.append(note(120, 805, ["t½ = 0.693 / k   ·   k = CL / Vd", "~5 half-lives to eliminate (97%)", "or reach steady state"], size=16))

    # right: biexponential semi-log
    g2 = Graph(800, 700, 520, 500, (0, 20), (0, 2))
    A, a, B, b = 70, 0.9, 30, 0.12
    o.append(g2.axes("Time", "Plasma concentration (log scale)", yticks=[(0, "1"), (1, "10"), (2, "100")]))
    o.append(g2.curve(lambda t: L10(B * E(-b * t)), 0, 20, GREY, w=3, dash="10 7"))
    o.append(g2.curve(lambda t: L10(A * E(-a * t)), 0, 3.6, ORANGE, w=3, dash="10 7"))
    o.append(g2.curve(lambda t: L10(A * E(-a * t) + B * E(-b * t)), 0, 20, BLUE))
    o.append(g2.dot(0, L10(A + B), BLUE))
    o.append(g2.dot(0, L10(B), GREY))
    o.append(g2.dot(0, L10(A), ORANGE))
    o.append(g2.label(0, L10(B), "B", size=18, dx=-28, dy=6))
    o.append(g2.label(0, L10(A), "A", size=18, dx=-28, dy=6, col=ORANGE))
    o.append(g2.label(1.6, 1.86, ["Distribution", "phase (α)"], size=18, lh=21, col=ORANGE))
    o.append(g2.label(11, 0.98, ["Elimination phase (β)", "slope = −β"], size=18, lh=21))
    o.append(g2.label(3.2, 0.25, ["Rapid phase = A·e^(−αt)", "(residuals: curve minus", "back-extrapolated β line)"],
                      size=15, lh=18, col=ORANGE, weight="700"))
    o.append(note(800, 805, ["C = A·e^(−αt) + B·e^(−βt)   (two-compartment model)",
                             "Back-extrapolating the β line gives B; t½β = 0.693 / β"], size=16))
    return W, H, "\n".join(o)


# --------------------------------------------- three-compartment model
def three_compartment():
    W, H = 1300, 900
    o = [title(W, "THREE-COMPARTMENT PHARMACOKINETIC MODEL", "Basis of target-controlled infusion (TCI) models")]

    def tank(cx, top, w, h, lvl, name, sub, col):
        out = [rect(cx - w / 2, top, w, h, fill="#fff", stroke="#111", sw=3, rx=6),
               rect(cx - w / 2 + 2, top + h * (1 - lvl), w - 4, h * lvl - 2, fill=col, stroke="none", sw=0, rx=4)]
        out.append(text(cx, top + h + 34, name, size=21, anchor="middle"))
        out.append(note(cx, top + h + 58, sub, size=16, anchor="middle", col="#444"))
        return "\n".join(out)

    v1 = (650, 300, 220, 200)
    v2 = (300, 300, 210, 200)
    v3 = (1030, 270, 300, 230)
    o.append(tank(v2[0], v2[1], v2[2], v2[3], 0.55, "V2: rapidly equilibrating", ["Vessel-rich tissue, muscle"], "#bfdbfe"))
    o.append(tank(v1[0], v1[1], v1[2], v1[3], 0.7, "V1: central compartment", ["Plasma (+ brain, heart)", "Drug given and removed here"], "#fecaca"))
    o.append(tank(v3[0], v3[1], v3[2], v3[3], 0.35, "V3: slowly equilibrating", ["Fat (vessel-poor)"], "#fde68a"))
    # arrows between
    yA, yB = 370, 430
    o.append(line(v2[0] + 110, yA, v1[0] - 115, yA, col=BLUE, w=3.5, marker="ar"))
    o.append(line(v1[0] - 115, yB, v2[0] + 110, yB, col=BLUE, w=3.5, marker="ar"))
    o.append(text(475, yA - 12, "k21", size=20, fill=BLUE, anchor="middle"))
    o.append(text(475, yB + 30, "k12", size=20, fill=BLUE, anchor="middle"))
    o.append(line(v1[0] + 115, yB, v3[0] - 155, yB, col=ORANGE, w=3.5, marker="ar"))
    o.append(line(v3[0] - 155, yA, v1[0] + 115, yA, col=ORANGE, w=3.5, marker="ar"))
    o.append(text(822, yA - 12, "k31", size=20, fill=ORANGE, anchor="middle"))
    o.append(text(822, yB + 30, "k13", size=20, fill=ORANGE, anchor="middle"))
    # input and elimination
    o.append(line(v1[0], 175, v1[0], 292, col="#111", w=4, marker="ar"))
    o.append(text(v1[0], 165, "Drug input (bolus / infusion)", size=19, anchor="middle"))
    o.append(line(v1[0] + 98, 505, v1[0] + 160, 610, col=RED, w=4, marker="ar"))
    o.append(text(v1[0] + 172, 618, "k10", size=20, fill=RED))
    o.append(text(v1[0] + 172, 640, "elimination", size=16, weight="600", fill=RED))
    # effect site
    es = (v1[0] + 170, 200)
    o.append(circle(*es, 34, fill="#e9d5ff", stroke="#111", sw=2.5))
    o.append(text(es[0], es[1] + 6, "Ce", size=19, anchor="middle"))
    o.append(pathd(f"M{v1[0] + 95},{v1[1]} Q{es[0] - 30},{es[1] + 60} {es[0] - 22},{es[1] + 28}", PURPLE, 3, marker="ar"))
    o.append(text(es[0] + 46, es[1] - 4, "Effect site", size=18, fill=PURPLE))
    o.append(note(es[0] + 46, es[1] + 18, ["Negligible volume; equilibrates", "with V1 by ke0"], size=15, col=PURPLE))

    tbl = [["Marsh (propofol)", "per min"], ["V1", "0.228 L/kg"], ["k10", "0.119"], ["k12 / k21", "0.112 / 0.055"],
           ["k13 / k31", "0.042 / 0.0033"], ["ke0", "0.26"]]
    x0, y0 = 60, 640
    for i, (a_, b_) in enumerate(tbl):
        y = y0 + i * 28
        o.append(text(x0, y, a_, size=17, weight="bold" if i == 0 else "600", fill=TITLE if i == 0 else "#111"))
        o.append(text(x0 + 200, y, b_, size=17, weight="bold" if i == 0 else "600", fill=TITLE if i == 0 else "#111"))
    o.append(note(470, 730, ["Rate constants: k_xy = transfer from compartment x to y.",
                             "Clearance CL = V1 · k10.  Context-sensitive half-time grows as V2 and V3 fill,",
                             "because drug returns to V1 (k21, k31) once the infusion stops.",
                             "Models differ in how V1 and rates scale: Marsh (weight), Schnider (age, height, LBM),",
                             "Eleveld (age, weight, height, sex)."], size=16))
    return W, H, "\n".join(o)


# ------------------------------------------- zero vs first order kinetics
def zero_first():
    W, H = 1400, 860
    o = [title(W, "ZERO-ORDER AND FIRST-ORDER KINETICS", "Michaelis–Menten: rate = Vmax · C / (Km + C)")]
    g = Graph(120, 680, 520, 480, (0, 10), (0, 100))
    o.append(g.axes("Time", "Plasma concentration", yticks=[]))
    o.append(g.curve(lambda t: 100 * E(-0.35 * t), 0, 10, BLUE))
    o.append(g.curve(lambda t: 100 - 12 * t, 0, 8.33, RED))
    o.append(g.label(1.5, 42, ["First order", "constant FRACTION", "eliminated per unit time"], col=BLUE, size=17, lh=20))
    o.append(g.label(5.6, 46, ["Zero order", "constant AMOUNT", "eliminated per unit time"], col=RED, size=17, lh=20))

    g2 = Graph(800, 680, 520, 480, (0, 10), (0, 1.1))
    o.append(g2.axes("Plasma concentration", "Rate of elimination", yticks=[]))
    km, vm = 1.0, 1.0
    mm = lambda c: vm * c / (km + c)
    o.append(g2.hline(vm, 0, 10, col=RED, dash="8 6"))
    o.append(g2.label(9.9, vm + 0.03, "Vmax", col=RED, anchor="end"))
    o.append(g2.curve(lambda c: c / km * 0.98, 0, 1.0, GREEN, w=3, dash="8 6"))
    o.append(g2.curve(mm, 0, 10, BLUE))
    o.append(g2.hline(0.5, 0, km))
    o.append(g2.vline(km, 0, 0.5))
    o.append(g2.label(km, 0, "Km", size=18, anchor="middle", dy=28))
    o.append(g2.label(0, 0.5, "Vmax/2", size=16, dx=6, dy=-8))
    o.append(g2.label(1.4, 0.32, ["C ≪ Km: rate ∝ C", "→ first order"], col=GREEN, size=17, lh=20))
    o.append(g2.label(5.5, 0.8, ["C ≫ Km: enzymes saturated,", "rate ≈ Vmax → zero order"], col=RED, size=17, lh=20))
    o.append(note(W / 2, 800, ["Zero-order (saturation) kinetics: ethanol, phenytoin, aspirin and thiopental at high doses, heparin.",
                               "Small dose increases can then cause large rises in plasma level; t½ is not constant."],
                  anchor="middle"))
    return W, H, "\n".join(o)


# ----------------------------------------- quantal dose-response / TI
def quantal():
    W, H = 1200, 900
    g = Graph(150, 720, 880, 560, (0, 4), (0, 100))
    o = [title(W, "QUANTAL DOSE–RESPONSE AND THERAPEUTIC INDEX", "% of population responding vs log dose")]
    o.append(g.axes("Log dose", "% of population responding", yticks=[0, 25, 50, 75, 100]))
    sig = lambda x, m, s: 100 / (1 + E(-(x - m) / s))
    ed = lambda x: sig(x, 1.3, 0.17)
    ld = lambda x: sig(x, 2.7, 0.17)
    o.append(g.curve(ed, 0, 4, BLUE))
    o.append(g.curve(ld, 0, 4, RED))
    o.append(g.hline(50, 0, 2.7))
    for x, col, lab in ((1.3, BLUE, "ED50"), (2.7, RED, "LD50")):
        o.append(g.vline(x, 0, 50, col=col))
        o.append(g.dot(x, 50, col))
        o.append(g.label(x, 0, lab, size=19, col=col, anchor="middle", dy=30))
    o.append(g.label(0.35, 86, "Therapeutic effect", col=BLUE, size=20))
    o.append(g.label(3.0, 70, "Death (toxicity)", col=RED, size=20))
    _, y = g.px(0, 50)
    x1, _ = g.px(1.3, 0)
    x2, _ = g.px(2.7, 0)
    o.append(f'<line x1="{x1 + 8}" y1="{y - 40}" x2="{x2 - 8}" y2="{y - 40}" stroke="#111" stroke-width="2" '
             f'marker-start="url(#ar)" marker-end="url(#ar)"/>')
    o.append(text((x1 + x2) / 2, y - 52, "Therapeutic index = LD50 / ED50", size=20, anchor="middle"))
    o.append(note(150, 830, ["A larger TI means a wider margin of safety. Certain safety factor = LD1 / ED99 (avoids overlap of the tails).",
                             "Graded curves give potency (EC50) and efficacy (Emax) in one individual; quantal curves describe a population."]))
    return W, H, "\n".join(o)


# --------------------------------------------- plasma vs effect site
def effect_site():
    W, H = 1200, 900
    g = Graph(150, 720, 880, 560, (0, 10), (0, 100))
    o = [title(W, "PLASMA AND EFFECT-SITE CONCENTRATION AFTER A BOLUS", "dCe/dt = ke0 · (Cp − Ce)")]
    o.append(g.axes("Time (min)", "Concentration (% of peak plasma)", xticks=list(range(0, 11, 2)),
                    yticks=[0, 25, 50, 75, 100]))
    cp = lambda t: 100 * (0.7 * E(-0.9 * t) + 0.3 * E(-0.08 * t))
    ke0 = math.log(2) / 1.5
    ce, dt, t, pts, peak = 0.0, 0.002, 0.0, [], (0, 0)
    while t <= 10:
        pts.append((t, ce))
        if ce > peak[1]:
            peak = (t, ce)
        ce += ke0 * (cp(t) - ce) * dt
        t += dt
    o.append(g.curve(cp, 0, 10, BLUE))
    o.append(g.pts(pts[::10], RED))
    o.append(g.vline(peak[0], 0, peak[1]))
    o.append(g.dot(*peak, "#111", 8))
    o.append(g.label(peak[0] + 0.15, peak[1] + 6, ["Peak effect: Ce = Cp", "(curves cross)"], size=17, lh=20))
    o.append(g.label(peak[0], 0, "t peak", size=17, anchor="middle", dy=50))
    o.append(g.label(0.35, 95, "Plasma (Cp)", col=BLUE, size=20))
    o.append(g.label(6.2, 31, "Effect site (Ce)", col=RED, size=20))
    o.append(note(150, 830, ["Hysteresis: effect lags plasma level. Smaller t½ke0 → faster onset.",
                             "Time to peak effect after a bolus: alfentanil ~1.4 min, remifentanil ~1.6 min, fentanyl ~3.6 min, propofol ~1.5–2 min."]))
    return W, H, "\n".join(o)


# ------------------------------------------------- neuromuscular junction
def nmj():
    W, H = 1600, 920
    DX = 150
    o = [title(W, "THE NEUROMUSCULAR JUNCTION", "Acetylcholine release, action and breakdown")]
    o.append(f'<g transform="translate({DX},0)">')
    # axon and terminal
    term = ("M560,110 L560,180 C430,190 330,250 320,330 C315,390 340,425 380,430 L920,430 "
            "C960,425 985,390 980,330 C970,250 870,190 740,180 L740,110 Z")
    o.append(rect(540, 95, 220, 40, fill="#fde68a", stroke="#111", sw=2.5, rx=10))
    o.append(text(650, 122, "Myelin", size=16, anchor="middle"))
    o.append(pathd(term, "#111", 3, fill="#fff7ed"))
    # mitochondria
    for cx, cy in ((470, 290), (820, 280)):
        o.append(ellipse(cx, cy, 42, 20, fill="#fecaca", stroke="#111", sw=2))
        o.append(pathd(f"M{cx - 30},{cy} q8,-12 16,0 q8,12 16,0 q8,-12 16,0", "#b91c1c", 1.5))
    # vesicles
    import random
    rnd = random.Random(3)
    ves = [(400 + 35 * i + rnd.randint(-6, 6), 380 + rnd.randint(-30, 10)) for i in range(15)]
    ves += [(560 + 40 * i, 320 + rnd.randint(-20, 20)) for i in range(5)]
    for x, y in ves:
        o.append(circle(x, y, 14, fill="#dbeafe", stroke=BLUE, sw=2))
        for dx, dy in ((-4, -3), (4, -2), (0, 5)):
            o.append(f'<circle cx="{x + dx}" cy="{y + dy}" r="2" fill="{BLUE}"/>')
    # exocytosis
    o.append(pathd("M625,430 C625,450 655,450 655,430", BLUE, 2.5, fill="#dbeafe"))
    for i in range(7):
        o.append(f'<circle cx="{612 + i * 9}" cy="{456 + (i % 3) * 8}" r="2.6" fill="{BLUE}"/>')
    # Ca channels and prejunctional receptors in membrane
    for x in (520, 760):
        o.append(rect(x - 8, 418, 16, 26, fill=ORANGE, stroke="#111", sw=1.5, rx=3))
    o.append(rect(872, 418, 16, 26, fill=PURPLE, stroke="#111", sw=1.5, rx=3))
    # cleft and basement membrane
    o.append(pathd("M300,470 C500,476 800,476 1000,470", "#999", 2, dash="6 6"))
    for x in (420, 560, 700, 840):
        o.append(f'<path d="M{x},{470} l8,-8 l8,8 l-8,8 Z" fill="{GREEN}" stroke="#111" stroke-width="1.2"/>')
    # postsynaptic membrane with junctional folds
    folds = "M240,500 "
    xs = list(range(330, 1000, 110))
    for x in xs:
        folds += f"L{x - 25},500 C{x - 25},560 {x - 12},620 {x},640 C{x + 12},620 {x + 25},560 {x + 25},500 "
    folds += "L1060,500 L1060,760 L240,760 Z"
    o.append(pathd(folds, "#111", 3, fill="#fde2e2"))
    for i in range(18):
        o.append(line(260 + i * 45, 690, 300 + i * 45, 690, col="#e8a8a8", w=6))
        o.append(line(260 + i * 45, 720, 300 + i * 45, 720, col="#f0c0c0", w=6))
    # receptors at crests, Na channels in troughs
    for x in [285] + [x + 55 for x in xs[:-1]] + [1030]:
        for dx in (-14, 8):
            o.append(f'<path d="M{x + dx},{500} l0,-16 l-4,-6 M{x + dx},{484} l4,-6" stroke="{RED}" stroke-width="3.5" fill="none" stroke-linecap="round"/>')
    for x in xs:
        o.append(rect(x - 7, 618, 14, 22, fill=BLUE, stroke="#111", sw=1.2, rx=3))
    o.append(text(650, 745, "Skeletal muscle fibre (sarcolemma)", size=19, anchor="middle"))
    o.append("</g>")
    L, R = 230 + DX, 1080 + DX
    import common
    lab = common.label

    def label(x, y, name, contents, t, side, colour="#1d4ed8", curve=0):
        return lab(x, y, name, contents, (t[0] + DX, t[1]), side, colour, curve)
    o.append(label(L, 260, "Mitochondria", ["ACh synthesis: choline +", "acetyl-CoA (choline acetyltransferase)"], (432, 288), "L", "#333"))
    o.append(label(L, 395, "Synaptic vesicles", ["1 quantum ≈ 5,000–10,000 ACh"], (388, 372), "L", BLUE))
    o.append(label(L, 520, "Synaptic cleft (~50 nm)", ["ACh diffuses across"], (612, 460), "L", "#333", curve=0.12))
    o.append(label(L, 640, "Junctional folds", ["Na⁺ channels (Nav1.4)", "in the troughs"], (323, 628), "L", BLUE))
    o.append(label(R, 175, "Nerve action potential", ["arrives at the terminal"], (742, 170), "R", "#333"))
    o.append(label(R, 280, "Voltage-gated Ca²⁺ channels", ["(P/Q type) Ca²⁺ entry → vesicle", "fusion (SNARE proteins)"], (768, 430), "R", ORANGE))
    o.append(label(R, 380, "Prejunctional nAChR (α3β2)", ["Positive feedback on release;", "block causes TOF fade"], (888, 428), "R", PURPLE))
    o.append(label(R, 470, "Acetylcholinesterase", ["In basement membrane:", "ACh → choline + acetate"], (848, 474), "R", GREEN))
    o.append(label(R, 620, "Postjunctional nAChR", ["On fold crests; α₂βδε pentamer;", "both α subunits must bind ACh"], (1038, 490), "R", RED))
    o.append(note(W / 2, 810, ["Receptor binding opens the channel (Na⁺ in, K⁺ out) → end-plate potential → muscle action potential.",
                               "Margin of safety: twitch height only starts to fall at ~70–75% receptor occupancy; ~92% for complete block.",
                               "Extrajunctional receptors (fetal γ instead of ε) spread after denervation, burns and immobility:",
                               "resistance to non-depolarising agents and hyperkalaemia with suxamethonium."],
                  anchor="middle", size=16.5, col="#333"))
    return W, H, "\n".join(o)


DIAGRAMS = {
    "iv_bolus_kinetics": iv_bolus,
    "three_compartment_model": three_compartment,
    "zero_first_order_kinetics": zero_first,
    "quantal_dose_response": quantal,
    "effect_site_concentration": effect_site,
    "neuromuscular_junction": nmj,
}
