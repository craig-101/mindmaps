"""Anatomy diagrams."""
from common import *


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


# ------------------------------------------------------------- larynx
def larynx():
    W, H = 1400, 1260
    X, Yc = 700, 470
    mucosa, dark, cord = "#f4a6a6", "#4c0f1c", "#fffdf5"
    o = [title(W, "THE LARYNX AT LARYNGOSCOPY", "Anterior (epiglottis) at the top, posterior (arytenoids) at the bottom")]
    o.append(ellipse(X, Yc, 330, 330, fill="#e88b8b", stroke="#111", sw=3))
    # tongue base and vallecula
    o.append(pathd(f"M{X - 300},{Yc - 140} Q{X},{Yc - 480} {X + 300},{Yc - 140}", "#111", 2, fill="#f6b8b0"))
    o.append(pathd(f"M{X - 130},{Yc - 258} Q{X},{Yc - 318} {X + 130},{Yc - 258} Q{X},{Yc - 278} {X - 130},{Yc - 258} Z", "none", 0, fill=dark))
    # piriform fossae
    for s_ in (-1, 1):
        o.append(ellipse(X + s_ * 205, Yc + 60, 34, 105, fill=dark, stroke="none", sw=0))
    # aryepiglottic folds (outer boundary of laryngeal inlet)
    inlet = (f"M{X - 175},{Yc - 205} C{X - 245},{Yc - 30} {X - 200},{Yc + 140} {X - 95},{Yc + 205} "
             f"L{X + 95},{Yc + 205} C{X + 200},{Yc + 140} {X + 245},{Yc - 30} {X + 175},{Yc - 205} Z")
    o.append(pathd(inlet, "#111", 3, fill="#f7c0c0"))
    # vestibular (false) folds
    for s_ in (-1, 1):
        o.append(pathd(f"M{X + s_ * 8},{Yc - 165} L{X + s_ * 140},{Yc + 150} L{X + s_ * 100},{Yc + 158} L{X + s_ * 2},{Yc - 150} Z",
                       "#b45a5a", 1.5, fill="#eb9a9a"))
    # glottis + trachea
    o.append(pathd(f"M{X},{Yc - 160} L{X - 62},{Yc + 150} L{X + 62},{Yc + 150} Z", "none", 0, fill=dark))
    for k in range(4):
        yy = Yc - 40 + k * 45
        o.append(pathd(f"M{X - 12 - k * 11},{yy} Q{X},{yy + 14} {X + 12 + k * 11},{yy}", "#a3586a", 3))
    # true vocal cords
    for s_ in (-1, 1):
        o.append(pathd(f"M{X + s_ * 2},{Yc - 160} L{X + s_ * 62},{Yc + 150} L{X + s_ * 95},{Yc + 150} L{X + s_ * 6},{Yc - 162} Z",
                       "#888", 1.5, fill=cord))
    # arytenoids: corniculate + cuneiform tubercles, interarytenoid notch
    for s_ in (-1, 1):
        o.append(ellipse(X + s_ * 72, Yc + 188, 34, 26, fill="#f9caca", stroke="#111", sw=2))
        o.append(ellipse(X + s_ * 140, Yc + 150, 20, 26, fill="#f9caca", stroke="#111", sw=2))
    o.append(pathd(f"M{X - 40},{Yc + 205} Q{X},{Yc + 175} {X + 40},{Yc + 205}", "#111", 2))
    o.append(ellipse(X, Yc + 262, 70, 14, fill=dark, stroke="none", sw=0))
    # epiglottis
    o.append(pathd(f"M{X - 190},{Yc - 205} Q{X},{Yc - 300} {X + 190},{Yc - 205} Q{X},{Yc - 165} {X - 190},{Yc - 205} Z",
                   "#111", 3, fill="#fbd0d0"))
    L, R = 300, 1100
    c = "#333"
    o.append(label(L, 170, "Vallecula", ["Tip of Macintosh blade sits here", "(lifts epiglottis via hyoepiglottic lig.)"], (X - 60, Yc - 278), "L", c))
    o.append(label(L, 290, "Epiglottis", [], (X - 120, Yc - 215), "L", c))
    o.append(label(L, 390, "Vestibular (false) fold", [], (X - 75, Yc - 20), "L", c, curve=-0.05))
    o.append(label(L, 480, "True vocal cord", ["Pale, avascular"], (X - 47, Yc + 20), "L", c, curve=0.08))
    o.append(label(L, 600, "Piriform fossa", ["Foreign bodies lodge here"], (X - 215, Yc + 80), "L", c))
    o.append(label(L, 720, "Cuneiform tubercle", [], (X - 150, Yc + 160), "L", c))
    o.append(label(R, 260, "Aryepiglottic fold", [], (X + 205, Yc - 80), "R", c))
    o.append(label(R, 380, "Glottis (rima glottidis)", ["Tracheal rings visible", "through the opening"], (X + 12, Yc + 20), "R", c, curve=-0.08))
    o.append(label(R, 560, "Corniculate tubercle", ["Over the arytenoid cartilage"], (X + 90, Yc + 180), "R", c))
    o.append(label(R, 680, "Interarytenoid notch", ["Posterior commissure"], (X + 10, Yc + 196), "R", c))
    o.append(label(R, 780, "Oesophagus", [], (X + 50, Yc + 262), "R", c))
    # nerve supply box
    by = 860
    o.append(rect(40, by, 760, 360, fill="#f8fafc", stroke="#111", sw=2, rx=10))
    o.append(text(60, by + 34, "Nerve supply (larynx: all from the vagus, CN X)", size=21, fill=TITLE))
    rows = [("Superior laryngeal n. – internal branch", "Sensory: mucosa ABOVE the cords"),
            ("Superior laryngeal n. – external branch", "Motor: cricothyroid (tenses cords)"),
            ("Recurrent laryngeal nerve", "Motor: all other intrinsic muscles;"),
            ("", "sensory: mucosa BELOW the cords"),
            ("Posterior cricoarytenoid", "The ONLY abductor of the cords"),
            ("Glossopharyngeal nerve (CN IX)", "Sensory: vallecula, anterior epiglottis")]
    for i, (a, b) in enumerate(rows):
        o.append(text(60, by + 80 + i * 40, a, size=17))
        o.append(text(440, by + 80 + i * 40, b, size=17, weight="600", fill="#1d4ed8"))
    o.append(note(60, by + 330, "Unilateral RLN palsy: cord in paramedian position (hoarse). Bilateral: stridor, airway obstruction.", size=15))
    # Cormack-Lehane
    o.append(rect(830, by, 530, 360, fill="#f8fafc", stroke="#111", sw=2, rx=10))
    o.append(text(850, by + 34, "Cormack–Lehane grades", size=21, fill=TITLE))
    descs = ["Most of glottis", "Posterior glottis /\narytenoids only", "Epiglottis only", "Epiglottis not seen"]
    for i in range(4):
        cx, cy = 900 + i * 128, by + 160
        o.append(circle(cx, cy, 52, fill="#e88b8b", stroke="#111", sw=2))
        if i <= 2:
            o.append(pathd(f"M{cx - 38},{cy - 28} Q{cx},{cy - 58} {cx + 38},{cy - 28} Q{cx},{cy - 16} {cx - 38},{cy - 28} Z", "#111", 1.5, fill="#fbd0d0"))
        if i == 0:
            o.append(pathd(f"M{cx},{cy - 18} L{cx - 16},{cy + 32} L{cx + 16},{cy + 32} Z", "none", 0, fill=dark))
            for s_ in (-1, 1):
                o.append(line(cx, cy - 18, cx + s_ * 20, cy + 32, col=cord, w=5))
        if i <= 1:
            for s_ in (-1, 1):
                o.append(circle(cx + s_ * 14, cy + 38, 9, fill="#f9caca", stroke="#111", sw=1.5))
        if i == 1:
            o.append(line(cx - 10, cy + 22, cx - 16, cy + 32, col=cord, w=4))
            o.append(line(cx + 10, cy + 22, cx + 16, cy + 32, col=cord, w=4))
        o.append(text(cx, cy + 82, str(i + 1), size=22, anchor="middle"))
        o.append(note(cx, cy + 106, descs[i].split("\n"), size=14, anchor="middle"))
    return W, H, "\n".join(o)


# ------------------------------------------------------- lumbar puncture
def lp_layers():
    W, H = 1400, 980
    o = [title(W, "LAYERS CROSSED AT LUMBAR PUNCTURE (MIDLINE)", "Sagittal view in the gap between two spinous processes; posterior (skin) on the left")]
    top, bot = 250, 680
    bands = [  # x1, x2, fill, name, details, label row (top / bottom)
        (110, 150, "#f5c9a8", "Skin", [], "t"),
        (150, 270, "#fde68a", "Subcutaneous fat", [], "b"),
        (270, 300, "#d1d5db", "Supraspinous ligament", ["Joins spinous process tips"], "t"),
        (300, 450, "#eef2f7", "Interspinous ligament", ["Between spinous processes"], "b"),
        (450, 495, "#f59e0b", "Ligamentum flavum", ["Yellow, elastic: 'give'", "then loss of resistance"], "t"),
        (495, 560, "#fef3c7", "Epidural space", ["Fat, veins", "4–6 cm deep"], "b"),
        (560, 572, "#8b5cf6", "Dura mater", [], "t"),
        (572, 580, "#c4b5fd", "Arachnoid mater", ["Subdural space between", "dura and arachnoid"], "b"),
        (580, 800, "#dbeafe", "Subarachnoid space", ["CSF + cauda equina", "(cord ends L1–2 adult)"], "t"),
        (800, 812, "#8b5cf6", "", [], ""),
        (812, 850, "#fef3c7", "", [], ""),
        (850, 872, "#d1d5db", "Posterior longitudinal lig.", [], "b"),
        (872, 1150, "#fbf1cc", "Vertebral body / disc", [], "t"),
    ]
    for x1, x2, f, *_ in bands:
        o.append(rect(x1, top, x2 - x1, bot - top, fill=f, stroke="#555", sw=1))
    # interspinous fibres
    for k in range(9):
        o.append(line(305, top + 20 + k * 46, 445, top + 46 + k * 46, col="#b8c2cf", w=2))
    # epidural veins
    for y in (310, 560, 620):
        o.append(circle(530, y, 11, fill="#93c5fd", stroke="#1d4ed8", sw=1.5))
    # cauda equina
    for k in range(7):
        y = top + 40 + k * 58
        o.append(pathd(f"M590,{y} C650,{y - 8} 730,{y + 8} 795,{y}", "#a16207", 3))
    # needle
    ny = 455
    o.append(rect(20, ny - 14, 70, 28, fill="#e5e7eb", stroke="#111", sw=2, rx=4))
    o.append(pathd(f"M90,{ny - 4} L690,{ny - 4} L715,{ny} L690,{ny + 4} L90,{ny + 4} Z", "#111", 1.5, fill="#9ca3af"))
    o.append(text(55, ny - 26, "Spinal needle", size=16, anchor="middle"))
    # labels
    for x1, x2, f, name, det, row in bands:
        if not name:
            continue
        cx = (x1 + x2) / 2
        if row == "t":
            ly = 222 if name not in ("Supraspinous ligament", "Dura mater") else 160
            if name == "Ligamentum flavum":
                ly = 118
            if name == "Dura mater":
                ly = 180
            if name == "Subarachnoid space":
                ly = 200
            o.append(line(cx, ly + 8 + 18 * len(det), cx, top - 2, w=1.6, marker="ar"))
            o.append(text(cx, ly - 6, name, size=17, anchor="middle"))
            o.append(note(cx, ly + 14, det, size=14.5, anchor="middle", col="#1d4ed8"))
        else:
            ly = 720 if name not in ("Arachnoid mater",) else 840
            if name == "Interspinous ligament":
                ly = 860
            if name == "Posterior longitudinal lig.":
                ly = 720
            o.append(line(cx, ly - 22, cx, bot + 2, w=1.6, marker="ar"))
            tx = cx - 20 if name == "Epidural space" else cx
            o.append(text(tx, ly, name, size=17, anchor="middle"))
            o.append(note(tx, ly + 20, det, size=14.5, anchor="middle", col="#1d4ed8"))
    o.append(note(910, 760, ["Spinal: needle continues through dura +", "arachnoid → CSF flows back.",
                             "Epidural: stop at loss of resistance", "after ligamentum flavum.",
                             "Paramedian approach avoids supraspinous", "and interspinous ligaments."], size=16, col="#333"))
    o.append(text(1010, 470, "ANTERIOR →", size=18, fill="#666", anchor="middle"))
    return W, H, "\n".join(o)


# ---------------------------------------------------- intercostal space
def intercostal():
    W, H = 1500, 960
    o = [title(W, "THE INTERCOSTAL SPACE", "Coronal section · the neurovascular bundle runs in the costal groove")]
    # skin & fat (outside, left); pleura & lung (inside, right)
    o.append(rect(200, 130, 80, 700, fill="#f5c9a8", stroke="#555", sw=1))
    o.append(rect(280, 130, 110, 700, fill="#fde68a", stroke="#555", sw=1))
    o.append(rect(760, 130, 360, 700, fill="#fde2e2", stroke="none", sw=0))
    o.append(line(760, 130, 760, 830, col="#2563eb", w=4))
    o.append(line(780, 130, 780, 830, col="#93c5fd", w=4))
    o.append(text(940, 480, "LUNG", size=26, fill="#b45a5a", anchor="middle"))
    # muscles: three layers between ribs
    layers = [(390, 500, "#fca5a5", 1), (500, 620, "#f87171", -1), (620, 700, "#ef4444", 1)]
    for x1, x2, col, d in layers:
        o.append(rect(x1, 130, x2 - x1, 700, fill=col, stroke="#7f1d1d", sw=1.5))
        for k in range(15):
            y = 140 + k * 44
            o.append(line(x1 + 6, y + (30 if d < 0 else 0), x2 - 6, y + (0 if d < 0 else 30), col="#7f1d1d", w=1.4))
    o.append(rect(700, 130, 60, 700, fill="#fff7ed", stroke="#555", sw=1))
    # ribs (upper with costal groove on inferior inner border; lower)
    upper = "M380,190 C380,150 700,150 712,190 L712,330 C712,350 690,352 668,340 L640,318 C620,340 600,350 560,352 L420,352 C390,350 380,340 380,320 Z"
    lower = "M380,600 C380,580 700,580 712,600 L712,740 C712,770 700,780 668,780 L420,780 C390,778 380,770 380,750 Z"
    o.append(pathd(upper, "#111", 3, fill="#fbf1cc"))
    o.append(pathd(lower, "#111", 3, fill="#fbf1cc"))
    o.append(text(540, 260, "RIB (upper)", size=20, anchor="middle"))
    o.append(text(540, 700, "RIB (lower)", size=20, anchor="middle"))
    # neurovascular bundle in costal groove (between internal and innermost)
    for i, (col, lab) in enumerate(((BLUE, "V"), (RED, "A"), ("#facc15", "N"))):
        y = 352 + i * 30
        o.append(circle(640, y, 13, fill=col, stroke="#111", sw=2))
        o.append(text(640, y + 6, lab, size=15, anchor="middle", fill="#111" if lab == "N" else "#fff"))
    # collateral branches above lower rib
    o.append(circle(650, 585, 7, fill="#facc15", stroke="#111", sw=1.5))
    o.append(circle(670, 585, 7, fill=RED, stroke="#111", sw=1.5))
    # needle
    o.append(pathd("M40,555 L700,555", "#111", 6))
    o.append(pathd("M700,551 L740,555 L700,559 Z", "#111", 1, fill="#111"))
    o.append(rect(20, 541, 40, 28, fill="#e5e7eb", stroke="#111", sw=2, rx=4))
    o.append(text(40, 530, "Needle / drain", size=16))
    o.append(text(20, 600, ["Insert just ABOVE", "the rib below"], size=17, fill=GREEN, lh=20))
    L, R = 180, 1140
    o.append(label(L, 160, "Skin", [], (240, 160), "L", "#333"))
    o.append(label(L, 250, "Subcutaneous", ["fat"], (330, 245), "L", "#333"))
    for cx, nm in ((445, "External intercostal"), (560, "Internal intercostal"), (683, "Innermost intercostal")):
        o.append(f'<g transform="rotate(-90 {cx} 455)">' + text(cx, 461, nm, size=17, fill="#fff", anchor="middle") + "</g>")
    o.append(label(R, 420, "Neurovascular bundle", ["Vein, Artery, Nerve (VAN)", "top to bottom, in the costal groove,", "between internal and innermost layers"], (655, 382), "R", "#333"))
    o.append(label(R, 560, "Collateral branches", ["Along upper border of", "the rib below"], (678, 590), "R", "#333"))
    o.append(label(R, 660, "Parietal pleura", [], (762, 680), "R", BLUE))
    o.append(label(R, 730, "Visceral pleura", [], (781, 730), "R", "#3b82f6"))
    o.append(note(200, 880, ["Safe triangle for chest drains: anterior border of latissimus dorsi, lateral border of pectoralis major,",
                             "line above the 5th intercostal space (nipple level), apex below the axilla. Intercostal nerve block: posterior angle of rib.",
                             "External intercostal fibres run down and forward (hands in pockets); internal intercostal fibres run down and back."], size=16))
    return W, H, "\n".join(o)


# ----------------------------------------------------- femoral triangle
def femoral_triangle():
    W, H = 1300, 1170
    o = [title(W, "FEMORAL TRIANGLE (RIGHT THIGH, ANTERIOR VIEW)", "Lateral → medial: Nerve, Artery, Vein, Empty space, Lymphatics (NAVEL)")]
    asis, pt, apex = (260, 210), (900, 330), (620, 900)
    # thigh skin outline
    o.append(pathd("M190,170 C170,500 300,900 420,1060 L860,1060 C930,800 1000,500 960,260", "#999", 2, fill="#fdf1e6"))
    # floor: iliopsoas & pectineus
    o.append(poly([(360, 240), (620, 290), (600, 880), (470, 600)], fill="#fbd5d5", stroke="#c08080", sw=1.5))
    o.append(poly([(620, 290), (860, 335), (630, 880)], fill="#f8c4c4", stroke="#c08080", sw=1.5))
    o.append(text(485, 460, "Iliopsoas", size=16, weight="700", fill="#9f4646", anchor="middle"))
    o.append(text(740, 470, "Pectineus", size=16, weight="700", fill="#9f4646", anchor="middle"))
    # sartorius (lateral border) and adductor longus (medial border)
    o.append(pathd(f"M{asis[0] - 20},{asis[1]} L{asis[0] + 30},{asis[1] - 10} L{apex[0] + 40},{apex[1] + 160} L{apex[0] - 20},{apex[1] + 170} Z",
                   "#7f1d1d", 2, fill="#f87171"))
    o.append(pathd(f"M{pt[0] - 40},{pt[1] - 5} L{pt[0] + 10},{pt[1] + 10} L{apex[0] + 60},{apex[1] + 120} L{apex[0] + 10},{apex[1] + 100} Z",
                   "#7f1d1d", 2, fill="#ef4444"))
    o.append(f'<g transform="rotate(67 440 625)">' + text(440, 625, "SARTORIUS", size=19, fill="#fff", anchor="middle") + "</g>")
    o.append(f'<g transform="rotate(-73 764 668)">' + text(764, 674, "ADDUCTOR LONGUS", size=16, fill="#fff", anchor="middle") + "</g>")
    # inguinal ligament
    o.append(pathd(f"M{asis[0]},{asis[1]} Q580,320 {pt[0]},{pt[1]}", "#111", 6))
    o.append(circle(*asis, 10, fill="#fbf1cc", stroke="#111", sw=2))
    o.append(circle(*pt, 10, fill="#fbf1cc", stroke="#111", sw=2))
    # contents
    xs = [(505, "#facc15", "N"), (565, RED, "A"), (625, BLUE, "V"), (700, GREEN, "L")]
    for x, col, lab in xs:
        if lab == "L":
            for k in range(4):
                o.append(circle(x + (k % 2) * 10, 360 + k * 26, 7, fill=col, stroke="#111", sw=1.5))
            continue
        bend = 40 if lab != "N" else 70
        d = f"M{x},230 C{x},400 {x + (apex[0] - x) * 0.6},{apex[1] - 260} {apex[0] + (x - 565) * 0.25},{apex[1] + bend}"
        o.append(pathd(d, col, 18 if lab != "N" else 12))
        o.append(text(x, 222, lab, size=20, anchor="middle"))
    # femoral nerve branches
    for dx in (-60, -20, 25):
        o.append(pathd(f"M520,430 Q{520 + dx},500 {520 + dx * 1.6},560", "#facc15", 5))
    # great saphenous vein
    o.append(pathd("M780,1060 C760,800 700,560 640,470", BLUE, 9))
    # femoral sheath
    o.append(pathd("M540,300 C530,420 560,470 600,520 L730,520 C735,440 735,360 725,300", "#111", 2.5, dash="9 7"))
    L, R = 250, 1010
    o.append(label(L, 330, "Femoral nerve", ["L2–4; OUTSIDE the sheath,", "deep to fascia iliaca"], (500, 330), "L", "#a16207"))
    o.append(label(L, 120, "ASIS", [], (asis[0] - 4, asis[1] - 10), "L", "#333"))
    o.append(label(R, 150, "Inguinal ligament", ["ASIS → pubic tubercle", "(base of the triangle)"], (720, 302), "R", "#333"))
    o.append(label(R, 270, "Pubic tubercle", [], (pt[0] + 10, pt[1] - 4), "R", "#333"))
    o.append(label(R, 390, "Femoral canal", ["Lymphatics, node of Cloquet;", "site of femoral hernia"], (712, 400), "R", GREEN))
    o.append(label(R, 510, "Femoral sheath", ["Encloses artery, vein", "and canal"], (732, 500), "R", "#333"))
    o.append(label(R, 650, "Femoral vein", ["Medial to artery"], (625, 600), "R", BLUE, curve=-0.05))
    o.append(label(R, 790, "Great saphenous vein", ["Joins femoral vein via", "the saphenous opening"], (735, 820), "R", BLUE))
    o.append(label(L, 560, "Femoral artery", ["Mid-inguinal point", "(midway ASIS – symphysis)"], (575, 520), "L", RED, curve=0.05))
    o.append(label(L, 860, "Apex", ["Continues as the", "adductor (subsartorial) canal"], (apex[0] - 10, apex[1] + 10), "L", "#333"))
    o.append(note(120, 1112, ["Roof: fascia lata (cribriform fascia). Floor: iliopsoas (lateral), pectineus and adductor longus (medial).",
                              "Femoral nerve block: lateral to the artery, under fascia lata AND fascia iliaca."], size=16))
    return W, H, "\n".join(o)


# --------------------------------------------------- autonomic nervous system
def autonomic():
    W, H = 1400, 1040
    o = [title(W, "AUTONOMIC AND SOMATIC EFFERENT PATHWAYS", "Neurotransmitters and receptors at each synapse")]
    rows = [
        ("Somatic", None, [("ACh", "Nicotinic (Nm)", "#111")], "Skeletal muscle", "#fee2e2"),
        ("Parasympathetic", (0.72, "Ganglion near / in the organ"),
         [("ACh", "Nicotinic (Nn)", PURPLE), ("ACh", "Muscarinic", PURPLE)], "Effector organ", "#ede9fe"),
        ("Sympathetic", (0.32, "Paravertebral chain / prevertebral ganglia"),
         [("ACh", "Nicotinic (Nn)", RED), ("Noradrenaline", "α / β adrenergic", RED)], "Effector organ", "#fee2e2"),
        ("Sympathetic: sweat glands", (0.32, ""),
         [("ACh", "Nicotinic (Nn)", RED), ("ACh", "Muscarinic", RED)], "Sweat gland", "#fee2e2"),
        ("Sympathetic: adrenal medulla", (0.55, "Chromaffin cells = modified ganglion"),
         [("ACh", "Nicotinic (Nn)", RED)], "Adrenaline (80%) + NA into blood", "#fef3c7"),
    ]
    x0, x1 = 420, 1120
    for i, (name, gang, syn, eff, ef) in enumerate(rows):
        y = 190 + i * 150
        o.append(text(40, y + 7, name, size=20, fill=TITLE))
        o.append(boxlabel(x0 - 30, y, 70, 60, "CNS", fill="#e0e7ff", size=17))
        col = syn[0][2]
        if gang is None:
            o.append(line(x0 + 5, y, x1 - 10, y, col=col, w=4))
            o.append(text((x0 + x1) / 2, y - 28, syn[0][0], size=19, anchor="middle"))
            o.append(text((x0 + x1) / 2, y + 30, syn[0][1], size=17, weight="600", fill="#555", anchor="middle"))
            o.append(text((x0 + x1) / 2, y + 52, "(no ganglion: single myelinated α motor neuron)", size=15, weight="600", fill="#888", anchor="middle"))
        else:
            f, glab = gang
            gx = x0 + (x1 - x0) * f
            o.append(line(x0 + 5, y, gx - 26, y, col=col, w=4))
            if name.endswith("medulla"):
                o.append(boxlabel(gx, y, 120, 60, "Adrenal", fill="#fde68a", size=17))
                o.append(line(gx + 60, y, x1 - 10, y, col=ORANGE, w=4, dash="10 7"))
                o.append(text((gx + x1) / 2 + 30, y - 16, "Blood-borne", size=16, weight="600", fill=ORANGE, anchor="middle"))
            else:
                o.append(circle(gx, y, 24, fill="#fef9c3", stroke="#111", sw=2.5))
                o.append(line(gx + 26, y, x1 - 10, y, col=col, w=4, dash="12 7"))
                o.append(text((gx + x1) / 2, y - 16, syn[1][0], size=19, anchor="middle"))
                o.append(text((gx + x1) / 2, y + 30, syn[1][1], size=17, weight="600", fill="#555", anchor="middle"))
            o.append(text((x0 + gx) / 2, y - 16, syn[0][0], size=19, anchor="middle"))
            o.append(text((x0 + gx) / 2, y + 30, syn[0][1], size=17, weight="600", fill="#555", anchor="middle"))
            if glab:
                o.append(text(gx, y + 52 if not name.endswith("medulla") else y + 52, glab, size=14.5, weight="600", fill="#888", anchor="middle"))
        o.append(boxlabel(x1 + 70, y, 150, 60, eff.split(" (")[0] if len(eff) > 20 else eff, fill=ef, size=16))
        if name.endswith("medulla"):
            o.append(text(x1 + 70, y + 50, "(80% adrenaline, 20% NA)", size=14, weight="600", fill="#888", anchor="middle"))
    o.append(note(40, 900, ["Solid line = preganglionic (myelinated B fibres); dashed = postganglionic (unmyelinated C fibres).",
                            "Sympathetic: THORACOLUMBAR outflow (T1–L2), short preganglionic, long postganglionic fibres.",
                            "Parasympathetic: CRANIOSACRAL outflow (CN III, VII, IX, X; S2–S4), long preganglionic, short postganglionic fibres.",
                            "Ganglion blockers (trimetaphan) act at Nn; neuromuscular blockers at Nm; atropine/glycopyrronium at muscarinic receptors."],
                  size=16.5, col="#333"))
    return W, H, "\n".join(o)


# ------------------------------------------------------ liver sinusoid
def liver_sinusoid():
    W, H = 1600, 1080

    def lab(x, y, name, contents, target, colour, below=True):
        """Name + coloured lines; leader leaves from under the text (labels above) or above it (labels below)."""
        lines = [name] + [(c, {"size": 17, "weight": "600", "fill": colour}) for c in contents]
        t = text(x, y, lines, size=21, lh=21)
        sy = y + 21 * len(contents) + 10 if below else y - 24
        return t + "\n" + arrow(x + 30, sy, target[0], target[1])
    o = [title(W, "THE LIVER SINUSOID AND ACINUS", "Blood flows from the portal triad to the central vein; bile flows the opposite way")]
    o.append('<defs><linearGradient id="o2g" x1="0" x2="1" y1="0" y2="0">'
             '<stop offset="0" stop-color="#f9a8a8"/><stop offset="1" stop-color="#c7b8f5"/></linearGradient></defs>')
    X1, X2 = 320, 1280                      # sinusoid extent
    ST, SB = 420, 510                       # sinusoid lumen top / bottom
    # space of Disse
    o.append(rect(X1, ST - 28, X2 - X1, 28, fill="#fef3c7", stroke="none", sw=0))
    o.append(rect(X1, SB, X2 - X1, 28, fill="#fef3c7", stroke="none", sw=0))
    # lumen with O2 gradient
    o.append(rect(X1, ST, X2 - X1, SB - ST, fill="url(#o2g)", stroke="none", sw=0))
    # fenestrated endothelium (gaps)
    for y in (ST, SB):
        o.append(line(X1, y, X2, y, col=PURPLE, w=5, dash="34 10", cap="butt"))
    # hepatocyte plates: two rows each side, bile canaliculus between rows
    n = 9
    cw = (X2 - X1) / n
    bile = []
    for top, rows in ((True, (ST - 28 - 80, ST - 28 - 162)), (False, (SB + 28, SB + 28 + 82))):
        for r, y in enumerate(rows):
            for k in range(n):
                x = X1 + k * cw
                o.append(rect(x + 2, y, cw - 4, 80, fill="#fde2c8", stroke="#9a5b2c", sw=2, rx=8))
                o.append(circle(x + cw / 2, y + 40, 13, fill="#c08457", stroke="#7c3f14", sw=1.5))
        # microvilli into Disse
        edge = ST - 28 if top else SB + 28
        for k in range(n * 6):
            x = X1 + 8 + k * cw / 6
            o.append(line(x, edge, x, edge + (10 if top else -10), col="#9a5b2c", w=1.6))
        cy = (rows[0] + rows[1] + 80) / 2 if top else rows[1] - 1
        cy = ST - 28 - 81 if top else SB + 28 + 81
        bd = "M%d,%d L%d,%d C%d,%d 262,%d 252,%d" % (X2, cy, X1, cy, X1 - 30, cy, cy, 515 if top else 557)
        bile.append(pathd(bd, GREEN, 5, marker="ars"))
    # Kupffer cells (in lumen, on the wall) and stellate cells (in Disse)
    for cx, cy in ((560, SB - 16), (1030, ST + 16)):
        o.append(ellipse(cx, cy, 46, 16, fill="#a78bfa", stroke="#4c1d95", sw=2))
        o.append(circle(cx - 12, cy, 6, fill="#4c1d95", stroke="none", sw=0))
    for cx, cy in ((800, ST - 14), (1150, SB + 14)):
        o.append(ellipse(cx, cy, 40, 11, fill="#facc15", stroke="#854d0e", sw=2))
        for d in (-18, -4, 10):
            o.append(circle(cx + d, cy, 3.5, fill="#fff", stroke="#854d0e", sw=1))
    # red cells and flow arrow
    for k, (dx, dy) in enumerate(((380, 445), (450, 482), (660, 440), (740, 480), (880, 450), (1110, 485), (1200, 440))):
        o.append(ellipse(dx, dy, 13, 7, fill="#dc2626", stroke="#7f1d1d", sw=1))
    o.append(line(600, 465, 960, 465, col="#111", w=5, marker="ars"))
    o.append(text(780, 455, "BLOOD", size=18, anchor="middle"))

    # portal triad
    o.append(ellipse(190, 465, 120, 150, fill="#e5e7eb", stroke="#6b7280", sw=2))
    o.append(circle(190, 430, 50, fill="#a5b4fc", stroke="#1e3a8a", sw=3))
    o.append(text(190, 437, "PV", size=22, anchor="middle"))
    o.append(circle(140, 535, 24, fill="#f87171", stroke="#7f1d1d", sw=3))
    o.append(text(140, 541, "HA", size=16, anchor="middle"))
    o.append(circle(240, 535, 22, fill="#86efac", stroke="#166534", sw=3))
    o.append(text(240, 541, "BD", size=16, anchor="middle"))
    o.append(pathd("M238,425 C280,430 300,455 320,455", "#1e3a8a", 8))
    o.append(pathd("M160,530 C230,500 280,480 320,475", "#b91c1c", 5))
    o += bile
    o.append(text(190, 655, "PORTAL TRIAD", size=20, anchor="middle"))
    o.append(note(190, 680, ["Portal vein ≈ 75% of flow", "Hepatic artery ≈ 25%", "Each gives ≈ half the O₂"],
                  size=15, anchor="middle"))
    # central vein
    o.append(circle(1400, 465, 82, fill="#c7d2fe", stroke="#312e81", sw=3))
    o.append(text(1400, 458, "CENTRAL", size=18, anchor="middle"))
    o.append(text(1400, 480, "VEIN", size=18, anchor="middle"))
    o.append(line(X2, 465, 1318, 465, col="#312e81", w=8))
    o.append(note(1400, 580, ["Terminal hepatic venule", "→ hepatic veins → IVC"], size=15, anchor="middle"))

    # labels above
    o.append(lab(340, 135, "Hepatocyte plates", ["One to two cells thick"], (420, 250), "#9a5b2c"))
    o.append(lab(680, 135, "Bile canaliculus", ["Between hepatocytes; bile", "flows towards the bile duct"], (640, ST - 113), GREEN))
    o.append(lab(1080, 135, "Space of Disse", ["Plasma meets hepatocyte", "microvilli: exchange site"], (920, ST - 12), "#a16207"))
    # labels below
    o.append(lab(440, 740, "Kupffer cell", ["Resident macrophage:", "clears gut bacteria, endotoxin"], (545, SB - 10), PURPLE, below=False))
    o.append(lab(790, 740, "Fenestrated endothelium", ["No basement membrane:", "plasma reaches hepatocytes"], (870, SB + 2), PURPLE, below=False))
    o.append(lab(1130, 740, "Stellate (Ito) cell", ["Stores vitamin A;", "drives fibrosis"], (1150, SB + 24), "#a16207", below=False))

    # acinar zones
    zy = 860
    zones = (("ZONE 1 · periportal", "#fca5a5", ["Highest O₂ and nutrients", "Gluconeogenesis, β-oxidation,", "urea cycle, bile acid uptake"]),
             ("ZONE 2 · midzonal", "#f5c4d8", ["Intermediate", "Yellow fever damage"]),
             ("ZONE 3 · centrilobular", "#c4b5fd", ["Lowest O₂; most CYP450", "Glycolysis, lipogenesis", "Damaged first by hypoxia,", "paracetamol, halothane hepatitis"]))
    zw = (X2 - X1) / 3
    for k, (nm, col, lines) in enumerate(zones):
        x = X1 + k * zw
        o.append(rect(x + 3, zy, zw - 6, 44, fill=col, stroke="#111", sw=2, rx=8))
        o.append(text(x + zw / 2, zy + 29, nm, size=19, anchor="middle"))
        o.append(note(x + zw / 2, zy + 76, lines, size=16, anchor="middle", col="#333"))
    o.append(text(X1 - 20, zy + 29, "Acinus", size=19, anchor="end"))
    return W, H, "\n".join(o)


DIAGRAMS = {
    "skull_base": skull_base,
    "larynx": larynx,
    "lumbar_puncture_layers": lp_layers,
    "intercostal_space": intercostal,
    "femoral_triangle": femoral_triangle,
    "autonomic_pathways": autonomic,
    "liver_sinusoid": liver_sinusoid,
}
