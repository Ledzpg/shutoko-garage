"""Turns data/lines.csv into two 3D models of the roads.

  roads.obj          the real roads, in metres, one object per segment
  roads-preview.stl  a light copy with the roads 4 times wider, just to be seen from far away

Usage: python make_road_obj.py
Needs only Python 3. Z is up and Y is flipped to point north (Blender style).
When importing roads.obj into Blender, choose Forward = Y and Up = Z.
"""
import csv
import struct
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
WIDER = 4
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
    edges = []
    for side in (0, 4):
        edges.append([tuple(c + (e - c) * (WIDER if k < 2 else 1) for k, (c, e) in enumerate(zip(centre, edge)))
                      for centre, edge in zip(five[2], five[side])])
    a, b = edges
    for j in range(len(a) - 1):
        triangles += [(a[j], b[j], b[j + 1]), (a[j], b[j + 1], a[j + 1])]
with open(HERE.parent / "roads-preview.stl", "wb") as o:
    o.write(b"Shutoko roads, 4 times wider than the real ones".ljust(80) + struct.pack("<I", len(triangles)))
    for t in triangles:
        o.write(struct.pack("<12fH", 0, 0, 0, *(v for p in t for v in p), 0))
print("roads-preview.stl done:", len(triangles), "triangles")
