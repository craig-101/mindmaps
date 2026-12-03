#!/usr/bin/env python3
"""Rebuild diagrams/must-know-diagrams.pdf from the PNGs: one A4 page per diagram, in gallery order
(category, then title). Run after adding or changing any diagram: python3 diagrams/src/make_pdf.py"""
import html
import json
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
DG = os.path.dirname(HERE)
ROOT = os.path.dirname(DG)
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

items = sorted(json.load(open(os.path.join(ROOT, "site_diagrams.json"))), key=lambda x: (x[2], x[1].lower()))
pages = "".join(
    f'<section><p class="c">{html.escape(c)} · {n}/{len(items)}</p><h1>{html.escape(t)}</h1>'
    f'<img src="file://{os.path.join(DG, i)}.png"></section>'
    for n, (i, t, c) in enumerate(items, 1))
doc = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@page{{size:A4;margin:14mm}}body{{margin:0;font-family:'Helvetica Neue',Helvetica,Arial,sans-serif;color:#111}}
section{{height:269mm;display:flex;flex-direction:column;align-items:center;page-break-after:always;break-after:page}}
section:last-child{{page-break-after:auto;break-after:auto}}
.c{{margin:0;font-size:9pt;color:#777;text-transform:uppercase;letter-spacing:.06em}}
h1{{margin:2mm 0 6mm;font-size:16pt;text-align:center}}
img{{max-width:100%;max-height:235mm;object-fit:contain}}
</style></head><body>{pages}</body></html>"""
hp = os.path.join(HERE, "_diagrams_pdf.html")
open(hp, "w").write(doc)
out = os.path.join(DG, "must-know-diagrams.pdf")
subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--allow-file-access-from-files", "--no-pdf-header-footer",
                f"--print-to-pdf={out}", "file://" + hp], check=True, capture_output=True)
os.unlink(hp)
print("wrote", out, f"{os.path.getsize(out) / 1e6:.1f} MB,", len(items), "diagrams")
