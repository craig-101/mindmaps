#!/usr/bin/env python3
"""Correct errors in the rescued (raster) must-know diagrams by overlaying white-out boxes and new labels.

The untouched originals are kept in diagrams/src/rescued_orig/<id>.png; this script always patches from those,
so it can be re-run safely. Usage: python3 diagrams/src/patch_rescued.py [id ...]
"""
import base64
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import CHROME, esc  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
ORIG = os.path.join(HERE, "rescued_orig")
SANS = "'Helvetica Neue', Helvetica, Arial, sans-serif"
SERIF = "'Times New Roman', Times, serif"


def T(x, y, s, size=20, weight="bold", fill="#000", anchor="middle", font=SANS, rotate=None, italic=False):
    """Text; s may contain <tspan> markup (sub/superscripts), so it is not escaped."""
    rot = f' transform="rotate({rotate} {x} {y})"' if rotate else ""
    it = ' font-style="italic"' if italic else ""
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="{anchor}"{rot}{it}>{s}</text>')


def W(x, y, w, h, fill="#fff"):
    """White-out box (or a box filled with the local background colour)."""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>'


def sub(s, dy=None, size="70%"):
    return f'<tspan baseline-shift="sub" font-size="{size}">{s}</tspan>'


def sup(s, dy=None, size="65%"):
    return f'<tspan baseline-shift="super" font-size="{size}">{s}</tspan>'


PATCHES = {
    # Orbit: infraorbital nerve is a branch of the maxillary nerve (V2); spelling of oculomotor
    "p47_2": [
        W(200, 526, 70, 26), T(237, 546, "(V2)", 17),
        W(160, 193, 118, 24), T(217, 213, "Oculomotor", 17),
        W(222, 349, 118, 24), T(278, 369, "Oculomotor", 17),
    ],
    # Pituitary: supraoptic nucleus is mainly ADH, paraventricular mainly oxytocin
    "p50_1": [
        W(140, 42, 185, 44), T(232, 77, "(ADH)", 33, "normal", font=SERIF),
        W(800, 44, 168, 42), T(806, 77, "(oxytocin)", 33, "normal", anchor="start", font=SERIF),
    ],
    # Isoflurane is CHF2–O–CHCl–CF3 (the drawing had the H and F of the middle carbons swapped)
    "p67_1": [
        W(565, 535, 40, 42), T(584, 568, "H", 34),
        W(628, 535, 40, 42), T(648, 568, "F", 34),
    ],
    # SVP v temperature: axes were labelled the wrong way round
    "p59_1": [
        W(0, 180, 32, 240), T(20, 300, "SVP (kPa)", 12, "normal", rotate=-90),
        W(340, 565, 180, 28), T(427, 585, "Temperature (K)", 12, "normal"),
    ],
    # Fuel cell: balanced half-equations
    "p30_1": [
        W(18, 344, 245, 30),
        T(22, 365, "O" + sub("2") + " + 4e" + sup("−") + " + 2H" + sub("2") + "O ➞ 4OH" + sup("−"), 21, "normal", anchor="start", font=SERIF),
        W(625, 270, 340, 34),
        T(630, 293, "Pb + 2OH" + sup("−") + " ➞ PbO + H" + sub("2") + "O + 2e" + sup("−"), 21, "normal", anchor="start", font=SERIF),
    ],
    # Clark electrode: spelling, balanced cathode reaction, silver/silver chloride anode reaction
    "p21_1": [
        W(470, 15, 360, 50), T(648, 52, "The Clark Electrode", 36, "normal", font=SERIF),
        W(660, 370, 300, 32),
        T(663, 392, "O" + sub("2") + " + 4e" + sup("−") + " + 2H" + sub("2") + "O ➞ 4OH" + sup("−"), 21, "normal", anchor="start", font=SERIF),
        W(95, 512, 165, 30),
        T(96, 533, "Ag + Cl" + sup("−") + " ➞ AgCl + e" + sup("−"), 18, "normal", anchor="start", font=SERIF),
    ],
    # Coagulation (cell-based model): thrombin drives amplification; spelling of propagation
    "p15_1": [
        W(70, 665, 185, 75, "#fdd1d4"),
        T(162, 684, "Thrombin from initiation", 15, "normal", font=SERIF),
        T(162, 702, "activates platelets and", 15, "normal", font=SERIF),
        T(162, 720, "factors V, VIII and XI", 15, "normal", font=SERIF),
        T(162, 738, "(AMPLIFICATION)", 15, "normal", font=SERIF),
        W(818, 300, 124, 21), T(879, 317, "PROPAGATION", 15, "normal", font=SERIF),
    ],
    # Brachial plexus: ulnar nerve C8–T1
    "p07_1": [
        W(725, 410, 120, 24), T(728, 428, "Ulnar (C8-T1)", 17, fill="#2a54f5", anchor="start", italic=True),
    ],
    # Lumbar plexus: ilioinguinal L1; lateral cutaneous nerve of thigh L2/3
    "p36_1": [
        W(705, 172, 245, 26), T(710, 191, "Ilioinguinal (L1)", 19, fill="#ef3737", anchor="start"),
        W(670, 248, 200, 26), T(672, 266, "Nerve of Thigh (L2/3)", 19, fill="#ef3737", anchor="start"),
    ],
    # Cholesterol: C19 methyl is H3C
    "p19_1": [
        W(245, 260, 65, 34), T(248, 286, "H" + sub("3", 5) + "C", 22, anchor="start"),
    ],
    # Morphine: spelling and the 6-glucuronide substituent
    "p43_1": [
        W(85, 1040, 790, 50, "#ffb780"),
        T(88, 1074, "Morphine-6-glucuronide: R1 = H ; R2 = glucuronide", 30, anchor="start"),
    ],
    # Catecholamines: tyrosine OH is para (position 4); adrenaline is a secondary amine (NH–CH3)
    "p12_1": [
        W(70, 2, 60, 36), W(110, 18, 40, 40),
        f'<line x1="86" y1="121" x2="112" y2="121" stroke="#000" stroke-width="1.3"/>',
        T(60, 131, "HO", 26, anchor="middle"),
        W(553, 1135, 62, 48), T(585, 1168, "NH", 26),
    ],
}


def size(p):
    o = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", p], capture_output=True, text=True).stdout
    v = [int(ln.split()[-1]) for ln in o.splitlines()[1:]]
    return v[0], v[1]


def patch(name):
    os.makedirs(ORIG, exist_ok=True)
    src = os.path.join(ORIG, name + ".png")
    if not os.path.exists(src):
        shutil.copy(os.path.join(OUT, name + ".png"), src)
    w, h = size(src)
    b64 = base64.b64encode(open(src, "rb").read()).decode()
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
           f'<image href="data:image/png;base64,{b64}" width="{w}" height="{h}"/>' + "".join(PATCHES[name]) + "</svg>")
    hp = os.path.join(HERE, f"_patch_{name}.html")
    open(hp, "w").write(f'<!DOCTYPE html><html><body style="margin:0">{svg}</body></html>')
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--window-size={w},{h}",
                    "--force-device-scale-factor=1", f"--screenshot={os.path.join(OUT, name + '.png')}", "file://" + hp],
                   check=True, capture_output=True)
    os.unlink(hp)
    print("patched", name)


if __name__ == "__main__":
    for n in sys.argv[1:] or list(PATCHES):
        patch(n)
