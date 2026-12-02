"""Anatomy diagrams, set 2: dermatomes, epidural space, cord blood supply, bronchial tree with DLT, neck for central access."""
import math
from common import *


def flow(pts, col="#111", w=4, dash=None, head=True):
    d = "M" + " L".join("%.0f,%.0f" % p for p in pts)
    return pathd(d, col, w, dash=dash, marker="ars" if head else None)


def sm(s, fill="#444"):
    return (s, {"size": 14, "weight": "600", "fill": fill})


def panel(x, y, w, h, head, lines, size=15, lh=22):
    return (rect(x, y, w, h, fill="#f8fafc", stroke="#94a3b8", sw=2, rx=12) +
            text(x + 20, y + 34, head, size=19, fill=TITLE) +
            text(x + 20, y + 64, lines, size=size, weight="600", fill="#333", lh=lh))


def lab(x, y, name, tx, ty, sub=None, anchor="start", col="#111"):
    """Label with a leader that starts at the end of the name, never through the text."""
    r = text(x, y, name, size=17, anchor=anchor, fill=col)
    if sub:
        r += text(x, y + 19, sub, size=13, weight="600", fill="#555", anchor=anchor)
    wdt = 9.6 * len(name)
    x0, x1 = (x, x + wdt) if anchor == "start" else (x - wdt, x)
    ax = x1 + 6 if tx > x1 else (x0 - 6 if tx < x0 else (x0 + x1) / 2)
    return r + line(ax, y - 6, tx, ty, col="#111", w=1.8) + circle(tx, ty, 3.5, fill="#111", stroke="#111", sw=1)


SKIN, SKINE = "#fde7cf", "#9a6b3c"


# ------------------------------------------------------------------ dermatomes
def dermatomes():
    W, H = 1440, 1110
    o = [title(W, "DERMATOMES: KEY LANDMARKS", "Anterior view; levels that matter for testing neuraxial and regional blocks")]
    # body (front view, symmetric about x=560)
    cx = 560

    def side(s):
        p = [(cx, 300), (cx - s * 115, 300), (cx - s * 150, 320), (cx - s * 205, 600), (cx - s * 215, 650),
             (cx - s * 190, 655), (cx - s * 168, 600), (cx - s * 125, 400), (cx - s * 105, 520), (cx - s * 115, 620),
             (cx - s * 100, 960), (cx - s * 110, 1010), (cx - s * 40, 1010), (cx - s * 50, 960), (cx - s * 12, 660), (cx, 660)]
        return p
    for s in (1, -1):
        o.append(poly(side(s), fill=SKIN, stroke=SKINE, sw=3))
    o.append(rect(cx - 12, 300, 24, 362, fill=SKIN, stroke="none", sw=0))
    o.append(rect(cx - 25, 250, 50, 60, fill=SKIN, stroke=SKINE, sw=3))
    o.append(rect(cx - 23, 290, 46, 22, fill=SKIN, stroke="none", sw=0))
    o.append(ellipse(cx, 195, 55, 68, fill=SKIN, stroke=SKINE, sw=3))
    # hands: thumbs lateral
    for s in (1, -1):
        hx = cx - s * 200
        o.append(ellipse(hx, 690, 24, 42, fill=SKIN, stroke=SKINE, sw=3))
        o.append(ellipse(hx - s * 24, 672, 9, 22, fill=SKIN, stroke=SKINE, sw=2.5))
    # trunk levels
    lv = ((360, "T4", "Nipples", RED), (412, "T6", "Xiphisternum", ORANGE), (520, "T10", "Umbilicus", GREEN), (606, "L1", "Inguinal ligament", BLUE))
    for y, nm, desc, col in lv:
        o.append(line(cx - 108, y, cx + 108, y, col=col, w=3, dash="9 6"))
        o.append(text(cx + 260, y + 6, nm, size=20, fill=col))
        o.append(text(cx + 310, y + 6, desc, size=16, weight="600", fill="#333"))
        o.append(line(cx + 112, y, cx + 250, y, col=col, w=1.5))
    for x in (cx - 45, cx + 45):
        o.append(circle(x, 360, 6, fill=SKINE, stroke=SKINE, sw=1))
    o.append(circle(cx, 520, 6, fill=SKINE, stroke=SKINE, sw=1))
    o.append(pathd(f"M{cx - 105},585 L{cx - 20},640 M{cx + 105},585 L{cx + 20},640", BLUE, 2.5))
    # C3/4 cape
    o.append(text(cx + 260, 302, "C4", size=20, fill=PURPLE))
    o.append(text(cx + 310, 302, "Over the clavicles ('cape')", size=16, weight="600", fill="#333"))
    o.append(line(cx + 140, 312, cx + 250, 298, col=PURPLE, w=1.5))
    o.append(text(cx + 260, 250, "C2–C3", size=20, fill=PURPLE))
    o.append(text(cx + 330, 250, "Angle of jaw, neck (C2 back of head)", size=16, weight="600", fill="#333"))
    o.append(line(cx + 50, 240, cx + 250, 244, col=PURPLE, w=1.5))
    # upper limb (patient's right = screen left)
    for sg in (1, -1):
        o.append(ellipse(cx - sg * 78, 1018, 42, 15, fill=SKIN, stroke=SKINE, sw=3))
    up = (("C5", "Lateral upper arm (regimental badge)", (cx - 150, 360), 360),
          ("T2", "Medial upper arm, axilla", (cx - 128, 425), 430),
          ("T1", "Medial forearm", (cx - 172, 560), 520),
          ("C6", "Thumb, lateral forearm", (cx - 230, 668), 600),
          ("C8", "Little finger, medial hand", (cx - 178, 712), 670),
          ("C7", "Middle finger", (cx - 200, 730), 740))
    for nm, desc, (tx, ty), y in up:
        o.append(text(60, y, nm, size=20, fill=BLUE))
        o.append(text(60, y + 20, desc, size=14, weight="600", fill="#333"))
        o.append(line(100, y - 7, tx, ty, col="#64748b", w=1.5) + circle(tx, ty, 5, fill=BLUE, stroke="#111", sw=1))
    lo = (("L2", "Anterior thigh", (cx - 70, 720), 810),
          ("L3", "Medial knee", (cx - 50, 820), 870),
          ("L4", "Medial leg, medial malleolus", (cx - 50, 985), 930),
          ("L5", "Lateral leg, dorsum of foot, big toe", (cx - 62, 1014), 990),
          ("S1", "Lateral foot, little toe, sole", (cx - 116, 1020), 1050))
    for nm, desc, (tx, ty), y in lo:
        o.append(text(60, y, nm, size=20, fill=GREEN))
        o.append(text(60, y + 20, desc, size=14, weight="600", fill="#333"))
        o.append(line(100, y - 7, tx, ty, col="#64748b", w=1.5) + circle(tx, ty, 5, fill=GREEN, stroke="#111", sw=1))
    o.append(text(cx + 260, 680, "S2–S4", size=20, fill=GREEN))
    o.append(text(cx + 330, 680, "Perineum ('saddle')", size=16, weight="600", fill="#333"))
    o.append(line(cx + 20, 668, cx + 250, 675, col="#64748b", w=1.5))
    o.append(panel(cx + 250, 740, 600, 270, "Block heights needed", [
        "Caesarean section: T4 bilaterally to cold, S5 below",
        "Inguinal hernia repair: T10",
        "TURP, vaginal surgery: T10",
        "Hip and lower limb: T12–L1",
        "", "Test with ethyl chloride (cold) and touch;",
        "cold block is usually 1–2 segments above touch"], size=15, lh=24))
    return W, H, "\n".join(o)


# ------------------------------------------------------------------ epidural space
def epidural_space():
    W, H = 1500, 1080
    o = [title(W, "THE EPIDURAL SPACE: LUMBAR CROSS-SECTION", "Transverse view through an interspace; posterior at the bottom, where the needle enters")]
    cx = 640
    BONE, BONEE = "#f5f0e6", "#7c6f57"
    # skin and fat
    o.append(rect(300, 860, 680, 40, fill=SKIN, stroke=SKINE, sw=2))
    o.append(rect(300, 780, 680, 80, fill="#fef9c3", stroke="none", sw=0))
    # vertebral body
    o.append(ellipse(cx, 240, 180, 95, fill=BONE, stroke=BONEE, sw=4))
    # pedicles, transverse processes
    for s in (-1, 1):
        o.append(poly([(cx + s * 120, 300), (cx + s * 160, 310), (cx + s * 175, 420), (cx + s * 130, 440)], fill=BONE, stroke=BONEE, sw=4))
        o.append(poly([(cx + s * 160, 360), (cx + s * 330, 380), (cx + s * 335, 420), (cx + s * 170, 420)], fill=BONE, stroke=BONEE, sw=4))
        o.append(poly([(cx + s * 175, 420), (cx + s * 130, 440), (cx + s * 24, 600), (cx + s * 40, 640), (cx + s * 200, 470)],
                      fill=BONE, stroke=BONEE, sw=4))
    # canal contents: epidural fat
    canal = f"M{cx - 120},310 C{cx - 60},300 {cx + 60},300 {cx + 120},310 L{cx + 128},438 L{cx + 22},590 L{cx - 22},590 L{cx - 128},438 Z"
    o.append(pathd(canal, "#d97706", 2, fill="#fde68a"))
    # ligamentum flavum
    for s in (-1, 1):
        o.append(line(cx + s * 128, 442, cx + s * 22, 592, col="#ca8a04", w=14))
    # veins
    for x, y in ((cx - 95, 330), (cx + 95, 330), (cx - 60, 318), (cx + 60, 318)):
        o.append(circle(x, y, 10, fill="#3b82f6", stroke="#1e3a8a", sw=1.5))
    # dural sac
    o.append(ellipse(cx, 420, 88, 95, fill="#dbeafe", stroke="#1e3a8a", sw=4))
    o.append(ellipse(cx, 420, 80, 87, fill="#e0f2fe", stroke="#60a5fa", sw=1.5, extra='stroke-dasharray="4 4"'))
    for k in range(14):
        a = k * 2 * math.pi / 14
        o.append(circle(cx + 45 * math.cos(a) + (8 if k % 2 else -4), 415 + 40 * math.sin(a), 8, fill="#fcd34d", stroke="#92400e", sw=1.5))
    # nerve roots leaving
    for s in (-1, 1):
        o.append(pathd(f"M{cx + s * 80},380 C{cx + s * 130},370 {cx + s * 170},350 {cx + s * 220},330", "#92400e", 10))
        o.append(pathd(f"M{cx + s * 80},380 C{cx + s * 130},370 {cx + s * 170},350 {cx + s * 220},330", "#fcd34d", 5))
    # interspinous / supraspinous ligament
    o.append(rect(cx - 14, 600, 28, 180, fill="#e7e5e4", stroke="#78716c", sw=2))
    o.append(rect(cx - 30, 770, 60, 18, fill="#d6d3d1", stroke="#78716c", sw=2))
    # needle
    o.append(rect(cx - 5, 560, 10, 450, fill="#cbd5e1", stroke="#334155", sw=2))
    o.append(poly([(cx - 5, 560), (cx + 5, 560), (cx + 9, 552), (cx - 2, 548)], fill="#334155", stroke="#334155", sw=1))
    o.append(pathd(f"M{cx + 230},1010 L{cx + 20},560", "#64748b", 3, dash="9 7"))
    o.append(text(cx + 240, 1030, "Paramedian approach", size=14, weight="600", fill="#64748b"))
    o.append(text(cx + 16, 1040, "Midline Tuohy needle", size=15, fill="#334155"))
    # labels
    o.append(lab(60, 210, "Vertebral body", cx - 160, 230))
    o.append(lab(60, 330, "Epidural veins", cx - 98, 330, sub="valveless (Batson's plexus)"))
    o.append(lab(60, 420, "Transverse process", cx - 300, 400))
    o.append(lab(60, 520, "Ligamentum flavum", cx - 80, 520, sub="'give' on loss of resistance"))
    o.append(lab(60, 640, "Lamina", cx - 100, 540))
    o.append(lab(60, 700, "Interspinous ligament", cx - 14, 690))
    o.append(lab(60, 790, "Supraspinous ligament", cx - 30, 779))
    o.append(lab(60, 830, "Subcutaneous fat", 340, 820))
    o.append(lab(60, 880, "Skin", 340, 880))
    o.append(lab(1440, 300, "Nerve root", cx + 200, 336, anchor="end"))
    o.append(lab(1440, 380, "Dura and arachnoid", cx + 88, 420, anchor="end"))
    o.append(lab(1440, 450, "CSF and cauda equina", cx + 40, 430, anchor="end"))
    o.append(lab(1440, 520, "Epidural fat", cx + 100, 440, anchor="end"))
    o.append(lab(1440, 600, "Posterior epidural space", cx + 8, 552, anchor="end", sub="4–6 mm deep at L2–3 in the midline"))
    o.append(panel(1000, 660, 460, 320, "Points", [
        "Skin to epidural space ≈ 4–6 cm in most", "adults (range 2–9 cm)", "",
        "Space extends foramen magnum to", "sacral hiatus; contents: fat, veins,", "arteries, lymphatics, nerve roots", "",
        "Negative pressure is greatest in", "thoracic region"], size=15, lh=24))
    return W, H, "\n".join(o)


# ------------------------------------------------------------------ spinal cord blood supply
def cord_blood_supply():
    W, H = 1520, 1080
    o = [title(W, "BLOOD SUPPLY OF THE SPINAL CORD", "One anterior and two posterior spinal arteries, reinforced by segmental arteries")]
    x0 = 430
    o.append(rect(x0 - 32, 200, 64, 760, fill="#fde7cf", stroke=SKINE, sw=3, rx=30))
    o.append(rect(x0 - 32, 470, 64, 200, fill="#fecaca", stroke="none", sw=0))
    o.append(rect(x0 - 32, 200, 64, 760, fill="none", stroke=SKINE, sw=3, rx=30))
    o.append(line(x0 + 20, 180, x0 + 20, 960, col=RED, w=5))
    o.append(pathd(f"M{x0 - 120},120 C{x0 - 80},150 {x0 - 20},150 {x0 + 20},185", RED, 6))
    o.append(pathd(f"M{x0 + 160},120 C{x0 + 120},150 {x0 + 60},150 {x0 + 20},185", RED, 6))
    o.append(text(x0 + 170, 125, "Vertebral arteries", size=16, fill=RED))
    ax = 700
    aorta = f"M{ax},150 C{ax + 40},180 {ax + 40},250 {ax},300 L{ax},980"
    o.append(pathd(aorta, RED, 34))
    o.append(pathd(aorta, "#fca5a5", 26))
    o.append(text(ax + 30, 1000, "Aorta", size=17, fill=RED))
    for y, big in ((300, False), (380, False), (560, False), (640, False), (720, True), (860, False)):
        w = 8 if big else 3.5
        o.append(pathd(f"M{ax - 14},{y} C{ax - 120},{y + 10} {x0 + 140},{y - 20} {x0 + 22},{y - 6}", RED, w))
    o.append(lab(745, 720, "Artery of Adamkiewicz", ax + 14, 720, sub="T9–L2 in 75%, usually left-sided", col=RED))
    o.append(lab(745, 380, "Segmental arteries", ax + 14, 380, sub="radicular: intercostal and lumbar"))
    o.append(lab(40, 180, "Anterior spinal artery", x0 + 20, 215, sub="both vertebrals, at foramen magnum"))
    o.append(lab(40, 560, "Watershed: T4–T8", x0 - 30, 570, sub="least collateral supply", col="#b91c1c"))
    for y1, y2, nm in ((200, 400, "Cervical"), (400, 780, "Thoracic"), (780, 960, "Lumbar / sacral")):
        o.append(line(x0 - 60, y1 + 4, x0 - 60, y2 - 4, col="#64748b", w=3))
        o.append(f'<g transform="rotate(-90 {x0 - 76} {(y1 + y2) / 2})">' + text(x0 - 76, (y1 + y2) / 2 + 6, nm, size=15, fill="#64748b", anchor="middle") + "</g>")
    # cross-section
    cx, cy, r = 1240, 360, 135
    o.append(text(cx, 168, "Cross-section (anterior at bottom)", size=18, fill=TITLE, anchor="middle"))
    o.append(circle(cx, cy, r, fill="#dbeafe", stroke="#111", sw=3))
    dy = -45
    hw = math.sqrt(r * r - dy * dy)
    o.append(pathd(f"M{cx - hw:.1f},{cy + dy} A{r},{r} 0 1,0 {cx + hw:.1f},{cy + dy} Z", "#111", 0, fill="#fecaca"))
    o.append(circle(cx, cy, r, fill="none", stroke="#111", sw=3))
    butterfly = (f"M{cx},{cy - 10} C{cx - 25},{cy - 30} {cx - 50},{cy - 105} {cx - 35},{cy - 115} C{cx - 18},{cy - 100} {cx - 18},{cy - 40} {cx - 9},{cy - 18} "
                 f"C{cx - 36},{cy} {cx - 90},{cy + 27} {cx - 80},{cy + 72} C{cx - 45},{cy + 80} {cx - 18},{cy + 36} {cx},{cy + 18} "
                 f"C{cx + 18},{cy + 36} {cx + 45},{cy + 80} {cx + 80},{cy + 72} C{cx + 90},{cy + 27} {cx + 36},{cy} {cx + 9},{cy - 18} "
                 f"C{cx + 18},{cy - 40} {cx + 18},{cy - 100} {cx + 35},{cy - 115} C{cx + 50},{cy - 105} {cx + 25},{cy - 30} {cx},{cy - 10} Z")
    o.append(pathd(butterfly, "#57534e", 2, fill="#d6d3d1"))
    o.append(circle(cx, cy + r + 4, 12, fill=RED, stroke="#7f1d1d", sw=2))
    for sg in (-1, 1):
        o.append(circle(cx + sg * 62, cy - r + 16, 9, fill=RED, stroke="#7f1d1d", sw=2))
    o.append(text(cx, cy + r + 42, "Anterior spinal artery: anterior ⅔", size=15, fill=RED, anchor="middle"))
    o.append(text(cx, cy - r - 14, "Posterior spinal arteries (×2): posterior ⅓", size=15, fill="#1d4ed8", anchor="middle"))
    o.append(lab(1060, 250, "Dorsal columns", cx, cy - 80, anchor="end", col="#1e3a8a"))
    o.append(lab(1060, 360, "Lateral corticospinal", cx - 100, cy + 10, anchor="end", col="#7f1d1d"))
    o.append(lab(1060, 470, "Spinothalamic", cx - 95, cy + 70, anchor="end", col="#7f1d1d"))
    o.append(panel(1000, 600, 500, 410, "Anterior spinal artery syndrome", [
        "Below the lesion:",
        "· paralysis (corticospinal)",
        "· loss of pain and temperature (spinothalamic)",
        "Spared: proprioception, vibration, fine touch",
        "(dorsal columns: posterior circulation)", "",
        "Causes: aortic cross-clamp or aneurysm",
        "repair, prolonged hypotension, epidural",
        "haematoma or abscess compression", "",
        "Cord perfusion pressure = MAP − CSF",
        "pressure: lumbar CSF drainage in aortic", "surgery"], size=15, lh=25))
    return W, H, "\n".join(o)


# ------------------------------------------------------------------ bronchial tree and DLT
def bronchial_tree_dlt():
    W, H = 1520, 1040
    o = [title(W, "BRONCHIAL TREE AND DOUBLE-LUMEN TUBE POSITION", "Anterior view: patient's right on the left of the page; left-sided DLT shown")]
    AW, AWE = "#fbcfe8", "#9d174d"

    segs = []

    def airway(pts, w):
        segs.append(("M" + " L".join("%.0f,%.0f" % p for p in pts), w))
        return ""
    C = (650, 480)
    airway([(650, 140), C], 66)
    # right
    airway([(640, 478), (600, 560), (575, 640)], 44)
    airway([(612, 535), (520, 470)], 26)
    for p in ((470, 420), (460, 480), (500, 400)):
        airway([(520, 470), p], 14)
    airway([(580, 620), (640, 700)], 22)
    airway([(575, 640), (545, 800)], 28)
    for p in ((480, 840), (530, 880), (590, 870)):
        airway([(545, 800), p], 14)
    airway([(640, 700), (680, 760)], 12)
    # left
    airway([(662, 478), (780, 600)], 38)
    airway([(760, 580), (860, 520)], 24)
    airway([(860, 520), (900, 450)], 14)
    airway([(860, 520), (940, 590)], 14)
    airway([(780, 600), (800, 800)], 26)
    for p in ((760, 870), (820, 880), (860, 840)):
        airway([(800, 800), p], 14)
    for d, w in segs:
        o.append(pathd(d, AWE, w + 6))
    for d, w in segs:
        o.append(pathd(d, AW, w))
    for y in range(170, 460, 26):
        o.append(line(620, y, 680, y, col="#be185d", w=2))
    # DLT
    o.append(pathd("M650,112 L650,455", "#334155", 44, extra='opacity="0.35"'))
    o.append(pathd("M650,455 C652,500 690,520 742,560", "#334155", 26, extra='opacity="0.45"'))
    o.append(rect(616, 300, 68, 36, fill="#f8fafc", stroke="#334155", sw=2, rx=12, extra='opacity="0.9"'))
    o.append(ellipse(738, 557, 26, 16, fill="#60a5fa", stroke="#1e3a8a", sw=2, extra='transform="rotate(45 738 557)"'))
    o.append(flow([(652, 448), (652, 466)], "#111", 2))
    # labels
    o.append(lab(60, 200, "Trachea", 618, 220, sub="≈ 11–13 cm; C6 to T4–5"))
    o.append(lab(60, 318, "Tracheal cuff", 616, 318, sub="white"))
    o.append(lab(60, 400, "Right upper lobe bronchus", 520, 470, sub="≈ 2.5 cm from carina (can be < 1.5 cm)"))
    o.append(lab(60, 560, "Right main bronchus", 600, 560, sub="short, wide, ≈ 25° from vertical"))
    o.append(lab(60, 660, "Bronchus intermedius", 578, 630))
    o.append(lab(60, 740, "Right middle lobe", 655, 720))
    o.append(lab(60, 880, "Right lower lobe", 480, 840))
    o.append(lab(1000, 300, "Tracheal lumen opens", 652, 450, sub="just above the carina"))
    o.append(lab(1000, 470, "Carina (T4–5, sternal angle)", 652, 486))
    o.append(lab(1000, 540, "Bronchial cuff (blue)", 754, 560, sub="just below the carina in left main bronchus"))
    o.append(lab(1000, 640, "Left main bronchus", 772, 594, sub="≈ 5 cm, ≈ 45° from vertical"))
    o.append(lab(1000, 400, "Left upper lobe and lingula", 896, 458))
    o.append(lab(1000, 860, "Left lower lobe", 830, 870))
    o.append(panel(1000, 140, 500, 120, "Why left-sided?", [
        "Long left main bronchus: cuff fits without", "blocking an upper lobe. A right DLT needs a slot",
        "for the right upper lobe."], size=14, lh=20))
    o.append(panel(60, 930, 1440, 90, "Fibreoptic check", [
        "Tracheal lumen: carina seen, blue cuff edge just visible in left main bronchus.  Bronchial lumen: patent left upper and lower lobe orifices."],
        size=15))
    return W, H, "\n".join(o)


# ------------------------------------------------------------------ neck veins for central access
def neck_cvc():
    W, H = 1540, 1080
    o = [title(W, "CENTRAL VENOUS ACCESS: RIGHT NECK", "Surface anatomy and deep relations for internal jugular and subclavian puncture")]
    # outline
    o.append(pathd("M180,200 C230,150 360,140 470,170 C560,195 700,200 860,190 L860,860 L120,860 L120,700 C160,640 170,420 180,200 Z",
                   SKINE, 3, fill=SKIN))
    o.append(text(840, 180, "Midline", size=14, weight="600", fill="#64748b", anchor="end"))
    o.append(line(860, 190, 860, 860, col="#64748b", w=2, dash="8 6"))
    # deep structures first
    o.append(pathd("M520,430 C540,520 555,620 560,730", "#a16207", 26))
    o.append(text(470, 560, "Anterior", size=13, fill="#a16207", anchor="end"))
    o.append(text(470, 576, "scalene", size=13, fill="#a16207", anchor="end"))
    o.append(pathd("M520,430 C540,520 555,620 560,730", "#16a34a", 3, dash="6 5"))
    o.append(pathd("M520,250 C560,350 620,470 655,560 C690,650 715,720 760,900", RED, 18))
    o.append(pathd("M140,760 C300,730 430,700 560,690 C640,690 700,740 760,900", RED, 14))
    o.append(pathd("M450,240 C490,350 560,480 600,580 C630,650 660,720 690,795", "#1d4ed8", 30))
    o.append(pathd("M140,790 C300,770 480,760 660,790 L780,880", "#1d4ed8", 26))
    o.append(pathd("M520,680 C560,640 620,630 660,660", "#64748b", 3, dash="6 5"))
    # SCM (translucent)
    o.append(pathd("M270,215 L345,205 L600,520 L570,528 L565,530 L530,545 Z", "#991b1b", 2.5, fill="#f87171", extra='opacity="0.55"'))
    o.append(pathd("M528,545 L566,530 L600,714 L540,718 Z", "#991b1b", 2.5, fill="#f87171", extra='opacity="0.6"'))
    o.append(pathd("M570,528 L600,520 L790,705 L750,725 Z", "#991b1b", 2.5, fill="#f87171", extra='opacity="0.55"'))
    # EJV
    o.append(pathd("M420,250 C400,420 360,560 330,705", "#60a5fa", 7))
    # clavicle and sternum
    o.append(pathd("M140,735 C300,700 520,720 760,725", "#7c6f57", 26))
    o.append(pathd("M140,735 C300,700 520,720 760,725", "#f5f0e6", 20))
    o.append(rect(760, 700, 100, 160, fill="#f5f0e6", stroke="#7c6f57", sw=3, rx=10))
    o.append(text(810, 790, ["Manu-", "brium"], size=13, fill="#7c6f57", anchor="middle", lh=16))
    # puncture sites
    for x, y in ((600, 590), (450, 750)):
        o.append(circle(x, y, 15, fill="none", stroke="#111", sw=3))
        o.append(line(x - 22, y, x + 22, y, w=2))
        o.append(line(x, y - 22, x, y + 22, w=2))
    # labels
    o.append(lab(1000, 200, "Sternocleidomastoid", 400, 330, sub="sternal (medial) and clavicular heads"))
    o.append(lab(1000, 280, "Internal jugular vein", 512, 400, sub="lateral to carotid, under SCM", col="#1d4ed8"))
    o.append(lab(1000, 350, "Common carotid artery", 597, 420, sub="medial; vagus lies between", col=RED))
    o.append(lab(1000, 420, "External jugular vein", 395, 450, col="#2563eb"))
    o.append(lab(1000, 490, "IJV puncture: apex of the triangle", 612, 582, sub="between SCM heads; aim to ipsilateral nipple"))
    o.append(lab(1000, 570, "Phrenic nerve (on scalene)", 552, 640, col="#16a34a"))
    o.append(lab(1000, 640, "Pleural dome", 640, 652, sub="rises above medial clavicle", col="#64748b"))
    o.append(lab(1000, 710, "Clavicle", 700, 724))
    o.append(lab(1000, 790, "Subclavian vein", 600, 775, sub="anterior to scalene; artery behind it", col="#1d4ed8"))
    o.append(lab(1000, 860, "Subclavian puncture", 466, 756, sub="below clavicle, junction of medial ⅓; aim to sternal notch"))
    o.append(lab(1000, 930, "Brachiocephalic vein", 760, 870, sub="behind sternoclavicular joint", col="#1d4ed8"))
    o.append(panel(60, 900, 880, 160, "Ultrasound and tips", [
        "IJV: larger, oval, compressible, distends with head-down tilt or Valsalva; carotid: round, pulsatile.",
        "Tip at the cavo-atrial junction (≈ carina level on CXR). Head-down to reduce air embolism.",
        "Subclavian: lowest infection rate, highest pneumothorax risk; left side risks the thoracic duct."], size=15, lh=26))
    return W, H, "\n".join(o)


# ------------------------------------------------------------------ bronchopulmonary segments
def bronchopulmonary_segments():
    W, H = 1600, 1080
    o = [title(W, "BRONCHOPULMONARY SEGMENTS", "Anterior view: patient's right on the left of the page; numbers match the key")]
    UL, ML, LL = "#2563eb", "#16a34a", "#ea580c"
    o.append(pathd("M765,200 C700,185 560,235 505,400 C455,560 470,770 525,905 C600,925 700,915 765,895 C785,700 780,420 765,200 Z",
                   "#94a3b8", 3, fill="#f1f5f9"))
    o.append(pathd("M835,200 C900,185 1040,235 1095,400 C1145,560 1130,770 1075,905 C1000,925 900,915 835,895 "
                   "C860,820 900,760 880,690 C850,640 840,560 835,200 Z", "#94a3b8", 3, fill="#f1f5f9"))
    segs, nodes = [], []

    def br(pts, w):
        segs.append(("M" + " L".join("%.0f,%.0f" % q for q in pts), w))

    def seg(hub, end, n, col):
        br([hub, end], 10)
        nodes.append((end, n, col))
    br([(800, 140), (800, 380)], 44)
    # right
    br([(792, 378), (740, 450), (722, 560), (712, 740)], 28)
    br([(752, 430), (660, 400)], 18)
    seg((660, 400), (650, 270), "1", UL)
    seg((660, 400), (560, 330), "2", UL)
    seg((660, 400), (590, 440), "3", UL)
    br([(728, 520), (655, 560)], 14)
    seg((655, 560), (575, 560), "4", ML)
    seg((655, 560), (640, 625), "5", ML)
    seg((716, 640), (590, 700), "6", LL)
    for end, n in (((760, 825), "7"), ((700, 860), "8"), ((630, 845), "9"), ((575, 780), "10")):
        seg((712, 740), end, n, LL)
    # left
    br([(808, 378), (900, 470), (908, 620), (915, 740)], 24)
    br([(880, 450), (960, 420)], 16)
    seg((960, 420), (990, 280), "1+2", UL)
    seg((960, 420), (1060, 410), "3", UL)
    br([(960, 420), (985, 500)], 12)
    seg((985, 500), (1062, 505), "4", ML)
    seg((985, 500), (1030, 585), "5", ML)
    seg((908, 620), (1010, 665), "6", LL)
    for end, n in (((852, 840), "7+8"), ((935, 862), "9"), ((1012, 800), "10")):
        seg((915, 740), end, n, LL)
    for d, w in segs:
        o.append(pathd(d, "#9d174d", w + 5))
    for d, w in segs:
        o.append(pathd(d, "#fbcfe8", w))
    for (x, y), n, col in nodes:
        r = 21 if "+" in n else 17
        o.append(circle(x, y, r, fill=col, stroke="#fff", sw=2.5))
        o.append(text(x, y + 5, n, size=13 if "+" in n else 15, fill="#fff", anchor="middle"))

    def key(x, head, groups):
        r = [rect(x, 150, 400, 480, fill="#f8fafc", stroke="#94a3b8", sw=2, rx=12), text(x + 20, 186, head, size=20, fill=TITLE)]
        y = 226
        for lobe, col, items in groups:
            r.append(text(x + 20, y, lobe, size=17, fill=col))
            y += 28
            for n, nm in items:
                r.append(circle(x + 42, y - 6, 15 if "+" in n else 13, fill=col, stroke="#fff", sw=1.5))
                r.append(text(x + 42, y - 1, n, size=11 if "+" in n else 13, fill="#fff", anchor="middle"))
                r.append(text(x + 68, y, nm, size=16, weight="600", fill="#333"))
                y += 30
            y += 14
        return "\n".join(r)
    o.append(key(40, "Right lung (10)", (
        ("Upper lobe", UL, (("1", "Apical"), ("2", "Posterior"), ("3", "Anterior"))),
        ("Middle lobe", ML, (("4", "Lateral"), ("5", "Medial"))),
        ("Lower lobe", LL, (("6", "Superior (apical)"), ("7", "Medial basal"), ("8", "Anterior basal"),
                            ("9", "Lateral basal"), ("10", "Posterior basal"))))))
    o.append(key(1160, "Left lung (8)", (
        ("Upper lobe", UL, (("1+2", "Apicoposterior"), ("3", "Anterior"))),
        ("Lingula (upper lobe)", ML, (("4", "Superior lingular"), ("5", "Inferior lingular"))),
        ("Lower lobe", LL, (("6", "Superior (apical)"), ("7+8", "Anteromedial basal"), ("9", "Lateral basal"),
                            ("10", "Posterior basal"))))))
    o.append(text(770, 170, "Trachea", size=15, fill="#9d174d", anchor="end"))
    o.append(panel(40, 940, 1520, 120, "Aspiration: where it goes", [
        "Supine: posterior segment of the right upper lobe (2) and superior segment of the right lower lobe (6).",
        "Upright: basal segments of the right lower lobe. The right main bronchus is wider, shorter and more vertical."], size=15, lh=24))
    return W, H, "\n".join(o)


DIAGRAMS = {
    "dermatomes": dermatomes,
    "epidural_space": epidural_space,
    "cord_blood_supply": cord_blood_supply,
    "bronchial_tree_dlt": bronchial_tree_dlt,
    "neck_cvc": neck_cvc,
    "bronchopulmonary_segments": bronchopulmonary_segments,
}
