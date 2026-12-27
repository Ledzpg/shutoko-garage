"""Turns data/lines.csv into two 3D models of the roads.

  roads.obj          the real roads, in metres, one object per segment
  roads-preview.stl  a light copy with wider and taller roads, just to be seen from far away

Usage: python make_road_obj.py
Needs only Python 3. Z is up and Y is flipped to point north (Blender style).
When importing roads.obj into Blender, choose Forward = Y and Up = Z.
"""
import csv
import struct
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
HALF, TALLER, THICK, LIFT, STEP = 110, 10, 150, 700, 3       # only for the preview
segments = defaultdict(lambda: defaultdict(list))
with open(HERE.parent / "data" / "lines.csv", encoding="utf-8", newline="") as f:
    for r in csv.DictReader(f):
        segments[r["segment"]][int(r["line"])].append((float(r["x_m"]), -float(r["y_m"]), float(r["z_m"])))

base = 1
with open(HERE.parent / "roads.obj", "w", encoding="utf-8", newline="\n") as o:
    o.write("# Map roads, in metres, Z up\n")
    for name, five in segments.items():
        o.write(f"o {name}\n")
        n = len(five[0])
        for i in range(5):
            for x, y, z in five[i]:
                o.write(f"v {x:.3f} {y:.3f} {z:.3f}\n")
        for i in range(4):
            for j in range(n - 1):
                a = base + i * n + j
                b = a + n
                o.write(f"f {a} {b} {b + 1} {a + 1}\n")
        base += 5 * n
print("roads.obj done:", len(segments), "segments,", base - 1, "points")

triangles = []
for five in segments.values():
    n = len(five[0])
    keep = sorted({*range(0, n, STEP), n - 1})
    ring = []                                                # left top, right top, right bottom, left bottom
    for j in keep:
        x, y, z = five[2][j]
        dx, dy = (five[4][j][k] - five[0][j][k] for k in (0, 1))
        size = (dx * dx + dy * dy) ** .5 or 1                # every road gets the same width here
        left, right = ((x + side * dx / size * HALF, y + side * dy / size * HALF) for side in (-1, 1))
        top = z * TALLER + LIFT
        ring.append([(*left, top), (*right, top), (*right, top - THICK), (*left, top - THICK)])
    for a, b in zip(ring, ring[1:]):
        for k in range(4):
            m = (k + 1) % 4
            triangles += [(a[k], a[m], b[m]), (a[k], b[m], b[k])]
    a, b = ring[0], ring[-1]
    triangles += [(a[0], a[2], a[1]), (a[0], a[3], a[2]), (b[0], b[1], b[2]), (b[0], b[2], b[3])]


def direction(a, b, c):
    """Which way a triangle faces."""
    u, v = ([q - p for p, q in zip(a, e)] for e in (b, c))
    n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
    size = sum(k * k for k in n) ** .5 or 1
    return [k / size for k in n]


with open(HERE.parent / "roads-preview.stl", "wb") as o:
    o.write(b"Shutoko roads, not to scale: wider and taller than the real ones".ljust(80) + struct.pack("<I", len(triangles)))
    for t in triangles:
        o.write(struct.pack("<12fH", *direction(*t), *(v for p in t for v in p), 0))
print("roads-preview.stl done:", len(triangles), "triangles")
