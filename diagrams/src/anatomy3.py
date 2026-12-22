"""Anatomy diagrams, set 3: first rib and thoracic inlet, trigeminal sensory distribution,
cardiac conduction system, popliteal fossa."""
import math
from common import *


SKIN, SKINE = "#fde7cf", "#9a6b3c"
BONE, BONEE = "#f5f0e6", "#7c6f57"
MUS, MUSE = "#f87171", "#991b1b"
NERVE, NERVEE = "#facc15", "#a16207"
VEIN = "#1d4ed8"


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


def catmull(pts, n=16):
    """Sample a Catmull-Rom spline through pts."""
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 +
                                    (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in range(2)))
    out.append(pts[-1])
    return out


def spline(pts, closed=False):
    s = catmull(pts + ([pts[0]] if closed else []))
    return "M" + " L".join("%.1f,%.1f" % p for p in s) + (" Z" if closed else "")


def band(pts, w0, w1=None):
    """Polygon of a band of width w0 (tapering to w1) along a smooth centreline."""
    w1 = w0 if w1 is None else w1
    s = catmull(pts)
    L, R = [], []
    n = len(s)
    for i, (x, y) in enumerate(s):
        a = s[max(i - 1, 0)]
        b = s[min(i + 1, n - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        d = math.hypot(dx, dy) or 1
        nx, ny = -dy / d, dx / d
        hw = (w0 + (w1 - w0) * i / (n - 1)) / 2
        L.append((x + nx * hw, y + ny * hw))
        R.append((x - nx * hw, y - ny * hw))
    return L + R[::-1]


def tube(pts, col, w, edge="#111"):
    d = spline(pts)
    return pathd(d, edge, w + 4) + pathd(d, col, w)


# ------------------------------------------------------------------ first rib and thoracic inlet
def first_rib_thoracic_inlet():
    W, H = 1520, 1180
    o = [title(W, "THE FIRST RIB AND THORACIC INLET",
               "Viewed from above: anterior at the bottom, patient's right on the left of the page")]
    cx = 760

    def P(s, dx, y):          # s = -1 patient's right (page left), +1 patient's left
        return (cx + s * dx, y)

    rib = [(80, 300), (140, 282), (215, 296), (292, 342), (342, 420), (360, 515), (342, 608), (292, 680), (228, 722)]
    cart = [(232, 720), (178, 742), (122, 752)]
    # cervical pleura domes (under everything)
    for s in (-1, 1):
        o.append(pathd(spline([P(s, 185, 410), P(s, 230, 362), P(s, 290, 372), P(s, 322, 440), P(s, 333, 515), P(s, 318, 600),
                                 P(s, 272, 660), P(s, 205, 640), P(s, 180, 520)], closed=True),
                       "#60a5fa", 2.5, fill="#dbeafe", dash="7 5"))
    # vertebra T1
    for s in (-1, 1):
        o.append(poly([P(s, 40, 262), P(s, 62, 262), P(s, 150, 240), P(s, 156, 262), P(s, 70, 288), P(s, 46, 290)],
                      fill=BONE, stroke=BONEE, sw=3))
        o.append(poly([P(s, 50, 250), P(s, 30, 200), P(s, 8, 160), P(s, 0, 160), P(s, 0, 180), P(s, 20, 205), P(s, 34, 252)],
                      fill=BONE, stroke=BONEE, sw=3))
    o.append(rect(cx - 10, 150, 20, 60, fill=BONE, stroke=BONEE, sw=3, rx=8))
    o.append(rect(cx - 8, 160, 16, 50, fill=BONE, stroke="none", sw=0))
    o.append(ellipse(cx, 228, 30, 26, fill="#fff", stroke=BONEE, sw=2))
    o.append(ellipse(cx, 228, 15, 13, fill="#fef3c7", stroke=NERVEE, sw=1.5))
    o.append(ellipse(cx, 300, 82, 40, fill=BONE, stroke=BONEE, sw=3.5))
    o.append(text(cx, 307, "T1", size=20, fill=BONEE, anchor="middle"))
    # manubrium
    o.append(pathd(f"M{cx - 125},748 L{cx - 40},742 C{cx - 20},762 {cx + 20},762 {cx + 40},742 L{cx + 125},748 "
                   f"L{cx + 118},840 L{cx - 118},840 Z", BONEE, 3, fill=BONE))
    o.append(text(cx, 810, "Manubrium", size=16, fill=BONEE, anchor="middle"))
    # ribs and cartilages
    for s in (-1, 1):
        o.append(poly(band([P(s, *p) for p in cart], 30), fill="#e0f2fe", stroke="#64748b", sw=2.5))
        o.append(poly(band([P(s, *p) for p in rib], 30, 46), fill=BONE, stroke=BONEE, sw=3.5))
    # muscles seen end-on (descending to the rib)
    for s in (-1, 1):
        o.append(ellipse(*P(s, 345, 598), 24, 19, fill=MUS, stroke=MUSE, sw=2.5))     # scalenus anterior
        o.append(ellipse(*P(s, 350, 425), 28, 22, fill=MUS, stroke=MUSE, sw=2.5, extra='opacity="0.85"'))  # medius
    o.append(circle(*P(-1, 318, 604), 8, fill=BONE, stroke=BONEE, sw=2.5))   # scalene tubercle
    # subclavian vessels and lower trunk crossing the rib
    for s in (-1, 1):
        o.append(tube([P(s, 425, 492), P(s, 360, 488), P(s, 270, 478), P(s, 200, 470)], NERVE, 9, NERVEE))
    o.append(tube([P(-1, 425, 546), P(-1, 360, 545), P(-1, 240, 548), P(-1, 120, 565), P(-1, 60, 578)], RED, 16, "#7f1d1d"))
    o.append(tube([P(1, 425, 546), P(1, 360, 545), P(1, 220, 535), P(1, 115, 522)], RED, 16, "#7f1d1d"))
    for s in (-1, 1):
        o.append(tube([P(s, 425, 663), P(s, 380, 660), P(s, 290, 662), P(s, 200, 672), P(s, 150, 685)], "#3b82f6", 18, "#1e3a8a"))
    # vessels in the inlet, seen end-on
    o.append(circle(cx - 60, 578, 21, fill=RED, stroke="#7f1d1d", sw=2.5))      # brachiocephalic trunk
    o.append(circle(cx + 52, 566, 15, fill=RED, stroke="#7f1d1d", sw=2.5))      # left CCA
    o.append(circle(cx + 115, 522, 15, fill=RED, stroke="#7f1d1d", sw=2.5))     # left subclavian
    o.append(circle(cx - 150, 688, 24, fill="#3b82f6", stroke="#1e3a8a", sw=2.5))  # R brachiocephalic vein
    o.append(circle(cx + 150, 688, 22, fill="#3b82f6", stroke="#1e3a8a", sw=2.5))  # L brachiocephalic vein
    # oesophagus, trachea
    o.append(ellipse(cx + 8, 372, 52, 24, fill="#fecdd3", stroke="#9f1239", sw=2.5))
    o.append(circle(cx, 470, 50, fill="#fff", stroke="#475569", sw=2))
    o.append(pathd(f"M{cx - 30},{430} A50,50 0 1,0 {cx + 30},{430}", "#475569", 9, fill="none"))
    o.append(pathd(f"M{cx - 30},{430} A50,50 0 1,0 {cx + 30},{430}", "#e2e8f0", 5, fill="none"))
    # nerves seen end-on
    def nv(x, y, r=7):
        return circle(x, y, r, fill=NERVE, stroke=NERVEE, sw=2)
    o.append(nv(cx - 118, 592))                  # right vagus
    o.append(nv(cx + 84, 548))                   # left vagus
    o.append(nv(*P(-1, 318, 630)))               # right phrenic on scalenus anterior
    o.append(nv(*P(1, 318, 630)))
    o.append(nv(cx + 52, 418, 5))                # left RLN
    o.append(nv(cx - 50, 418, 5))                # right RLN
    o.append(nv(*P(1, 122, 320), 8))             # sympathetic trunk on neck of rib
    o.append(nv(*P(-1, 122, 320), 8))
    o.append(circle(cx + 74, 352, 7, fill="#f0fdf4", stroke="#166534", sw=2))   # thoracic duct

    # labels: patient's right (page left)
    L = 290
    o.append(lab(L, 250, "Neck of 1st rib", *P(-1, 160, 292), anchor="end", sub="sympathetic trunk / stellate ganglion"))
    o.append(lab(L, 330, "Scalenus medius", *P(-1, 365, 412), anchor="end", sub="behind the subclavian groove", col=MUSE))
    o.append(lab(L, 405, "Cervical pleura", *P(-1, 240, 430), anchor="end", sub="apex of lung, under Sibson's fascia", col="#2563eb"))
    o.append(lab(L, 480, "Lower trunk (C8, T1)", *P(-1, 405, 491), anchor="end", sub="behind the artery", col=NERVEE))
    o.append(lab(L, 555, "Subclavian artery", *P(-1, 405, 545), anchor="end", sub="groove behind scalenus anterior", col=RED))
    o.append(lab(L, 610, "Scalenus anterior", *P(-1, 352, 592), anchor="end", sub="inserts on the scalene tubercle", col=MUSE))
    o.append(lab(L, 680, "Scalene tubercle", *P(-1, 318, 608), anchor="end", sub="inner border of the 1st rib"))
    o.append(lab(L, 820, "Phrenic nerve", *P(-1, 318, 634), anchor="end", sub="on scalenus anterior, behind the vein", col=NERVEE))
    o.append(lab(L, 750, "Subclavian vein", *P(-1, 405, 662), anchor="end", sub="groove in front of scalenus anterior", col=VEIN))
    o.append(lab(L, 895, "1st costal cartilage", *P(-1, 175, 744), anchor="end"))
    # midline and patient's left (page right)
    R = 1220
    o.append(lab(R, 180, "T1 vertebral body", cx + 60, 290))
    o.append(lab(R, 250, "Thoracic duct", cx + 80, 352, sub="left of the oesophagus", col="#166534"))
    o.append(lab(R, 320, "Oesophagus", cx + 50, 378, col="#9f1239"))
    o.append(lab(R, 390, "Recurrent laryngeal n.", cx + 56, 420, sub="in tracheo-oesophageal groove", col=NERVEE))
    o.append(lab(R, 460, "Trachea", cx + 40, 476))
    o.append(lab(R, 530, "L subclavian artery", cx + 128, 518, col=RED))
    o.append(lab(R, 600, "Left vagus", cx + 88, 552, sub="between carotid and subclavian", col=NERVEE))
    o.append(lab(R, 660, "L common carotid artery", cx + 64, 574, col=RED))
    o.append(lab(R, 730, "Brachiocephalic trunk", cx - 44, 594, sub="right vagus lies in front of it", col=RED))
    o.append(lab(R, 810, "Brachiocephalic veins", cx + 168, 694, col=VEIN))
    o.append(lab(R, 880, "Manubrium: jugular notch", cx + 30, 755))
    o.append(panel(40, 975, 700, 185, "Boundaries of the thoracic inlet", [
        "Posterior: body of T1 vertebra",
        "Lateral: first ribs and their costal cartilages",
        "Anterior: superior border of the manubrium",
        "Kidney-shaped, ≈ 5 cm AP × 10 cm wide; slopes down and forwards",
        "(the manubrium lies at the level of T2–T3)"], size=15, lh=22))
    o.append(panel(770, 975, 710, 185, "Clinical relevance", [
        "Cervical rib / thoracic outlet: lower trunk (T1) and subclavian artery",
        "Pancoast tumour at the apex: Horner's (stellate) and lower trunk signs",
        "Supraclavicular and interscalene blocks: pneumothorax, phrenic palsy",
        "Subclavian line: vein in front of scalenus anterior, artery behind",
        "Retrosternal goitre compresses the trachea at the inlet"], size=15, lh=22))
    return W, H, "\n".join(o)


# ------------------------------------------------------------------ trigeminal sensory distribution
def trigeminal_sensory():
    W, H = 1600, 1130
    o = [title(W, "TRIGEMINAL NERVE: SENSORY DISTRIBUTION OF THE FACE",
               "Front and side views; the three divisions and the foramina used for facial nerve blocks")]
    C1, C2c, C3, CG = "#bfdbfe", "#bbf7d0", "#fed7aa", "#e5e7eb"
    E1, E2, E3, EG = "#1d4ed8", "#15803d", "#c2410c", "#4b5563"
    FEAT = "#7c4a1e"
    # ---------------- frontal view
    fx = 520
    face = (f"M{fx},165 C{fx + 110},165 {fx + 182},232 {fx + 186},330 C{fx + 192},420 {fx + 186},510 {fx + 166},600 "
            f"C{fx + 150},664 {fx + 100},732 {fx},752 C{fx - 100},732 {fx - 150},664 {fx - 166},600 "
            f"C{fx - 186},510 {fx - 192},420 {fx - 186},330 C{fx - 182},232 {fx - 110},165 {fx},165 Z")
    o.append(f'<defs><clipPath id="tgface">{f"<path d={chr(34)}{face}{chr(34)}/>"}</clipPath></defs>')
    # neck and ears (behind the face)
    o.append(pathd(f"M{fx - 100},690 L{fx - 110},880 L{fx + 110},880 L{fx + 100},690 Z", EG, 2.5, fill=CG))
    for sg in (-1, 1):
        ex = fx + sg * 190
        o.append(pathd(f"M{ex},405 C{ex + sg * 40},390 {ex + sg * 45},470 {ex + sg * 30},510 C{ex + sg * 20},540 {ex},535 {ex - sg * 4},520 Z",
                       SKINE, 2.5, fill=SKIN))
    reg = []
    for sg in (-1, 1):
        def Q(dx, y):
            return f"{fx + sg * dx},{y}"
        reg.append((C1, E1, f"M{Q(0, 100)} L{Q(260, 100)} L{Q(260, 330)} L{Q(186, 330)} L{Q(122, 394)} L{Q(40, 400)} "
                            f"L{Q(16, 420)} L{Q(14, 518)} L{Q(0, 524)} Z"))
        reg.append((C2c, E2, f"M{Q(260, 330)} L{Q(186, 330)} L{Q(122, 394)} L{Q(40, 400)} L{Q(16, 420)} L{Q(14, 518)} "
                             f"L{Q(0, 524)} L{Q(0, 592)} L{Q(62, 590)} L{Q(140, 520)} L{Q(260, 430)} Z"))
        reg.append((C3, E3, f"M{Q(0, 592)} L{Q(62, 590)} L{Q(140, 520)} L{Q(260, 430)} L{Q(260, 900)} L{Q(0, 900)} Z"))
        reg.append((CG, EG, f"M{Q(260, 480)} L{Q(186, 492)} L{Q(158, 590)} L{Q(122, 680)} L{Q(260, 680)} Z"))
    g = [pathd(d, e, 1.5, fill=c) for c, e, d in reg]
    o.append('<g clip-path="url(#tgface)">' + "\n".join(g) + "</g>")
    o.append(pathd(face, SKINE, 3))
    # features
    for sg in (-1, 1):
        ex = fx + sg * 70
        o.append(pathd(f"M{ex - 38},400 Q{ex},378 {ex + 38},400 Q{ex},418 {ex - 38},400 Z", FEAT, 2.5, fill="#fff"))
        o.append(circle(ex, 399, 10, fill="#78350f", stroke=FEAT, sw=1.5))
        o.append(pathd(f"M{ex - 44},366 Q{ex},346 {ex + 46},360", FEAT, 4))
    o.append(pathd(f"M{fx - 14},410 L{fx - 18},495 M{fx + 14},410 L{fx + 18},495 M{fx - 34},512 Q{fx - 30},528 {fx - 12},524 "
                   f"Q{fx},532 {fx + 12},524 Q{fx + 30},528 {fx + 34},512", FEAT, 2.5))
    o.append(pathd(f"M{fx - 60},590 Q{fx},574 {fx + 60},590 Q{fx},612 {fx - 60},590 Z", FEAT, 2.5, fill="#fca5a5"))
    o.append(line(fx - 60, 590, fx + 60, 590, col=FEAT, w=2))
    # mid-pupillary line and foramina on the patient's right (page left)
    px = fx - 70
    o.append(line(px, 175, px, 760, col="#111", w=1.8, dash="7 6"))
    o.append(text(px, 160, "Mid-pupillary line", size=14, weight="600", fill="#111", anchor="middle"))
    for y, fan in ((362, [(px - 40, 220), (px, 200), (px + 30, 215)]),
                   (456, [(px - 50, 470), (px - 40, 520), (px + 30, 520), (px + 50, 560), (px + 15, 575)]),
                   (690, [(px - 30, 730), (px + 20, 640), (px + 45, 610), (px + 10, 740)])):
        for tx, ty in fan:
            o.append(pathd(f"M{px},{y} Q{(px + tx) / 2},{(y + ty) / 2 + (8 if ty > y else -8)} {tx},{ty}", NERVEE, 3))
    for y in (362, 456, 690):
        o.append(circle(px, y, 9, fill="#111", stroke="#fff", sw=2.5))
    o.append(text(fx + 10, 262, "V1", size=34, fill=E1, anchor="middle"))
    o.append(text(fx + 118, 478, "V2", size=34, fill=E2, anchor="middle"))
    o.append(text(fx + 95, 678, "V3", size=34, fill=E3, anchor="middle"))
    L = 270
    o.append(lab(L, 230, "Supraorbital nerve (V1)", px - 2, 210, anchor="end", sub="forehead and scalp back to the vertex", col=E1))
    o.append(lab(L, 345, "Supraorbital notch", px - 8, 362, anchor="end", sub="junction of medial ⅓ and lateral ⅔ of rim"))
    o.append(lab(L, 455, "Infraorbital foramen (V2)", px - 8, 456, anchor="end", sub="≈ 1 cm below the orbital rim", col=E2))
    o.append(lab(L, 535, "Infraorbital nerve", px - 42, 505, anchor="end", sub="lower lid, cheek, side of nose, upper lip", col=E2))
    o.append(lab(L, 700, "Mental foramen (V3)", px - 8, 690, anchor="end", sub="below the 2nd premolar: lower lip, chin", col=E3))
    o.append(lab(L, 615, "Angle of jaw: C2, C3", fx - 168, 640, anchor="end", sub="great auricular nerve", col=EG))
    o.append(lab(L, 800, "Neck: C2, C3", fx - 80, 820, anchor="end", sub="cervical plexus, not trigeminal", col=EG))

    # ---------------- profile view (facing left)
    def S(pts):
        return [(x - 40, y) for x, y in pts]
    head = S([(1120, 168), (1235, 190), (1310, 280), (1325, 410), (1295, 540), (1255, 630), (1245, 700), (1250, 880),
              (1070, 880), (1068, 740), (1060, 718), (990, 700), (955, 668), (948, 640), (960, 610), (944, 584),
              (952, 562), (940, 542), (944, 506), (912, 488), (918, 462), (952, 400), (948, 372), (960, 330),
              (975, 262), (1030, 196)])
    hd = spline(head, closed=True)
    o.append(f'<defs><clipPath id="tghead"><path d="{hd}"/></clipPath></defs>')
    R1 = S([(800, 100), (800, 488), (908, 486), (962, 425), (1015, 405), (1060, 372), (1090, 300), (1130, 250), (1175, 160), (1180, 100)])
    R2 = S([(800, 488), (908, 486), (962, 425), (1015, 405), (1060, 372), (1090, 300), (1130, 250), (1148, 300),
            (1110, 420), (1040, 500), (952, 562), (800, 562)])
    R3 = S([(800, 562), (952, 562), (1040, 500), (1110, 420), (1148, 300), (1130, 250), (1162, 214), (1196, 300),
            (1188, 440), (1176, 528), (1130, 585), (1095, 625), (1060, 668), (1000, 706), (800, 720)])
    g = [rect(780, 100, 600, 800, fill=CG, stroke="none", sw=0)]
    for pts, c, e in ((R1, C1, E1), (R2, C2c, E2), (R3, C3, E3)):
        g.append(poly(pts, fill=c, stroke=e, sw=1.5))
    o.append('<g clip-path="url(#tghead)">' + "\n".join(g) + "</g>")
    o.append(pathd(hd, SKINE, 3))
    # ear, eye, brow, mouth, jaw line
    o.append(pathd(spline(S([(1190, 440), (1215, 425), (1238, 450), (1236, 510), (1222, 555), (1200, 566), (1188, 540)])), SKINE, 3, fill="none"))
    o.append(pathd(spline(S([(1200, 460), (1218, 462), (1222, 505), (1208, 530)])), SKINE, 2))
    o.append(pathd(spline(S([(1200, 468), (1205, 500)])), SKINE, 2))
    o.append(pathd(f"M{960 - 40},402 Q{985 - 40},392 {1005 - 40},402 Q{985 - 40},410 {960 - 40},402 Z", FEAT, 2.5, fill="#fff"))
    o.append(circle(968 - 40, 401, 5, fill="#78350f", stroke=FEAT, sw=1))
    o.append(pathd(f"M{955 - 40},372 Q{985 - 40},362 {1015 - 40},372", FEAT, 4))
    o.append(line(944 - 40, 562, 975 - 40, 562, col=FEAT, w=2.5))
    o.append(pathd(f"M{965 - 40},666 C{1040 - 40},668 {1120 - 40},655 {1155 - 40},632 C{1168 - 40},600 {1170 - 40},560 {1172 - 40},530",
                   "#a16207", 2.5, dash="7 5"))
    o.append(text(1030 - 40, 270, "V1", size=34, fill=E1, anchor="middle"))
    o.append(text(1020 - 40, 470, "V2", size=34, fill=E2, anchor="middle"))
    o.append(text(1082 - 40, 610, "V3", size=34, fill=E3, anchor="middle"))
    o.append(text(1255 - 40, 330, "C2", size=30, fill=EG, anchor="middle"))
    R = 1310
    o.append(lab(R, 200, "Ophthalmic (V1)", 1080, 230, col=E1, sub="forehead, upper lid, dorsum of nose to tip"))
    o.append(lab(R, 290, "Greater occipital (C2)", 1250, 380, col=EG, sub="back of the scalp"))
    o.append(lab(R, 380, "Maxillary (V2)", 1040, 430, col=E2, sub="lower lid, cheek, ala, upper lip, temple"))
    o.append(lab(R, 470, "Mandibular (V3)", 1130, 400, col=E3, sub="auriculotemporal: in front of ear, temple"))
    o.append(lab(R, 560, "Mandibular (V3)", 1010, 640, col=E3, sub="lower lip, chin, skin over the mandible"))
    o.append(lab(R, 650, "Angle of the jaw", 1112, 628, col=EG, sub="great auricular (C2, C3): NOT trigeminal"))
    # panels
    o.append(panel(40, 905, 740, 200, "Trigeminal ganglion and exits", [
        "Sensory (Gasserian) ganglion in Meckel's cave, petrous apex",
        "V1 → superior orbital fissure (sensory only)",
        "V2 → foramen rotundum (sensory only)",
        "V3 → foramen ovale: sensory + motor (muscles of mastication)",
        "Ganglion block / RF lesion via foramen ovale: trigeminal neuralgia"], size=15, lh=25))
    o.append(panel(820, 905, 740, 200, "Facial nerve blocks", [
        "Foramina lie in a vertical line through the pupil",
        "Supraorbital ± supratrochlear (V1): forehead, scalp block, craniotomy",
        "Infraorbital (V2): cleft lip repair, upper lip and nose (oral or skin route)",
        "Mental (V3): lower lip and chin",
        "Inject beside the foramen, not into the canal (nerve injury)"], size=15, lh=25))
    return W, H, "\n".join(o)


# ------------------------------------------------------------------ cardiac conduction system
def cardiac_conduction():
    W, H = 1500, 1100
    o = [title(W, "THE CARDIAC CONDUCTION SYSTEM",
               "Four-chamber (coronal) section, anterior view: patient's right on the left of the page")]
    MY, MYE, CAV = "#fecaca", "#9f1239", "#fff5f5"
    NODE, NODEE, CS = "#f59e0b", "#92400e", "#15803d"
    # great veins
    o.append(pathd("M445,150 L445,300", "#1e3a8a", 74))
    o.append(pathd("M445,150 L445,300", "#93c5fd", 66))
    o.append(text(445, 180, "SVC", size=18, fill="#1e3a8a", anchor="middle"))
    outer = [(408, 262), (350, 300), (322, 400), (330, 500), (378, 592), (478, 690), (615, 790), (752, 862), (838, 828),
             (892, 704), (906, 560), (884, 420), (846, 322), (764, 268), (660, 256), (560, 268), (484, 262)]
    o.append(pathd(spline(outer, closed=True), MYE, 3.5, fill=MY))
    cav = {
        "RA": [(408, 290), (366, 335), (355, 420), (372, 500), (430, 528), (520, 524), (528, 450), (515, 350), (472, 292)],
        "LA": [(575, 300), (680, 288), (800, 312), (836, 372), (796, 424), (690, 434), (594, 424), (560, 362)],
        "RV": [(378, 568), (470, 556), (550, 566), (602, 640), (690, 772), (610, 762), (488, 684), (396, 618)],
        "LV": [(614, 452), (720, 446), (800, 452), (842, 530), (842, 660), (800, 770), (742, 806), (708, 764), (648, 630), (618, 530)],
    }
    for k, pts in cav.items():
        o.append(pathd(spline(pts, closed=True), MYE, 2, fill=CAV))
    # valves
    o.append(pathd("M382,560 Q420,600 452,562 M470,556 Q505,598 545,564", "#64748b", 3))
    o.append(pathd("M616,446 Q660,492 705,446 M720,446 Q760,494 800,452", "#64748b", 3))
    o.append(text(300 + 160, 625, "Tricuspid", size=13, fill="#64748b", anchor="middle"))
    o.append(text(712, 500, "Mitral", size=13, fill="#64748b", anchor="middle"))
    # coronary sinus ostium and Koch's triangle
    o.append(ellipse(436, 506, 15, 10, fill="#1e293b", stroke="#1e293b", sw=1))
    o.append(poly([(454, 474), (454, 540), (548, 530)], fill="none", stroke="#111", sw=2))
    o.append(f'<path d="M454,474 L454,540 L548,530 Z" fill="#fde68a" fill-opacity="0.45" stroke="#111" stroke-width="2" stroke-dasharray="6 4"/>')
    # Purkinje network (subendocardial), drawn first
    pk = [
        [(575, 640), (560, 700), (600, 750), (660, 772)],
        [(470, 650), (430, 640), (395, 610)], [(470, 650), (480, 690), (530, 715)],
        [(640, 720), (700, 790), (750, 812)], [(700, 720), (760, 780), (800, 772)],
        [(790, 610), (840, 640), (842, 700)], [(790, 610), (820, 560), (842, 530)],
        [(720, 720), (790, 720), (825, 730)], [(780, 600), (800, 650), (790, 700)],
        [(540, 700), (520, 740)], [(640, 720), (640, 765)], [(810, 520), (835, 495)],
    ]
    for pts in pk:
        o.append(pathd(spline(pts), CS, 2.5))
    for x, y in ((395, 610), (530, 715), (660, 772), (750, 812), (800, 772), (842, 700), (842, 530), (825, 730), (790, 700), (520, 740), (640, 765), (835, 495)):
        for a in (-35, 35):
            r = math.radians(a)
            o.append(line(x, y, x + 12 * math.cos(r) * (1 if x > 600 else -1), y + 12 * math.sin(r), col=CS, w=2))
    # internodal pathways and Bachmann's bundle
    sa, av = (408, 282), (522, 514)
    for pts in ([sa, (470, 300), (520, 360), (530, 450), av], [sa, (450, 360), (490, 440), av], [sa, (385, 380), (410, 470), (480, 500), av]):
        o.append(pathd(spline(pts), "#b45309", 3, dash="8 5"))
    o.append(pathd(spline([(470, 300), (560, 300), (640, 320), (720, 330)]), "#b45309", 3, dash="8 5"))
    # His, bundle branches
    o.append(pathd(spline([av, (550, 540), (576, 578)]), CS, 8))
    o.append(pathd(spline([(576, 578), (600, 625), (630, 672), (668, 728)]), CS, 6))       # RBB
    o.append(pathd(spline([(624, 664), (540, 662), (470, 650)]), CS, 5))                   # moderator band
    o.append(pathd(spline([(576, 578), (612, 562)]), CS, 7))                               # LBB
    o.append(pathd(spline([(612, 562), (680, 560), (760, 580), (790, 610)]), CS, 5))        # LAF
    o.append(pathd(spline([(612, 562), (652, 640), (692, 700), (730, 728)]), CS, 5))        # LPF
    # nodes
    o.append(ellipse(*sa, 22, 12, fill=NODE, stroke=NODEE, sw=2.5, extra=f'transform="rotate(-30 {sa[0]} {sa[1]})"'))
    o.append(ellipse(*av, 16, 10, fill=NODE, stroke=NODEE, sw=2.5))
    o.append(text(440, 420, "RA", size=24, fill=MYE, anchor="middle"))
    o.append(text(700, 375, "LA", size=24, fill=MYE, anchor="middle"))
    o.append(text(500, 620, "RV", size=24, fill=MYE, anchor="middle"))
    o.append(text(760, 680, "LV", size=24, fill=MYE, anchor="middle"))
    # labels
    L = 290
    o.append(lab(L, 230, "Sinoatrial (SA) node", sa[0] - 12, sa[1] - 4, anchor="end", col=NODEE, sub="junction of SVC and RA (crista terminalis)"))
    o.append(lab(L, 330, "Internodal pathways", 383, 380, anchor="end", col="#b45309", sub="anterior, middle and posterior"))
    o.append(lab(L, 440, "Coronary sinus ostium", 432, 506, anchor="end", col="#1e293b"))
    o.append(lab(L, 520, "Koch's triangle", 470, 520, anchor="end", sub="CS ostium, Todaro, septal tricuspid leaflet"))
    o.append(lab(L, 610, "Atrioventricular (AV) node", 516, 520, anchor="end", col=NODEE, sub="apex of Koch's triangle; slow conduction"))
    o.append(lab(L, 710, "Moderator band", 520, 660, anchor="end", col=CS, sub="carries the RBB to the RV free wall"))
    o.append(lab(L, 800, "Right bundle branch", 640, 690, anchor="end", col=CS, sub="right side of the septum"))
    R = 940
    o.append(lab(R, 250, "Bachmann's bundle", 640, 320, col="#b45309", sub="interatrial: SA node to LA"))
    o.append(lab(R, 470, "Bundle of His", 550, 545, col=CS, sub="through the central fibrous body"))
    o.append(lab(R, 540, "Left bundle branch", 596, 568, col=CS))
    o.append(lab(R, 610, "Left anterior fascicle", 720, 566, col=CS, sub="thin, single supply: blocks easily"))
    o.append(lab(R, 690, "Left posterior fascicle", 682, 688, col=CS, sub="broad, dual supply"))
    o.append(lab(R, 780, "Purkinje fibres", 820, 730, col=CS, sub="subendocardial network; fastest conduction"))
    o.append(lab(R, 380, "Interatrial septum", 545, 400))
    # panels
    o.append(panel(40, 890, 460, 190, "Intrinsic rates (pacemaker hierarchy)", [
        "SA node: 60–100 /min",
        "AV junction: 40–60 /min",
        "Ventricular (Purkinje): 20–40 /min",
        "The fastest pacemaker suppresses the",
        "others (overdrive suppression)"], size=15, lh=25))
    o.append(panel(520, 890, 460, 190, "Usual blood supply", [
        "SA node: RCA ≈ 60%, circumflex ≈ 40%",
        "AV node: RCA ≈ 80–90% (via the AV nodal",
        "artery in right-dominant hearts)",
        "Bundle branches: LAD septal perforators;",
        "left posterior fascicle also from PDA"], size=15, lh=25))
    o.append(panel(1000, 890, 460, 190, "Clinical points", [
        "AV node: slowest conduction (≈ 0.05 m/s),",
        "delay ≈ 0.1 s lets the atria fill the ventricles",
        "Purkinje: fastest (≈ 2–4 m/s)",
        "Inferior MI (RCA): bradycardia, AV block",
        "Anterior MI (LAD): bundle branch / CHB"], size=15, lh=25))
    return W, H, "\n".join(o)


# ------------------------------------------------------------------ popliteal fossa
def popliteal_fossa():
    W, H = 1500, 1080
    o = [title(W, "THE POPLITEAL FOSSA",
               "Right knee, posterior view: lateral on the right of the page; superficial structures drawn on top")]
    kx = 520
    # leg outline
    o.append(pathd(spline([(kx - 215, 140), (kx - 200, 400), (kx - 185, 560), (kx - 200, 720), (kx - 175, 900), (kx - 120, 1040)]) +
                   " L" + " L".join("%.0f,%.0f" % p for p in reversed(catmull([(kx + 215, 140), (kx + 200, 400), (kx + 185, 560),
                                                                                 (kx + 200, 720), (kx + 175, 900), (kx + 120, 1040)]))) + " Z",
                   SKINE, 3, fill=SKIN))
    # fossa (fat) diamond
    top, lat, bot, med = (kx + 5, 250), (kx + 128, 545), (kx, 815), (kx - 125, 545)
    o.append(poly([top, lat, bot, med], fill="#fef9c3", stroke="none", sw=0))
    # contents (drawn before the muscles, which overlap them at the margins)
    art = [(kx - 98, 200), (kx - 92, 260), (kx - 70, 400), (kx - 40, 600), (kx - 28, 760), (kx - 25, 830)]
    vein = [(kx - 66, 200), (kx - 60, 260), (kx - 36, 420), (kx - 18, 620), (kx - 10, 760), (kx - 8, 830)]
    o.append(tube(art, RED, 16, "#7f1d1d"))
    o.append(tube(vein, "#3b82f6", 20, "#1e3a8a"))
    o.append(tube([(kx + 8, 200), (kx + 8, 300)], NERVE, 22, NERVEE))
    o.append(tube([(kx + 6, 296), (kx + 5, 500), (kx + 2, 700), (kx, 840)], NERVE, 14, NERVEE))
    # gastrocnemius heads
    o.append(poly([(kx - 178, 500), (kx - 112, 520), (kx - 20, 800), (kx - 8, 1000), (kx - 135, 1000), (kx - 192, 720)], fill=MUS, stroke=MUSE, sw=2.5))
    o.append(poly([(kx + 178, 500), (kx + 115, 520), (kx + 22, 800), (kx + 10, 1000), (kx + 138, 1000), (kx + 194, 720)], fill="#fb7185", stroke=MUSE, sw=2.5))
    # fibular head and common peroneal nerve winding round the neck
    o.append(ellipse(kx + 176, 652, 24, 18, fill=BONE, stroke=BONEE, sw=2.5))
    o.append(tube([(kx + 12, 300), (kx + 50, 380), (kx + 105, 520), (kx + 135, 610), (kx + 150, 670), (kx + 176, 698), (kx + 200, 702)], NERVE, 11, NERVEE))
    # semimembranosus (deep) and semitendinosus (superficial)
    o.append(poly([(kx - 25, 140), (kx - 205, 140), (kx - 200, 520), (kx - 170, 600), (kx - 140, 600), (kx - 118, 540), (kx - 8, 255), (kx + 10, 140)],
                  fill="#fca5a5", stroke=MUSE, sw=2.5))
    o.append(poly([(kx - 130, 140), (kx - 60, 140), (kx - 120, 430), (kx - 150, 560), (kx - 158, 640), (kx - 170, 640), (kx - 165, 520), (kx - 165, 400)],
                  fill="#ef4444", stroke=MUSE, sw=2.5))
    # biceps femoris
    o.append(poly([(kx + 10, 140), (kx + 205, 140), (kx + 200, 520), (kx + 182, 640), (kx + 160, 640), (kx + 122, 548), (kx + 18, 258)],
                  fill="#f87171", stroke=MUSE, sw=2.5))
    o.append(text(kx + 120, 330, "BICEPS", size=16, fill="#fff", anchor="middle"))
    o.append(text(kx + 120, 350, "FEMORIS", size=16, fill="#fff", anchor="middle"))
    o.append(f'<g transform="rotate(-78 {kx - 140} 330)">' + text(kx - 140, 336, "SEMITENDINOSUS", size=14, fill="#fff", anchor="middle") + "</g>")
    o.append(text(kx - 62, 205, ["SEMI-", "MEMBR."], size=13, fill="#7f1d1d", anchor="middle", lh=15))
    o.append(text(kx - 100, 900, ["MEDIAL", "HEAD"], size=15, fill="#fff", anchor="middle", lh=18))
    o.append(text(kx + 100, 900, ["LATERAL", "HEAD"], size=15, fill="#fff", anchor="middle", lh=18))
    # sciatic nerve above the apex (deep to the hamstrings): dashed outline
    o.append(rect(kx - 3, 140, 22, 160, fill="none", stroke=NERVEE, sw=2.5, rx=10, extra='stroke-dasharray="7 5"'))
    # small saphenous vein in the roof, joining the popliteal vein
    o.append(pathd(spline([(kx + 40, 1040), (kx + 30, 900), (kx + 12, 790), (kx - 8, 735)]), "#1e3a8a", 9))
    o.append(pathd(spline([(kx + 40, 1040), (kx + 30, 900), (kx + 12, 790), (kx - 8, 735)]), "#60a5fa", 5))
    # popliteal crease
    o.append(line(kx - 190, 560, kx + 190, 560, col="#64748b", w=2, dash="8 6"))
    # division bracket
    o.append(line(kx - 240, 300, kx - 225, 300, col="#111", w=2))
    o.append(line(kx - 232, 300, kx - 232, 560, col="#111", w=2))
    o.append(line(kx - 240, 560, kx - 225, 560, col="#111", w=2))
    # labels
    L = 270
    o.append(lab(L, 180, "Semimembranosus", kx - 180, 300, anchor="end", col=MUSE, sub="deep; superomedial border"))
    o.append(lab(L, 250, "Semitendinosus", kx - 150, 470, anchor="end", col=MUSE, sub="superficial to semimembranosus"))
    o.append(text(L, 420, ["Sciatic division:", "usually 5–10 cm above", "the crease (variable)"], size=15, fill="#111", anchor="end", lh=19))
    o.append(lab(L, 520, "Popliteal artery", kx - 52, 520, anchor="end", col=RED, sub="deepest; on the femur and capsule"))
    o.append(lab(L, 600, "Popliteal vein", kx - 18, 640, anchor="end", col=VEIN, sub="between artery and nerve"))
    o.append(lab(L, 680, "Popliteal crease", kx - 180, 560, anchor="end", col="#64748b"))
    o.append(lab(L, 800, "Medial head of gastrocnemius", kx - 110, 700, anchor="end", col=MUSE, sub="inferomedial border"))
    R = 770
    o.append(lab(R, 170, "Sciatic nerve (dashed)", kx + 20, 200, col=NERVEE, sub="deep to the hamstrings above the apex"))
    o.append(lab(R, 250, "Apex: sciatic divides", kx + 10, 300, col=NERVEE))
    o.append(lab(R, 330, "Biceps femoris", kx + 170, 420, col=MUSE, sub="superolateral border"))
    o.append(lab(R, 440, "Common peroneal nerve", kx + 92, 480, col=NERVEE, sub="follows biceps tendon laterally"))
    o.append(lab(R, 520, "Tibial nerve", kx + 10, 560, col=NERVEE, sub="most superficial, in the midline"))
    o.append(lab(R, 640, "Fibular head and neck", kx + 190, 650, sub="CPN winds round the neck: foot drop"))
    o.append(lab(R, 730, "Small saphenous vein", kx + 22, 840, col=VEIN, sub="pierces the roof to join popliteal v."))
    o.append(lab(R, 820, "Lateral head of gastrocnemius", kx + 110, 760, col=MUSE, sub="inferolateral border"))
    # inset: transverse section above the crease
    ix, iy = 1290, 360
    o.append(rect(1085, 130, 395, 470, fill="#f8fafc", stroke="#94a3b8", sw=2, rx=12))
    o.append(text(ix, 162, "Transverse section above the crease", size=17, fill=TITLE, anchor="middle"))
    o.append(text(ix, 184, "posterior (skin, probe) at the top", size=13, weight="600", fill="#555", anchor="middle"))
    o.append(pathd(f"M1105,205 L1460,205", SKINE, 6))
    o.append(pathd(f"M{ix - 85},540 A85,60 0 0,1 {ix + 85},540 Z", BONEE, 3, fill=BONE))
    o.append(text(ix, 528, "Femur", size=14, fill=BONEE, anchor="middle"))
    o.append(ellipse(ix + 128, 300, 50, 52, fill="#f87171", stroke=MUSE, sw=2.5))
    o.append(text(ix + 128, 305, "BF", size=15, fill="#fff", anchor="middle"))
    o.append(ellipse(ix - 115, 300, 60, 55, fill="#fca5a5", stroke=MUSE, sw=2.5))
    o.append(ellipse(ix - 120, 248, 30, 22, fill="#ef4444", stroke=MUSE, sw=2))
    o.append(text(ix - 115, 320, "SM", size=15, fill="#7f1d1d", anchor="middle"))
    o.append(text(ix - 120, 253, "ST", size=13, fill="#fff", anchor="middle"))
    o.append(circle(ix - 10, 458, 17, fill=RED, stroke="#7f1d1d", sw=2.5))
    o.append(ellipse(ix + 4, 418, 22, 15, fill="#3b82f6", stroke="#1e3a8a", sw=2.5))
    o.append(circle(ix + 18, 340, 14, fill=NERVE, stroke=NERVEE, sw=2.5))
    o.append(circle(ix + 52, 332, 11, fill=NERVE, stroke=NERVEE, sw=2.5))
    o.append(text(ix - 40, 345, "TN", size=13, fill=NERVEE, anchor="end"))
    o.append(line(ix - 36, 341, ix + 2, 341, col=NERVEE, w=1.5))
    o.append(text(ix + 52, 365, "CPN", size=13, fill=NERVEE, anchor="middle"))
    o.append(text(ix - 40, 422, "V", size=14, fill=VEIN, anchor="end"))
    o.append(line(ix - 36, 418, ix - 20, 418, col=VEIN, w=1.5))
    o.append(text(ix - 40, 463, "A", size=14, fill=RED, anchor="end"))
    o.append(line(ix - 36, 459, ix - 28, 459, col=RED, w=1.5))
    o.append(pathd(f"M{ix + 170},215 L{ix + 60},322", "#111", 2.5, marker="ar"))
    o.append(text(ix + 120, 232, "Needle", size=13, fill="#111", anchor="end"))
    o.append(note(1105, 585, "Nerve: superficial and lateral to the vessels", size=13, col="#333"))
    o.append(panel(1085, 625, 395, 425, "Boundaries and block", [
        "Roof: skin, superficial and popliteal",
        "fascia (small saphenous vein pierces it)",
        "Floor: popliteal surface of femur, knee",
        "capsule, popliteus",
        "Contents, superficial → deep:",
        "tibial nerve → popliteal vein → artery",
        "",
        "Popliteal sciatic block (lateral or",
        "posterior approach): ultrasound, at or",
        "above the division; local anaesthetic",
        "around both TN and CPN",
        "Spares the medial leg (saphenous, L3–4):",
        "add a saphenous / adductor canal block"], size=14, lh=22))
    return W, H, "\n".join(o)


DIAGRAMS = {
    "first_rib_thoracic_inlet": first_rib_thoracic_inlet,
    "trigeminal_sensory": trigeminal_sensory,
    "cardiac_conduction": cardiac_conduction,
    "popliteal_fossa": popliteal_fossa,
}
