"""Extracts the map's models and textures from YOUR copy of Tokyo Xtreme Racer (2025).

Usage:
  python extract_models.py --paks "<game folder>/TokyoXtremeRacer/Content/Paks" --out C:/shutoko-export

Needs, in the same folder as this file:
  retoc.exe   https://github.com/trumank/retoc/releases (tested with 0.1.5)
  aes.txt     the game's AES key, 0x followed by 64 hexadecimal digits (not included)
and:  pip install numpy pillow

What it does:
  1. retoc copies the map files out of the game archives into <out>/game-files
  2. the models become <out>/models/.../*.glb  (metres, ready for rebuild_in_blender.py)
  3. the textures those models use become <out>/textures/.../*.png

Options:
  --only REGEX      convert only the models whose name matches, e.g. --only "^SMsr_c1_00"
  --skip-extract    skip step 1 and use the files already in <out>/game-files
  --workers N       how many processes to use (default: half of the processor's threads)

The game files are only read, never changed.
"""
import argparse
import csv
import hashlib
import io
import json
import os
import re
import struct
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
CONTENT = Path("game-files/TokyoXtremeRacer/Content")
FOLDERS = ["/Models/Course/", "/Models/PA/", "/Models/Pa/", "/Foliage_Sets/", "/Megascans/",
           "/Parallax_Night_Building_Material/", "/MS_AsphaltPatchV1/", "/AdvancedGlassPack/",
           "/Course/Prototype/BP_stop/", "/PN_GrassLibrary/",
           # the cars parked in the Daikoku parking area
           "/Car/Body/Daihatsu/L152S/", "/Car/Body/Mazda/BPFJ3R/", "/Car/Body/Mazda/GG3S/", "/Car/Body/Subaru/VMG/",
           "/Car/Body/Subaru/ZD8/", "/Car/Body/Suzuki/HA36S/", "/Car/Body/Toyota/GRS184/", "/Car/Wheel/YOKOHAMA/GTBE/"]
# master materials that keep their color texture inside, where the parameters do not show it
BUILT_IN = {"masr_msroad": "T_Rough_Asphalt_vewncdffw_2K_D", "masr_msroad_wet": "T_Rough_Asphalt_vewncdffw_2K_D",
            "mapa_car_col": "Tsr_COM_car"}
# masters that read the wall picture and its normal map from the second UV channel (the windows use the first)
SECOND_UV = {"Masb_ImpWin", "Masb_zzImpWin"}
# Unreal pixel format -> (DXGI format, bytes per pixel)
FORMATS = {b"PF_DXT1": (71, .5), b"PF_DXT3": (74, 1), b"PF_DXT5": (77, 1), b"PF_BC4": (80, .5),
           b"PF_BC5": (83, 1), b"PF_BC7": (98, 1), b"PF_B8G8R8A8": (87, 4), b"PF_G8": (61, 1)}


# ---------------------------------------------------------------- step 1: game archives

def extract(paks, out, folders=FOLDERS):
    retoc, key_file = HERE / "retoc.exe", HERE / "aes.txt"
    if not retoc.exists():
        sys.exit(f"retoc.exe not found. Put it in {HERE}")
    if not key_file.exists():
        sys.exit(f"aes.txt not found. Put the game's AES key in {key_file}")
    key = key_file.read_text(encoding="utf-8-sig").strip()
    if not re.fullmatch(r"0x[0-9a-fA-F]{64}", key):
        sys.exit("aes.txt must have only the key: 0x followed by 64 hexadecimal digits")
    if not paks or not list(Path(paks).glob("*.utoc")):
        sys.exit("--paks must point to the game's Content/Paks folder")
    command = [str(retoc), "-a", key, "to-legacy", "--version", "UE5_6", "--no-shaders", "--no-script-objects"]
    for folder in folders:
        command += ["-f", folder]
    command += [str(paks), str(out / "game-files")]
    print("Step 1: extracting the game files. It can take a few minutes...", flush=True)
    done = subprocess.run(command, capture_output=True, text=True, errors="replace")
    text = (done.stdout + done.stderr).replace(key, "<key>").strip()
    print("\n".join(text.splitlines()[-3:]))
    if done.returncode:
        sys.exit("retoc failed. Check the AES key and the Paks folder.")


# ---------------------------------------------------------------- Unreal packages

class Package:
    """Names, imports and exports of a .uasset or .umap written by "retoc to-legacy"."""

    def __init__(self, base):
        self.uexp = open(str(base) + ".uexp", "rb").read()
        asset = next(str(base) + e for e in (".uasset", ".umap") if os.path.exists(str(base) + e))
        a = open(asset, "rb").read()
        start = 56 + struct.unpack_from("<i", a, 52)[0]
        head = struct.unpack_from("<14I", a, start)
        self.names, at = [], head[2]
        for _ in range(head[1]):
            n = struct.unpack_from("<i", a, at)[0]
            at += 4
            if n >= 0:
                self.names.append(a[at:at + n - 1].decode("latin1"))
                at += n
            else:
                self.names.append(a[at:at - 2 * n - 2].decode("utf-16-le"))
                at -= 2 * n
            at += 4
        count, first, exports = head[9], head[10], head[8]
        step = (exports - first) // count if count and exports > first else 32
        if step not in (28, 32, 36, 40):
            step = 32
        self.imports = []                             # (class, outer, name)
        for i in range(count):
            _, _, cls, _, outer, name, number = struct.unpack_from("<7i", a, first + i * step)
            self.imports.append((self.name(cls), outer, self.name(name, number)))
        self.exports = []                             # (class, outer, name, data)
        for i in range(head[7]):
            cls, _, _, outer, name, number, _, size, offset = struct.unpack_from("<7i2q", a, exports + i * 96)
            offset -= len(a) if offset >= len(a) else 0
            self.exports.append((cls, outer, self.name(name, number), self.uexp[offset:offset + size]))

    def name(self, i, number=0):
        text = self.names[i] if 0 <= i < len(self.names) else "?"
        return text + (f"_{number - 1}" if number else "")

    def ref(self, index):
        """Name of the object a reference points to: negative = import, positive = export."""
        if index < 0:
            return self.imports[-index - 1][2] if -index <= len(self.imports) else "?"
        return self.exports[index - 1][2] if 0 < index <= len(self.exports) else ""

    def imported(self, index):
        """(class, package path without /Game/) of an import reference (negative number)."""
        cls, outer, _ = self.imports[-index - 1]
        while outer < 0:
            _, outer, path = self.imports[-outer - 1]
        return cls, path[6:] if path.startswith("/Game/") else path


def index_files(root):
    """Lower-case package path -> path on disk without extension (the game mixes upper and lower case)."""
    found = {}
    for folder, _, files in os.walk(root):
        for f in files:
            if f.endswith(".uasset"):
                base = os.path.join(folder, f[:-7])
                found[os.path.relpath(base, root).replace(os.sep, "/").lower()] = base
    return found


# ---------------------------------------------------------------- models

def read_mesh(base):
    """First level of detail of a static mesh."""
    p = Package(base)
    b = p.uexp
    for m in re.finditer(rb"\x0c\0\0\0(....)\x0c\0\0\0\1", b, re.S):
        n = struct.unpack("<i", m.group(1))[0]
        if 2 < n < 5000000 and b[m.end() + 12 * n:m.end() + 12 * n + 2] == b"\x05\0":
            break
    else:
        raise ValueError("no vertices found")
    position = np.frombuffer(b, "<f4", n * 3, m.end()).reshape(n, 3)
    at = m.end() + 12 * n + 2
    channels = struct.unpack_from("<i", b, at)[0]
    at += 16
    size, count = struct.unpack_from("<2i", b, at)
    if count != n or size not in (8, 16):
        raise ValueError("unexpected normals")
    kind, scale = ("i1", 127) if size == 8 else ("<i2", 32767)
    normal = np.frombuffer(b, kind, n * 8, at + 8).reshape(n, 8)[:, 4:7].astype("f4") / scale
    at += 8 + n * size
    size, count = struct.unpack_from("<2i", b, at)
    each = size * count // (n * channels)             # 4 = half floats, 8 = floats
    uv = np.frombuffer(b, "<f4" if each == 8 else "<f2", n * channels * 2, at + 8).reshape(n, channels, 2).astype("f4")
    at += 8 + size * count + 2
    _, colours = struct.unpack_from("<2i", b, at)
    at += 8
    if colours:
        at += 8 + 4 * colours
    wide, _, length = struct.unpack_from("<3i", b, at)
    index = np.frombuffer(b, "<u4" if wide else "<u2", length // (4 if wide else 2), at + 12).astype("<u4")

    # sections (material, first index, triangles, ...) come just before the vertices
    sections = None
    for total in range(1, 100):
        for back in range(20, 120):
            s = m.start() - back - 40 * total
            if s < 4 or struct.unpack_from("<i", b, s - 4)[0] != total:
                continue
            rows = [struct.unpack_from("<3i", b, s + 40 * i) for i in range(total)]
            ends = [r[1] + 3 * r[2] for r in rows]
            if [r[1] for r in rows] == [0] + ends[:-1] and ends[-1] == len(index):
                sections = rows
                break
        if sections:
            break
    if not sections:
        raise ValueError("no sections found")
    materials = []
    for x in re.finditer(rb"\x80\x0b\x10(............)", b[:m.start()], re.S):
        ref, slot, number = struct.unpack("<3i", x.group(1))
        if 0 <= slot < len(p.names) and -len(p.imports) <= ref <= 0 <= number < 50:
            materials.append(p.imported(ref)[1] if ref else "")
    return position, normal, uv, index, sections, materials


def read_material(package, files, depth=0):
    """Textures of a material: {parameter: texture package} and the name of the master material."""
    base = files.get(package.lower())
    if not base or depth > 5:
        return {}, package.split("/")[-1]
    p = Package(base)
    end = p.uexp.find(b"FMaterialShaderMapContent")
    data = p.uexp[:end] if end > 0 else p.uexp
    textures = {}
    for m in re.finditer(rb"\x02\xff\xff\xff\xff", data):
        at = m.start()
        if at < 8 or at + 9 > len(data):
            continue
        name, number = struct.unpack_from("<2i", data, at - 8)
        ref = struct.unpack_from("<i", data, at + 5)[0]
        if 0 <= name < len(p.names) and number == 0 and -len(p.imports) <= ref < 0:
            cls, path = p.imported(ref)
            if cls == "Texture2D":
                textures[p.names[name].strip().lower()] = path
    parents = [p.imported(-i - 1) for i, x in enumerate(p.imports)
               if x[0] in ("Material", "MaterialInstanceConstant") and not x[2].startswith("Default__")]
    if not parents:
        master = package.split("/")[-1]
        for i, x in enumerate(p.imports):
            if x[0] == "Texture2D" and x[2] == BUILT_IN.get(master.lower()):
                textures.setdefault("albedo", p.imported(-i - 1)[1])
        return textures, master
    inherited, master = read_material(parents[0][1], files, depth + 1)
    return {**inherited, **textures}, master


def pick(textures, *names):
    return next((textures[n] for n in names if n in textures), None)


def read_numbers(package, files, *names):
    """Numbers (4 at a time: a plain number is the first one) that a material stores under these names."""
    p, found = Package(files[package.lower()]), {}
    for m in re.finditer(rb"\x02\xff\xff\xff\xff", p.uexp[:20000]):
        at = m.start()
        name = struct.unpack_from("<i", p.uexp, at - 8)[0] if at >= 8 else -1
        if 0 <= name < len(p.names) and p.names[name] in names and at + 21 <= len(p.uexp):
            found[p.names[name]] = struct.unpack_from("<4f", p.uexp, at + 5)
    return found


def paint_car(image, mask, numbers):
    """Color of the simple parked cars, as their shader does it: grey picture where the mask is red, paint elsewhere."""
    grey = np.asarray(image.convert("RGB"), "f4") / 255
    grey = np.where(grey <= .04045, grey / 12.92, ((grey + .055) / 1.055) ** 2.4)
    keep, light, shade = np.moveaxis(np.asarray(mask.convert("RGB").resize(image.size), "f4") / 255, -1, 0)[..., None]
    body = np.array(numbers.get("body_color", (0, 0, 1))[:3])
    paint = (shade + numbers.get("Param_shadow", (0,))[0]) * body * (light * numbers.get("Param_light", (1,))[0] + body)
    color = np.clip(paint + keep * (grey - paint), 0, 1)
    color = np.where(color <= .0031308, color * 12.92, 1.055 * color ** (1 / 2.4) - .055)
    return Image.fromarray(np.rint(color * 255).astype("u1"))


def describe_material(package, files):
    textures, master = read_material(package, files) if package else ({}, "")
    low, paint = master.lower(), None
    if low == "m_car_bodypaint":
        paint = read_numbers(package, files, "BaseColor").get("BaseColor")
    return {"name": package.split("/")[-1] or "None", "master": master, "textures": textures,
            "paint": paint, "color": pick(textures, "tex_color", "albedo", "tex", "building tex", "building_tex", "basetexture"),
            "normal": pick(textures, "tex_normal", "nml", "normal", "wall_nml"),
            "emissive": pick(textures, "tex_emi", "tex_towerlight"),
            "alpha": "BLEND" if "sprite" in low or "_add" in low or "glass" in low else
                     "MASK" if any(w in low for w in ("mask", "tree", "foliage", "line", "mapa_mj")) else "OPAQUE"}


def write_glb(target, name, mesh, materials, textures_dir, available):
    """Writes a .glb in metres, Y up. The pictures stay outside, so models can share them."""
    position, normal, uv, index, sections, slots = mesh
    # Unreal (x, y, z) in cm -> glTF (x, z, y) in m. Swapping two axes mirrors the space,
    # which is exactly the change from Unreal's left-handed axes to glTF's right-handed ones.
    position = (position[:, [0, 2, 1]].astype("f8") / 100).astype("<f4")
    normal = normal[:, [0, 2, 1]]
    normal = (normal / np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-6)).astype("<f4")
    blob, views, accessors = bytearray(), [], []

    def add(array, kind, component, target_type, limits=False):
        raw = array.tobytes()
        views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(raw), "target": target_type})
        blob.extend(raw)
        entry = {"bufferView": len(views) - 1, "componentType": component, "type": kind,
                 "count": len(array) if array.ndim > 1 else array.size}
        if limits:
            entry.update(min=array.min(0).tolist(), max=array.max(0).tolist())
        accessors.append(entry)
        return len(accessors) - 1

    attributes = {"POSITION": add(position, "VEC3", 5126, 34962, True), "NORMAL": add(normal, "VEC3", 5126, 34962)}
    for i in range(min(uv.shape[1], 2)):
        attributes[f"TEXCOORD_{i}"] = add(uv[:, i].astype("<f4"), "VEC2", 5126, 34962)
    images, out_materials, seen, primitives = [], [], {}, []

    def texture(package, channel=0):
        if not package or package.lower() not in available:
            return None
        uri = os.path.relpath(textures_dir / (package + ".png"), target.parent).replace(os.sep, "/")
        if uri not in images:
            images.append(uri)
        return {"index": images.index(uri), **({"texCoord": 1} if channel else {})}

    for slot, first, triangles in sections:
        if not triangles:
            continue
        package = slots[slot] if 0 <= slot < len(slots) else ""
        if package not in seen:
            info = materials[package]
            look = {"metallicFactor": 0.0, "roughnessFactor": 0.8}
            wall = int(info["master"] in SECOND_UV and uv.shape[1] > 1)
            color = texture(info["color"], wall)
            if color:
                look["baseColorTexture"] = color
            else:
                look["baseColorFactor"] = [*(info["paint"] or (.5, .5, .5))[:3], 1.0]
            if info["alpha"] == "BLEND" and "glass" in info["master"].lower():
                look["baseColorFactor"] = [0.6, 0.7, 0.75, 0.35]
            entry = {"name": info["name"], "pbrMetallicRoughness": look, "alphaMode": info["alpha"],
                     "extras": {"master": info["master"], "textures": info["textures"]}}
            if texture(info["normal"]):
                entry["normalTexture"] = texture(info["normal"], wall)
            if texture(info["emissive"]):
                entry["emissiveTexture"] = texture(info["emissive"])
                entry["emissiveFactor"] = [1.0, 1.0, 1.0]
            seen[package] = len(out_materials)
            out_materials.append(entry)
        part = index[first:first + 3 * triangles]
        primitives.append({"attributes": attributes, "material": seen[package],
                           "indices": add(part, "SCALAR", 5125, 34963)})
    doc = {"asset": {"version": "2.0", "generator": "extract_models.py"}, "scene": 0,
           "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0, "name": name}],
           "meshes": [{"name": name, "primitives": primitives}], "materials": out_materials,
           "accessors": accessors, "bufferViews": views, "buffers": [{"byteLength": len(blob)}]}
    if images:
        doc["samplers"] = [{"wrapS": 10497, "wrapT": 10497}]
        doc["images"] = [{"uri": uri} for uri in images]
        doc["textures"] = [{"source": i, "sampler": 0} for i in range(len(images))]
    text = json.dumps(doc, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    blob.extend(b"\0" * (-len(blob) % 4))
    target.parent.mkdir(parents=True, exist_ok=True)
    with open(target, "wb") as f:
        f.write(struct.pack("<4s2I", b"glTF", 2, 28 + len(text) + len(blob)))
        f.write(struct.pack("<I4s", len(text), b"JSON") + text)
        f.write(struct.pack("<I4s", len(blob), b"BIN\0") + blob)


# ---------------------------------------------------------------- textures

def read_texture(base):
    data = open(base + ".uexp", "rb").read()
    found = re.search(rb"PF_\w+", data)
    if not found:
        raise ValueError("not a texture")
    name = found.group()
    width, height = struct.unpack_from("<ii", data, found.start() - 16)
    if name not in FORMATS:
        raise ValueError("pixel format " + name.decode())
    dxgi, size = FORMATS[name]
    if name in (b"PF_B8G8R8A8", b"PF_G8"):
        need = width * height * size
    else:
        need = int(((width + 3) // 4 * 4) * ((height + 3) // 4 * 4) * size)
    # the largest size comes first; on the biggest textures it is in a file of its own (.uptnl)
    big = next((base + e for e in (".uptnl", ".ubulk") if os.path.exists(base + e)), None)
    if big:
        with open(big, "rb") as f:
            pixels = f.read(need)
    else:                                             # small textures live inside the .uexp
        pixels = data[found.end() + 13:found.end() + 13 + need]
    if len(pixels) < need:
        raise ValueError(f"only {len(pixels)} of {need} bytes")
    if name == b"PF_B8G8R8A8":
        return Image.frombytes("RGBA", (width, height), pixels, "raw", "BGRA")
    if name == b"PF_G8":
        return Image.frombytes("L", (width, height), pixels)
    dds = (b"DDS " + struct.pack("<7I", 124, 0x81007, height, width, need, 0, 0) + b"\0" * 44
           + struct.pack("<2I4s5I", 32, 4, b"DX10", 0, 0, 0, 0, 0) + struct.pack("<5I", 0x1000, 0, 0, 0, 0)
           + struct.pack("<5I", dxgi, 3, 0, 1, 0))
    image = Image.open(io.BytesIO(dds + pixels))
    image.load()
    return image


def convert_normal(image):
    """Unreal normal map -> glTF: green points the other way and blue is calculated."""
    a = np.asarray(image.convert("RGB"), "f4") / 127.5 - 1
    x, y = a[..., 0], -a[..., 1]
    z = np.sqrt(np.clip(1 - x * x - y * y, 0, 1))
    return Image.fromarray(np.rint((np.dstack([x, y, z]) + 1) * 127.5).astype("u1"))


# ---------------------------------------------------------------- work in parallel

def do_model(job):
    package, base, materials, out, available, changes = job
    package = variant(package, changes)
    try:
        mesh = read_mesh(base)
        for change in filter(None, changes.split("; ")):
            slot, material = change.split("=")
            mesh[5][int(slot)] = material
        write_glb(out / "models" / (package + ".glb"), package.split("/")[-1], mesh, materials,
                  out / "textures", available)
        return package, None
    except Exception as error:
        return package, f"{type(error).__name__}: {error}"


def do_texture(job):
    package, base, is_normal, out, numbers = job
    try:
        image = read_texture(base)
        if numbers is not None:
            image = paint_car(image, read_texture(base + "_c"), numbers)
        target = out / "textures" / (package + ".png")
        target.parent.mkdir(parents=True, exist_ok=True)
        (convert_normal(image) if is_normal else image).save(target, compress_level=4)
        return package, None
    except Exception as error:
        return package, f"{type(error).__name__}: {error}"


def run(title, function, jobs, pool):
    failed = []
    for i, (package, error) in enumerate(pool.map(function, jobs, chunksize=8), 1):
        if error:
            failed.append((package, error))
        if i % 500 == 0 or i == len(jobs):
            print(f"  {title}: {i} of {len(jobs)}", flush=True)
    for package, error in failed:
        print("  FAILED", package, "-", error)
    return failed


def variant(package, changes):
    """File name of a model whose materials were changed on some pieces (the "materials" column of the tables)."""
    return package + ("@" + hashlib.md5(changes.encode()).hexdigest()[:8] if changes else "")


def changed_list():
    """(model, changes) of the pieces that do not use the materials of their model."""
    found = set()
    for table in ("data/placements.csv", "data/object_pieces.csv", "data/parking_pieces.csv"):
        if (HERE.parent / table).exists():
            with open(HERE.parent / table, encoding="utf-8", newline="") as f:
                found |= {(row["package"], row["materials"]) for row in csv.DictReader(f) if row.get("materials")}
    return sorted(found)


def model_list():
    for path in ("data/models.csv", "dados/modelos.csv"):
        if (HERE.parent / path).exists():
            with open(HERE.parent / path, encoding="utf-8", newline="") as f:
                models = [row[1] for row in list(csv.reader(f))[1:]]
            # barriers and cameras, set inside blueprints, and the parking areas
            for table in ("data/object_pieces.csv", "data/parking_pieces.csv"):
                if (HERE.parent / table).exists():
                    with open(HERE.parent / table, encoding="utf-8", newline="") as f:
                        models += sorted({row["package"] for row in csv.DictReader(f)} - set(models))
            return models
    sys.exit("data/models.csv not found. Keep the scripts folder next to the data folder.")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--paks")
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--only", default="")
    parser.add_argument("--skip-extract", action="store_true")
    parser.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) // 2))
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    if not args.skip_extract:
        extract(args.paks, out)
    files = index_files(out / CONTENT)
    if not files:
        sys.exit(f"no game files in {out / CONTENT}")

    wanted = [m for m in model_list() if re.search(args.only, m.split("/")[-1])]
    present = [m for m in wanted if m.lower() in files]
    print(f"Step 2: {len(present)} models to convert", flush=True)
    for m in wanted:
        if m.lower() not in files:
            print("  not in the game files:", m)
    # materials are read once, because many models share them
    materials, per_model = {}, {}
    for m in present:
        p = Package(files[m.lower()])
        per_model[m] = [""] + [p.imported(-i - 1)[1] for i, x in enumerate(p.imports)
                               if x[0] in ("Material", "MaterialInstanceConstant")]
    changed = [(m, c) for m, c in changed_list() if m in per_model]
    for m, changes in changed:
        per_model[m] += [c.split("=")[1] for c in changes.split("; ")]
    for package in sorted({package for some in per_model.values() for package in some}):
        materials[package] = describe_material(package, files)
    normal, used, painted = set(), {}, {}
    for package, info in materials.items():
        if info["master"] == "MaPA_car_col" and info["color"]:     # one picture for each color of paint
            source, info["color"] = info["color"], info["color"] + "@" + info["name"]
            painted[info["color"].lower()] = (files[source.lower()],
                                              read_numbers(package, files, "body_color", "Param_light", "Param_shadow"))
    for info in materials.values():
        for key in ("color", "normal", "emissive"):
            if info[key] and (info[key].lower() in files or info[key].lower() in painted):
                used.setdefault(info[key].lower(), info[key])
        if info["normal"]:
            normal.add(info["normal"].lower())
    # the same texture can be spelled in two ways: use a single one
    for info in materials.values():
        for key in ("color", "normal", "emissive"):
            if info[key]:
                info[key] = used.get(info[key].lower(), info[key])

    with ProcessPoolExecutor(args.workers) as pool:
        failed = run("textures", do_texture,
                     [(p, painted[low][0] if low in painted else files[low], low in normal, out, painted.get(low, (0, None))[1])
                      for low, p in used.items()], pool)
        available = set(used) - {p.lower() for p, _ in failed}
        jobs = []
        for m, changes in [(m, "") for m in present] + changed:
            mine = {k: materials[k] for k in per_model[m]}
            needed = {i[k].lower() for i in mine.values() for k in ("color", "normal", "emissive") if i[k]}
            jobs.append((m, files[m.lower()], mine, out, needed & available, changes))
        failed += run("models", do_model, jobs, pool)
    print(f"Done: {len(present)} models, {len(changed)} versions with other materials and {len(used)} textures, {len(failed)} failed. Result in {out}")


if __name__ == "__main__":
    main()
