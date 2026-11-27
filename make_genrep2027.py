#!/usr/bin/env python3
"""Genrep 2027 map base: maps/genrep2027/GXXX.pdf (A4, same layout as the 2026
maps/genrep/GXXX.pdf, year only) plus one copy per course in the gafflingar CSVs
given as arguments (what copy_gxxx_to_maps.hs.txt did by hand in 2026)."""
import csv, shutil, sys
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

NEUE = "/System/Library/Fonts/HelveticaNeue.ttc"
pdfmetrics.registerFont(TTFont("HNB", NEUE, subfontIndex=1))
pdfmetrics.registerFont(TTFont("HNI", NEUE, subfontIndex=2))
OUT = Path(__file__).parent / "maps" / "genrep2027"
OUT.mkdir(parents=True, exist_ok=True)
gxxx = OUT / "GXXX.pdf"

# positions (pt) taken from the 2026 GXXX.pdf, 27 pt text, left x 56.69
X = 56.69292
lines = [("HNB", 659.8392, "Genrep 2027"), ("HNI", 593.704, "Bana U/D 101—704"),
         ("HNB", 494.8392, "Start"), ("HNB", 428.8392, "Kontroll: 50"),
         ("HNB", 362.8392, "Kontroll: 100"), ("HNB", 296.8392, "Mål")]
c = canvas.Canvas(str(gxxx), pagesize=(595.28, 841.89))
for font, y, text in lines:
    c.setFont(font, 27); c.drawString(X, y, text)
c.save()

courses = set()
for path in sys.argv[1:]:
    with open(path, newline="", encoding="utf-8-sig") as f:
        for row in csv.reader(f):
            if row and row[0] != "Lag":
                courses.update(x.strip() for x in row[1:] if x.strip())
for name in sorted(courses):
    shutil.copyfile(gxxx, OUT / f"{name}.pdf")
print(f"{gxxx} + {len(courses)} course copies: {' '.join(sorted(courses))}")
