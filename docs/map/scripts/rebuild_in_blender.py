"""Rebuilds the map in Blender with the models exported from YOUR copy of the game.

1. Run extract_models.py. It creates the models and textures from your copy of the game.
2. Set MODELS_DIR, DATA_DIR and, for a first test, FILTER.
3. In Blender: Scripting tab > open this file > Run.

Expects models with Z up and 1 unit = 1 metre once imported.
"""
import csv
import hashlib
import math
import re
from pathlib import Path

MODELS_DIR = Path(r"C:\shutoko-export\models")   # made by extract_models.py
DATA_DIR = Path(r"C:\shutoko-map\data")          # the data folder that comes with these scripts
FILTER = r"^SMsr_c1_00"                          # start small; "" = everything
AREA = ""                                        # a parking area instead of the expressway: "daikoku", "hakozaki", "heiwa",
                                                 # "heiwaUP", "shibaura" or "tatsumi" (set FILTER to "" too)
SHOWN = {"always"}                               # roadwork barriers: see the "shown" column of object_pieces.csv
SKIP = "Models/Course/Colli/"                    # invisible collision walls; "" = keep them


def variant(package, changes):
    """File name of a model whose materials were changed on some pieces (the "materials" column of the tables)."""
    return package + ("@" + hashlib.md5(changes.encode()).hexdigest()[:8] if changes else "")


def blender_matrix(x, y, z, pitch, yaw, roll, sx, sy, sz):
    """Unreal location in cm, rotation in degrees and scale -> Blender 4x4 matrix, in metres."""
    sp, cp = math.sin(math.radians(pitch)), math.cos(math.radians(pitch))
    sw, cw = math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
    sr, cr = math.sin(math.radians(roll)), math.cos(math.radians(roll))
    # columns = where the model's X, Y and Z axes end up, in Unreal's system
    ax = (cp * cw, cp * sw, sp)
    ay = (sr * sp * cw - cr * sw, sr * sp * sw + cr * cw, -sr * cp)
    az = (-(cr * sp * cw + sr * sw), cw * sr - cr * sp * sw, cr * cp)
    m = [[ax[i] * sx, ay[i] * sy, az[i] * sz, t] for i, t in enumerate((x / 100, y / 100, z / 100))]
    # flip Y on both sides: Unreal is left-handed, Blender is right-handed
    for j in range(4):
        m[1][j] = -m[1][j]
    for i in range(3):
        m[i][1] = -m[i][1]
    return m + [[0.0, 0.0, 0.0, 1.0]]


def main():
    import bpy
    from mathutils import Matrix

    loaded, missing, total = {}, set(), 0
    target = bpy.data.collections.new("Shutoko")
    bpy.context.scene.collection.children.link(target)

    def load(name, package):
        """Imports each model only once, into a collection that is then instanced."""
        if package not in loaded:
            path = MODELS_DIR / (package + ".glb")
            if not path.exists():
                missing.add(package)
                loaded[package] = None
            else:
                before = set(bpy.data.objects)
                bpy.ops.import_scene.gltf(filepath=str(path))
                col = bpy.data.collections.new(name)
                for ob in set(bpy.data.objects) - before:
                    for c in list(ob.users_collection):
                        c.objects.unlink(ob)
                    col.objects.link(ob)
                    share_materials(ob)
                loaded[package] = col
        return loaded[package]

    def share_materials(ob):
        """Each file brings its own copy of a material (name.001): use the first one instead."""
        for slot in getattr(ob, "material_slots", ()):
            copy = slot.material
            first = copy and bpy.data.materials.get(re.sub(r"\.\d{3,}$", "", copy.name))
            if first and first != copy:
                slot.material = first
                if not copy.users:
                    bpy.data.materials.remove(copy)

    for table in ("parking_pieces.csv",) if AREA else ("placements.csv", "object_pieces.csv"):
        with open(DATA_DIR / table, encoding="utf-8", newline="") as f:
            rows = [r for r in csv.DictReader(f) if r.get("shown", "always") in SHOWN | {"always"}
                    and r.get("area", "") == AREA]
        for r in rows:
            if FILTER and not re.search(FILTER, r["model"]):
                continue
            if SKIP and SKIP in r["package"]:
                continue
            col = load(r["model"], variant(r["package"], r.get("materials", "")))
            if col is None:
                continue
            ob = bpy.data.objects.new(r["model"], None)
            ob.instance_type = "COLLECTION"
            ob.instance_collection = col
            ob.matrix_world = Matrix(blender_matrix(*(float(r[k]) for k in (
                "x_cm", "y_cm", "z_cm", "pitch", "yaw", "roll", "scale_x", "scale_y", "scale_z"))))
            target.objects.link(ob)
            total += 1
    print(total, "pieces placed;", len(missing), "models not found")
    for n in sorted(missing)[:50]:
        print("  missing:", n)


if __name__ == "__main__":
    main()
