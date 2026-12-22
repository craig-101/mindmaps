#!/usr/bin/env python3
"""Generate the hand-drawn-style diagrams as SVG and render them to PNG with headless Chrome.

Usage: python3 diagrams/src/make_diagrams.py [id ...]
Writes diagrams/src/<id>.svg and diagrams/<id>.png. Each module below holds one gallery category.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import render, svg_doc  # noqa: E402
import anatomy, physiology, pharmacology, physics, physio2, pharm2, physics2, anatomy2  # noqa: E402,E401
import physio3, pharm3, physics3, anatomy3  # noqa: E402,E401

DIAGRAMS = {}
for mod in (anatomy, physiology, pharmacology, physics, physio2, pharm2, physics2, anatomy2, physio3, pharm3, physics3, anatomy3):
    DIAGRAMS.update(mod.DIAGRAMS)

if __name__ == "__main__":
    names = sys.argv[1:] or list(DIAGRAMS)
    for n in names:
        w, h, body = DIAGRAMS[n]()
        render(n, w, h, svg_doc(w, h, body))
