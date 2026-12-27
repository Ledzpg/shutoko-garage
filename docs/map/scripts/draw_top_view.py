"""Draws the map seen from above (images/map-top-view.png) from the tables of the data folder.

Usage: python draw_top_view.py [output.png]
Needs: pip install pillow
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
SCALE = .16                                                  # pixels per metre
COLORS = {"C1 inner": (255, 90, 90), "C1 outer": (255, 160, 90), "Wangan east": (80, 170, 255), "Wangan west": (60, 120, 255),
          "Yokohane north": (90, 230, 160), "Yokohane south": (40, 180, 120), "Route 9 north": (240, 220, 90),
          "Route 9 south": (200, 180, 50), "Route 11 north": (210, 130, 255), "Route 11 south": (170, 90, 230)}


def rows(name):
    with open(DATA / name, encoding="utf-8", newline="") as f:
        yield from csv.DictReader(f)


area = {r["segment"]: r["area"] for r in rows("segments.csv")}
lines = defaultdict(list)
for r in rows("lines.csv"):
    if r["line"] == "2":                                     # the centre line
        lines[r["segment"]].append((float(r["x_m"]), float(r["y_m"])))
xs, ys = zip(*(p for line in lines.values() for p in line))
left, top = min(xs) - 300, min(ys) - 300


def pixel(x, y):
    return (x - left) * SCALE, (y - top) * SCALE


image = Image.new("RGB", tuple(int(v) for v in pixel(max(xs) + 300, max(ys) + 300)), (16, 18, 24))
draw = ImageDraw.Draw(image)
for r in rows("placements.csv"):
    if r["model"].startswith(("SM_Tree", "SM_Bush")):
        draw.point(pixel(float(r["x_cm"]) / 100, float(r["y_cm"]) / 100), (60, 120, 70))
for name, line in lines.items():
    draw.line([pixel(*p) for p in line], fill=COLORS.get(area[name], (170, 170, 170)), width=3)
font = ImageFont.load_default(34)
for i, (name, color) in enumerate(COLORS.items()):
    draw.text((40, 40 + i * 44), name, fill=color, font=font)
target = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / "images" / "map-top-view.png"
image.save(target, optimize=True)
print(target, image.size)
