"""Reads the map from YOUR copy of Tokyo Xtreme Racer (2025) and writes the tables of the data folder.

Run extract_models.py first: this program uses the same tools and the same output folder.

Usage:
  python extract_map_data.py --paks "<game folder>/TokyoXtremeRacer/Content/Paks" --out C:/shutoko-export

It creates <out>/data with:
  segments.csv, lines.csv, routes.csv      the roads
  placements.csv, models.csv, points.csv   the scenery, race starts and lane closures
  lights.csv, light_presets.csv            every light
  parking_pieces.csv, parking_lights.csv   the six parking areas, which are maps of their own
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
import read_blueprints as rb
from read_blueprints import read_header

FOLDERS = ["/Maps/Course/", "/CoursePath/", "/UltraDynamicSky/", "/Core/Race/Course/", "/Core/BP_RaceGameMode"]
LIGHT_FOLDER = "ITSB/ArtAssets/Models/Course/ACOMMON/Light/"
SKY_FOLDER = "ITSB/ArtAssets/Models/Course/ACOMMON/Sky/"
WORLD = "Maps/Course/Production/L_Shutoko_WP"
PARKING = "ITSB/ArtAssets/Models/Pa/Level/L_PA*_00.umap"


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
VISIBLE = 169
AFTER = {164: 24, **{s: 1 for s in range(165, 184)}, 188: 1, 189: 1, 195: 1, 197: 1}
POINTS = {"BP_spLight_C": "spot light (poles and facades)", "BP_tnLight_C": "tunnel light", "BP_btmLight_C": "low light",
          "BP_ObstacleStartPoint_C": "obstacle start", "BP_RaceStart_C": "race start",
          "BP_TrafficJamStart_C": "traffic jam start (seems disabled in the game)"}


def class_of(p, export):
    return p.ref(export[0])


def tail(b):
    """Bytes after the last property of a mesh component: 20, or 54 when it brings light data of its own."""
    return 54 if len(b) > 60 and b[-46:-40] == b"\1\0\0\0\5\1" else 20


def is_visible(b):
    """False when the mesh component was saved with its "visible" box off."""
    present, zero, _ = read_header(b)
    if VISIBLE in zero:
        return False
    later = [s for s in present if s >= VISIBLE and s not in zero]
    if VISIBLE not in later or any(s not in AFTER for s in later):
        return True
    return b[len(b) - tail(b) - sum(AFTER[s] for s in later)] != 0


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
            at = len(b) - tail(b) - sum(AFTER[s] for s in later) - 24 * sum(s not in zero for s in slots)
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


def attached_to(b, is_mesh):
    """Number of the component this one is attached to (its position is then relative to it), or 0."""
    present, zero, at = read_header(b)
    first = 161 if is_mesh else 5
    if first - 4 not in present or first - 4 in zero:
        return 0
    if is_mesh:
        if any(s in present and s not in zero for s in (first - 3, first - 2, first - 1)):
            return 0
        later = [s for s in present if s >= first and s not in zero]
        at = len(b) - tail(b) - sum(24 if s < first + 3 else AFTER[s] for s in later) - 4
    elif 0 in present and 0 not in zero:
        at += 4
    return struct.unpack_from("<i", b, at)[0]


SLOTS = {}                                                    # original materials of each model


def new_materials(p, b, package, files):
    """Materials this piece uses instead of the ones of its model: "slot=material; ...", or "" when nothing changes."""
    present, zero, at = read_header(b)
    if 42 not in present or 42 in zero:
        return ""
    for s in (s for s in present if s < 42 and s not in zero):
        if s not in (4, 22):
            raise ValueError(f"property {s} before the materials")
        at += 4 if s == 4 else 1
    refs = struct.unpack_from(f"<{struct.unpack_from('<i', b, at)[0]}i", b, at + 4)
    found = {i: p.imported(ref)[1] for i, ref in enumerate(refs) if ref < 0}
    if found and package not in SLOTS:
        base = files.get(package.lower())
        SLOTS[package] = em.read_mesh(base)[5] if base else []
    # a slot the model does not have, or that gets the material it already had, changes nothing
    return "; ".join(f"{i}={m}" for i, m in found.items() if i < len(SLOTS[package]) and m != SLOTS[package][i])


def scenery(content, out, files):
    """Returns the position of every actor, which the lights need."""
    pieces, points, actors, unread, hidden = [], [], {}, Counter(), 0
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
                if is_mesh and 4 not in read_header(b)[0]:
                    continue                                 # no model of its own: the sky and the markers of the exits
                unread[kind] += 1
                continue
            has_parent, moved, location, rotation, scale = read
            if is_mesh:
                present, zero, at = read_header(b)
                if 4 in present and in_world and not any(s < 4 and s not in zero for s in present):
                    ref, = struct.unpack_from("<i", b, at)
                    if ref < 0 and not is_visible(b):
                        hidden += 1                          # old helper pieces the game never shows
                    elif ref < 0:
                        package = p.imported(ref)[1]
                        pieces.append((p.ref(ref), package, *r3(location), *r3(rotation), *r3(scale),
                                       new_materials(p, b, package, files)))
                continue
            owner = p.exports[export[1] - 1] if export[1] > 0 else None
            actor = class_of(p, owner) if owner else ""
            if moved and owner:
                actors[level.split("/")[-1], owner[2]] = (location, rotation, scale)
            if not has_parent and moved and (actor in POINTS or re.match(r"BP_(stop|CBO_)", actor)):
                points.append((actor[:-2], POINTS.get(actor, "lane closure"), *r3(location), *r3(rotation), *r3(scale)))
    if unread:
        print("  components that could not be read:", dict(unread))
    print(f"  {hidden} pieces saved as invisible were left out")
    where = ["x_cm", "y_cm", "z_cm", "pitch", "yaw", "roll", "scale_x", "scale_y", "scale_z"]
    pieces = sorted(set(pieces))
    write_csv(out, "placements.csv", ["model", "package", *where, "materials"], pieces)
    count = defaultdict(lambda: [0, 0])
    for row in pieces:
        count[row[:2]][0] += 1
        count[row[:2]][1] += row[2:11] == (0, 0, 0, 0, 0, 0, 1, 1, 1)
    write_csv(out, "models.csv", ["model", "package", "count", "count_untransformed"], [[*k, *v] for k, v in sorted(count.items())])
    write_csv(out, "points.csv", ["class", "description", *where], sorted(set(points)))
    return actors


# ---------------------------------------------------------------- lights

# Property numbers of each light component: (name, type). f float, i int32, b 1 byte, c color, g 16 bytes, 3 vector.
LOCAL = {0: ("", "b"), 1: ("", "f"), 2: ("", "f"), 3: ("", "f"), 4: ("", "f"), 5: ("unit", "b"), 6: ("", "f"), 8: ("radius", "f"),
         10: ("kelvin", "f"), 11: ("", "f"), 12: ("", "f"), 13: ("use_kelvin", "b"), 17: ("", "f"), 20: ("", "f"), 49: ("", "g"),
         50: ("", "g"), 52: ("intensity", "f"), 53: ("color", "c"), 54: ("affects_world", "b"), 55: ("", "b"), 56: ("", "b"),
         57: ("", "b"), 58: ("", "b"), 64: ("", "b"), 65: ("", "b"), 67: ("", "f"), 68: ("", "f"), 71: ("parent", "i"),
         75: ("location", "3"), 76: ("rotation", "3"), 77: ("", "3"), 78: ("", "3"), **{s: ("", "b") for s in range(79, 98)},
         83: ("visible", "b")}
RECT = {0: ("width", "f"), 1: ("height", "f"), 2: ("door_angle", "f"), 3: ("door_length", "f"), 4: ("", "f"), 5: ("", "i"),
        6: ("", "f"), **{k + 4: v for k, v in LOCAL.items() if k >= 5}}
LIGHTS = {"SpotLightComponent": {0: ("inner", "f"), 1: ("outer", "f"), **{k + 2: v for k, v in LOCAL.items()}},
          "PointLightComponent": LOCAL, "RectLightComponent": RECT}
ENGINE = dict(intensity=5000, color=(255, 255, 255), radius=1000, kelvin=6500, use_kelvin=0, inner=0, outer=44,
              width=64, height=64, door_angle=88, door_length=20, unit=0, visible=1, affects_world=1)
UNITS = {0: "unitless", 1: "candela", 2: "lumen"}
LIGHT_COLUMNS = ["class", "preset", "type", "x_cm", "y_cm", "z_cm", "pitch", "yaw", "roll", "intensity", "unit", "r", "g", "b",
                 "temperature_k", "radius_cm", "inner_cone_deg", "outer_cone_deg", "width_cm", "height_cm", "barn_door_deg",
                 "barn_door_length_cm", "shown"]


def when_shown(cls, light, values):
    """When a light is on. The blueprints decide it as the race starts, from the graphics options."""
    if not values["affects_world"]:
        return "never"
    if cls in ("BP_tnLight_C", "BP_btmLight_C"):
        return "shadow quality 1 or more"
    if re.match(r"BP_(sp|tn|btm)Light_\w+_C$", cls) and cls != "BP_btmLight_11goD_C" and light not in (
            "RectLight", "btmLight_c1M007", "btmLight_c1M008"):
        return "shadow quality 0"                            # one simple light in place of many
    if cls == "BP_PALight_hakozaki_C":
        return "global illumination quality 0 or 1"
    return "always" if values["visible"] else "never"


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


def object_pieces(content, out, files, actors):
    """Pieces whose model is set inside a blueprint: roadwork barriers and speed cameras."""
    blueprints = {k.split("/")[-1]: v for k, v in files.items() if k.split("/")[-1].startswith("bp_")}
    known, rows = {}, []

    def look_up(cls):
        """Models of a blueprint, and whether it shows up only when the player drives the wrong way."""
        if cls not in known:
            p, models = em.Package(blueprints[cls[:-2].lower()]), {}
            for export in p.exports:
                if class_of(p, export) == "StaticMeshComponent" and export[2].endswith("_GEN_VARIABLE"):
                    present, zero, at = read_header(export[3])
                    where = transform(export[3], True)
                    if 4 in present and where and all(where[4]):
                        ref, = struct.unpack_from("<i", export[3], at)
                        models[export[2][:-13]] = (p.ref(ref), p.imported(ref)[1], *where[2:])
            when = "always"
            if cls.startswith("BP_CBO"):
                when = "while the area beyond is closed"
            elif cls.startswith("BP_stop"):
                own = rb.declared(blueprints[cls[:-2].lower()]) + rb.declared(blueprints["bp_stop_parent"])
                values = {"bDispOnlyPlayerWrongWay": 1}              # the value of the parent
                values.update(rb.Reader(files).values(p, next(e for e in p.exports if e[2].startswith("Default__")), own))
                when = "only when driving the wrong way" if values["bDispOnlyPlayerWrongWay"] else "always"
            known[cls] = models, when
        return known[cls]

    for path in sorted(glob.glob(str(content / "ITSB" / WORLD / "_Generated_/*.umap"))):
        level = os.path.basename(path)[:-5]
        p = em.Package(path[:-5])
        for export in p.exports:
            owner = p.exports[export[1] - 1] if export[1] > 0 else None
            cls = class_of(p, owner) if owner else ""
            if class_of(p, export) != "StaticMeshComponent" or not re.match(r"BP_(stop|CBO_|com_orbis)", cls):
                continue
            models, when = look_up(cls)
            piece = models.get(re.sub("_UAID.*", "", export[2]))
            if not piece or "Colli" in piece[0]:                     # invisible walls and pieces with size zero
                continue
            name, package, shift, turn, size = piece
            location, rotation, scale = actors[level, owner[2]]
            base = matrix(*rotation)
            rows.append([cls[:-2], when, name, package, *r3(np.array(location) + base @ (np.array(shift) * scale)),
                         *r3(angles(base @ matrix(*turn))), *r3(np.array(scale) * size),
                         new_materials(p, export[3], package, files)])
    write_csv(out, "object_pieces.csv", ["object", "shown", "model", "package", "x_cm", "y_cm", "z_cm", "pitch", "yaw", "roll",
                                         "scale_x", "scale_y", "scale_z", "materials"], sorted(rows))
    return sorted({row[3] for row in rows})


def instances(p, export):
    """Model and matrices of a group of plants, stored as one object with many copies."""
    b, ref = export[3], None
    for at in range(read_header(b)[2], len(b) - 4):
        i, = struct.unpack_from("<i", b, at)
        if ref is None and -len(p.imports) <= i < 0 and p.imports[-i - 1][0] == "StaticMesh":
            ref = i
        size, count = struct.unpack_from("<2i", b, at) if at < len(b) - 8 else (0, 0)
        if ref and size == 128 and 0 < count < 100000 and at + 8 + 128 * count <= len(b):
            return ref, np.frombuffer(b, "<f8", 16 * count, at + 8).reshape(-1, 4, 4)
    raise ValueError("no copies in " + export[2])


def parking(content, out, files):
    """The six parking areas: separate maps, each with its own origin."""
    blueprints = {k.split("/")[-1]: v for k, v in files.items() if k.split("/")[-1].startswith("bp_")}
    read, known, pieces, rows, skipped, hidden = light_reader(files), {}, [], [], Counter(), Counter()

    def models(cls):
        if cls not in known:
            known[cls] = {}
            if cls[:-2].lower() in blueprints:
                q = em.Package(blueprints[cls[:-2].lower()])
                for export in q.exports:
                    if class_of(q, export) == "StaticMeshComponent" and export[2].endswith("_GEN_VARIABLE"):
                        present, _, at = read_header(export[3])
                        where = transform(export[3], True)
                        if where and 4 in present:
                            ref, = struct.unpack_from("<i", export[3], at)
                            known[cls][export[2][:-13]] = (q.ref(ref), q.imported(ref)[1]), where[2:]
        return known[cls]

    for path in sorted(glob.glob(str(content / PARKING))):
        area = re.search(r"L_PA(\w+)_00", path)[1]
        p, places = em.Package(path[:-5]), {}

        def place(index):
            """Matrix, location and scale of a component in the map, through everything it is attached to."""
            if index not in places:
                export = p.exports[index]
                mesh = class_of(p, export) == "StaticMeshComponent"
                where = transform(export[3], mesh)
                if where is None:
                    raise ValueError("position of " + export[2])
                _, _, location, rotation, scale = where
                owner = p.exports[export[1] - 1] if export[1] > 0 else None
                own = models(class_of(p, owner)).get(export[2]) if owner else None
                if own and not where[1]:
                    location, rotation, scale = own[1]
                turn, location, scale = matrix(*rotation), np.array(location, float), np.array(scale, float)
                parent = attached_to(export[3], mesh)
                if parent > 0:
                    base, origin, size = place(parent - 1)
                    turn, location, scale = base @ turn, origin + base @ (location * size), scale * size
                places[index] = turn, location, scale
            return places[index]

        actors = {}
        for index, export in enumerate(p.exports):
            kind, owner = class_of(p, export), p.exports[export[1] - 1] if export[1] > 0 else None
            cls = class_of(p, owner) if owner else ""
            if kind == "SceneComponent" and owner and cls.startswith("BP_"):
                where = transform(export[3], False)
                if where and where[1]:
                    actors[owner[2]] = where[2:]
            elif kind == "StaticMeshComponent" and "Sky" not in cls:
                present, zero, at = read_header(export[3])
                own = models(cls).get(export[2])
                if 4 in present and 4 not in zero:
                    ref, = struct.unpack_from("<i", export[3], at)
                    model = p.ref(ref), p.imported(ref)[1]
                elif own:
                    model = own[0]
                else:
                    skipped[cls] += 1
                    continue
                if not is_visible(export[3]) or re.search("coli|colli", model[0], re.I):
                    hidden[area] += 1                        # invisible walls, and pieces turned off
                    continue
                turn, location, scale = place(index)
                pieces.append((area, *model, *r3(location), *r3(angles(turn)), *r3(scale),
                               new_materials(p, export[3], model[1], files)))
            elif kind == "FoliageInstancedStaticMeshComponent":
                ref, copies = instances(p, export)
                for m in copies:
                    scale = np.linalg.norm(m[:3, :3], axis=1)
                    turn = (m[:3, :3] / scale[:, None]).T
                    pieces.append((area, p.ref(ref), p.imported(ref)[1], *r3(m[3, :3]), *r3(angles(turn)), *r3(scale), ""))
        nowhere = (0, 0, 0), (0, 0, 0), (1, 1, 1)
        rows += [[area, *row] for row in read(p, lambda name: actors.get(name, nowhere), skipped)]
    if skipped:
        print("  parking areas, left out:", dict(skipped))
    print("  parking areas, invisible pieces left out:", dict(hidden))
    write_csv(out, "parking_pieces.csv", ["area", "model", "package", "x_cm", "y_cm", "z_cm", "pitch", "yaw", "roll",
                                          "scale_x", "scale_y", "scale_z", "materials"], sorted(set(pieces)))
    write_csv(out, "parking_lights.csv", ["area", *LIGHT_COLUMNS], rows)
    return sorted({row[2] for row in pieces})


def angles(m):
    x = m[:, 0]
    pitch, yaw = math.degrees(math.atan2(x[2], math.hypot(x[0], x[1]))), math.degrees(math.atan2(x[1], x[0]))
    level = matrix(pitch, yaw, 0)
    return pitch, yaw, math.degrees(math.atan2(m[:, 2] @ level[:, 1], m[:, 1] @ level[:, 1]))


def light_reader(files):
    """A function that lists the lights of a map file."""
    blueprints = {k.split("/")[-1]: v for k, v in files.items() if k.split("/")[-1].startswith("bp_")}
    templates = {}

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

    def read(p, place, skipped):
        for export in p.exports:
            kind = class_of(p, export)
            if kind not in LIGHTS or export[1] <= 0:
                continue
            owner = p.exports[export[1] - 1]
            cls, own, preset = class_of(p, owner), read_light(kind, export[3]), ""
            light = re.sub("_UAID.*", "", export[2])
            if cls.startswith("BP_"):
                base = template(cls)
                base = base.get(light) or base.get(export[2]) or (next(iter(base.values())) if len(base) == 1 else None)
                if base is None:
                    skipped[cls] += 1
                    continue
                values = {**ENGINE, **base, **own}
                location, rotation, scale = place(owner[2])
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
            yield [re.sub("_C$", "", cls), preset, kind[:-14].lower(), *(round(float(v), 1) for v in location),
                   *(round(float(v), 2) for v in rotation), round(float(values["intensity"]), 3), UNITS.get(values["unit"], ""),
                   *values["color"], "%d" % values["kelvin"] if values["use_kelvin"] else "", round(float(values["radius"]), 3),
                   *(round(float(values[k]), 3) if spot else "" for k in ("inner", "outer")),
                   *(round(float(values[k]), 3) if rect else "" for k in ("width", "height", "door_angle", "door_length")),
                   when_shown(cls, light, values)]
    return read


def lights(content, out, files, actors):
    rows, skipped, by_name, read = [], Counter(), {}, light_reader(files)
    for (level, name), where in actors.items():
        by_name.setdefault(name, where)
    nowhere = (0, 0, 0), (0, 0, 0), (1, 1, 1)
    world = content / "ITSB" / WORLD
    for path in [f"{world}.umap", *sorted(glob.glob(str(world / "_Generated_/*.umap")))]:
        level = os.path.basename(path)[:-5]
        rows += read(em.Package(path[:-5]), lambda name: actors.get((level, name)) or by_name.get(name) or nowhere, skipped)
    if skipped:
        print("  lights left out:", dict(skipped))
    write_csv(out, "lights.csv", LIGHT_COLUMNS, rows)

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


def master_defaults(base):
    """[(kind, parameter, value)] a master material starts from: what an instance does not set."""
    p = em.Package(base)
    b = next((e[3] for e in p.exports if class_of(p, e) == "Material"), None)
    if b is None:
        return []
    integer = lambda at: struct.unpack_from("<i", b, at)[0]

    def name_lists(at):
        """The names of the parameters, one list per kind: numbers, colors, two sorts of vector, textures..."""
        lists = []
        while b[at:at + 2] == b"\0\3" and integer(at + 2) == 0:
            names, at = [], at + 10
            for _ in range(integer(at - 4)):
                head, = struct.unpack_from("<H", b, at)
                if head not in (0x0700, 0x0780) or (head == 0x0780 and b[at + 2]):
                    raise ValueError
                at += 3 if head == 0x0780 else 2
                names.append(p.names[integer(at)])
                at += 13
            lists.append(names)
        return lists, at

    for start in range(min(len(b) - 40, 3000)):
        try:
            lists, at = name_lists(start)
        except (ValueError, struct.error, IndexError):
            continue
        if len(lists) >= 4 and any(lists):
            break
    else:
        return []
    numbers, colors, textures = lists[0], lists[1], lists[3]
    sane = lambda v: all(x == 0 or 1e-6 < abs(x) < 1e7 for x in v)
    # the values come after the names, each list preceded by its length
    for at in range(at, min(at + 6000, len(b) - 8 - 4 * len(numbers))):
        if integer(at) != len(numbers) or (not numbers and not colors):
            continue
        values = struct.unpack_from(f"<{len(numbers)}f", b, at + 4)
        if not sane(values):
            continue
        end = at + 4 + 4 * len(numbers)
        for there in range(end, min(end + 120, len(b) - 4 - 16 * len(colors))) if colors else ():
            if integer(there) == len(colors):
                flat = struct.unpack_from(f"<{4 * len(colors)}f", b, there + 4)
                if sane(flat) and any(flat):
                    end = there + 4 + 16 * len(colors)
                    break
        else:
            if colors:
                continue
            flat = ()
        rows = [("number", k, f"{v:.5g}") for k, v in zip(numbers, values)]
        rows += [("color", k, "(" + ", ".join(f"{x:.5g}" for x in flat[4 * i:4 * i + 4]) + ")") for i, k in enumerate(colors)]
        if textures and (at := next((x for x in range(end, end + 12) if integer(x) == len(textures)), 0)):
            at += 4
            for k in textures:
                rows.append(("texture", k, p.name(*struct.unpack_from("<2i", b, at + 8))))
                at += 20 + integer(at + 16)
        return rows
    return []


def masters(out, files, used):
    """Starting values of the master materials, and the brightness the tunnel materials look up by number."""
    by_name, rows = {}, []
    for key, base in files.items():
        by_name.setdefault(key.split("/")[-1], base)
    for master in sorted(used):
        base = by_name.get(master.lower())
        found = master_defaults(base) if base else []
        rows += [[master, *row] for row in found]
    p = em.Package(by_name["mpc_masr_tnl_emi"])
    b = p.exports[0][3]
    for at in range(len(b) - 14):                            # a number, then its name
        value, name, number = struct.unpack_from("<f2i", b, at + 2)
        if b[at:at + 2] == b"\0\7" and number == 0 and 0 <= name < 11 and p.names[name].startswith("Emi_"):
            rows.append(["MPC_Masr_Tnl_emi", "number", f"{p.names[name]} (Light_Index {name})", f"{value:.5g}"])
    write_csv(out, "masters.csv", ["master", "kind", "parameter", "default"], rows)


def surfaces(content, out, files, models):
    used = defaultdict(set)
    for model in models:
        base = files.get(model.lower())
        if base:
            p = em.Package(base)
            for i, x in enumerate(p.imports):
                if x[0] in ("Material", "MaterialInstanceConstant"):
                    used[p.imported(-i - 1)[1]].add(model)
    for name in ("placements.csv", "object_pieces.csv", "parking_pieces.csv"):       # materials changed on single pieces
        with open(out / name, encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                for change in filter(None, row["materials"].split("; ")):
                    used[change.split("=")[1]].add(row["package"])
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
    masters(out, files, {row[1] for row in rows if row[1]})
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

def lines_of(values):
    """(setting, value) as text. Of the post-processing, only what is turned on."""
    for name, value in values:
        if name == "Post Process Components" and value:
            for stage in value:
                look = stage.get("PostProcessSettings") or {}
                for k, v in look.items():
                    if look.get("bOverride_" + k):
                        yield "Post process: " + k, text(v)
                for item in (look.get("WeightedBlendables") or {}).get("Array", []):
                    yield "Post process: material, weight", f"{item['Object']} {item['Weight']:g}"
        elif not re.match("Cached|Unmodified|Current|Last |Old |Editor|UberGraph|Cache |Previous|.*MID", name):
            yield name, text(value)


def text(value):
    if isinstance(value, float):
        return f"{value:.7g}"
    if isinstance(value, (tuple, list)):
        return " ".join(map(text, value))
    if isinstance(value, dict):
        return "; ".join(f"{k}={text(v)}" for k, v in value.items())
    return str(value)


def exposure(files):
    """The exposure curve, the darkening of the top of the screen and the table of sky quality levels."""
    b, rows = em.Package(files[(SKY_FOLDER + "Curve_ExposureCompensation").lower()]).exports[0][3], []
    for i in range(struct.unpack_from("<i", b, 4)[0]):       # each key: 3 bytes for the modes and 6 floats
        mode, _, _, x, y, arrive, _, leave, _ = struct.unpack_from("<3B6f", b, 8 + 27 * i)
        rows.append(["Curve_ExposureCompensation", f"key {i + 1}: brightness (EV), correction (EV), slope", f"{x:g} {round(y, 5) + 0:g} {leave:.5g}"])
    look = material_values(files[(SKY_FOLDER[:-4] + "Mat/PPMI_NDGrad").lower()])["s"]
    rows += [["PPMI_NDGrad", k, f"{look[k][0]:g}"] for k in ("EV", "GradientEnd", "GradientCurve")]
    for name in ("DT_SkyWeatherScalability", "DT_SkyWeatherScalability_Garage", "DT_SkyWeatherScalability_Dealer"):
        p = em.Package(files[(SKY_FOLDER + name).lower()])
        b, at = p.exports[0][3], 14
        for _ in range(struct.unpack_from("<i", b, 10)[0]):
            level = p.name(*struct.unpack_from("<2i", b, at))
            present, zero, at = read_header(b, at + 8)
            used = []
            for slot in present:
                if slot not in zero:
                    used.append(p.name(*struct.unpack_from("<2i", b, at + 8))[:-2])
                    at += 20
            rows.append([name, "quality level " + level, " ".join(used)])
    return rows


def race_night(files):
    """Hour and dates the race gives to the sky as it starts, in place of the ones saved in the map."""
    base = files.get("itsb/core/bp_racegamemode")
    if not base:
        return []
    b = next(e[3] for e in em.Package(base).exports if e[2].startswith("Default__"))
    for at in range(4, len(b) - 8):                          # hour, list of days, list of (month, day)
        n, = struct.unpack_from("<i", b, at)
        if not 2 <= n <= 366 or at + 8 + 12 * n > len(b):
            continue
        days = struct.unpack_from(f"<{n}i", b, at + 4)
        again, *pairs = struct.unpack_from(f"<{1 + 2 * n}i", b, at + 4 + 4 * n)
        if again == n and tuple(pairs[1::2]) == days and all(1 <= m <= 12 for m in pairs[::2]):
            dates = " ".join("2025-%02d-%02d" % pair for pair in zip(pairs[::2], pairs[1::2]))
            return [["BP_RaceGameMode", "hour", struct.unpack_from("<i", b, at - 4)[0]], ["BP_RaceGameMode", "dates", dates]]
    return []


def presets(files, reader):
    """The three kinds of weather the race can pick."""
    folder = "ultradynamicsky/blueprints/weather_effects/"
    fields = rb.declared(files[folder + "system/uds_weather_settings"])
    fields = fields[:next((i for i, f in enumerate(fields) if f.kind == "Text"), None)]
    p = em.Package(files[folder + "system/uds_weather_settings"])
    base = dict(reader.values(p, next(e for e in p.exports if e[2].startswith("Default__")), fields))
    rows = []
    for name in ("Clear_Skies", "Partly_Cloudy", "Cloudy"):
        p = em.Package(files[folder + "weather_presets/" + name.lower()])
        found = {**base, **dict(reader.values(p, p.exports[0], fields))}
        rows += [[name, k, text(found.get(k, 0))] for k in ("Cloud Coverage", "Fog", "Wind Intensity", "Rain", "Snow")]
    return rows


def sky(content, out, files):
    find = lambda name: next((v for k, v in files.items() if k.endswith("/" + name)), None)
    if not find("ultra_dynamic_sky") or not find("ultra_dynamic_weather"):
        print("  sky.csv skipped: the sky plugin was not extracted")
        return
    reader, rows, fields = rb.Reader(files), [], {}
    for names, plugin in ((("BP_Sky", "BP_CourseSky"), "ultra_dynamic_sky"), (("BP_Weather", "BP_CourseWeather"), "ultra_dynamic_weather")):
        below = rb.declared(find(plugin))
        for name in names:                                   # its own variables come first, then the inherited ones
            base = files[(SKY_FOLDER + name).lower()]
            below = fields[name] = rb.declared(base) + below
            p = em.Package(base)
            export = next(e for e in p.exports if e[2].startswith("Default__"))
            rows += [[name, *v] for v in lines_of(reader.values(p, export, below))]
    p = em.Package(content / "ITSB" / WORLD)
    look = [rb.Field("Struct", "Settings", "PostProcessSettings"), rb.Field("Float", "Priority"),
            rb.Field("Float", "BlendRadius"), rb.Field("Float", "BlendWeight"), rb.Field("Bool", "bEnabled"), rb.Field("Bool", "bUnbound")]
    zones = Counter()
    for export in p.exports:
        kind = class_of(p, export)
        if kind == "BP_CourseSky_C":                         # the rest of what it stores are results, not settings
            keep = {"Cloud Coverage", "Fog", "Moon Phase"}
            rows += [["map", k, text(v)] for k, v in reader.values(p, export, fields["BP_CourseSky"]) if k in keep]
        elif kind == "PostProcessVolume":
            found = dict(reader.values(p, export, look))
            settings = found.pop("Settings", {}) or {}
            kept = {k: v for k, v in settings.items() if settings.get("bOverride_" + k)}
            zones[text(kept), text(found)] += 1
    rows += [[f"map, {n} zones (PostProcessVolume)", *what] for what, n in zones.items()]
    rows += exposure(files) + race_night(files) + presets(files, reader)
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
    actors = scenery(content, data, files)
    lights(content, data, files, actors)
    with open(data / "models.csv", encoding="utf-8", newline="") as f:
        models = [row["package"] for row in csv.DictReader(f)]
    more = object_pieces(content, data, files, actors) + parking(content, data, files)
    surfaces(content, data, files, sorted({*models, *more}))
    sky(content, data, files)
    print("Done:", data)


if __name__ == "__main__":
    main()
