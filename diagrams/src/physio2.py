"""Physiology diagrams, set 2: circulation, reflexes, fluids, CSF, muscle and acid–base."""
import math
from common import *


def flow(pts, col="#111", w=4, dash=None, head=True):
    d = "M" + " L".join("%.0f,%.0f" % p for p in pts)
    return pathd(d, col, w, dash=dash, marker="ars" if head else None)


def box(cx, cy, w, h, lines, fill="#fff", size=18, col="#111", stroke="#111"):
    return boxlabel(cx, cy, w, h, lines, fill=fill, stroke=stroke, size=size, col=col)


# ------------------------------------------------------------------ fetal circulation
def fetal_circulation():
    W, H = 1640, 1120
    o = [title(W, "THE FETAL CIRCULATION", "Three shunts divert oxygenated placental blood past the liver and the lungs")]
    OX, MIX, DE = "#dc2626", "#9333ea", "#2563eb"
    # boxes
    o.append(box(640, 170, 330, 70, ["LUNGS", ("High PVR: ≈ 10% of output", {"size": 15, "weight": "600"})], fill="#e0f2fe"))
    o.append(box(440, 330, 170, 64, "Pulmonary artery", fill="#ede9fe", size=17))
    o.append(box(860, 330, 150, 64, "Aortic arch", fill="#fde2e2", size=17))
    o.append(box(1110, 200, 230, 64, ["Head, brain, arms", ("Pre-ductal: best-oxygenated", {"size": 14, "weight": "600"})], fill="#fff1f2", size=17))
    o.append(box(250, 470, 150, 64, ["SVC", ("from head", {"size": 14, "weight": "600"})], fill="#dbeafe", size=17))
    o.append(box(440, 560, 120, 70, "RA", fill="#ede9fe", size=22))
    o.append(box(440, 720, 120, 70, "RV", fill="#ede9fe", size=22))
    o.append(box(860, 560, 120, 70, "LA", fill="#fde2e2", size=22))
    o.append(box(860, 720, 120, 70, "LV", fill="#fde2e2", size=22))
    o.append(box(1110, 600, 230, 64, ["Descending aorta", ("Post-ductal: lower O₂", {"size": 14, "weight": "600"})], fill="#f3e8ff", size=17))
    o.append(box(1110, 760, 230, 64, "Lower body", fill="#f3e8ff", size=17))
    o.append(box(250, 880, 200, 80, ["LIVER", ("mostly bypassed", {"size": 14, "weight": "600"})], fill="#fef3c7", size=19))
    o.append(box(640, 1020, 300, 70, ["PLACENTA", ("Gas exchange", {"size": 15, "weight": "600"})], fill="#fde2e2", size=20))
    # vessels
    o.append(flow([(490, 1020), (250, 1020), (250, 925)], OX, 6))                     # umbilical vein
    o.append(text(370, 1006, "Umbilical vein", size=16, fill=OX, anchor="middle"))
    o.append(text(370, 1048, "PO₂ ≈ 4 kPa, SO₂ ≈ 80%", size=14, weight="600", fill="#555", anchor="middle"))
    o.append(flow([(250, 838), (250, 700), (380, 600)], OX, 6))                        # IVC to RA
    o.append(text(240, 760, "IVC", size=17, fill=OX, anchor="end"))
    o.append(flow([(250, 505), (250, 540), (378, 555)], DE, 5))                        # SVC to RA
    o.append(flow([(500, 560), (798, 560)], OX, 6))                                    # foramen ovale
    o.append(text(650, 545, "FORAMEN OVALE", size=17, fill=OX, anchor="middle"))
    o.append(text(650, 590, "RA → LA (IVC stream)", size=15, weight="600", fill="#555", anchor="middle"))
    o.append(flow([(440, 597), (440, 683)], DE, 5))                                    # RA to RV
    o.append(flow([(380, 720), (330, 720), (330, 330), (353, 330)], MIX, 5))           # RV to PA
    o.append(flow([(440, 298), (440, 250), (520, 210)], MIX, 3, dash="8 6"))           # PA to lungs (little)
    o.append(flow([(525, 330), (783, 330)], MIX, 6))                                   # ductus arteriosus
    o.append(text(655, 315, "DUCTUS ARTERIOSUS", size=17, fill=MIX, anchor="middle"))
    o.append(text(655, 360, "PA → aorta", size=15, weight="600", fill="#555", anchor="middle"))
    o.append(flow([(860, 597), (860, 683)], OX, 5))                                    # LA to LV
    o.append(flow([(920, 720), (960, 720), (960, 380), (905, 362)], OX, 6))            # LV to aorta
    o.append(flow([(935, 310), (990, 230)], OX, 5))                                    # arch to head
    o.append(flow([(935, 345), (1030, 420), (1110, 568)], MIX, 6))                     # descending aorta
    o.append(flow([(1110, 632), (1110, 728)], MIX, 5))
    o.append(flow([(1110, 792), (1110, 1020), (790, 1020)], DE, 6))                    # umbilical arteries
    o.append(text(1120, 900, "Umbilical arteries", size=16, fill=DE))
    o.append(text(1120, 920, "(from internal iliacs)", size=14, weight="600", fill="#555"))
    o.append(text(262, 800, "DUCTUS VENOSUS", size=16, fill=OX))
    o.append(text(262, 820, "(liver bypass)", size=14, weight="600", fill="#555"))
    # key
    for k, (c, t) in enumerate(((OX, "Best oxygenated"), (MIX, "Mixed"), (DE, "Deoxygenated"))):
        o.append(line(60, 150 + k * 30, 110, 150 + k * 30, col=c, w=6))
        o.append(text(120, 156 + k * 30, t, size=16, fill=c))
    # at-birth panel
    px = 1290
    o.append(rect(px, 300, 330, 470, fill="#f8fafc", stroke="#94a3b8", sw=2, rx=12))
    o.append(text(px + 165, 336, "AT BIRTH", size=21, fill=TITLE, anchor="middle"))
    items = (("Lungs expand", ["↓ PVR, ↑ pulmonary flow"]),
             ("Cord clamped", ["↑ SVR; placenta removed"]),
             ("Foramen ovale", ["Closes as LAP > RAP", "(functional at once;", "patent in ≈ 25% of adults)"]),
             ("Ductus arteriosus", ["Closes in hours–days:", "↑ PaO₂, ↓ prostaglandin E₂", "→ ligamentum arteriosum"]),
             ("Ductus venosus", ["→ ligamentum venosum"]),
             ("Umbilical vessels", ["Vein → ligamentum teres"]))
    y = 376
    for nm, ls in items:
        o.append(text(px + 20, y, nm, size=17))
        o.append(text(px + 20, y + 20, ls, size=14, weight="600", fill="#444", lh=18))
        y += 32 + 18 * len(ls)
    o.append(note(px, 810, ["Hypoxia, acidosis and cold keep", "PVR high: persistent pulmonary", "hypertension (reverts to fetal flow)."], size=15))
    return W, H, "\n".join(o)


# ------------------------------------------------------------------ RAAS
def raas():
    W, H = 1600, 1100
    o = [title(W, "THE RENIN–ANGIOTENSIN–ALDOSTERONE SYSTEM", "Defends blood pressure and circulating volume; drug targets in red")]
    o.append(box(330, 170, 520, 104, ["TRIGGERS", ("↓ renal perfusion pressure (afferent baroreceptor)", {"size": 15, "weight": "600"}),
                                      ("↓ NaCl at macula densa", {"size": 15, "weight": "600"}),
                                      ("β₁ sympathetic stimulation", {"size": 15, "weight": "600"})], fill="#f1f5f9"))
    o.append(box(330, 320, 360, 64, ["Renin", ("from juxtaglomerular (granular) cells", {"size": 14, "weight": "600"})], fill="#fef3c7"))
    o.append(box(800, 320, 300, 64, ["Angiotensinogen", ("from liver", {"size": 14, "weight": "600"})], fill="#f1f5f9"))
    o.append(box(800, 460, 300, 60, "Angiotensin I", fill="#f1f5f9"))
    o.append(box(800, 610, 300, 64, ["Angiotensin II", ("Octapeptide; AT₁ receptors", {"size": 14, "weight": "600"})], fill="#fde2e2", size=20))
    o.append(box(1240, 460, 260, 64, ["ACE", ("Lung endothelium", {"size": 14, "weight": "600"})], fill="#fef3c7"))
    o.append(box(1240, 320, 260, 64, ["Bradykinin", ("→ inactive peptides", {"size": 14, "weight": "600"})], fill="#f1f5f9"))
    o.append(flow([(330, 222), (330, 286)]))
    o.append(flow([(510, 320), (648, 320)]))
    o.append(flow([(800, 352), (800, 428)]))
    o.append(flow([(800, 490), (800, 576)]))
    o.append(flow([(1110, 470), (814, 533)], "#111", 3, dash="7 5"))
    o.append(flow([(1240, 428), (1240, 354)], "#111", 3, dash="7 5"))
    o.append(text(560, 300, "cleaves", size=15, weight="600", fill="#555", anchor="middle"))
    # effects
    eff = (("Arteriolar vasoconstriction", "↑ SVR", 180),
           ("Aldosterone (adrenal cortex)", "Na⁺ and water retention, K⁺ and H⁺ loss", 480),
           ("ADH release + thirst", "Water retention and intake", 800),
           ("Efferent arteriole constriction", "Maintains GFR", 1120),
           ("↑ Sympathetic activity", "Noradrenaline release", 1420))
    for nm, sub, x in eff:
        o.append(box(x, 790, 280, 74, [nm, (sub, {"size": 14, "weight": "600"})], fill="#fff1f2", size=16))
        o.append(flow([(800, 642), (x, 750)], "#111", 3))
    o.append(box(800, 940, 520, 66, ["↑ Blood pressure and ↑ circulating volume", ("Negative feedback: ↓ renin", {"size": 15, "weight": "600"})], fill="#dcfce7", size=19))
    for x, _a, _b in [(e[2], 0, 0) for e in eff]:
        o.append(line(x, 828, x, 870, col="#16a34a", w=2.5))
    o.append(line(180, 870, 1420, 870, col="#16a34a", w=2.5))
    o.append(flow([(800, 870), (800, 905)], "#16a34a", 3))
    o.append(flow([(540, 940), (60, 940), (60, 170), (68, 170)], "#16a34a", 3, dash="9 6"))
    o.append(text(72, 560, "inhibits", size=15, fill="#16a34a"))
    # drug tags
    def tag(x, y, s):
        w = 10.5 * len(s) + 26
        return rect(x - w / 2, y - 16, w, 30, fill="#fee2e2", stroke="#dc2626", sw=2, rx=15) + text(x, y + 6, s, size=15, fill="#b91c1c", anchor="middle")
    o.append(tag(330, 400, "β-blockers ↓ renin release"))
    o.append(tag(560, 400, "Aliskiren"))
    o.append(tag(1240, 530, "ACE inhibitors (also ↑ bradykinin: cough)"))
    o.append(tag(1085, 610, "ARBs (AT₁ blockers)"))
    o.append(tag(330, 905, "Spironolactone, eplerenone"))
    o.append(note(800, 1040, ["ANP and BNP (stretched atria and ventricles) oppose the system: natriuresis and vasodilation."], size=16, anchor="middle"))
    return W, H, "\n".join(o)


# ------------------------------------------------------------------ baroreceptor reflex
def baroreflex():
    W, H = 1600, 1040
    o = [title(W, "THE BARORECEPTOR REFLEX", "Response to a rise in arterial pressure (reversed for a fall)")]
    o.append(box(260, 210, 330, 90, ["↑ Arterial pressure", ("stretches vessel walls", {"size": 15, "weight": "600"})], fill="#fde2e2", size=20))
    o.append(box(170, 410, 260, 90, ["Carotid sinus", ("at carotid bifurcation", {"size": 14, "weight": "600"})], fill="#fff1f2"))
    o.append(box(170, 620, 260, 90, ["Aortic arch", ("receptors", {"size": 14, "weight": "600"})], fill="#fff1f2"))
    o.append(flow([(220, 256), (190, 363)]))
    o.append(flow([(120, 256), (120, 300), (20, 300), (20, 620), (38, 620)]))
    o.append(box(720, 510, 330, 110, ["Nucleus tractus", "solitarius (medulla)", ("integrates afferents", {"size": 14, "weight": "600"})], fill="#e0e7ff", size=19))
    o.append(flow([(300, 410), (553, 490)], BLUE, 4))
    o.append(text(430, 400, "CN IX (sinus nerve of Hering)", size=15, fill=BLUE, anchor="middle"))
    o.append(flow([(300, 620), (553, 540)], BLUE, 4))
    o.append(text(430, 612, "CN X (vagus)", size=15, fill=BLUE, anchor="middle"))
    o.append(text(430, 650, "↑ firing as pressure rises", size=14, weight="600", fill="#555", anchor="middle"))
    # efferents
    o.append(box(1130, 330, 330, 90, ["Nucleus ambiguus /", "dorsal vagal nucleus"], fill="#dcfce7", size=18))
    o.append(box(1130, 690, 330, 90, ["Vasomotor centre (RVLM)", ("inhibited", {"size": 15, "weight": "600"})], fill="#fef3c7", size=18))
    o.append(flow([(887, 480), (963, 360)], GREEN, 4))
    o.append(text(910, 400, "excites", size=15, fill=GREEN, anchor="end"))
    o.append(flow([(887, 540), (963, 660)], ORANGE, 4))
    o.append(text(910, 640, "inhibits", size=15, fill=ORANGE, anchor="end"))
    o.append(box(1130, 170, 330, 74, ["↑ Vagal tone → SA and AV nodes", ("↓ heart rate", {"size": 15, "weight": "600"})], fill="#f0fdf4", size=17))
    o.append(flow([(1130, 285), (1130, 209)], GREEN, 4))
    o.append(box(1130, 870, 400, 110, ["↓ Sympathetic outflow", ("↓ HR and contractility", {"size": 15, "weight": "600"}),
                                        ("↓ arteriolar tone (↓ SVR)", {"size": 15, "weight": "600"}),
                                        ("↓ venous tone (↓ venous return)", {"size": 15, "weight": "600"})], fill="#fffbeb", size=17))
    o.append(flow([(1130, 735), (1130, 813)], ORANGE, 4))
    o.append(box(720, 870, 300, 80, ["BP returns towards", "set point"], fill="#dcfce7", size=18))
    o.append(flow([(928, 870), (872, 870)], "#16a34a", 3))
    o.append(flow([(1300, 170), (1440, 170), (1440, 980), (720, 980), (720, 912)], "#16a34a", 3))
    # notes
    o.append(rect(40, 760, 470, 205, fill="#f8fafc", stroke="#94a3b8", sw=2, rx=12))
    o.append(text(60, 795, "Clinical points", size=19, fill=TITLE))
    o.append(text(60, 825, ["Fast (seconds): short-term BP control only",
                            "Most sensitive around normal MAP",
                            "Resets in chronic hypertension",
                            "Blunted by age, volatiles, diabetes",
                            "Carotid sinus massage: vagal response",
                            "Carotid endarterectomy can disrupt it"], size=15, weight="600", fill="#333", lh=24))
    return W, H, "\n".join(o)


# ------------------------------------------------------------------ Valsalva
def valsalva():
    W, H = 1500, 1060
    o = [title(W, "THE VALSALVA MANOEUVRE", "Forced expiration against a closed glottis (≈ 40 mmHg for 15 s)")]
    # time base 0–30 s; strain 5–20 s
    g = Graph(170, 560, 1080, 340, (0, 30), (60, 160))

    def bp_mean(t):
        if t < 5: return 100
        if t < 6.5: return 100 + 25 * math.sin((t - 5) / 1.5 * math.pi / 2)
        if t < 12: return 125 - 50 * (1 - math.exp(-(t - 6.5) / 1.8))
        if t < 20: return 78 + 14 * (1 - math.exp(-(t - 12) / 2.5))
        if t < 22: return 92 - 18 * math.sin((t - 20) / 2 * math.pi / 2)
        if t < 25: return 74 + 66 * math.sin((t - 22) / 3 * math.pi / 2)
        return 100 + 40 * math.exp(-(t - 25) / 2)

    def pp(t):
        return 18 if (t < 6.5 or t > 21) else 9
    pts = []
    for i in range(1500):
        t = 30 * i / 1499
        pts.append((t, bp_mean(t) + pp(t) * math.sin(2 * math.pi * t * 1.2)))
    o.append(rect(g.px(5, 0)[0], g.y0 - g.h, g.px(20, 0)[0] - g.px(5, 0)[0], g.h, fill="#f1f5f9", stroke="none", sw=0))
    o.append(g.axes("", "Arterial pressure (mmHg)", yticks=[60, 80, 100, 120, 140, 160]))
    o.append(g.pts(pts, RED, w=2.5))
    o.append(g.curve(bp_mean, 0, 30, "#111", w=3, dash="8 6"))
    for x1, x2, lab in ((5, 6.5, "I"), (6.5, 20, "II"), (20, 22, "III"), (22, 30, "IV")):
        X1, X2 = g.px(x1, 0)[0], g.px(x2, 0)[0]
        o.append(text((X1 + X2) / 2, g.y0 - g.h - 8, lab, size=24, fill=TITLE, anchor="middle"))
    o.append(g.label(12.5, 150, "STRAIN", size=18, col="#64748b", anchor="middle"))
    # HR panel
    h = Graph(170, 860, 1080, 200, (0, 30), (50, 110))

    def hr(t):
        if t < 5: return 72
        if t < 6.5: return 72 - 4 * (t - 5) / 1.5
        if t < 20: return 68 + 28 * (1 - math.exp(-(t - 6.5) / 3))
        if t < 22.5: return 96 + 2 * (t - 20)
        if t < 26: return 101 - 45 * (t - 22.5) / 3.5
        return 56 + 16 * (1 - math.exp(-(t - 26) / 2))
    o.append(rect(h.px(5, 0)[0], h.y0 - h.h, h.px(20, 0)[0] - h.px(5, 0)[0], h.h, fill="#f1f5f9", stroke="none", sw=0))
    o.append(h.axes("Time (s)", "Heart rate", xticks=[0, 5, 10, 15, 20, 25, 30], yticks=[50, 70, 90, 110]))
    o.append(h.curve(hr, 0, 30, BLUE, w=4))
    # phase notes
    notes = (("I", "Intrathoracic pressure squeezes aorta: BP ↑ briefly"),
             ("II", "Venous return ↓ → BP ↓, reflex ↑ HR; late recovery from vasoconstriction"),
             ("III", "Release: intrathoracic pressure falls → brief BP dip"),
             ("IV", "Venous return restored into constricted bed: overshoot + reflex bradycardia"))
    o.append(rect(170, 925, 1080, 120, fill="#f8fafc", stroke="#94a3b8", sw=1.5, rx=10))
    for k, (ph, t) in enumerate(notes):
        o.append(text(190, 952 + k * 26, ph, size=17, fill=TITLE))
        o.append(text(230, 952 + k * 26, t, size=15, weight="600", fill="#333"))
    o.append(note(1290, 400, ["Autonomic", "neuropathy:", "no overshoot,", "no HR change.", "", "Heart failure:", "'square wave'", "(BP stays up)."], size=15))
    return W, H, "\n".join(o)


# ------------------------------------------------------------------ body fluid compartments
def body_fluids():
    W, H = 1600, 1040
    o = [title(W, "BODY FLUID COMPARTMENTS", "70 kg adult man: total body water ≈ 60% of body weight (≈ 42 L)")]
    X0, Y0, BW, BH = 140, 180, 900, 520
    s = BW / 42
    icf, isf, pl = 28 * s, 10.5 * s, 3.5 * s
    o.append(rect(X0, Y0, icf, BH, fill="#dbeafe", stroke="#111", sw=3))
    o.append(rect(X0 + icf, Y0, isf, BH, fill="#dcfce7", stroke="#111", sw=3))
    o.append(rect(X0 + icf + isf, Y0, pl, BH, fill="#fecaca", stroke="#111", sw=3))
    o.append(text(X0 + icf / 2, Y0 + 230, "INTRACELLULAR", size=28, anchor="middle", fill="#1e3a8a"))
    o.append(text(X0 + icf / 2, Y0 + 270, "28 L  (⅔ of TBW, 40% body weight)", size=19, anchor="middle", fill="#1e3a8a"))
    o.append(text(X0 + icf + isf / 2, Y0 + 230, "INTERSTITIAL", size=17, anchor="middle", fill="#166534"))
    o.append(text(X0 + icf + isf / 2, Y0 + 260, "10.5 L", size=19, anchor="middle", fill="#166534"))
    o.append(f'<g transform="rotate(-90 {X0 + icf + isf + pl / 2} {Y0 + 260})">' +
             text(X0 + icf + isf + pl / 2, Y0 + 266, "PLASMA 3.5 L", size=17, anchor="middle", fill="#7f1d1d") + "</g>")
    # brackets
    o.append(line(X0 + icf, Y0 - 40, X0 + BW, Y0 - 40, w=3))
    o.append(text(X0 + icf + (BW - icf) / 2, Y0 - 52, "EXTRACELLULAR 14 L (⅓ of TBW)", size=18, anchor="middle"))
    o.append(line(X0 + icf + isf, Y0 - 8, X0 + icf + isf, Y0 + BH + 8, col="#b91c1c", w=6, dash="4 6"))
    o.append(text(X0 + icf + isf, Y0 + BH + 34, "Capillary wall", size=15, fill="#b91c1c", anchor="middle"))
    o.append(line(X0 + icf, Y0 - 8, X0 + icf, Y0 + BH + 8, col="#1e3a8a", w=6))
    o.append(text(X0 + icf, Y0 + BH + 34, "Cell membrane", size=15, fill="#1e3a8a", anchor="middle"))
    # composition table
    rows = (("", "ICF", "ISF", "Plasma"), ("Na⁺", "10", "140", "140"), ("K⁺", "150", "4", "4"), ("Cl⁻", "5", "115", "105"),
            ("HCO₃⁻", "10", "28", "24"), ("Protein", "high", "low", "≈ 70 g/L"))
    tx = 1110
    o.append(text(tx, 200, "Typical composition (mmol/L)", size=18, fill=TITLE))
    for r, row in enumerate(rows):
        for c, v in enumerate(row):
            o.append(text(tx + [0, 130, 230, 330][c], 240 + r * 34, v, size=17, weight="bold" if r == 0 or c == 0 else "600"))
    o.append(note(tx, 470, ["Blood volume ≈ 70 ml/kg (≈ 5 L):", "plasma + red cells.", "Transcellular fluid ≈ 1 L", "(CSF, pleural, GI)."], size=16))
    # where 1 L goes
    o.append(text(140, 800, "WHERE 1 LITRE OF INFUSED FLUID ENDS UP (at equilibrium)", size=20, fill=TITLE))
    fl = (("5% glucose", (667, 250, 83), "Distributes through total body water"),
          ("0.9% saline / Hartmann's", (0, 750, 250), "Distributes through the ECF"),
          ("Colloid (e.g. albumin 5%)", (0, 0, 1000), "Largely stays intravascular (if endothelium intact)"))
    for k, (nm, (a, b, c), note_) in enumerate(fl):
        y = 830 + k * 66
        o.append(text(140, y + 28, nm, size=17))
        x = 430
        for v, col in ((a, "#dbeafe"), (b, "#dcfce7"), (c, "#fecaca")):
            if v:
                w = v * 0.5
                o.append(rect(x, y + 6, w, 34, fill=col, stroke="#111", sw=1.5))
                if w > 60:
                    o.append(text(x + w / 2, y + 29, f"{v} ml", size=15, anchor="middle"))
                x += w
        o.append(text(x + 16, y + 29, note_, size=15, weight="600", fill="#444"))
    return W, H, "\n".join(o)


# ------------------------------------------------------------------ CSF circulation
def csf_circulation():
    W, H = 1600, 1080
    o = [title(W, "CEREBROSPINAL FLUID: PRODUCTION AND CIRCULATION", "Midline sagittal view (schematic); anterior to the left")]
    # skull / subarachnoid space, continuous with the spinal canal
    o.append(pathd("M200,720 C180,420 340,190 640,180 C950,172 1110,380 1110,640 C1110,800 1060,880 980,905 "
                   "L762,905 L762,1040 L638,1040 L638,905 L300,905 C230,885 205,800 200,720 Z", "#555", 5, fill="#e0f2fe"))
    o.append(pathd("M300,420 C380,240 620,190 760,206 C900,222 1010,300 1060,420", "#1e3a8a", 20))
    for x, y in ((470, 260), (640, 214), (820, 222)):
        o.append(ellipse(x, y + 14, 20, 13, fill="#93c5fd", stroke="#1e3a8a", sw=2))
    # cerebrum, cerebellum, brainstem and cord
    o.append(pathd("M265,700 C255,465 395,255 640,250 C885,245 1045,410 1045,600 C1045,660 1020,690 980,700 "
                   "C900,700 820,690 770,690 L650,690 C560,700 420,760 330,790 C285,780 268,745 265,700 Z", "#9a6b3c", 3, fill="#fde7cf"))
    o.append(ellipse(880, 780, 115, 62, fill="#fcd9b6", stroke="#9a6b3c", sw=3))
    o.append(pathd("M650,680 C662,760 665,840 665,1040 L735,1040 C735,840 745,760 775,680 Z", "#9a6b3c", 3, fill="#fbd5ad"))
    # ventricles
    o.append(pathd("M400,470 C420,370 560,340 700,355 C790,365 810,420 760,445 C700,470 570,465 490,500 C440,520 400,515 400,470 Z",
                   "#1d4ed8", 3, fill="#93c5fd"))
    o.append(ellipse(650, 540, 36, 58, fill="#93c5fd", stroke="#1d4ed8", sw=3))
    o.append(pathd("M668,594 C690,640 712,670 730,702", "#1d4ed8", 10))
    o.append(pathd("M726,698 L802,745 L742,792 Z", "#1d4ed8", 3, fill="#93c5fd"))
    for x, y in ((520, 440), (610, 415), (650, 520), (765, 745)):
        o.append(circle(x, y, 8, fill="#dc2626", stroke="#7f1d1d", sw=1.5))
    # flow
    F = "#0f172a"
    o.append(flow([(585, 452), (630, 490)], F, 3))
    o.append(flow([(758, 792), (768, 872)], F, 3))
    o.append(flow([(800, 885), (985, 885), (1068, 790), (1085, 620), (1078, 470)], F, 3))
    o.append(flow([(1040, 360), (970, 290), (900, 250)], F, 3))
    o.append(flow([(750, 910), (750, 1020)], F, 3))
    o.append(flow([(250, 700), (238, 520), (300, 360)], F, 3))

    def mk(x, y, n, lx=None, ly=None):
        r = ""
        if lx is not None:
            r += line(x, y, lx, ly, col="#111", w=2)
        return r + circle(x, y, 16, fill="#111", stroke="#fff", sw=2) + text(x, y + 6, str(n), size=16, fill="#fff", anchor="middle")
    o.append(mk(560, 318, 1))
    o.append(mk(594, 528, 2))
    o.append(mk(712, 548, 3))
    o.append(mk(728, 626, 4))
    o.append(mk(812, 702, 5))
    o.append(mk(800, 838, 6))
    o.append(mk(1077, 545, 7))
    o.append(mk(900, 150, 8, 822, 228))
    o.append(mk(330, 190, 9, 350, 330))
    o.append(mk(800, 980, 10, 756, 980))
    # key
    keys = (("Lateral ventricles (×2)", None),
            ("Foramen of Monro", "interventricular"),
            ("Third ventricle", None),
            ("Aqueduct of Sylvius", "narrowest point: common site of block"),
            ("Fourth ventricle", None),
            ("Foramina of Magendie and Luschka", "median (1) and lateral (2): exit to cisterns"),
            ("Subarachnoid space and cisterns", "around brain and cord"),
            ("Arachnoid granulations", "absorb CSF into venous blood (pressure-dependent)"),
            ("Superior sagittal sinus", None),
            ("Spinal subarachnoid space", "lumbar puncture below L1–L2"))
    kx = 1150
    o.append(rect(kx, 140, 435, 625, fill="#f8fafc", stroke="#94a3b8", sw=2, rx=12))
    y = 182
    for k, (nm, sub) in enumerate(keys):
        o.append(circle(kx + 30, y - 6, 14, fill="#111", stroke="#111", sw=1))
        o.append(text(kx + 30, y, str(k + 1), size=14, fill="#fff", anchor="middle"))
        o.append(text(kx + 56, y, nm, size=17))
        if sub:
            o.append(text(kx + 56, y + 20, sub, size=13, weight="600", fill="#475569"))
        y += 60 if sub else 44
    o.append(circle(kx + 30, y - 6, 9, fill="#dc2626", stroke="#7f1d1d", sw=1.5))
    o.append(text(kx + 56, y, "Choroid plexus", size=17, fill="#b91c1c"))
    o.append(text(kx + 56, y + 20, "in all four ventricles; most CSF made laterally", size=13, weight="600", fill="#475569"))
    o.append(rect(kx, 790, 435, 190, fill="#fff", stroke="#94a3b8", sw=2, rx=12))
    o.append(text(kx + 20, 824, "Numbers", size=19, fill=TITLE))
    o.append(text(kx + 20, 854, ["≈ 500 ml/day (0.35 ml/min)", "Volume ≈ 150 ml; turned over ≈ 3× daily",
                                 "Pressure 5–15 cmH₂O (lying)", "Glucose ≈ 60% of plasma; little protein",
                                 "Arrows: direction of CSF flow"], size=15, weight="600", fill="#333", lh=24))
    return W, H, "\n".join(o)


# ------------------------------------------------------------------ excitation–contraction coupling
def ec_coupling():
    W, H = 1600, 1060
    o = [title(W, "EXCITATION–CONTRACTION COUPLING IN SKELETAL MUSCLE", "Mechanical link between DHP receptor and RyR1; Ca²⁺ from the sarcoplasmic reticulum")]
    # sarcolemma and T-tubule
    o.append(rect(100, 170, 1000, 40, fill="#fde68a", stroke="#92400e", sw=3))
    o.append(text(120, 197, "Sarcolemma", size=18, fill="#92400e"))
    o.append(rect(520, 210, 80, 340, fill="#fde68a", stroke="#92400e", sw=3))
    o.append(rect(530, 205, 60, 10, fill="#fde68a", stroke="none", sw=0))
    o.append(text(560, 590, "T-tubule", size=17, fill="#92400e", anchor="middle"))
    # SR terminal cisternae either side
    for x in (240, 620):
        o.append(rect(x, 300, 260, 160, fill="#dbeafe", stroke="#1e3a8a", sw=3, rx=30))
        for k in range(6):
            o.append(circle(x + 40 + k * 36, 400, 8, fill="#22c55e", stroke="#166534", sw=1))
    o.append(text(350, 335, "SR terminal cisterna", size=16, fill="#1e3a8a", anchor="middle"))
    o.append(text(370, 440, "Ca²⁺ (bound to calsequestrin)", size=14, weight="600", fill="#166534", anchor="middle"))
    # DHPR and RyR1
    for side in (-1, 1):
        x = 560 + side * 40
        o.append(rect(x - 14, 340, 28, 50, fill="#a855f7", stroke="#581c87", sw=2, rx=6))
        rx = 560 + side * 74
        o.append(rect(rx - 16, 335, 32, 60, fill="#f97316", stroke="#7c2d12", sw=2, rx=6))
        o.append(line(x + side * 14, 365, rx - side * 16, 365, col="#111", w=4))
    # Ca release arrows
    o.append(flow([(634, 400), (700, 560), (720, 640)], GREEN, 5))
    o.append(flow([(486, 400), (420, 560), (400, 640)], GREEN, 5))
    o.append(text(760, 600, "Ca²⁺", size=20, fill=GREEN))
    # myofilaments
    o.append(rect(180, 660, 840, 160, fill="#fff7ed", stroke="#9a6b3c", sw=2, rx=12))
    for k in range(3):
        o.append(line(220, 700 + k * 40, 980, 700 + k * 40, col="#dc2626", w=6))
    for k in range(2):
        y = 720 + k * 40
        o.append(line(380, y, 820, y, col="#1e3a8a", w=12))
        for j in range(12):
            x = 400 + j * 36
            o.append(line(x, y, x + 12, y - 12, col="#1e3a8a", w=3))
    o.append(text(600, 850, "Actin (thin, with troponin–tropomyosin) and myosin (thick)", size=16, anchor="middle", fill="#555"))
    # SERCA
    o.append(flow([(860, 660), (860, 470)], "#0891b2", 5))
    o.append(text(870, 560, "SERCA (ATP)", size=17, fill="#0891b2"))
    # steps panel
    steps = ("Action potential spreads down the T-tubule",
             "DHP receptor (L-type Ca²⁺ channel) senses voltage",
             "Mechanically opens RyR1 on the SR",
             "Ca²⁺ floods the cytoplasm (≈ 100-fold rise)",
             "Ca²⁺ binds troponin C → tropomyosin shifts",
             "Myosin heads bind actin: cross-bridge cycling (ATP)",
             "SERCA pumps Ca²⁺ back into SR → relaxation")
    o.append(rect(1140, 170, 440, 490, fill="#f8fafc", stroke="#94a3b8", sw=2, rx=12))
    o.append(text(1160, 205, "Sequence", size=20, fill=TITLE))
    for k, st in enumerate(steps):
        y = 245 + k * 62
        o.append(circle(1176, y - 6, 14, fill="#111", stroke="#111", sw=1))
        o.append(text(1176, y, str(k + 1), size=15, fill="#fff", anchor="middle"))
        words = st.split(" ")
        l1, l2 = [], []
        for w in words:
            (l1 if len(" ".join(l1 + [w])) <= 30 and not l2 else l2).append(w)
        o.append(text(1200, y, [" ".join(l1)] + ([" ".join(l2)] if l2 else []), size=16, weight="600", fill="#333", lh=20))
    # key labels
    o.append(text(400, 264, "DHP receptor", size=17, fill="#7e22ce", anchor="end"))
    o.append(arrow(406, 260, 514, 338))
    o.append(text(780, 270, "RyR1", size=17, fill="#c2410c"))
    o.append(arrow(776, 266, 652, 340))
    o.append(rect(100, 890, 1480, 140, fill="#fff7ed", stroke="#f97316", sw=2, rx=12))
    o.append(text(120, 924, "Clinical", size=19, fill="#c2410c"))
    o.append(text(120, 952, ["Malignant hyperthermia: RyR1 (or CACNA1S) mutation → uncontrolled Ca²⁺ release with volatiles or suxamethonium.",
                             "Dantrolene blocks RyR1. Cardiac muscle differs: Ca²⁺ entry via L-type channels triggers RyR2 (Ca²⁺-induced Ca²⁺ release).",
                             "Smooth muscle has no troponin: Ca²⁺–calmodulin activates myosin light-chain kinase."], size=15, weight="600", fill="#333", lh=24))
    return W, H, "\n".join(o)


# ------------------------------------------------------------------ Davenport diagram
def davenport():
    W, H = 1500, 1080
    o = [title(W, "THE DAVENPORT DIAGRAM", "Plasma HCO₃⁻ against pH, with PCO₂ isobars and the blood buffer line")]
    g = Graph(170, 900, 900, 700, (7.0, 7.8), (0, 50))
    o.append(g.axes("pH", "Plasma HCO₃⁻ (mmol/L)", xticks=[7.0, 7.1, 7.2, 7.3, 7.4, 7.5, 7.6, 7.7, 7.8],
                    yticks=[0, 10, 20, 30, 40, 50]))

    def iso(p):
        return lambda ph: 0.23 * p * 10 ** (ph - 6.1)
    for p, col, lab in ((2.7, BLUE, "PCO₂ 2.7 kPa"), (5.3, "#111", "PCO₂ 5.3 kPa"), (8.0, RED, "PCO₂ 8 kPa"), (10.7, "#7f1d1d", "PCO₂ 10.7 kPa")):
        f = iso(p)
        hi = min(7.8, 6.1 + math.log10(50 / (0.23 * p)))
        o.append(g.curve(f, 7.0, hi, col, w=3.5))
        if hi < 7.8:
            o.append(g.label(hi, f(hi), lab, col=col, size=16, dx=-10, dy=-8, anchor="end"))
        else:
            o.append(g.label(7.68, 28, lab, col=col, size=16, anchor="end"))
    # buffer line through (7.4, 24), slope -25 mmol/L per pH
    o.append(g.curve(lambda ph: 24 - 25 * (ph - 7.4), 7.05, 7.75, GREEN, w=3, dash="10 7"))
    o.append(g.label(7.08, 24 + 25 * 0.32, "Blood buffer line", col=GREEN, size=16, dy=-14))
    o.append(g.dot(7.4, 24, "#111", r=9))
    o.append(g.label(7.4, 24, "Normal (7.4, 24)", size=16, dx=10, dy=64))
    # disturbance arrows
    dist = ((7.24, 28, RED, "Respiratory acidosis"), (7.56, 20, BLUE, "Respiratory alkalosis"),
            (7.21, 15.6, "#b45309", "Metabolic acidosis"), (7.52, 32, PURPLE, "Metabolic alkalosis"))
    for x2, y2, col, _t in dist:
        o.append(line(*g.px(7.4, 24), *g.px(x2, y2), col=col, w=5, marker="ars"))
    o.append(rect(1100, 200, 380, 520, fill="#f8fafc", stroke="#94a3b8", sw=2, rx=12))
    for k, (_x, _y, col, t) in enumerate(dist):
        y = 560 + k * 36
        o.append(line(1120, y - 6, 1170, y - 6, col=col, w=5, marker="ars"))
        o.append(text(1192, y, t, size=17, fill=col))
    o.append(text(1120, 235, "Reading it", size=20, fill=TITLE))
    o.append(text(1120, 268, ["Respiratory changes move along", "the buffer line (non-bicarbonate",
                              "buffers, mainly Hb).", "", "Metabolic changes move along a", "PCO₂ isobar.", "",
                              "Compensation moves the point", "towards pH 7.4: respiratory by",
                              "shifting isobar, metabolic by", "renal HCO₃⁻ change (days)."], size=16, weight="600", fill="#333", lh=22))
    o.append(note(1100, 770, ["Isobars from Henderson–", "Hasselbalch:", "HCO₃⁻ = 0.23 × PCO₂ × 10^(pH − 6.1)"], size=15))
    return W, H, "\n".join(o)


DIAGRAMS = {
    "fetal_circulation": fetal_circulation,
    "raas": raas,
    "baroreflex": baroreflex,
    "valsalva": valsalva,
    "body_fluids": body_fluids,
    "csf_circulation": csf_circulation,
    "ec_coupling": ec_coupling,
    "davenport": davenport,
}
