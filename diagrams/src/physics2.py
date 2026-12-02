"""Physics and equipment diagrams, set 2: machine, circle, Tec 6, scavenging, diathermy, Doppler, regulator."""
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


O2C, N2OC, AIRC = "#16a34a", "#2563eb", "#111"


# ------------------------------------------------------------------ anaesthetic machine
def anaesthetic_machine():
    W, H = 1700, 1040
    o = [title(W, "THE ANAESTHETIC MACHINE", "Gas supply to the common gas outlet (schematic)")]
    rows = (("O₂", 300, O2C, True), ("N₂O", 470, N2OC, True), ("Air", 640, "#475569", False))
    for nm, y, col, cyl in rows:
        o.append(box(170, y - 45, 220, 54, [f"{nm} pipeline", sm("400 kPa (4 bar)")], fill="#f1f5f9", size=16, stroke=col))
        o.append(flow([(280, y - 45), (470, y - 45), (470, y - 6)], col, 4, head=False))
        if cyl:
            p = "13 700 kPa" if nm == "O₂" else "4 400 kPa (liquid)"
            o.append(box(170, y + 45, 220, 54, [f"{nm} cylinder", sm(p)], fill="#fff", size=16, stroke=col))
            o.append(box(375, y + 45, 110, 54, ["Regulator", sm("→ ≈ 400 kPa")], fill="#fef3c7", size=14))
            o.append(flow([(280, y + 45), (320, y + 45)], col, 4, head=False))
            o.append(flow([(430, y + 45), (470, y + 45), (470, y + 6)], col, 4, head=False))
        o.append(circle(470, y, 7, fill=col, stroke=col, sw=1))
        o.append(flow([(470, y), (818, y)], col, 5))
        o.append(text(490, y - 10, nm, size=17, fill=col))
    # O2 alarm and flush
    o.append(flow([(690, 300), (690, 232)], O2C, 3))
    o.append(box(690, 205, 260, 54, ["O₂ failure alarm", sm("pressure-driven; cuts N₂O")], fill="#fee2e2", size=16))
    o.append(flow([(525, 300), (525, 140), (1560, 140), (1560, 368)], O2C, 4, dash="10 6"))
    o.append(text(1060, 128, "Emergency O₂ flush: 35–75 L/min at ≈ 400 kPa; bypasses flowmeters and vaporiser", size=15, fill=O2C, anchor="middle"))
    # flowmeter block
    o.append(rect(820, 230, 200, 470, fill="#f8fafc", stroke="#111", sw=3, rx=12))
    o.append(text(920, 262, "Flowmeters", size=18, anchor="middle"))
    for k, (x, col) in enumerate(((860, "#475569"), (920, N2OC), (980, O2C))):
        o.append(rect(x - 14, 290, 28, 230, fill="#fff", stroke=col, sw=2.5, rx=6))
        o.append(circle(x, 470 - k * 40, 9, fill=col, stroke="#111", sw=1))
        o.append(circle(x, 560, 14, fill="#fff", stroke=col, sw=3))
    o.append(text(920, 600, ["Needle valve", "+ rotameter", "O₂ enters last", "(downstream)"], size=13, weight="600", fill="#444", anchor="middle", lh=17))
    o.append(line(934, 560, 966, 560, col="#b45309", w=4, dash="3 4"))
    o.append(text(920, 724, "Hypoxic guard: link keeps O₂ ≥ 25%", size=14, fill="#b45309", anchor="middle"))
    # back bar
    o.append(flow([(1020, 400), (1080, 400)], "#111", 5))
    o.append(box(1170, 400, 180, 90, ["Vaporiser", sm("Selectatec back bar")], fill="#ede9fe", size=17))
    o.append(flow([(1260, 400), (1310, 400)], "#111", 5))
    o.append(box(1385, 400, 150, 90, ["Non-return +", "relief valve", sm("≈ 35 kPa")], fill="#fef3c7", size=15))
    o.append(flow([(1460, 400), (1500, 400)], "#111", 5))
    o.append(box(1575, 400, 150, 64, ["Common gas", "outlet"], fill="#dcfce7", size=16))
    o.append(text(1575, 450, "22 mm F / 15 mm M", size=13, weight="600", fill="#444", anchor="middle"))
    # pressure zones
    zones = ((60, 300, "#fecaca", "HIGH", "cylinders: up to 13 700 kPa"),
             (300, 820, "#fde68a", "INTERMEDIATE", "pipelines / after regulators ≈ 400 kPa"),
             (820, 1650, "#bbf7d0", "LOW", "after flowmeters: just above atmospheric"))
    for x1, x2, col, nm, sub in zones:
        o.append(rect(x1, 780, x2 - x1 - 6, 50, fill=col, stroke="#111", sw=1.5, rx=8))
        o.append(text((x1 + x2) / 2, 802, nm, size=16, anchor="middle"))
        o.append(text((x1 + x2) / 2, 821, sub, size=13, weight="600", fill="#333", anchor="middle"))
    o.append(panel(60, 860, 1590, 160, "Safety features", [
        "Pipelines: NIST (non-interchangeable screw thread) at the machine, gas-specific Schrader probes at the wall, tug test.",
        "Cylinders: pin index system, colour coding (UK: white shoulder O₂, blue N₂O, black/white air), Bourdon gauges.",
        "Flowmeters: O₂ knob largest and ridged; O₂ added last so a cracked tube leaks other gases rather than O₂.",
        "Downstream: vaporiser interlock, O₂ analyser, pressure relief at CGO; check the machine (AAGBI checklist) before every list."], size=15, lh=26))
    return W, H, "\n".join(o)


# ------------------------------------------------------------------ circle system
def circle_system():
    W, H = 1640, 1000
    o = [title(W, "THE CIRCLE BREATHING SYSTEM", "Unidirectional valves, CO₂ absorber and reservoir bag; arrows show gas flow")]
    T = "#334155"

    def tube(pts):
        d = "M" + " L".join("%.0f,%.0f" % p for p in pts)
        return pathd(d, "#cbd5e1", 30) + pathd(d, T, 2.5, dash="1 0", extra='opacity="0"')

    def valve(x, y, nm):
        return (circle(x, y, 40, fill="#fff", stroke="#111", sw=3) + ellipse(x, y - 4, 26, 8, fill="#fde68a", stroke="#92400e", sw=2) +
                line(x - 34, y + 12, x + 34, y + 12, col="#111", w=2) + text(x, y - 52, nm, size=16, anchor="middle"))
    path_top = [(300, 390), (300, 300), (1060, 300), (1060, 460)]
    path_bot = [(1060, 520), (1060, 700), (300, 700), (300, 650)]
    o.append(tube(path_top))
    o.append(tube(path_bot))
    o.append(tube([(560, 700), (560, 820)]))
    o.append(tube([(420, 700), (420, 760)]))
    # absorber
    o.append(rect(220, 390, 160, 260, fill="#f8fafc", stroke="#111", sw=3, rx=10))
    for i in range(9):
        for j in range(5):
            o.append(circle(240 + j * 30 + (i % 2) * 12, 410 + i * 27, 9, fill="#c4b5fd" if i >= 5 else "#e5e7eb", stroke="#6b7280", sw=1))
    o.append(text(300, 680, "", size=12))
    o.append(text(180, 500, ["CO₂", "absorber"], size=17, anchor="end", lh=20))
    o.append(text(180, 545, ["Soda lime", "(violet =", "exhausted)"], size=13, weight="600", fill="#555", anchor="end", lh=16))
    # valves
    o.append(valve(680, 300, "Inspiratory valve"))
    o.append(valve(780, 700, "Expiratory valve"))
    # fresh gas
    o.append(flow([(460, 170), (460, 282)], O2C, 4))
    o.append(text(460, 160, "Fresh gas flow (from CGO)", size=16, fill=O2C, anchor="middle"))
    # patient and Y
    o.append(rect(1035, 460, 50, 60, fill="#e2e8f0", stroke="#111", sw=2.5, rx=6))
    o.append(text(1060, 450, "Y-piece", size=15, anchor="middle"))
    o.append(flow([(1085, 490), (1150, 490)], "#111", 3, head=False))
    o.append(circle(1190, 490, 40, fill="#fde7cf", stroke="#9a6b3c", sw=3))
    o.append(text(1190, 496, "Patient", size=14, anchor="middle"))
    o.append(text(1040, 272, "Inspiratory limb", size=16, fill=T, anchor="end"))
    o.append(text(900, 738, "Expiratory limb", size=16, fill=T))
    # bag and APL
    o.append(ellipse(420, 820, 55, 70, fill="#bfdbfe", stroke="#111", sw=3))
    o.append(text(420, 826, "Bag", size=16, anchor="middle"))
    o.append(rect(530, 820, 60, 40, fill="#fef3c7", stroke="#111", sw=2.5, rx=6))
    o.append(text(600, 846, "APL valve", size=16))
    o.append(flow([(560, 860), (560, 930)], "#b45309", 3))
    o.append(text(575, 925, "to scavenging", size=14, weight="600", fill="#b45309"))
    # flow arrows
    for p1, p2 in (((300, 360), (300, 320)), ((820, 300), (900, 300)), ((1060, 340), (1060, 420)), ((1060, 560), (1060, 640)),
                   ((980, 700), (900, 700)), ((680, 700), (620, 700)), ((300, 690), (300, 670))):
        o.append(line(*p1, *p2, col="#111", w=4, marker="ars"))
    o.append(panel(1270, 160, 350, 360, "Soda lime", [
        "Ca(OH)₂ ≈ 80%", "NaOH ≈ 3% (activator)", "Water 14–19%", "Indicator dye; 4–8 mesh granules", "",
        "CO₂ + H₂O → H₂CO₃", "H₂CO₃ + 2NaOH → Na₂CO₃ + 2H₂O", "    + heat", "Na₂CO₃ + Ca(OH)₂ →", "    CaCO₃ + 2NaOH",
        "", "Exothermic: warms, humidifies"], size=15, lh=24))
    o.append(panel(1270, 540, 350, 330, "Points", [
        "Low flows: economy, warmth,", "humidity, less pollution", "",
        "Monitor FiO₂ and agent at low flow", "(N₂O and N₂ accumulate)", "",
        "Sevoflurane → compound A", "Dry absorbent + desflurane → CO", "",
        "Valves must not stick: rebreathing"], size=15, lh=24))
    return W, H, "\n".join(o)


# ------------------------------------------------------------------ Tec 6
def tec6():
    W, H = 1600, 1000
    o = [title(W, "THE TEC 6 DESFLURANE VAPORISER", "Heated, pressurised dual-circuit design: vapour is metered into the fresh gas")]
    FG, VP = "#2563eb", "#9333ea"
    o.append(flow([(70, 300), (480, 300)], FG, 6, head=False))
    o.append(text(80, 285, "Fresh gas in", size=17, fill=FG))
    o.append(box(560, 300, 160, 64, ["Fixed", "restrictor (R1)"], fill="#dbeafe", size=15))
    o.append(flow([(640, 300), (1080, 300)], FG, 6))
    o.append(text(1060, 285, "To CGO", size=17, fill=FG, anchor="end"))
    # sump
    o.append(rect(230, 620, 320, 220, fill="#fff", stroke="#111", sw=3, rx=14))
    o.append(rect(233, 730, 314, 107, fill="#e9d5ff", stroke="none", sw=0, rx=10))
    o.append(text(390, 660, "Desflurane sump", size=18, anchor="middle"))
    o.append(text(390, 684, "heated to 39 °C, ≈ 2 atm (194 kPa)", size=14, weight="600", fill="#555", anchor="middle"))
    zz = "M250,860 " + " ".join("L%d,%d" % (250 + 20 * k, 860 + (12 if k % 2 else -0)) for k in range(1, 15))
    o.append(pathd(zz, "#dc2626", 3))
    o.append(text(390, 895, "Electric heater (mains power needed)", size=14, fill="#dc2626", anchor="middle"))
    # vapour path
    o.append(flow([(390, 620), (390, 560)], VP, 5, head=False))
    o.append(box(390, 535, 150, 50, ["Shut-off valve"], fill="#f3e8ff", size=14))
    o.append(flow([(390, 510), (390, 480), (560, 480)], VP, 5, head=False))
    o.append(box(650, 480, 180, 64, ["Pressure-regulating", "valve"], fill="#f3e8ff", size=14))
    o.append(flow([(740, 480), (810, 480)], VP, 5, head=False))
    o.append(box(900, 480, 180, 64, ["Concentration", "control (dial) R2"], fill="#f3e8ff", size=14))
    o.append(flow([(900, 448), (900, 306)], VP, 5))
    o.append(text(912, 400, "vapour joins", size=15, fill=VP))
    # transducer
    o.append(box(650, 390, 200, 50, ["Differential pressure", "transducer"], fill="#fef3c7", size=13))
    o.append(line(450, 300, 550, 390, col="#b45309", w=2.5, dash="6 5"))
    o.append(line(775, 480, 750, 390, col="#b45309", w=2.5, dash="6 5"))
    o.append(flow([(650, 415), (650, 446)], "#b45309", 2.5, dash="6 5"))
    o.append(text(420, 360, "senses FGF back-pressure", size=13, weight="600", fill="#b45309", anchor="end"))
    o.append(panel(1120, 160, 460, 310, "Why desflurane is different", [
        "SVP 89 kPa at 20 °C; boils at 22.8 °C", "Low potency (MAC ≈ 6%): needs up to 18%",
        "A variable-bypass vaporiser would be", "unstable with room temperature", "", "Principle",
        "R1 creates a back-pressure proportional", "to fresh gas flow. The transducer sets the", "vapour pressure to match it, so vapour",
        "flow rises with FGF: constant output %."], size=15, lh=24))
    o.append(panel(1120, 490, 460, 200, "Clinical points", [
        "Delivers constant volume %, not partial", "pressure: turn the dial up at altitude",
        "(setting × 101 / ambient kPa)", "Alarms: no power, tilt, low level", "Filled with Saf-T-Fill bottle adaptor"], size=15, lh=24))
    return W, H, "\n".join(o)


# ------------------------------------------------------------------ scavenging
def scavenging():
    W, H = 1600, 980
    o = [title(W, "ACTIVE SCAVENGING (AGSS)", "Collecting, transferring, receiving and disposing of waste anaesthetic gas")]
    o.append(box(200, 420, 230, 120, ["Breathing system", sm("APL valve / ventilator"), sm("exhaust port")], fill="#f1f5f9", size=17))
    o.append(text(200, 330, "COLLECTING", size=16, fill=TITLE, anchor="middle"))
    o.append(pathd("M315,420 L560,420", "#94a3b8", 26))
    o.append(flow([(330, 420), (550, 420)], "#111", 3))
    o.append(text(440, 330, "TRANSFER", size=16, fill=TITLE, anchor="middle"))
    o.append(text(440, 460, "30 mm tubing", size=15, anchor="middle"))
    o.append(text(440, 480, "(cannot fit 22/15 mm)", size=13, weight="600", fill="#555", anchor="middle"))
    # receiver
    o.append(text(680, 310, "RECEIVING", size=16, fill=TITLE, anchor="middle"))
    o.append(rect(600, 360, 160, 300, fill="#f8fafc", stroke="#111", sw=3, rx=12))
    o.append(text(680, 690, ["Open reservoir", "with air break"], size=15, anchor="middle", lh=19))
    for k in range(4):
        o.append(rect(612, 600 - k * 14, 14, 8, fill="#fff", stroke="#111", sw=1.5))
    o.append(flow([(560, 570), (610, 570)], "#0891b2", 2.5))
    o.append(text(555, 560, "room air", size=13, weight="600", fill="#0891b2", anchor="end"))
    o.append(rect(705, 380, 30, 120, fill="#fff", stroke="#111", sw=2, rx=6))
    o.append(rect(710, 420, 20, 14, fill="#16a34a", stroke="#111", sw=1))
    o.append(text(720, 352, "Flow indicator", size=14, weight="600", fill="#333", anchor="middle"))
    o.append(pathd("M760,420 L1000,420", "#94a3b8", 26))
    o.append(flow([(770, 420), (990, 420)], "#111", 3))
    # disposal
    o.append(text(1080, 330, "DISPOSAL", size=16, fill=TITLE, anchor="middle"))
    o.append(circle(1080, 420, 70, fill="#fef3c7", stroke="#111", sw=3))
    for a in range(0, 360, 90):
        r = math.radians(a)
        o.append(ellipse(1080 + 30 * math.cos(r), 420 + 30 * math.sin(r), 28, 12, fill="#f59e0b", stroke="#92400e", sw=1.5,
                         extra=f'transform="rotate({a} {1080 + 30 * math.cos(r):.0f} {420 + 30 * math.sin(r):.0f})"'))
    o.append(text(1080, 520, ["Fan / pump", "high flow, low pressure"], size=15, anchor="middle", lh=19))
    o.append(pathd("M1150,420 L1300,420 L1300,200 L1420,200", "#94a3b8", 26))
    o.append(flow([(1160, 420), (1300, 420), (1300, 200), (1430, 200)], "#111", 3))
    o.append(text(1440, 190, "Outside", size=17))
    o.append(text(1440, 212, ["away from windows", "and air intakes"], size=13, weight="600", fill="#555", lh=16))
    o.append(panel(60, 760, 720, 200, "Design points", [
        "Air break stops the pump applying suction to the patient",
        "Positive and negative pressure relief in closed receivers",
        "Flow ≈ 80 L/min (high-flow) to cope with peak expiration",
        "Passive systems rely on patient's breath; charcoal absorbers miss N₂O"], size=15, lh=28))
    o.append(panel(800, 760, 740, 200, "UK occupational limits (8-hour TWA)", [
        "Nitrous oxide 100 ppm; isoflurane 50 ppm",
        "Enflurane 50 ppm; halothane 10 ppm",
        "(COSHH; no UK limit set for sevoflurane or desflurane)",
        "Risks of exposure: B₁₂ inactivation (N₂O), possible fertility effects"], size=15, lh=28))
    return W, H, "\n".join(o)


# ------------------------------------------------------------------ diathermy
def diathermy():
    W, H = 1600, 1060
    o = [title(W, "SURGICAL DIATHERMY", "High-frequency current (0.3–3 MHz) heats tissue where current density is high")]
    AC = "#ea580c"
    for x0, nm in ((60, "MONOPOLAR"), (830, "BIPOLAR")):
        o.append(rect(x0, 130, 710, 560, fill="#f8fafc", stroke="#94a3b8", sw=2, rx=14))
        o.append(text(x0 + 355, 166, nm, size=21, fill=TITLE, anchor="middle"))
    # monopolar
    o.append(box(250, 240, 220, 70, ["Generator", sm("isolated output")], fill="#fef3c7"))
    o.append(rect(150, 460, 520, 120, fill="#fde7cf", stroke="#9a6b3c", sw=3, rx=50))
    o.append(text(240, 510, "Patient", size=17, fill="#9a6b3c", anchor="middle"))
    o.append(flow([(360, 240), (520, 240), (520, 430)], AC, 4))
    o.append(poly([(510, 430), (530, 430), (520, 462)], fill="#111", stroke="#111", sw=1))
    o.append(text(535, 410, "Active electrode", size=15))
    o.append(text(535, 428, "tiny area: high density → heat", size=13, weight="600", fill="#555"))
    for px_ in (215, 270, 325, 380, 425):
        o.append(line(520, 466, px_, 576, col=AC, w=1.5, dash="5 4"))
    o.append(rect(200, 580, 240, 22, fill="#94a3b8", stroke="#111", sw=2, rx=4))
    o.append(text(320, 628, "Return (neutral) plate: large area ≥ 70 cm²", size=14, weight="600", anchor="middle"))
    o.append(text(320, 648, "low density, no heating", size=13, weight="600", fill="#555", anchor="middle"))
    o.append(flow([(200, 591), (110, 591), (110, 240), (138, 240)], AC, 4))
    # bipolar
    o.append(box(1020, 240, 220, 70, ["Generator", sm("lower power")], fill="#fef3c7"))
    o.append(rect(920, 470, 530, 120, fill="#fde7cf", stroke="#9a6b3c", sw=3, rx=50))
    o.append(text(1120, 550, "Patient", size=17, fill="#9a6b3c", anchor="middle"))
    o.append(flow([(1130, 225), (1280, 225), (1280, 380)], AC, 4, head=False))
    o.append(flow([(1130, 255), (1250, 255), (1250, 380)], "#7c2d12", 4, head=False))
    o.append(poly([(1244, 380), (1256, 380), (1262, 470), (1258, 470)], fill="#94a3b8", stroke="#111", sw=2))
    o.append(poly([(1274, 380), (1286, 380), (1280, 470), (1276, 470)], fill="#94a3b8", stroke="#111", sw=2))
    o.append(ellipse(1268, 478, 16, 10, fill="#fca5a5", stroke="#b91c1c", sw=2))
    o.append(text(1300, 420, "Forceps tips", size=15))
    o.append(text(1300, 440, "current flows only", size=13, weight="600", fill="#555"))
    o.append(text(1300, 456, "through tissue between them", size=13, weight="600", fill="#555"))
    o.append(text(1135, 640, "No plate; safer near pacemakers and in extremities", size=15, weight="600", anchor="middle"))
    # waveforms
    g1 = Graph(150, 815, 560, 60, (0, 10), (-1.2, 1.2))
    o.append(text(150, 735, "Cutting: continuous sine wave", size=16))
    o.append(g1.curve(lambda t: math.sin(2 * math.pi * 2.4 * t), 0, 10, AC, w=2, n=800))
    o.append(line(150, 785, 710, 785, col="#94a3b8", w=1))
    g2 = Graph(150, 945, 560, 60, (0, 10), (-1.2, 1.2))
    o.append(text(150, 855, "Coagulation: interrupted bursts (higher peak voltage)", size=16))

    def burst(t):
        ph = t % 2.5
        return math.sin(2 * math.pi * 2.4 * t) * math.exp(-ph * 1.6) if ph < 1.2 else 0
    o.append(g2.curve(burst, 0, 10, AC, w=2, n=1200))
    o.append(line(150, 915, 710, 915, col="#94a3b8", w=1))
    o.append(panel(830, 720, 710, 320, "Hazards", [
        "Plate burns: poor contact or small area (gel dried, hair)",
        "Alternative current paths: ECG electrodes, metal on table",
        "Pacemakers and ICDs: interference, reprogramming",
        "Fire: alcohol prep, oxygen-rich airway surgery",
        "Capacitive coupling in laparoscopy",
        "", "High frequency avoids muscle and nerve stimulation",
        "(VF risk is greatest at 50–60 Hz mains frequency)"], size=15, lh=28))
    return W, H, "\n".join(o)


# ------------------------------------------------------------------ oesophageal Doppler
def oesophageal_doppler():
    W, H = 1600, 1060
    o = [title(W, "OESOPHAGEAL DOPPLER WAVEFORMS", "Descending aortic blood velocity against time: one beat")]

    def beat(pv, ft, tp):
        def f(t):
            if t <= 0 or t >= ft: return 0
            if t < tp: return pv * math.sin(math.pi / 2 * t / tp)
            return pv * math.cos(math.pi / 2 * (t - tp) / (ft - tp)) ** 1.3
        return f
    g = Graph(170, 620, 760, 420, (-40, 520), (0, 110))
    o.append(g.axes("", "Velocity (cm/s)", xticks=[0, 100, 200, 300, 400, 500], yticks=[0, 20, 40, 60, 80, 100]))
    o.append(text(930, 672, "Time (ms)", size=18, anchor="end"))
    f = beat(90, 340, 85)
    pts = [(t, f(t)) for t in [i * 0.5 for i in range(0, 700)]]
    o.append(g.pts([(0, 0)] + pts + [(340, 0)], "#111", w=0.1, fill="#dbeafe", close=True))
    o.append(g.curve(f, 0, 345, BLUE, w=4, n=600))
    o.append(g.label(170, 30, "Stroke distance", size=18, col="#1e3a8a", anchor="middle"))
    o.append(g.label(170, 30, "(area under curve)", size=14, col="#1e3a8a", anchor="middle", dy=20))
    # PV
    o.append(g.hline(90, -40, 85, col=RED, w=2.5))
    o.append(g.label(105, 98, "Peak velocity (contractility)", col=RED, size=16))
    # FT
    X1, Y1 = g.px(0, 0)
    X2, _ = g.px(340, 0)
    o.append(line(X1, Y1 + 50, X2, Y1 + 50, col=GREEN, w=3, marker="ars"))
    o.append(line(X2, Y1 + 50, X1, Y1 + 50, col=GREEN, w=3, marker="ars"))
    o.append(text((X1 + X2) / 2, Y1 + 76, "Flow time (FTc 330–360 ms): preload and afterload", size=15, fill=GREEN, anchor="middle"))
    # mean acceleration
    o.append(g.curve(lambda t: 90 * t / 85, 0, 85, PURPLE, w=2.5, dash="7 5"))
    o.append(g.label(95, 58, "Mean acceleration", col=PURPLE, size=15))
    o.append(g.label(95, 58, "(also contractility)", col=PURPLE, size=13, dy=18))
    o.append(panel(980, 150, 590, 400, "Measurements", [
        "Probe in mid-oesophagus (≈ 35–40 cm), facing the aorta",
        "Doppler shift → velocity: Δf = 2·f₀·v·cos θ / c", "",
        "Stroke volume = stroke distance × aortic", "cross-sectional area (from nomogram)",
        "Cardiac output = SV × heart rate", "",
        "FTc = flow time corrected to HR 60", "(FT / √cycle time)",
        "Peak velocity falls with age:", "≈ 90–120 cm/s at 20 y, 50–80 at 70 y", "",
        "Measures descending aorta only (≈ 70%", "of output): trends matter more"], size=15, lh=24))
    # small panels
    cases = (("Normal", 90, 340, 85, "#111"),
             ("Hypovolaemia", 90, 250, 80, BLUE),
             ("LV failure", 45, 330, 130, RED),
             ("↑ Afterload", 55, 260, 90, PURPLE))
    notes = ("", "narrow base (↓ FTc), PV normal", "↓ PV, rounded, slow upstroke", "↓ PV and ↓ FTc")
    for k, ((nm, pv, ft, tp, col), nt) in enumerate(zip(cases, notes)):
        x0 = 100 + k * 370
        s = Graph(x0 + 30, 950, 280, 170, (-10, 420), (0, 110))
        o.append(s.axes("", "", arrows=False))
        o.append(s.curve(beat(90, 340, 85), 0, 345, "#cbd5e1", w=3, n=300))
        o.append(s.curve(beat(pv, ft, tp), 0, ft + 5, col, w=4, n=300))
        o.append(text(x0 + 170, 762, nm, size=17, fill=col, anchor="middle"))
        o.append(text(x0 + 170, 980, nt, size=14, weight="600", fill="#444", anchor="middle"))
    o.append(text(1440, 1025, "Grey: normal for comparison", size=13, weight="600", fill="#64748b", anchor="end"))
    return W, H, "\n".join(o)


# ------------------------------------------------------------------ pressure regulator
def pressure_regulator():
    W, H = 1560, 1020
    o = [title(W, "THE PRESSURE REGULATOR (REDUCING VALVE)", "Converts high, falling cylinder pressure to a steady ≈ 400 kPa")]
    HP, LP = "#fecaca", "#bfdbfe"
    # body
    o.append(rect(400, 200, 400, 250, fill="#fff", stroke="#111", sw=4))
    o.append(rect(400, 455, 400, 165, fill=LP, stroke="#111", sw=4))
    o.append(rect(400, 620, 400, 40, fill="#94a3b8", stroke="#111", sw=3))
    o.append(rect(584, 618, 32, 44, fill=LP, stroke="none", sw=0))
    o.append(rect(450, 660, 300, 110, fill=HP, stroke="#111", sw=4))
    o.append(rect(150, 690, 302, 40, fill=HP, stroke="#111", sw=3))
    o.append(rect(440, 692, 20, 36, fill=HP, stroke="none", sw=0))
    o.append(rect(798, 520, 260, 40, fill=LP, stroke="#111", sw=3))
    o.append(rect(790, 522, 20, 36, fill=LP, stroke="none", sw=0))
    # adjusting screw and spring
    o.append(rect(580, 130, 40, 100, fill="#cbd5e1", stroke="#111", sw=2.5))
    o.append(rect(530, 112, 140, 28, fill="#64748b", stroke="#111", sw=2.5, rx=6))
    o.append(rect(540, 228, 120, 14, fill="#64748b", stroke="#111", sw=2))
    zz = "M600,242 " + " ".join("L%d,%d" % (600 + (55 if k % 2 else -55), 242 + 18 * k) for k in range(1, 11)) + " L600,440"
    o.append(pathd(zz, "#111", 4))
    o.append(rect(796, 392, 10, 16, fill="#fff", stroke="none", sw=0))
    # diaphragm and rod
    o.append(pathd("M400,452 C470,438 530,466 600,452 C670,438 730,466 800,452", "#7c2d12", 7))
    o.append(rect(550, 440, 100, 16, fill="#7c2d12", stroke="#111", sw=1.5))
    o.append(rect(595, 456, 10, 196, fill="#475569", stroke="#111", sw=1))
    o.append(poly([(570, 676), (630, 676), (600, 652)], fill="#475569", stroke="#111", sw=2))
    # flow arrows
    o.append(flow([(170, 710), (430, 710)], "#b91c1c", 4))
    o.append(flow([(540, 740), (578, 684)], "#b91c1c", 3))
    o.append(flow([(810, 540), (1080, 540)], "#1d4ed8", 4))
    o.append(text(160, 680, "From cylinder: up to 13 700 kPa", size=16, fill="#b91c1c"))
    o.append(text(1090, 546, "To machine ≈ 400 kPa", size=16, fill="#1d4ed8"))
    # labels

    def lab(x, y, s, tx, ty, anchor="start", sub=None):
        r = text(x, y, s, size=16, anchor=anchor)
        if sub:
            r += text(x, y + 18, sub, size=13, weight="600", fill="#555", anchor=anchor)
        ax = x - 6 if anchor == "start" else x + 6
        return r + line(ax, y - 6, tx, ty, col="#111", w=1.8)
    o.append(lab(850, 130, "Adjusting screw", 670, 126))
    o.append(lab(850, 300, "Spring", 655, 300, sub="pushes diaphragm down: opens valve"))
    o.append(lab(850, 380, "Vent to atmosphere", 808, 398))
    o.append(lab(850, 460, "Diaphragm", 760, 454, sub="outlet pressure pushes it up: closes"))
    o.append(lab(350, 520, "Low-pressure chamber", 430, 520, anchor="end"))
    o.append(lab(350, 640, "Valve seat and poppet", 572, 668, anchor="end"))
    o.append(lab(350, 800, "High-pressure chamber", 470, 750, anchor="end"))
    o.append(panel(60, 850, 1440, 150, "Principle", [
        "At equilibrium: outlet pressure × diaphragm area = spring force. If outlet pressure falls (more flow drawn), the spring opens the valve wider;",
        "if it rises, the diaphragm lifts and closes it. Outlet pressure stays constant while cylinder pressure falls. Second-stage regulators on",
        "the machine smooth pipeline fluctuations; a relief valve vents at ≈ 700 kPa if the regulator fails."], size=15, lh=26))
    return W, H, "\n".join(o)


DIAGRAMS = {
    "anaesthetic_machine": anaesthetic_machine,
    "circle_system": circle_system,
    "tec6": tec6,
    "scavenging": scavenging,
    "diathermy": diathermy,
    "oesophageal_doppler": oesophageal_doppler,
    "pressure_regulator": pressure_regulator,
}
