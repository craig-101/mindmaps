"""Pharmacology diagrams, set 2: eicosanoids, local anaesthetics, ion trapping, antiarrhythmics, anticoagulants, isomerism."""
import math
from common import *


def flow(pts, col="#111", w=4, dash=None, head=True):
    d = "M" + " L".join("%.0f,%.0f" % p for p in pts)
    return pathd(d, col, w, dash=dash, marker="ars" if head else None)


def box(cx, cy, w, h, lines, fill="#fff", size=18, col="#111", stroke="#111"):
    return boxlabel(cx, cy, w, h, lines, fill=fill, stroke=stroke, size=size, col=col)


def sm(s, fill="#444"):
    return (s, {"size": 14, "weight": "600", "fill": fill})


def tag(x, y, s, size=15):
    w = 0.6 * size * len(s) + 28
    return (rect(x - w / 2, y - 16, w, 30, fill="#fee2e2", stroke="#dc2626", sw=2, rx=15) +
            text(x, y + 6, s, size=size, fill="#b91c1c", anchor="middle"))


# ------------------------------------------------------------------ arachidonic acid
def arachidonic():
    W, H = 1600, 1080
    o = [title(W, "THE ARACHIDONIC ACID PATHWAY", "Eicosanoid synthesis and where anti-inflammatory drugs act (red)")]
    o.append(box(800, 170, 360, 64, "Membrane phospholipids", fill="#f1f5f9", size=20))
    o.append(box(800, 330, 300, 64, "Arachidonic acid", fill="#fef3c7", size=20))
    o.append(flow([(800, 202), (800, 296)]))
    o.append(text(820, 258, "Phospholipase A₂", size=17))
    o.append(tag(1140, 252, "Corticosteroids (via lipocortin)"))
    o.append(box(450, 470, 330, 70, ["Cyclo-oxygenase", sm("COX-1 constitutive, COX-2 inducible")], fill="#e0e7ff"))
    o.append(box(1150, 470, 300, 70, ["5-Lipoxygenase", sm("leukocytes, mast cells")], fill="#dcfce7"))
    o.append(flow([(650, 350), (450, 350), (450, 433)]))
    o.append(flow([(950, 350), (1150, 350), (1150, 433)]))
    o.append(tag(450, 548, "NSAIDs (reversible); aspirin (irreversible)"))
    o.append(tag(450, 590, "Coxibs: COX-2; paracetamol: central"))
    o.append(tag(1150, 548, "Zileuton"))
    o.append(box(1150, 680, 200, 56, "LTA₄", fill="#dcfce7"))
    o.append(flow([(1150, 507), (1150, 531)], head=False))
    o.append(flow([(1150, 565), (1150, 650)]))
    o.append(box(450, 680, 260, 56, "PGG₂ → PGH₂", fill="#e0e7ff"))
    o.append(flow([(450, 507), (450, 529)], head=False))
    o.append(flow([(450, 610), (450, 650)]))
    prods = ((130, "Prostacyclin (PGI₂)", ["Endothelium", "Vasodilation", "↓ platelet aggregation"], "#fff1f2"),
             (365, "Thromboxane A₂", ["Platelets", "Vasoconstriction", "↑ platelet aggregation"], "#fff1f2"),
             (600, "PGE₂", ["Fever, pain, inflammation", "Gastric mucosal protection", "Renal blood flow;", "keeps ductus open"], "#fff1f2"),
             (835, "PGF₂α / PGD₂", ["Uterine contraction", "Bronchoconstriction"], "#fff1f2"))
    for x, nm, ls, fl in prods:
        o.append(box(x, 870, 220, 150, [nm] + [sm(l) for l in ls], fill=fl, size=17))
        o.append(flow([(450, 708), (x, 793)], "#111", 3))
    lts = ((1095, "LTB₄", ["Neutrophil chemotaxis"]),
           (1350, "LTC₄, LTD₄, LTE₄", ["Cysteinyl leukotrienes", "Bronchoconstriction", "↑ vascular permeability", "(old 'SRS-A')"]))
    for x, nm, ls in lts:
        o.append(box(x, 870, 230, 150, [nm] + [sm(l) for l in ls], fill="#f0fdf4", size=17))
        o.append(flow([(1150, 708), (x, 793)], "#111", 3))
    o.append(tag(1350, 975, "Montelukast (CysLT₁ receptor)"))
    o.append(rect(60, 1000, 1480, 64, fill="#fffbeb", stroke="#f59e0b", sw=2, rx=10))
    o.append(text(80, 1027, ["Aspirin-exacerbated respiratory disease: COX blockade shunts arachidonic acid down the lipoxygenase path → bronchospasm.",
                             "Low-dose aspirin: irreversible platelet COX-1 (no nucleus, 7–10 day lifespan) → ↓ TXA₂, while endothelium remakes PGI₂."],
                    size=15, weight="600", fill="#333", lh=22))
    return W, H, "\n".join(o)


# ------------------------------------------------------------------ LA at the Na+ channel
def la_mechanism():
    W, H = 1600, 1000
    o = [title(W, "LOCAL ANAESTHETIC ACTION AT THE Na⁺ CHANNEL", "The unionised base crosses the membrane; the ionised cation blocks from inside")]
    M1, M2 = 400, 540
    o.append(text(110, 200, "EXTRACELLULAR (pH 7.4)", size=19, fill="#0369a1"))
    o.append(text(110, 640, "AXOPLASM (pH ≈ 7.1–7.2)", size=19, fill="#0369a1"))
    o.append(rect(100, M1, 1000, M2 - M1, fill="#fde68a", stroke="#92400e", sw=3))
    for k in range(25):
        x = 120 + k * 40
        if 500 < x < 700:
            continue
        for y, d in ((M1 + 14, 1), (M2 - 14, -1)):
            o.append(circle(x, y, 11, fill="#f59e0b", stroke="#92400e", sw=1.5))
            o.append(line(x - 4, y + d * 11, x - 4, y + d * 50, col="#92400e", w=2))
            o.append(line(x + 4, y + d * 11, x + 4, y + d * 50, col="#92400e", w=2))
    # channel
    for x in (520, 640):
        o.append(rect(x, M1 - 40, 40, M2 - M1 + 80, fill="#c4b5fd", stroke="#5b21b6", sw=3, rx=14))
    o.append(text(690, M1 - 50, "Voltage-gated Na⁺ channel", size=17, fill="#5b21b6"))
    # binding site
    o.append(poly([(600, 452), (610, 470), (630, 472), (614, 484), (620, 504), (600, 492), (580, 504), (586, 484), (570, 472), (590, 470)],
                  fill="#dc2626", stroke="#7f1d1d", sw=1.5))
    o.append(text(1120, 470, "Binding site in the pore", size=17, fill="#b91c1c"))
    o.append(text(1120, 492, "(domain IV, S6 segment)", size=14, weight="600", fill="#555"))
    o.append(line(1114, 466, 634, 478, col="#b91c1c", w=2))
    # inactivation gate
    o.append(pathd("M660,%d C700,%d 700,%d 650,%d" % (M2 + 40, M2 + 70, M2 + 100, M2 + 100), "#5b21b6", 3))
    o.append(circle(640, M2 + 100, 14, fill="#a78bfa", stroke="#5b21b6", sw=2))
    o.append(text(700, M2 + 105, "Inactivation gate", size=14, weight="600", fill="#5b21b6"))
    # Na+ blocked
    for x in (585, 615):
        o.append(circle(x, 300, 15, fill="#fff", stroke="#0369a1", sw=2.5))
        o.append(text(x, 305, "Na⁺", size=11, fill="#0369a1", anchor="middle"))
    o.append(flow([(600, 320), (600, 354)], "#0369a1", 3))
    o.append(text(640, 310, "Na⁺ entry blocked → no action potential", size=15, weight="600", fill="#0369a1"))
    # equilibria
    o.append(text(260, 290, "BH⁺  ⇌  B + H⁺", size=26, anchor="middle"))
    o.append(text(260, 320, "ionised        unionised", size=14, weight="600", fill="#555", anchor="middle"))
    o.append(flow([(400, 335), (400, 705)], GREEN, 5))
    o.append(text(415, 362, "B diffuses", size=17, fill=GREEN))
    o.append(text(415, 382, "(lipid soluble)", size=14, weight="600", fill="#555"))
    o.append(text(260, 760, "B + H⁺  ⇌  BH⁺", size=26, anchor="middle"))
    o.append(text(260, 790, "re-equilibrates; more ionised", size=14, weight="600", fill="#555", anchor="middle"))
    o.append(flow([(365, 752), (500, 735), (585, 640), (598, 512)], RED, 5))
    o.append(text(600, 730, "BH⁺ enters the open pore", size=16, fill=RED))
    o.append(flow([(470, 430), (566, 466)], "#111", 3, dash="7 5"))
    o.append(text(110, 860, "Hydrophobic pathway (dashed): B reaches the site through the membrane, without the pore opening.", size=15, weight="600", fill="#333"))
    o.append(text(110, 885, "Use-dependent block: open and inactivated channels bind BH⁺ more avidly, so fast-firing fibres block first.", size=15, weight="600", fill="#333"))
    # panel
    px = 1160
    o.append(rect(px, 560, 420, 320, fill="#f8fafc", stroke="#94a3b8", sw=2, rx=12))
    o.append(text(px + 20, 596, "Physicochemical properties", size=19, fill=TITLE))
    rows = (("pKa → speed of onset", "closer to 7.4 = more unionised = faster", "(lidocaine 7.9 fast; bupivacaine 8.1 slower)"),
            ("Lipid solubility → potency", "bupivacaine > lidocaine", ""),
            ("Protein binding → duration", "bupivacaine 95%, lidocaine 65%", ""),
            ("Acidic tissue (abscess)", "more ionised outside → poor block", ""),
            ("Bicarbonate added", "more unionised → faster onset", ""))
    y = 632
    for a, b, c in rows:
        o.append(text(px + 20, y, a, size=16))
        o.append(text(px + 20, y + 20, [b] + ([c] if c else []), size=14, weight="600", fill="#444", lh=18))
        y += 62 if c else 46
    return W, H, "\n".join(o)


# ------------------------------------------------------------------ ion trapping
def ion_trapping():
    W, H = 1600, 1000
    o = [title(W, "ION TRAPPING ACROSS THE PLACENTA", "Bupivacaine (weak base, pKa 8.1): only the unionised form crosses")]
    o.append(box(360, 160, 440, 64, ["MATERNAL PLASMA", sm("pH 7.4")], fill="#fde2e2", size=20))
    o.append(box(880, 160, 440, 64, ["FETAL PLASMA", sm("pH 7.3 (lower)")], fill="#e0f2fe", size=20))
    o.append(rect(590, 250, 60, 510, fill="#fbcfe8", stroke="#9d174d", sw=3, rx=8))
    o.append(f'<g transform="rotate(-90 620 450)">' + text(620, 457, "PLACENTA (lipid membrane)", size=18, fill="#9d174d", anchor="middle") + "</g>")
    # unionised B
    o.append(box(420, 300, 140, 64, ["B", sm("1.0")], fill="#dcfce7", size=24))
    o.append(box(820, 300, 140, 64, ["B", sm("1.0")], fill="#dcfce7", size=24))
    o.append(flow([(492, 290), (748, 290)], GREEN, 5))
    o.append(flow([(748, 312), (492, 312)], GREEN, 5))
    o.append(text(620, 232, "Unionised B crosses freely: equal on both sides at equilibrium", size=15, fill=GREEN, anchor="middle"))
    # BH+ bars
    base, s = 740, 46
    for x, v, col in ((420, 5.0, "#fecaca"), (820, 6.3, "#bae6fd")):
        o.append(rect(x - 60, base - v * s, 120, v * s, fill=col, stroke="#111", sw=2))
        o.append(text(x, base - v * s / 2, "BH⁺", size=22, anchor="middle"))
        o.append(text(x, base - v * s / 2 + 26, "%.1f" % v, size=17, anchor="middle"))
        o.append(flow([(x, 334), (x, base - v * s - 6)], "#111", 2.5, dash="6 5"))
        o.append(flow([(x + 10, base - v * s - 6), (x + 10, 334)], "#111", 2.5, dash="6 5"))
    o.append(line(560, 640, 680, 600, col="#b91c1c", w=0))
    o.append(flow([(482, 680), (575, 680)], "#b91c1c", 3))
    o.append(flow([(758, 680), (665, 680)], "#b91c1c", 3))
    o.append(text(620, 695, "✕", size=40, fill="#b91c1c", anchor="middle"))
    o.append(text(620, 790, "Ionised BH⁺ cannot cross", size=15, fill="#b91c1c", anchor="middle"))
    o.append(text(420, 790, "Total 6.0", size=20, anchor="middle"))
    o.append(text(820, 790, "Total 7.3", size=20, anchor="middle"))
    o.append(box(620, 860, 680, 64, ["Fetal : maternal ratio ≈ 1.2", sm("drug accumulates on the more acidic side")], fill="#fef3c7", size=20))
    o.append(rect(280, 912, 680, 72, fill="#fee2e2", stroke="#dc2626", sw=2, rx=10))
    o.append(text(620, 940, "Fetal acidosis (pH 7.1): BH⁺ = 10, total 11, ratio ≈ 1.8", size=17, fill="#b91c1c", anchor="middle"))
    o.append(text(620, 966, "More drug is trapped in the distressed fetus", size=15, weight="600", fill="#7f1d1d", anchor="middle"))
    # panel
    px = 1110
    o.append(rect(px, 210, 470, 420, fill="#f8fafc", stroke="#94a3b8", sw=2, rx=12))
    o.append(text(px + 20, 246, "Henderson–Hasselbalch (base)", size=19, fill=TITLE))
    o.append(text(px + 20, 282, "pKa − pH = log [BH⁺] / [B]", size=19))
    o.append(text(px + 20, 318, ["Maternal: 8.1 − 7.4 = 0.7 → ratio 10⁰·⁷ = 5.0",
                                 "Fetal: 8.1 − 7.3 = 0.8 → ratio 10⁰·⁸ = 6.3"], size=15, weight="600", fill="#333", lh=22))
    o.append(text(px + 20, 392, "Same principle elsewhere", size=18, fill=TITLE))
    o.append(text(px + 20, 420, ["Weak bases (opioids, LAs) trap in acidic", "fetal blood, gastric juice and breast milk.", "",
                                 "Weak acids (aspirin, barbiturates) trap", "in alkaline fluid: urinary alkalinisation", "speeds salicylate excretion.", "",
                                 "Highly ionised drugs (NMBAs, glycopyrronium)", "barely cross the placenta at all."], size=15, weight="600", fill="#333", lh=22))
    return W, H, "\n".join(o)


# ------------------------------------------------------------------ Vaughan Williams
def vaughan_williams():
    W, H = 1600, 1140
    o = [title(W, "VAUGHAN WILLIAMS CLASSIFICATION ON THE ACTION POTENTIAL", "Where each class acts in ventricular muscle and the SA/AV node")]
    g = Graph(140, 560, 640, 360, (0, 450), (-100, 40))
    o.append(text(140 + 320, 170, "Ventricular myocyte", size=20, fill=TITLE, anchor="middle"))

    def vap(t, up=2.0, plat=230, rep=80):
        if t < 30: return -90
        if t < 30 + up: return -90 + 115 * (t - 30) / up
        t0 = 30 + up
        if t < t0 + 15: return 25 - 20 * (t - t0) / 15
        if t < t0 + plat: return 5 - 15 * (t - t0 - 15) / (plat - 15)
        if t < t0 + plat + rep: return -10 - 80 * (1 - math.cos(math.pi * (t - t0 - plat) / rep)) / 2
        return -90
    o.append(g.axes("Time (ms)", "Membrane potential (mV)", xticks=[0, 100, 200, 300, 400], yticks=[-100, -80, -60, -40, -20, 0, 20, 40]))
    o.append(g.curve(lambda t: vap(t, plat=300), 0, 450, PURPLE, w=3, dash="9 6", n=900))
    o.append(g.curve(lambda t: vap(t, up=10), 0, 120, ORANGE, w=3, dash="9 6", n=600))
    o.append(g.curve(vap, 0, 450, "#111", w=4, n=900))
    for t, v, lab in ((22, -40, "0"), (60, 34, "1"), (160, 14, "2"), (305, -40, "3"), (400, -82, "4")):
        o.append(g.label(t, v, lab, size=20, col=TITLE, anchor="middle"))

    def cls(x, y, c, col):
        return circle(x, y, 20, fill=col, stroke="#111", sw=2) + text(x, y + 7, c, size=18, fill="#fff", anchor="middle")
    X, Y = g.px(42, -60)
    o.append(cls(X + 40, Y + 40, "I", ORANGE))
    o.append(line(X + 22, Y + 28, X - 2, Y + 6, col=ORANGE, w=2))
    X, Y = g.px(420, -20)
    o.append(cls(X, Y, "III", PURPLE))
    o.append(g.label(48, -30, "Na⁺ in", size=15, col="#555"))
    o.append(g.label(170, -30, "Ca²⁺ in, K⁺ out", size=15, col="#555", anchor="middle"))
    o.append(g.label(282, -62, "K⁺ out", size=15, col="#555", anchor="end"))
    # nodal
    h = Graph(930, 560, 560, 360, (0, 800), (-80, 30))
    o.append(text(930 + 280, 170, "SA node", size=20, fill=TITLE, anchor="middle"))

    def nap(t, slope=1.0):
        period = 400 / slope
        t = t % (period + 0.0001)
        if t < period - 150: return -60 + 22 * t / (period - 150)
        t -= period - 150
        if t < 40: return -38 + 50 * (1 - math.cos(math.pi * t / 40)) / 2
        if t < 150: return 12 - 72 * (1 - math.cos(math.pi * (t - 40) / 110)) / 2
        return -60
    o.append(h.axes("Time (ms)", "", xticks=[0, 200, 400, 600, 800], yticks=[-80, -60, -40, -20, 0, 20]))
    o.append(h.curve(lambda t: nap(t, 0.72), 0, 800, GREEN, w=3, dash="9 6", n=1200))
    o.append(h.curve(nap, 0, 800, "#111", w=4, n=1200))
    for t, v, lab in ((120, -40, "4"), (285, 24, "0"), (360, -12, "3")):
        o.append(h.label(t, v, lab, size=20, col=TITLE, anchor="middle"))
    X, Y = h.px(190, -22)
    o.append(cls(X, Y, "II", GREEN))
    o.append(cls(X + 50, Y, "IV", BLUE))
    o.append(text(X + 25, Y - 30, "slower phase 4", size=14, fill=GREEN, anchor="middle"))
    X, Y = h.px(270, 0)
    o.append(cls(X + 60, Y - 40, "IV", BLUE))
    o.append(text(X + 60, Y - 70, "Ca²⁺ upstroke", size=14, fill=BLUE, anchor="middle"))
    # key for dashed curves
    o.append(line(150, 655, 200, 655, col=ORANGE, w=3, dash="9 6"))
    o.append(text(210, 661, "Class I: slower phase 0", size=15, weight="600", fill=ORANGE))
    o.append(line(450, 655, 500, 655, col=PURPLE, w=3, dash="9 6"))
    o.append(text(510, 661, "Class III: longer APD", size=15, weight="600", fill=PURPLE))
    o.append(line(940, 655, 990, 655, col=GREEN, w=3, dash="9 6"))
    o.append(text(1000, 661, "Classes II and IV: slower firing (and AV conduction)", size=15, weight="600", fill=GREEN))
    # table
    rows = (("Ia", "Na⁺ block (intermediate) + K⁺ block", "↑ APD", "Procainamide, disopyramide, quinidine", ORANGE),
            ("Ib", "Na⁺ block (fast on–off)", "↓ APD", "Lidocaine, mexiletine", ORANGE),
            ("Ic", "Na⁺ block (slow on–off)", "APD unchanged", "Flecainide, propafenone", ORANGE),
            ("II", "β-adrenoceptor block", "↓ phase 4 slope", "Esmolol, metoprolol, bisoprolol", GREEN),
            ("III", "K⁺ channel block", "↑ APD and refractory period", "Amiodarone, sotalol", PURPLE),
            ("IV", "L-type Ca²⁺ channel block", "↓ nodal conduction", "Verapamil, diltiazem", BLUE))
    ty = 720
    cols = (90, 160, 560, 840)
    for c, hd in zip(cols, ("Class", "Mechanism", "Effect", "Examples")):
        o.append(text(c, ty, hd, size=17, fill=TITLE))
    o.append(line(80, ty + 10, 1520, ty + 10, col="#94a3b8", w=1.5))
    for k, (c, m, e, ex, col) in enumerate(rows):
        y = ty + 44 + k * 42
        o.append(text(cols[0], y, c, size=18, fill=col))
        o.append(text(cols[1], y, m, size=16, weight="600"))
        o.append(text(cols[2], y, e, size=16, weight="600"))
        o.append(text(cols[3], y, ex, size=16, weight="600", fill="#333"))
    o.append(note(90, ty + 44 + 6 * 42 + 20, ["Outside the scheme: adenosine (A₁, transient AV block), digoxin (Na⁺/K⁺-ATPase, ↑ vagal tone), magnesium.",
                                             "Amiodarone has actions of all four classes."], size=15))
    return W, H, "\n".join(o)


# ------------------------------------------------------------------ anticoagulant sites
def anticoag_sites():
    W, H = 1720, 1160
    o = [title(W, "WHERE ANTICOAGULANT AND ANTIPLATELET DRUGS ACT", "Classical cascade, fibrinolysis and the platelet; drugs in red, vitamin K-dependent factors marked K")]

    def kb(x, y):
        return circle(x, y, 14, fill="#fde047", stroke="#a16207", sw=2) + text(x, y + 5, "K", size=14, fill="#713f12", anchor="middle")
    B = "#f1f5f9"
    o.append(text(180, 160, "INTRINSIC (contact)", size=17, fill=TITLE, anchor="middle"))
    o.append(text(760, 160, "EXTRINSIC (tissue factor)", size=17, fill=TITLE, anchor="middle"))
    o.append(box(180, 210, 150, 54, "XII → XIIa", fill=B))
    o.append(box(180, 320, 150, 54, "XI → XIa", fill=B))
    o.append(box(180, 430, 190, 64, ["IX → IXa", sm("+ VIIIa (tenase)")], fill=B))
    o.append(kb(268, 412))
    o.append(box(760, 430, 250, 64, ["Tissue factor + VIIa", sm("vessel injury: main trigger")], fill=B))
    o.append(kb(878, 410))
    o.append(flow([(180, 237), (180, 293)]))
    o.append(flow([(180, 347), (180, 398)]))
    o.append(box(470, 570, 260, 64, ["X → Xa", sm("+ Va (prothrombinase)")], fill="#fef3c7"))
    o.append(kb(592, 550))
    o.append(flow([(180, 462), (180, 570), (340, 570)]))
    o.append(flow([(760, 462), (760, 570), (600, 570)]))
    o.append(flow([(640, 445), (300, 445)], "#111", 2.5, dash="7 5"))
    o.append(text(470, 436, "VIIa also activates IX", size=14, weight="600", fill="#555", anchor="middle"))
    o.append(box(220, 720, 230, 60, "Prothrombin (II)", fill=B))
    o.append(kb(326, 700))
    o.append(box(700, 720, 230, 60, ["Thrombin (IIa)"], fill="#fde2e2", size=20))
    o.append(flow([(335, 720), (585, 720)], "#111", 5))
    o.append(flow([(470, 602), (470, 712)], "#111", 3, dash="7 5"))
    o.append(box(220, 870, 230, 60, "Fibrinogen (I)", fill=B))
    o.append(box(700, 870, 230, 60, "Fibrin monomer", fill=B))
    o.append(box(1030, 870, 230, 60, ["Cross-linked fibrin", sm("XIIIa")], fill="#fde68a"))
    o.append(flow([(335, 870), (585, 870)], "#111", 5))
    o.append(flow([(815, 870), (915, 870)], "#111", 5))
    o.append(flow([(700, 750), (470, 862)], "#111", 3, dash="7 5"))
    o.append(flow([(815, 700), (870, 640), (900, 520), (860, 470)], "#111", 2.5, dash="4 6"))
    o.append(text(905, 600, "Thrombin amplifies:", size=14, weight="600", fill="#555"))
    o.append(text(905, 618, "V, VIII, XI, platelets", size=14, weight="600", fill="#555"))
    # fibrinolysis
    o.append(box(220, 1020, 230, 60, "Plasminogen", fill="#ecfccb"))
    o.append(box(700, 1020, 230, 60, "Plasmin", fill="#ecfccb"))
    o.append(flow([(335, 1020), (585, 1020)], GREEN, 5))
    o.append(flow([(815, 1020), (1030, 1020), (1030, 902)], GREEN, 4))
    o.append(text(1045, 980, "→ FDPs, D-dimer", size=15, weight="600", fill=GREEN))
    o.append(text(460, 1004, "tPA, urokinase", size=14, weight="600", fill=GREEN, anchor="middle"))
    # drug tags
    o.append(tag(470, 666, "Rivaroxaban, apixaban, edoxaban (direct Xa)"))
    o.append(tag(470, 628, "LMWH, fondaparinux (AT → Xa)"))
    o.append(tag(1000, 778, "Dabigatran, bivalirudin, argatroban (direct IIa)"))
    o.append(tag(1000, 814, "UFH (AT → IIa and Xa)"))
    o.append(tag(460, 1062, "Tranexamic acid blocks"))
    o.append(tag(460, 960, "Alteplase (tPA)"))
    o.append(rect(40, 1080, 0, 0, fill="none", stroke="none", sw=0))
    o.append(kb(70, 1122))
    o.append(text(92, 1127, "Warfarin: VKORC1 block → ↓ II, VII, IX, X (and proteins C, S)", size=15, fill="#b91c1c"))
    # platelet
    cx, cy, r = 1440, 560, 160
    o.append(text(cx, 190, "PLATELET", size=20, fill=TITLE, anchor="middle"))
    o.append(text(cx, 250, "P2Y₁₂ (ADP receptor)", size=16, anchor="middle"))
    o.append(tag(cx, 282, "Clopidogrel, prasugrel, ticagrelor"))
    o.append(circle(cx, cy, r, fill="#fce7f3", stroke="#9d174d", sw=4))
    o.append(rect(cx - 22, cy - r - 14, 44, 28, fill="#a855f7", stroke="#581c87", sw=2, rx=6))
    o.append(flow([(cx, 300), (cx, cy - r - 16)], "#111", 2.5))
    o.append(text(cx, cy - 66, "AA → COX-1 → TXA₂", size=16, anchor="middle"))
    o.append(tag(cx, cy - 34, "Aspirin (irreversible)"))
    o.append(text(cx, cy + 30, "PDE: ↓ cAMP", size=16, anchor="middle"))
    o.append(tag(cx, cy + 62, "Dipyridamole"))
    o.append(rect(cx - 30, cy + r - 14, 60, 28, fill="#f97316", stroke="#7c2d12", sw=2, rx=6))
    o.append(text(cx, cy + r + 48, "GPIIb/IIIa (cross-links via fibrinogen)", size=16, anchor="middle"))
    o.append(tag(cx, cy + r + 80, "Abciximab, eptifibatide, tirofiban"))
    o.append(rect(cx - r - 14, cy + 60, 28, 44, fill="#22c55e", stroke="#166534", sw=2, rx=6))
    o.append(text(cx - r - 22, cy + 130, "PAR-1", size=15, fill="#166534", anchor="end"))
    o.append(flow([(815, 712), (1100, 700), (1266, 640)], "#166534", 3))
    o.append(text(1100, 690, "thrombin", size=14, weight="600", fill="#166534", anchor="middle"))
    o.append(note(1220, 900, ["Aspirin's effect lasts the platelet's", "lifespan (7–10 days). Check current", "neuraxial guidance for stop times."], size=15))
    return W, H, "\n".join(o)


# ------------------------------------------------------------------ isomerism
def isomerism():
    W, H = 1600, 1060
    o = [title(W, "ISOMERISM", "Same molecular formula, different arrangement")]
    o.append(box(800, 170, 360, 64, ["ISOMERS", sm("same formula")], fill="#e0e7ff", size=22))
    o.append(box(380, 330, 380, 74, ["Structural (constitutional)", sm("atoms bonded in a different order")], fill="#fef3c7", size=19))
    o.append(box(1180, 330, 380, 74, ["Stereoisomers", sm("same bonds, different 3-D arrangement")], fill="#dcfce7", size=19))
    o.append(flow([(620, 202), (380, 202), (380, 291)]))
    o.append(flow([(980, 202), (1180, 202), (1180, 291)]))
    kids = ((200, 540, "Structural isomers", ["Different drugs entirely", "Enflurane and isoflurane", "(both C₃H₂ClF₅O)"], "#fffbeb", 380),
            (560, 540, "Tautomers", ["Dynamic: interconvert", "with conditions (pH)", "Midazolam: ring open at", "pH < 4, closed at 7.4", "Thiopental: keto–enol"], "#fffbeb", 380),
            (930, 540, "Geometric (cis–trans)", ["Rotation restricted by", "double bond or ring", "Mivacurium: cis–trans", "and trans–trans active"], "#f0fdf4", 1180),
            (1350, 540, "Optical", ["Chiral centre: 4 different", "groups on one carbon", "Rotate polarised light"], "#f0fdf4", 1180))
    for x, y, nm, ls, fl, px in kids:
        o.append(box(x, y, 300, 170, [nm] + [sm(l) for l in ls], fill=fl, size=18))
        o.append(flow([(px, 367), (x, y - 89)], "#111", 3))
    o.append(box(1170, 790, 300, 150, ["Enantiomers", sm("Non-superimposable mirror"), sm("images; one chiral centre"),
                                       sm("Ketamine S(+): more potent"), sm("Levobupivacaine: less cardiotoxic")], fill="#f0fdf4", size=18))
    o.append(box(1480, 790, 220, 150, ["Diastereomers", sm("≥ 2 chiral centres,"), sm("not mirror images"),
                                       sm("Atracurium: 10"), sm("stereoisomers")], fill="#f0fdf4", size=18))
    o.append(flow([(1350, 626), (1350, 670), (1170, 670), (1170, 714)], "#111", 3))
    o.append(flow([(1350, 670), (1480, 670), (1480, 714)], "#111", 3))
    # chiral sketch
    def mol(cx, cy, flip):
        s = -1 if flip else 1
        r = [line(cx, cy, cx, cy - 70, w=3), line(cx, cy, cx + s * 66, cy + 30, w=3),
             line(cx, cy, cx - s * 40, cy + 56, w=3), line(cx, cy, cx - s * 54, cy - 10, w=3, dash="5 4")]
        for (dx, dy), col in (((0, -70), "#dc2626"), ((s * 66, 30), "#2563eb"), ((-s * 40, 56), "#16a34a"), ((-s * 54, -10), "#a855f7")):
            r.append(circle(cx + dx, cy + dy, 16, fill=col, stroke="#111", sw=1.5))
        r.append(circle(cx, cy, 20, fill="#334155", stroke="#111", sw=1.5))
        r.append(text(cx, cy + 6, "C", size=16, fill="#fff", anchor="middle"))
        return "\n".join(r)
    o.append(text(330, 700, "A chiral centre and its mirror image", size=18, fill=TITLE, anchor="middle"))
    o.append(mol(200, 810, False))
    o.append(mol(460, 810, True))
    o.append(line(330, 720, 330, 900, col="#64748b", w=2.5, dash="8 6"))
    o.append(text(330, 925, "mirror", size=14, weight="600", fill="#64748b", anchor="middle"))
    o.append(rect(640, 700, 360, 300, fill="#f8fafc", stroke="#94a3b8", sw=2, rx=12))
    o.append(text(660, 734, "Terms", size=19, fill=TITLE))
    o.append(text(660, 764, ["R / S: arrangement by priority", "(Cahn–Ingold–Prelog rules)",
                             "+ / − (d / l): direction light rotates", "R/S and +/− are unrelated",
                             "Racemic: 50 : 50 enantiomers", "(bupivacaine, ketamine)",
                             "Chiral switch: market one enantiomer", "(levobupivacaine, esketamine)",
                             "Cisatracurium: one of atracurium's 10"], size=15, weight="600", fill="#333", lh=24))
    return W, H, "\n".join(o)


DIAGRAMS = {
    "arachidonic": arachidonic,
    "la_mechanism": la_mechanism,
    "ion_trapping": ion_trapping,
    "vaughan_williams": vaughan_williams,
    "anticoag_sites": anticoag_sites,
    "isomerism": isomerism,
}
