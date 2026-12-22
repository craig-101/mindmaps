"""Pharmacology diagrams, set 3: paracetamol metabolism, GABA-A receptor, vitamin K cycle, atracurium breakdown."""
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


def gtag(x, y, s, size=15):
    w = 0.6 * size * len(s) + 28
    return (rect(x - w / 2, y - 16, w, 30, fill="#dcfce7", stroke="#16a34a", sw=2, rx=15) +
            text(x, y + 6, s, size=size, fill="#166534", anchor="middle"))


def panel(x, y, w, h, head, lines, size=15, lh=22):
    return (rect(x, y, w, h, fill="#f8fafc", stroke="#94a3b8", sw=2, rx=12) +
            text(x + 20, y + 34, head, size=19, fill=TITLE) +
            text(x + 20, y + 66, lines, size=size, weight="600", fill="#333", lh=lh))


# ------------------------------------------------------------------ paracetamol
def paracetamol_metabolism():
    W, H = 1560, 1040
    o = [title(W, "PARACETAMOL METABOLISM AND NAPQI", "Hepatic conjugation is the main route; the toxic metabolite is mopped up by glutathione")]
    o.append(box(780, 170, 300, 64, "Paracetamol", fill="#fef3c7", size=22))
    # three routes
    o.append(box(230, 340, 330, 74, ["Glucuronidation", sm("UDP-glucuronosyltransferase, ≈ 60%")], fill="#e0e7ff"))
    o.append(box(640, 340, 330, 74, ["Sulphation", sm("sulphotransferase, ≈ 30%")], fill="#e0e7ff"))
    o.append(box(1170, 340, 340, 74, ["Oxidation (minor)", sm("CYP2E1 (and CYP3A4), ≈ 5–10%")], fill="#fde2e2"))
    o.append(flow([(680, 202), (230, 202), (230, 301)]))
    o.append(flow([(640, 202), (640, 301)]))
    o.append(flow([(880, 202), (1170, 202), (1170, 301)]))
    # conjugates
    o.append(box(230, 500, 300, 64, ["Glucuronide conjugate", sm("inactive, water soluble")], fill="#f1f5f9"))
    o.append(box(640, 500, 300, 64, ["Sulphate conjugate", sm("inactive, water soluble")], fill="#f1f5f9"))
    o.append(flow([(230, 379), (230, 466)]))
    o.append(flow([(640, 379), (640, 466)]))
    o.append(box(435, 660, 440, 60, "Renal excretion", fill="#ecfccb", size=20))
    o.append(text(435, 712, "(with a small amount of unchanged drug)", size=14, weight="600", fill="#555", anchor="middle"))
    o.append(flow([(230, 534), (230, 626)]))
    o.append(flow([(640, 534), (640, 626)]))
    # NAPQI
    o.append(box(1170, 500, 340, 74, ["NAPQI", sm("N-acetyl-p-benzoquinone imine: highly reactive", "#7f1d1d")],
                 fill="#fecaca", stroke="#b91c1c", size=22))
    o.append(flow([(1170, 379), (1170, 461)], "#b91c1c"))
    # detox and toxic paths
    o.append(box(960, 680, 330, 96, ["Glutathione (GSH) conjugation", sm("→ cysteine and mercapturic"), sm("acid conjugates (non-toxic)")],
                 fill="#dcfce7", size=17))
    o.append(flow([(1080, 539), (1000, 630)], GREEN))
    o.append(text(1010, 590, "normal dose", size=15, fill=GREEN, anchor="end"))
    o.append(flow([(793, 670), (659, 670)], GREEN))
    o.append(box(1370, 680, 300, 96, ["GSH depleted:", sm("NAPQI binds covalently to"), sm("hepatocyte proteins")],
                 fill="#fecaca", stroke="#b91c1c", size=17))
    o.append(flow([(1260, 539), (1340, 630)], "#b91c1c"))
    o.append(text(1330, 590, "overdose", size=15, fill="#b91c1c"))
    o.append(box(1370, 850, 300, 80, ["Centrilobular (zone 3)", "hepatic necrosis"], fill="#b91c1c", col="#fff", size=18,
                 stroke="#7f1d1d"))
    o.append(flow([(1370, 728), (1370, 808)], "#b91c1c"))
    # NAC
    o.append(gtag(960, 790, "N-acetylcysteine: replenishes glutathione"))
    o.append(flow([(960, 774), (960, 730)], GREEN, 3))
    # overdose panel
    o.append(panel(60, 745, 700, 270, "Why overdose damages the liver", [
        "1. Glucuronidation and sulphation saturate,",
        "    so more is shunted down the CYP2E1 route.",
        "2. NAPQI production rises and hepatic glutathione is depleted.",
        "3. Free NAPQI binds hepatocyte proteins → cell death.",
        "Zone 3 suffers most: highest CYP2E1 activity, lowest O₂ tension.",
        "Higher risk: CYP2E1 induction (chronic alcohol, isoniazid)",
        "or low glutathione (malnutrition, eating disorders).",
        "NAC (cysteine donor for GSH synthesis) works best early."], size=15, lh=25))
    o.append(note(800, 950, ["Treatment decisions use the current national", "nomogram and guidance, not memorised doses."], size=15))
    return W, H, "\n".join(o)


# ------------------------------------------------------------------ GABA-A receptor
def gabaa_receptor():
    W, H = 1640, 1120
    o = [title(W, "THE GABA-A RECEPTOR", "Pentameric ligand-gated Cl⁻ channel (commonly 2α, 2β, 1γ): where anaesthetic drugs act")]
    # ---- top view
    cx, cy, R, r = 360, 445, 148, 82
    o.append(text(cx, 175, "Viewed from the synapse", size=20, fill=TITLE, anchor="middle"))
    subs = [("β", 90), ("α", 162), ("γ", 234), ("β", 306), ("α", 18)]
    fills = {"α": "#bfdbfe", "β": "#fde68a", "γ": "#ddd6fe"}
    pos = []
    for s, ang in subs:
        a = math.radians(ang)
        x, y = cx + R * math.cos(a), cy - R * math.sin(a)
        pos.append((x, y))
        o.append(circle(round(x, 1), round(y, 1), r, fill=fills[s], stroke="#111", sw=2.5))
        o.append(text(x, y + 12, s, size=36, anchor="middle"))
    o.append(circle(cx, cy, 34, fill="#fff", stroke="#111", sw=2.5))
    o.append(text(cx, cy + 7, "Cl⁻", size=20, fill="#0369a1", anchor="middle"))

    def iface(i, j, k=1.0):
        (x1, y1), (x2, y2) = pos[i], pos[j]
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        dx, dy = mx - cx, my - cy
        L = math.hypot(dx, dy)
        return cx + dx / L * (L * k), cy + dy / L * (L * k)
    # GABA sites at beta-alpha interfaces (0-1, 3-4); BZ at alpha-gamma (1-2)
    for i, j in ((0, 1), (3, 4)):
        x, y = iface(i, j, 1.05)
        o.append(circle(round(x, 1), round(y, 1), 15, fill="#22c55e", stroke="#14532d", sw=2))
    x, y = iface(1, 2, 1.05)
    o.append(poly([(x, y - 17), (x + 16, y), (x, y + 17), (x - 16, y)], fill="#dc2626", stroke="#7f1d1d", sw=2))
    g1, g2, bz = iface(0, 1, 1.05), iface(3, 4, 1.05), iface(1, 2, 1.05)
    o.append(text(110, 250, "GABA site", size=18, fill="#15803d", anchor="middle"))
    o.append(text(110, 270, "(β–α interface)", size=14, weight="600", fill="#555", anchor="middle"))
    o.append(arrow(140, 282, g1[0] - 14, g1[1] - 10))
    o.append(text(640, 290, "GABA site", size=18, fill="#15803d", anchor="middle"))
    o.append(text(640, 310, "(β–α interface)", size=14, weight="600", fill="#555", anchor="middle"))
    o.append(arrow(630, 322, g2[0] + 16, g2[1] - 6))
    o.append(text(110, 640, "Benzodiazepine site", size=18, fill="#b91c1c", anchor="middle"))
    o.append(text(110, 660, "(α–γ interface; flumazenil)", size=14, weight="600", fill="#555", anchor="middle"))
    o.append(arrow(110, 622, bz[0] - 14, bz[1] + 10))
    o.append(text(cx, 712, "Two GABA molecules must bind to open the channel", size=15, weight="600", fill="#333", anchor="middle"))
    o.append(text(cx, 736, "Each subunit has 4 transmembrane segments (M1–M4);", size=15, weight="600", fill="#333", anchor="middle"))
    o.append(text(cx, 758, "M2 of each lines the central pore", size=15, weight="600", fill="#333", anchor="middle"))

    # ---- side view
    ox = 1060
    o.append(text(ox, 175, "Side view in the membrane", size=20, fill=TITLE, anchor="middle"))
    M1, M2 = 470, 590
    o.append(text(800, 230, "EXTRACELLULAR", size=16, fill="#0369a1"))
    o.append(text(800, 720, "CYTOPLASM", size=16, fill="#0369a1"))
    o.append(rect(780, M1, 560, M2 - M1, fill="#fde68a", stroke="#92400e", sw=3))
    for k in range(15):
        x = 798 + k * 38
        if 935 < x < 1185:
            continue
        for y, d in ((M1 + 12, 1), (M2 - 12, -1)):
            o.append(circle(x, y, 10, fill="#f59e0b", stroke="#92400e", sw=1.5))
            o.append(line(x - 3, y + d * 10, x - 3, y + d * 42, col="#92400e", w=2))
            o.append(line(x + 3, y + d * 10, x + 3, y + d * 42, col="#92400e", w=2))
    # two subunits (alpha left, beta right)
    o.append(rect(945, 270, 90, 400, fill="#bfdbfe", stroke="#111", sw=2.5, rx=30))
    o.append(rect(1085, 270, 90, 400, fill="#fde68a", stroke="#111", sw=2.5, rx=30))
    o.append(text(990, 320, "α", size=32, anchor="middle"))
    o.append(text(1130, 320, "β", size=32, anchor="middle"))
    # GABA binding in ECD (beta-alpha interface, cut-away)
    o.append(circle(1085, 390, 15, fill="#22c55e", stroke="#14532d", sw=2))
    o.append(text(1250, 270, "GABA binds the β–α", size=16, fill="#15803d"))
    o.append(text(1250, 290, "interface (extracellular)", size=14, weight="600", fill="#555"))
    o.append(arrow(1245, 282, 1102, 384, curve=0.15))
    # Cl- through pore
    for y in (228, 290):
        o.append(circle(1060, y, 16, fill="#fff", stroke="#0369a1", sw=2))
        o.append(text(1060, y + 5, "Cl⁻", size=12, fill="#0369a1", anchor="middle"))
    o.append(flow([(1060, 316), (1060, 700)], "#0369a1", 5))
    o.append(text(1075, 740, "Cl⁻ influx → hyperpolarisation", size=16, fill="#0369a1", anchor="middle"))
    o.append(text(1075, 762, "→ neuronal inhibition", size=15, weight="600", fill="#0369a1", anchor="middle"))
    # TM sites
    sites = ((1120, 530, "#a855f7"), (1150, 500, "#f97316"), (1000, 560, "#0891b2"), (975, 505, "#db2777"))
    for x, y, c in sites:
        o.append(circle(x, y, 11, fill=c, stroke="#111", sw=1.5))
    o.append(text(1380, 440, "Propofol, etomidate", size=16, fill="#c2410c"))
    o.append(text(1380, 458, "β subunit TM (β–α interface)", size=13, weight="600", fill="#555"))
    o.append(line(1374, 444, 1162, 498, col="#c2410c", w=1.8))
    o.append(text(1380, 520, "Barbiturates", size=16, fill="#7e22ce"))
    o.append(text(1380, 538, "transmembrane domain", size=13, weight="600", fill="#555"))
    o.append(line(1374, 516, 1132, 530, col="#7e22ce", w=1.8))
    o.append(text(1380, 600, "Volatile agents", size=16, fill="#0e7490"))
    o.append(text(1380, 618, "TM cavities (α, β)", size=13, weight="600", fill="#555"))
    o.append(line(1374, 596, 1012, 562, col="#0e7490", w=1.8))
    o.append(text(760, 410, "Neurosteroids", size=16, fill="#be185d", anchor="end"))
    o.append(text(760, 428, "α subunit TM", size=13, weight="600", fill="#555", anchor="end"))
    o.append(line(766, 412, 963, 502, col="#be185d", w=1.8))
    # ---- bottom table
    y0 = 800
    o.append(rect(60, y0, 1520, 290, fill="#f8fafc", stroke="#94a3b8", sw=2, rx=12))
    o.append(text(80, y0 + 34, "How the drugs change channel behaviour", size=19, fill=TITLE))
    rows = (("Benzodiazepines", "↑ FREQUENCY of opening; need GABA present (positive allosteric modulators); ceiling effect"),
            ("Barbiturates", "↑ DURATION of opening; at high concentration open the channel directly (no ceiling)"),
            ("Propofol, etomidate", "potentiate GABA and, at higher concentration, activate directly (etomidate: β₂/β₃)"),
            ("Volatile agents, neurosteroids", "potentiate GABA-A (volatiles also act on other targets, e.g. K⁺ channels)"),
            ("Flumazenil", "competitive antagonist at the BZ site; short half-life, so resedation can occur"),
            ("Not GABA-A", "ketamine, nitrous oxide and xenon act mainly as NMDA antagonists"))
    for i, (a, b) in enumerate(rows):
        y = y0 + 72 + i * 36
        o.append(text(80, y, a, size=16, fill="#b91c1c" if a == "Flumazenil" else "#111"))
        o.append(text(400, y, b, size=15, weight="600", fill="#333"))
    return W, H, "\n".join(o)


# ------------------------------------------------------------------ vitamin K cycle
def vitamin_k_cycle():
    W, H = 1600, 1080
    o = [title(W, "THE VITAMIN K CYCLE AND WARFARIN", "Reduced vitamin K drives γ-carboxylation; warfarin blocks its recycling")]
    A = (380, 350)    # hydroquinone
    B = (1000, 570)   # epoxide
    C = (380, 790)    # quinone
    # carboxylation of clotting factors (top)
    o.append(box(440, 200, 300, 70, ["Inactive precursors", sm("glutamate (Glu) residues")], fill="#f1f5f9"))
    o.append(box(1090, 200, 440, 96, ["Active factors II, VII, IX, X", "and proteins C and S",
                                      sm("γ-carboxyglutamate (Gla): bind Ca²⁺ and phospholipid")], fill="#fde68a", size=18))
    o.append(flow([(590, 200), (866, 200)], "#111", 4))
    o.append(text(745, 186, "γ-carboxylation", size=15, weight="600", fill="#555", anchor="middle"))
    o.append(line(745, 320, 745, 206, col="#111", w=2.5, dash="7 5"))
    # cycle
    o.append(flow([(545, 350), (1000, 350), (1000, 525)], "#111", 5))
    o.append(flow([(1000, 613), (1000, 790), (548, 790)], "#111", 5))
    o.append(flow([(250, 748), (250, 395)], "#111", 5))
    o.append(flow([(510, 748), (510, 395)], GREEN, 4, dash="9 6"))
    o.append(box(*A, 330, 84, ["Vitamin K hydroquinone", sm("reduced form, KH₂ (active cofactor)")], fill="#dcfce7", size=19))
    o.append(box(*B, 300, 84, ["Vitamin K epoxide", sm("oxidised, KO")], fill="#fde2e2", size=19))
    o.append(box(*C, 330, 84, ["Vitamin K quinone", sm("dietary / IV vitamin K₁ enters here")], fill="#fef3c7", size=19))
    o.append(box(745, 350, 300, 60, ["γ-glutamyl carboxylase", sm("needs CO₂ and O₂")], fill="#e0e7ff", size=17))
    o.append(box(780, 790, 280, 60, ["VKORC1", sm("vitamin K epoxide reductase")], fill="#e0e7ff", size=18))
    o.append(tag(780, 850, "WARFARIN blocks"))
    o.append(box(250, 570, 250, 60, ["VKORC1 (reductase)", sm("warfarin-sensitive")], fill="#e0e7ff", size=17))
    o.append(tag(250, 628, "WARFARIN blocks"))
    o.append(text(525, 530, ["NAD(P)H quinone", "reductase", "warfarin-insensitive:"], size=15, weight="600", fill="#166534", lh=19))
    o.append(text(525, 592, ["why high-dose", "vitamin K reverses", "warfarin"], size=14, weight="600", fill="#444", lh=18))
    # panels
    o.append(panel(1190, 470, 380, 255, "Warfarin pharmacology", [
        "Racemic: S-warfarin is more",
        "potent, cleared by CYP2C9",
        "(R-warfarin by other CYPs).",
        "VKORC1 and CYP2C9 variants",
        "explain dose variation; many",
        "interactions via CYP2C9.",
        "Highly protein bound;",
        "crosses the placenta."], size=15, lh=24))
    o.append(panel(60, 900, 1510, 150, "Onset and reversal", [
        "Factor VII and protein C have the shortest half-lives, so they fall first: an early procoagulant window (heparin bridging; warfarin skin necrosis).",
        "Factor II falls slowest, so full anticoagulation takes days. Reversal: IV vitamin K (takes hours, as new factors must be made);",
        "prothrombin complex concentrate (II, VII, IX, X) for immediate reversal in major bleeding or urgent surgery."], size=15, lh=24))
    return W, H, "\n".join(o)


# ------------------------------------------------------------------ atracurium
def atracurium_breakdown():
    W, H = 1600, 1080
    o = [title(W, "ATRACURIUM AND CISATRACURIUM: HOFMANN ELIMINATION AND ESTER HYDROLYSIS",
               "Organ-independent breakdown of benzylisoquinolinium neuromuscular blockers")]
    o.append(box(800, 175, 460, 74, ["Atracurium", sm("bisbenzylisoquinolinium diester (10 stereoisomers)")], fill="#fef3c7", size=22))
    o.append(box(400, 345, 420, 96, ["Hofmann elimination", sm("spontaneous, non-enzymatic"), sm("temperature- and pH-dependent")],
                 fill="#e0e7ff", size=19))
    o.append(box(1200, 345, 420, 96, ["Ester hydrolysis", sm("non-specific plasma esterases"), sm("(not plasma cholinesterase)")],
                 fill="#e0e7ff", size=19))
    o.append(flow([(570, 190), (400, 190), (400, 295)]))
    o.append(flow([(1030, 190), (1200, 190), (1200, 295)]))
    # products
    o.append(box(250, 545, 270, 80, ["Laudanosine", sm("tertiary amine")], fill="#fecaca", stroke="#b91c1c", size=20))
    o.append(box(560, 545, 280, 80, ["Monoquaternary", "acrylate"], fill="#f1f5f9", size=18))
    o.append(flow([(330, 395), (260, 503)]))
    o.append(flow([(470, 395), (550, 503)]))
    o.append(box(1060, 545, 270, 80, ["Monoquaternary", "alcohol"], fill="#f1f5f9", size=18))
    o.append(box(1360, 545, 260, 80, ["Monoquaternary", "acid"], fill="#f1f5f9", size=18))
    o.append(flow([(1130, 395), (1070, 503)]))
    o.append(flow([(1270, 395), (1350, 503)]))
    # cross links
    o.append(flow([(1060, 587), (1060, 632), (250, 632), (250, 589)], "#b91c1c", 3, dash="8 6"))
    o.append(text(810, 656, "the alcohol undergoes Hofmann elimination too, also yielding laudanosine", size=15, fill="#b91c1c", anchor="middle"))
    o.append(text(560, 610, "reactive; not clinically significant", size=13, weight="600", fill="#555", anchor="middle"))
    # laudanosine panel
    o.append(rect(60, 690, 470, 180, fill="#fff1f2", stroke="#dc2626", sw=2, rx=12))
    o.append(text(80, 724, "Laudanosine", size=19, fill="#b91c1c"))
    o.append(text(80, 754, ["Crosses the blood–brain barrier: CNS", "excitation and seizures (animal data,",
                            "high concentrations). Hepatic metabolism and",
                            "renal excretion: accumulates in renal failure", "and with long ICU infusions."],
                  size=15, weight="600", fill="#333", lh=22))
    # cisatracurium panel
    o.append(rect(565, 690, 480, 180, fill="#f0fdf4", stroke="#16a34a", sw=2, rx=12))
    o.append(text(585, 724, "Cisatracurium (1R-cis, 1′R-cis isomer)", size=19, fill="#166534"))
    o.append(text(585, 754, ["Broken down mainly by Hofmann elimination", "(little direct ester hydrolysis).",
                             "More potent (≈ 3–4×) → smaller dose → much", "less laudanosine and acrylate.",
                             "Negligible histamine release."], size=15, weight="600", fill="#333", lh=22))
    # temperature / pH panel
    o.append(rect(1080, 690, 460, 180, fill="#f8fafc", stroke="#94a3b8", sw=2, rx=12))
    o.append(text(1100, 724, "Organ-independent elimination", size=19, fill=TITLE))
    o.append(text(1100, 754, ["Duration largely unchanged in renal or", "hepatic failure, so useful in ICU and",
                              "multi-organ failure. Vials kept chilled at", "acidic pH to stop Hofmann breakdown", "in storage."],
                  size=15, weight="600", fill="#333", lh=22))
    # rate bar
    y = 960
    o.append(text(800, 910, "Rate of Hofmann elimination", size=19, fill=TITLE, anchor="middle"))
    o.append(line(420, y, 1180, y, col="#111", w=4, marker="ar"))
    o.append(line(1180, y, 420, y, col="#111", w=4, marker="ar"))
    o.append(circle(800, y, 9, fill="#111", stroke="#111", sw=1))
    o.append(text(800, y + 34, "normal pH and temperature", size=14, weight="600", fill="#555", anchor="middle"))
    o.append(box(250, y, 300, 70, ["SLOWER", sm("acidosis, hypothermia → prolonged block")], fill="#dbeafe", size=19))
    o.append(box(1350, y, 300, 70, ["FASTER", sm("alkalosis, hyperthermia → shorter block")], fill="#fee2e2", size=19))
    return W, H, "\n".join(o)


DIAGRAMS = {
    "paracetamol_metabolism": paracetamol_metabolism,
    "gabaa_receptor": gabaa_receptor,
    "vitamin_k_cycle": vitamin_k_cycle,
    "atracurium_breakdown": atracurium_breakdown,
}
