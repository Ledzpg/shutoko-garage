"""Reads the map from YOUR copy of Tokyo Xtreme Racer (2025) and writes the tables of the data folder.

Run extract_models.py first: this program uses the same tools and the same output folder.

Usage:
  python extract_map_data.py --paks "<game folder>/TokyoXtremeRacer/Content/Paks" --out C:/shutoko-export

It creates <out>/data with:
  segments.csv, lines.csv, routes.csv      the roads
  placements.csv, models.csv, points.csv   the scenery, race starts and lane closures
  lights.csv, light_presets.csv            every light
  materials.csv, textures.csv              the look of the surfaces
  sky.csv                                  the sky settings that could be read

Options:
  --skip-extract    use the files already in <out>/game-files

Only reads the game files. docs/map/file-formats.md explains how the values are stored.
"""
import argparse
import csv
import glob
import math
import os
import re
import struct
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

import extract_models as em

FOLDERS = ["/Maps/Course/", "/CoursePath/", "/UltraDynamicSky/"]
LIGHT_FOLDER = "ITSB/ArtAssets/Models/Course/ACOMMON/Light/"
SKY_FOLDER = "ITSB/ArtAssets/Models/Course/ACOMMON/Sky/"
WORLD = "Maps/Course/Production/L_Shutoko_WP"


def write_csv(folder, name, header, rows):
    folder.mkdir(parents=True, exist_ok=True)
    with open(folder / name, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)
    print(f"  {name}: {len(rows)} rows", flush=True)


def r3(values):
    return [round(float(v), 3) for v in values]


# ---------------------------------------------------------------- property header

def read_header(b, at=0):
    """Unversioned property header -> (property numbers present, those stored as zero, where the values start)."""
    present, maskable, slot = [], [], 0
    while True:
        word, = struct.unpack_from("<H", b, at)
        at += 2
        slot += word & 0x7F
        for _ in range(word >> 9):
            present.append(slot)
            if word & 0x80:
                maskable.append(slot)
            slot += 1
        if word & 0x100:
            break
    zero = set()
    if maskable:
        n = len(maskable)
        size = 1 if n <= 8 else 2 if n <= 16 else 4 * ((n + 31) // 32)
        mask = int.from_bytes(b[at:at + size], "little")
        at += size
        zero = {s for i, s in enumerate(maskable) if mask >> i & 1}
    return present, zero, at


# ---------------------------------------------------------------- roads

def read_lines(content):
    """The 5 parallel lines of each segment, in metres."""
    segments = {}                                            # gksbline_240229, next to it, is an older layout
    for path in sorted(glob.glob(str(content / "ITSB/CoursePath/gksbline_240507/RPD_LINE_*.uasset"))):
        b = em.Package(path[:-7]).exports[0][3]
        lines, end = [], None
        for m in re.finditer(b"Vector\0", b):
            if end is None or m.start() - end > 12:          # a longer header starts a new line
                lines.append([])
            lines[-1].append(struct.unpack_from("<3d", b, m.start() + 7))
            end = m.start() + 31
        segments[os.path.basename(path)[9:-7]] = [np.array(x) / 100 for x in lines]
    return segments


AREAS = [("cS_", "C1 inner"), ("cU_", "C1 outer"), ("WE_", "Wangan east"), ("WW_", "Wangan west"),
         (r"HN\d_\d", "Yokohane north"), (r"HK\d_\d", "Yokohane south"), ("9N_", "Route 9 north"),
         ("9K_", "Route 9 south"), ("11N_", "Route 11 north"), ("11K_", "Route 11 south")]


def area_of(name):
    if "PA_" in name:
        return "PA entrance or exit"
    if name.startswith("ON_"):
        return "On-ramp"
    return next((area for pattern, area in AREAS if re.match(pattern, name)), "Connector or other")


def profile(segments, names, closed, step=5., smooth=2.):
    """Joins segments and measures curvature, slope and bank every 5 m."""
    joined = [np.concatenate([segments[n][i][:-1] for n in names] + ([] if closed else [segments[names[-1]][i][-1:]]))
              for i in range(5)]
    centre = np.vstack([joined[2], joined[2][:1]]) if closed else joined[2]
    along = np.r_[0, np.cumsum(np.linalg.norm(np.diff(centre[:, :2], axis=0), axis=1))]
    s = np.arange(0, along[-1], step)

    def sample(a):
        return np.stack([np.interp(s, along, np.r_[a[:, j], a[:1, j]] if closed else a[:, j]) for j in range(3)], 1)

    def soften(x):
        r = int(4 * smooth)
        k = np.exp(-.5 * (np.arange(-r, r + 1) / smooth) ** 2)
        return np.convolve(np.pad(x, r, mode="wrap" if closed else "edge"), k / k.sum(), "valid")

    def slope(a):
        return (np.roll(a, -1) - np.roll(a, 1)) / 2 / step if closed else np.gradient(a, step)

    points = [sample(a) for a in joined]
    x, y, z = (soften(points[2][:, j]) if closed else points[2][:, j] for j in range(3))
    dx, dy, dz = slope(x), slope(y), slope(z)
    curvature = (dx * slope(dy) - dy * slope(dx)) / (dx ** 2 + dy ** 2) ** 1.5       # + = right-hand corner
    across = points[4] - points[0]
    width = np.hypot(across[:, 0], across[:, 1])
    side = np.sign(dx * across[:, 1] - dy * across[:, 0])
    bank = soften(np.arctan2(-across[:, 2] * side, width))                           # + = slopes down to the right
    return s, points[2], curvature, np.degrees(np.arctan(dz)), np.degrees(bank), width


def roads(content, out):
    segments = read_lines(content)
    first = {n: v[2][0] for n, v in segments.items()}
    last = {n: v[2][-1] for n, v in segments.items()}
    following = {n: [m for m in segments if m != n and np.linalg.norm(last[n] - first[m]) < 6] for n in segments}
    rows = []
    for n in sorted(segments):
        centre, width = segments[n][2], np.linalg.norm(segments[n][4] - segments[n][0], axis=1)
        rows.append([n, area_of(n), len(centre), round(float(np.linalg.norm(np.diff(centre, axis=0), axis=1).sum()), 1),
                     round(float(np.median(width)), 2), " ".join(following[n])])
    write_csv(out, "segments.csv", ["segment", "area", "points", "length_m", "median_width_m", "next"], rows)
    write_csv(out, "lines.csv", ["segment", "line", "point", "x_m", "y_m", "z_m"],
              [[n, i, j, *r3(p)] for n in sorted(segments) for i, line in enumerate(segments[n]) for j, p in enumerate(line)])

    def chain(start, prefix):
        names = [start]
        while True:
            options = [m for m in following[names[-1]] if m.startswith(prefix) and m not in names]
            if not options:
                return names
            names.append(sorted(options, key=lambda m: m.endswith("_L"))[0])

    def longest(prefix):
        return max((chain(a, prefix) for a in segments if a.startswith(prefix)),
                   key=lambda c: sum(len(segments[m][2]) for m in c))

    routes = [("C1 inner (cS)", chain("cS_A0", "cS_"), True), ("C1 outer (cU)", chain("cU_A0", "cU_"), True),
              ("Wangan east", chain("WE_00", "WE_"), False), ("Wangan west", chain("WW_01", "WW_"), False),
              ("Yokohane north", longest("HN"), False), ("Yokohane south", longest("HK"), False),
              ("Route 9 north", longest("9N_"), False), ("Route 9 south", longest("9K_"), False)]
    rows = []
    for name, names, closed in routes:
        s, xyz, curvature, slope, bank, width = profile(segments, names, closed)
        for i in range(len(s)):
            rows.append([name, int(closed), round(float(s[i]), 1), *r3(xyz[i]), round(float(curvature[i]), 6),
                         round(float(slope[i]), 2), round(float(bank[i]), 2), round(float(width[i]), 2)])
    write_csv(out, "routes.csv", ["route", "closed", "distance_m", "x_m", "y_m", "z_m", "curvature_1_per_m",
                                  "slope_deg", "bank_deg", "width_m"], rows)


# ---------------------------------------------------------------- scenery

# bytes taken by the properties that come after location, rotation and scale (161 to 163) in a mesh component
AFTER = {169: 1, 188: 1, 189: 1, 195: 1, 197: 1}
POINTS = {"BP_spLight_C": "spot light (poles and facades)", "BP_tnLight_C": "tunnel light", "BP_btmLight_C": "low light",
          "BP_ObstacleStartPoint_C": "obstacle start", "BP_RaceStart_C": "race start",
          "BP_TrafficJamStart_C": "traffic jam start (seems disabled in the game)"}


def class_of(p, export):
    return p.ref(export[0])


def transform(b, is_mesh):
    """(has a parent, was moved, location, rotation, scale) of a component, or None if it cannot be read."""
    present, zero, at = read_header(b)
    first = 161 if is_mesh else 5                            # number of the location property
    has_parent = first - 4 in present
    found = {}
    if is_mesh:
        slots = [s for s in present if first <= s <= first + 2]
        if slots:
            later = [s for s in present if s > first + 2 and s not in zero]
            if any(s not in AFTER for s in later):
                return None
            at = len(b) - 20 - sum(AFTER[s] for s in later) - 24 * sum(s not in zero for s in slots)
            for s in slots:
                found[s - first] = (0, 0, 0) if s in zero else struct.unpack_from("<3d", b, at)
                at += 0 if s in zero else 24
    else:
        for s in present:
            if s > 7:
                break
            if s >= 5:
                found[s - 5] = (0, 0, 0) if s in zero else struct.unpack_from("<3d", b, at)
                at += 0 if s in zero else 24
            elif s not in zero:
                at += 4 if s < 2 else 8 if s == 2 else 4 + 4 * struct.unpack_from("<i", b, at)[0]
    location, rotation, scale = (found.get(i, (0, 0, 0) if i < 2 else (1, 1, 1)) for i in range(3))
    if (not all(map(math.isfinite, location + rotation + scale)) or max(map(abs, location)) > 5e6
            or max(map(abs, rotation)) > 1e5 or max(map(abs, scale)) > 5000
            or any(0 < abs(v) < 1e-9 for v in location + scale)):
        return None
    return has_parent, bool(found), location, rotation, scale


def scenery(content, out):
    """Returns the position of every actor, which the lights need."""
    pieces, points, actors, unread = [], [], {}, Counter()
    for path in sorted(glob.glob(str(content / "ITSB/Maps/Course/**/*.umap"), recursive=True)):
        level = path.replace("\\", "/").split("/Content/ITSB/")[1][:-5]
        in_world = "L_Shutoko_WP" in level
        if not in_world and not level.endswith(("L_CourseSetActorTemporary", "L_StartPointRelated", "L_ForControlObject")):
            continue
        p = em.Package(path[:-5])
        for export in p.exports:
            kind, b = class_of(p, export), export[3]
            is_mesh = kind == "StaticMeshComponent"
            if not is_mesh and kind not in ("SceneComponent", "DefaultSceneRoot"):
                continue
            read = transform(b, is_mesh)
            if not read:
                unread[kind] += 1
                continue
            has_parent, moved, location, rotation, scale = read
            if is_mesh:
                present, zero, at = read_header(b)
                if 4 in present and in_world and not any(s < 4 and s not in zero for s in present):
                    ref, = struct.unpack_from("<i", b, at)
                    if ref < 0:
                        pieces.append((p.ref(ref), p.imported(ref)[1], *r3(location), *r3(rotation), *r3(scale)))
                continue
            owner = p.exports[export[1] - 1] if export[1] > 0 else None
            actor = class_of(p, owner) if owner else ""
            if moved and owner:
                actors[level.split("/")[-1], owner[2]] = (location, rotation, scale)
            if not has_parent and moved and (actor in POINTS or re.match(r"BP_(stop|CBO_)", actor)):
                points.append((actor[:-2], POINTS.get(actor, "lane closure"), *r3(location), *r3(rotation), *r3(scale)))
    if unread:
        print("  components that could not be read:", dict(unread))
    where = ["x_cm", "y_cm", "z_cm", "pitch", "yaw", "roll", "scale_x", "scale_y", "scale_z"]
    pieces = sorted(set(pieces))
    write_csv(out, "placements.csv", ["model", "package", *where], pieces)
    count = defaultdict(lambda: [0, 0])
    for row in pieces:
        count[row[:2]][0] += 1
        count[row[:2]][1] += row[2:] == (0, 0, 0, 0, 0, 0, 1, 1, 1)
    write_csv(out, "models.csv", ["model", "package", "count", "count_untransformed"], [[*k, *v] for k, v in sorted(count.items())])
    write_csv(out, "points.csv", ["class", "description", *where], sorted(set(points)))
    return actors


# ---------------------------------------------------------------- lights

# Property numbers of each light component: (name, type). f float, i int32, b 1 byte, c color, g 16 bytes, 3 vector.
RECT = {0: ("width", "f"), 1: ("height", "f"), 2: ("door_angle", "f"), 3: ("door_length", "f"), 4: ("", "f"), 5: ("", "i"),
        6: ("", "f"), 9: ("unit", "b"), 10: ("", "f"), 12: ("radius", "f"), 14: ("kelvin", "f"), 15: ("", "f"), 16: ("", "f"),
        17: ("use_kelvin", "b"), 18: ("", "b"), 21: ("", "f"), 24: ("", "f"), 53: ("", "g"), 54: ("", "g"),
        56: ("intensity", "f"), 57: ("color", "c"), 59: ("", "b"), 60: ("", "b"), 61: ("", "b"), 62: ("", "b"), 68: ("", "b"),
        69: ("", "b"), 71: ("", "f"), 72: ("", "f"), 75: ("", "b"), 79: ("location", "3"), 80: ("rotation", "3"), 81: ("", "3")}
LOCAL = {0: ("", "b"), 1: ("", "f"), 2: ("", "f"), 3: ("", "f"), 4: ("", "f"), 5: ("unit", "b"), 6: ("", "f"), 8: ("radius", "f"),
         10: ("kelvin", "f"), 11: ("", "f"), 12: ("", "f"), 13: ("use_kelvin", "b"), 20: ("", "f"), 49: ("", "g"), 50: ("", "g"),
         52: ("intensity", "f"), 53: ("color", "c"), 55: ("", "b"), 56: ("", "b"), 57: ("", "b"), 58: ("", "b"), 64: ("", "b"),
         65: ("", "b"), 67: ("", "f"), 68: ("", "f"), 71: ("", "b"), 75: ("location", "3"), 76: ("rotation", "3"), 77: ("", "3")}
LIGHTS = {"SpotLightComponent": {0: ("inner", "f"), 1: ("outer", "f"), **{k + 2: v for k, v in LOCAL.items()}},
          "PointLightComponent": LOCAL, "RectLightComponent": RECT}
ENGINE = dict(intensity=5000, color=(255, 255, 255), radius=1000, kelvin=6500, use_kelvin=0, inner=0, outer=44,
              width=64, height=64, door_angle=88, door_length=20, unit=0)
UNITS = {0: "unitless", 1: "candela", 2: "lumen"}


def read_light(kind, b):
    present, zero, at = read_header(b)
    values = {}
    for slot in present:
        if slot not in LIGHTS[kind]:
            break                                            # unknown size: nothing after it can be read
        name, t = LIGHTS[kind][slot]
        if slot in zero:
            values[name] = (0, 0, 0) if t == "3" else 0
        elif t == "g":
            at += 16
        elif t == "b":
            values[name] = b[at]
            at += 1
        elif t == "c":
            values[name] = (b[at + 2], b[at + 1], b[at])
            at += 4
        elif t == "3":
            values[name] = struct.unpack_from("<3d", b, at)
            at += 24
        else:
            values[name], = struct.unpack_from("<" + t, b, at)
            at += 4
    return values


def matrix(pitch, yaw, roll):
    """Unreal rotation -> matrix whose columns are the X, Y and Z axes of the object."""
    (sp, sy, sr), (cp, cy, cr) = (tuple(f(math.radians(a)) for a in (pitch, yaw, roll)) for f in (math.sin, math.cos))
    return np.array([[cp * cy, cp * sy, sp], [sr * sp * cy - cr * sy, sr * sp * sy + cr * cy, -sr * cp],
                     [-(cr * sp * cy + sr * sy), cy * sr - cr * sp * sy, cr * cp]]).T


def angles(m):
    x = m[:, 0]
    pitch, yaw = math.degrees(math.atan2(x[2], math.hypot(x[0], x[1]))), math.degrees(math.atan2(x[1], x[0]))
    level = matrix(pitch, yaw, 0)
    return pitch, yaw, math.degrees(math.atan2(m[:, 2] @ level[:, 1], m[:, 1] @ level[:, 1]))


def lights(content, out, files, actors):
    blueprints = {k.split("/")[-1]: v for k, v in files.items() if k.split("/")[-1].startswith("bp_")}
    templates, rows, skipped = {}, [], Counter()

    def template(cls):
        """Default values of the lights inside a blueprint."""
        if cls not in templates:
            found, base = {}, blueprints.get(cls[:-2].lower())
            if base:
                p = em.Package(base)
                for export in p.exports:
                    if class_of(p, export) in LIGHTS and export[2].endswith("_GEN_VARIABLE"):
                        found[export[2][:-13]] = read_light(class_of(p, export), export[3])
            templates[cls] = found
        return templates[cls]

    by_name = {}
    for (level, name), where in actors.items():
        by_name.setdefault(name, where)
    for path in sorted(glob.glob(str(content / "ITSB" / WORLD / "_Generated_/*.umap"))):
        level = os.path.basename(path)[:-5]
        p = em.Package(path[:-5])
        for export in p.exports:
            kind = class_of(p, export)
            if kind not in LIGHTS or export[1] <= 0:
                continue
            owner = p.exports[export[1] - 1]
            cls, own, preset = class_of(p, owner), read_light(kind, export[3]), ""
            if cls.startswith("BP_"):
                base = template(cls)
                base = base.get(re.sub("_UAID.*", "", export[2])) or base.get(export[2]) or (
                    next(iter(base.values())) if len(base) == 1 else None)
                if base is None:
                    skipped[cls] += 1
                    continue
                values = {**ENGINE, **base, **own}
                location, rotation, scale = actors.get((level, owner[2])) or by_name.get(owner[2]) or ((0, 0, 0), (0, 0, 0), (1, 1, 1))
                turn = matrix(*rotation)
                location = np.array(location) + turn @ (np.array(values.get("location", (0, 0, 0))) * np.array(scale))
                rotation = angles(turn @ matrix(*values.get("rotation", (0, 0, 0))))
                if cls in ("BP_spLight_C", "BP_tnLight_C", "BP_btmLight_C"):
                    at = read_header(owner[3])[2]
                    for shift in (12, 8):
                        name, number = struct.unpack_from("<2i", owner[3], at + shift)
                        if number == 0 and 0 < name < len(p.names) and re.match("(sp|tn|btm)Light", p.names[name]):
                            preset = p.names[name]
                            break
            else:
                values = {**ENGINE, **own}
                location, rotation = values.get("location"), values.get("rotation", (0, 0, 0))
                if location is None:
                    skipped[cls + " without a position"] += 1
                    continue
            spot, rect = kind[:4] == "Spot", kind[:4] == "Rect"
            rows.append([re.sub("_C$", "", cls), preset, kind[:-14].lower(), *(round(float(v), 1) for v in location),
                         *(round(float(v), 2) for v in rotation), round(float(values["intensity"]), 3), UNITS.get(values["unit"], ""),
                         *values["color"], "%d" % values["kelvin"] if values["use_kelvin"] else "", round(float(values["radius"]), 3),
                         *(round(float(values[k]), 3) if spot else "" for k in ("inner", "outer")),
                         *(round(float(values[k]), 3) if rect else "" for k in ("width", "height", "door_angle", "door_length"))])
    if skipped:
        print("  lights left out:", dict(skipped))
    write_csv(out, "lights.csv", ["class", "preset", "type", "x_cm", "y_cm", "z_cm", "pitch", "yaw", "roll", "intensity", "unit",
                                  "r", "g", "b", "temperature_k", "radius_cm", "inner_cone_deg", "outer_cone_deg", "width_cm",
                                  "height_cm", "barn_door_deg", "barn_door_length_cm"], rows)

    used, presets = Counter(row[1] for row in rows), []
    for table in ("DT_spLight", "DT_btmLight", "DT_tnLight"):
        p = em.Package(files[(LIGHT_FOLDER + table).lower()])
        b, rect = p.exports[0][3], table == "DT_tnLight"
        fields = (["intensity", "color", "radius", "width", "height", "door", "length", "use_kelvin", "kelvin"] if rect else
                  ["intensity", "color", "radius", "inner", "outer", "use_kelvin", "kelvin"])
        for at in range(4, 40):                              # the number of rows, followed by the name of the first one
            count, name = struct.unpack_from("<2i", b, at)
            if 5 < count < 80 and 0 <= name < len(p.names) and "Light" in p.names[name]:
                break
        at += 4
        for _ in range(count):
            name = p.name(*struct.unpack_from("<2i", b, at))
            _, zero, at = read_header(b, at + 8)
            v = {}
            for i, field in enumerate(fields):
                if i in zero:
                    v[field] = 0
                elif field == "color":
                    v[field] = (b[at + 2], b[at + 1], b[at])
                    at += 4
                elif field == "use_kelvin":
                    v[field] = b[at]
                    at += 1
                else:
                    v[field], = struct.unpack_from("<i", b, at)
                    at += 4
            presets.append([table, name, v["intensity"], *v["color"], v["kelvin"] if v["use_kelvin"] else "", v["radius"],
                            *(v.get(k, "") for k in ("inner", "outer", "width", "height", "door", "length")), used[name]])
    write_csv(out, "light_presets.csv", ["table", "preset", "intensity_cd", "r", "g", "b", "temperature_k", "radius_cm",
                                         "inner_cone_deg", "outer_cone_deg", "width_cm", "height_cm", "barn_door_deg",
                                         "barn_door_length_cm", "lights_using_it"], presets)


# ---------------------------------------------------------------- materials and textures

def parameters(b, at, p, count, kind):
    """One list of material parameters: "s" numbers, "v" colors, "t" textures. Raises ValueError if it is not one."""
    found = []
    for _ in range(count):
        head, = struct.unpack_from("<H", b, at)
        if head not in (0x0700, 0x0780):
            raise ValueError
        mask = b[at + 2] if head == 0x0780 else 0
        at += 3 if head == 0x0780 else 2
        inner, = struct.unpack_from("<H", b, at)
        if mask & 1 or inner not in (0x0700, 0x0780) or (inner == 0x0780 and b[at + 2]):
            raise ValueError
        at += 3 if inner == 0x0780 else 2
        name, _, association, layer = struct.unpack_from("<iibi", b, at)
        at += 13
        if not 0 <= name < len(p.names) or association != 2 or layer != -1:
            raise ValueError
        value = None
        if not mask & 2:
            if kind == "s" and count == 1 and at + 16 <= len(b):    # a single color looks like a single number
                four = struct.unpack_from("<4f", b, at)
                if abs(four[3] - 1) < 1e-6 and all(x == 0 or 1e-6 < abs(x) < 1e5 for x in four[:3]):
                    raise ValueError
            value = struct.unpack_from({"s": "<f", "v": "<4f", "t": "<i"}[kind], b, at)
            at += 16 if kind == "v" else 4
            if kind == "t" and not -len(p.imports) <= value[0] < 0:
                raise ValueError
            if kind == "s" and not abs(value[0]) <= 1e8:
                raise ValueError
        at += 0 if mask & 4 else 16
        found.append((p.names[name], value))
    return found, at


def material_values(base):
    p = em.Package(base)
    b, at, out = p.uexp, 0, {"s": {}, "v": {}, "t": {}}
    while at < min(len(b) - 12, 4000):
        count, = struct.unpack_from("<i", b, at)
        if 0 < count < 200 and b[at + 4:at + 6] in (b"\0\7", b"\x80\7"):
            for kind in "tsv":
                try:
                    found, end = parameters(b, at + 4, p, count, kind)
                except (ValueError, struct.error, IndexError):
                    continue
                for name, value in found:
                    if kind == "t":
                        if value:
                            out[kind][name] = p.imported(value[0])[1]
                    else:
                        out[kind][name] = tuple(round(x, 5) for x in value) if value else (0.0,)
                at = end
                break
            else:
                at += 1
        else:
            at += 1
    return out


def surfaces(content, out, files, models):
    used = defaultdict(set)
    for model in models:
        base = files.get(model.lower())
        if base:
            p = em.Package(base)
            for i, x in enumerate(p.imports):
                if x[0] in ("Material", "MaterialInstanceConstant"):
                    used[p.imported(-i - 1)[1]].add(model)
    rows, uses = [], Counter()
    for package in sorted(used):
        if package.lower() not in files:
            continue
        values = material_values(files[package.lower()])
        values["s"].pop("RefractionDepthBias", None)
        for texture in values["t"].values():
            uses[texture.split("/")[-1].lower()] += 1
        rows.append([package, em.read_material(package, files)[1], len(used[package]),
                     "; ".join(f"{k}={v[0]:.5g}" for k, v in values["s"].items()),
                     "; ".join(f"{k}=({', '.join(f'{x:.5g}' for x in v)})" for k, v in values["v"].items()),
                     "; ".join(f"{k}={v.split('/')[-1]}" for k, v in values["t"].items())])
    write_csv(out, "materials.csv", ["material", "master", "model_slots_using_it", "numbers", "colors_and_vectors", "textures"], rows)
    rows = []
    for base in files.values():
        package = os.path.relpath(base, content).replace(os.sep, "/")
        if not any("/" + package.lower() in f or f.lower() in "/" + package.lower() for f in em.FOLDERS):
            continue
        with open(base + ".uasset", "rb") as f:
            if b"Texture2D\0" not in f.read():
                continue
        with open(base + ".uexp", "rb") as f:
            b = f.read()
        found = re.search(rb"PF_\w+", b)
        if found:
            rows.append([package, found.group().decode(), *struct.unpack_from("<2i", b, found.start() - 16),
                         uses[package.split("/")[-1].lower()]])
    write_csv(out, "textures.csv", ["texture", "format", "width", "height", "materials_using_it"], sorted(rows))


# ---------------------------------------------------------------- sky

def variables(base):
    """(type, name) of the variables a blueprint declares, in the order the property header counts them."""
    p = em.Package(base)
    b = next(e[3] for e in p.exports if class_of(p, e) == "BlueprintGeneratedClass")
    types = {i: n[:-8] for i, n in enumerate(p.names) if re.fullmatch("[A-Za-z0-9]+Property", n)}
    found, at = [], 0
    while at < len(b) - 24:
        t, zero, name, number, flags = struct.unpack_from("<4iI", b, at)
        if t in types and zero == 0 and 0 <= name < len(p.names) and 0 <= number < 50 and flags < 1 << 24:
            found.append((types[t], p.name(name, number)))
            at += 20
        else:
            at += 1
    out, i = [], 0
    while i < len(found):                                    # lists also declare the type of their items
        out.append(found[i])
        i += {"Array": 2, "Set": 2, "Map": 3}.get(found[i][0], 1)
    return out


def blueprint_values(p, export, declared):
    """Values up to the first type of unknown size."""
    present, zero, at = read_header(export[3])
    sizes = {"Double": "<d", "Float": "<f", "Int": "<i", "Bool": "<B", "Byte": "<B", "Object": "<i", "Class": "<i"}
    for slot in present:
        if slot >= len(declared):
            return
        kind, name = declared[slot]
        if slot in zero:
            yield name, 0
            continue
        layout = "<4f" if kind == "Struct" and re.search(r"Color|Tint|Light \(", name) else sizes.get(kind)
        if not layout:
            return
        value = struct.unpack_from(layout, export[3], at)
        at += struct.calcsize(layout)
        if kind not in ("Object", "Class"):
            yield name, " ".join(f"{v:.5g}" for v in value)


def sky(content, out, files):
    plugin = next((v for k, v in files.items() if k.endswith("/ultra_dynamic_sky")), None)
    if not plugin:
        print("  sky.csv skipped: the sky plugin was not extracted")
        return
    base = variables(plugin)
    own = {n: variables(files[(SKY_FOLDER + n).lower()]) for n in ("BP_Sky", "BP_CourseSky")}
    full = {"BP_Sky": own["BP_Sky"] + base, "BP_CourseSky": own["BP_CourseSky"] + own["BP_Sky"] + base}
    rows = []
    for name in full:
        p = em.Package(files[(SKY_FOLDER + name).lower()])
        export = next(e for e in p.exports if e[2].startswith("Default__"))
        rows += [[name, *v] for v in blueprint_values(p, export, full[name])]
    p = em.Package(content / "ITSB" / WORLD)
    export = next(e for e in p.exports if class_of(p, e) == "BP_CourseSky_C")
    rows += [["map", *v] for v in blueprint_values(p, export, full["BP_CourseSky"])]
    write_csv(out, "sky.csv", ["set_in", "setting", "value"], rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--paks")
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--skip-extract", action="store_true")
    args = parser.parse_args()
    out = args.out.resolve()
    if not args.skip_extract:
        out.mkdir(parents=True, exist_ok=True)
        em.extract(args.paks, out, FOLDERS)
    content, data = out / em.CONTENT, out / "data"
    files = em.index_files(content)
    if (LIGHT_FOLDER + "DT_spLight").lower() not in files:
        raise SystemExit("Run extract_models.py first, with the same --out folder.")
    print("Step 2: reading the map", flush=True)
    roads(content, data)
    actors = scenery(content, data)
    lights(content, data, files, actors)
    with open(data / "models.csv", encoding="utf-8", newline="") as f:
        surfaces(content, data, files, [row["package"] for row in csv.DictReader(f)])
    sky(content, data, files)
    print("Done:", data)


if __name__ == "__main__":
    main()
