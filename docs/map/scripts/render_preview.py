"""Draws pictures of the rebuilt map, without a 3D program: models, textures, positions and lights from the game.

Usage, after extract_models.py:
  python render_preview.py --export C:/shutoko-export --route "C1 inner" --point 200 out.png
  python render_preview.py --export C:/shutoko-export --route "C1 outer" --point 1500 --day out.png
  python render_preview.py --export C:/shutoko-export --camera 1350 3330 22 --target 1610 3860 35 out.png
  python render_preview.py --export C:/shutoko-export --area daikoku --camera 0 -60 12 --target 0 0 2 out.png
  python render_preview.py --list                    names and lengths of the routes

Needs: pip install numpy pillow numba   (the first run takes longer, because numba compiles the code)

--camera and --target are in metres with Y pointing north (Y = -y_cm / 100).
The first time a model is drawn it is read from disk, so each picture takes from 5 to 40 seconds.

From the game: shapes, textures, placement, and the position, color, strength, cone and range of each light.
Our own approximation: which windows are lit, sky, haze, water, exposure and glow.
Not drawn: shadows, reflections, normal maps and the lamp glow sprites.
"""
import argparse
import csv
import json
import math
import os
import struct
from itertools import chain
from pathlib import Path

import numba as nb
import numpy as np
from PIL import Image, ImageFilter

from extract_models import SECOND_UV
from rebuild_in_blender import blender_matrix, variant

DATA = Path(__file__).resolve().parent.parent / "data"
NEAR = .1


def table(name):
    with open(DATA / name, encoding="utf-8", newline="") as f:
        yield from csv.DictReader(f)


# ---------------------------------------------------------------- reading

class Model:
    """A .glb written by extract_models.py."""

    def __init__(self, path):
        raw = path.read_bytes()
        size = struct.unpack_from("<I", raw, 12)[0]
        self.doc, self.blob, self.folder = json.loads(raw[20:20 + size]), raw[28 + size:], path.parent

    def array(self, i):
        a = self.doc["accessors"][i]
        width = {"VEC3": 3, "VEC2": 2, "SCALAR": 1}[a["type"]]
        kind = {5126: "<f4", 5125: "<u4"}[a["componentType"]]
        start = self.doc["bufferViews"][a["bufferView"]]["byteOffset"]
        return np.frombuffer(self.blob, kind, a["count"] * width, start).reshape(a["count"], width)

    def box(self):
        a = self.doc["accessors"][0]
        corners = z_up(np.array([a["min"], a["max"]]))
        return corners.min(0), corners.max(0)


def z_up(p):
    """glTF (Y up) -> Z up, Y north."""
    return np.c_[p[:, 0], -p[:, 2], p[:, 1]]


def mipmaps(image):
    """Every size of a picture in one array, with where each starts and its width and height."""
    levels = []
    while True:
        levels.append(np.asarray(image, "u1"))
        if max(image.size) <= 1:
            break
        image = image.resize((max(1, image.width // 2), max(1, image.height // 2)), Image.BOX)
    starts = np.cumsum([0] + [a.shape[0] * a.shape[1] for a in levels[:-1]]).astype("i8")
    return (np.concatenate([a.reshape(-1, 4) for a in levels]).astype("f4"), starts,
            np.array([a.shape[1] for a in levels], "i8"), np.array([a.shape[0] for a in levels], "i8"), len(levels))


NO_PICTURE = (np.zeros((1, 4), "f4"), np.zeros(1, "i8"), np.ones(1, "i8"), np.ones(1, "i8"), 0)


# ---------------------------------------------------------------- drawing

@nb.njit(cache=True)
def texel(u, v, start, w, h):
    return start + int(math.floor((v - math.floor(v)) * h)) % h * w + int(math.floor((u - math.floor(u)) * w)) % w


@nb.njit(cache=True, fastmath=True)
def draw(xy, inv, uv, normals, tex, t0, tw, th, tn, cut, behind, emi, e0, ew, eh, en, strength, rooms, color, normal, glow, depth):
    """Draws triangles. inv = 1 / distance. rooms = seed for the lit windows of a building, 0 = not a building.

    uv = channel of the color, then channel of the light. behind = the light only shows through the glass (alpha 0)."""
    rows, columns = depth.shape
    for t in range(len(inv)):
        x0, y0, x1, y1, x2, y2 = xy[t, 0, 0], xy[t, 0, 1], xy[t, 1, 0], xy[t, 1, 1], xy[t, 2, 0], xy[t, 2, 1]
        area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(area) < 1e-9:
            continue
        z0, z1, z2 = inv[t]
        uv_area = ((uv[t, 1, 0] - uv[t, 0, 0]) * (uv[t, 2, 1] - uv[t, 0, 1])
                   - (uv[t, 2, 0] - uv[t, 0, 0]) * (uv[t, 1, 1] - uv[t, 0, 1]))
        light_area = ((uv[t, 1, 2] - uv[t, 0, 2]) * (uv[t, 2, 3] - uv[t, 0, 3])
                      - (uv[t, 2, 2] - uv[t, 0, 2]) * (uv[t, 1, 3] - uv[t, 0, 3]))
        for j in range(max(0, int(min(y0, y1, y2))), min(rows - 1, int(max(y0, y1, y2)) + 1) + 1):
            for i in range(max(0, int(min(x0, x1, x2))), min(columns - 1, int(max(x0, x1, x2)) + 1) + 1):
                px, py = i + .5, j + .5
                b1 = ((px - x0) * (y2 - y0) - (x2 - x0) * (py - y0)) / area
                b2 = ((x1 - x0) * (py - y0) - (px - x0) * (y1 - y0)) / area
                b0 = 1 - b1 - b2
                if b0 < 0 or b1 < 0 or b2 < 0:
                    continue
                q = b0 * z0 + b1 * z1 + b2 * z2
                if q <= depth[j, i] * 1.0000005:
                    continue
                w0, w1, w2 = b0 * z0 / q, b1 * z1 / q, b2 * z2 / q
                u = w0 * uv[t, 0, 0] + w1 * uv[t, 1, 0] + w2 * uv[t, 2, 0]
                v = w0 * uv[t, 0, 1] + w1 * uv[t, 1, 1] + w2 * uv[t, 2, 1]
                # how many texels fall on this pixel decides which size of the picture to use
                size = abs(uv_area / area) * z0 * z1 * z2 / (q * q * q) * tw[0] * th[0]
                k = min(tn - 1, max(0, int(.5 * math.log2(max(size, 1e-9)) + .5)))
                if cut:
                    c = min(k, 2)
                    if tex[texel(u, v, t0[c], tw[c], th[c]), 3] < 128:
                        continue
                depth[j, i] = q
                at = texel(u, v, t0[k], tw[k], th[k])
                for c in range(3):
                    color[j, i, c] = tex[at, c]
                    normal[j, i, c] = normals[t, c]
                    glow[j, i, c] = 0
                if rooms:
                    if tex[at, 3] < 128:                      # alpha 0 is glass: light some rooms at random
                        room, floor = int(math.floor(u * 2)), int(math.floor(v))
                        h1 = ((room * 73856093 ^ floor * 19349663 ^ rooms * 83492791) & 0xffff) * 40503 & 0xffff
                        h2 = ((floor * 7919 + rooms * 104729) & 0xffff) * 40503 & 0xffff
                        if h1 < 9000 + (26000 if h2 < 16000 else 0):
                            light = 255 * (.25 + .5 * ((h1 >> 4) & 15) / 15) * (1 - .55 * (v - math.floor(v)))
                            white = (h1 >> 2) & 3
                            glow[j, i, 0] = light
                            glow[j, i, 1] = light * (.93 if white else .8)
                            glow[j, i, 2] = light * (.82 if white else .55)
                elif en:
                    power = strength * (1 - tex[at, 3] / 255) if behind else strength
                    u = w0 * uv[t, 0, 2] + w1 * uv[t, 1, 2] + w2 * uv[t, 2, 2]
                    v = w0 * uv[t, 0, 3] + w1 * uv[t, 1, 3] + w2 * uv[t, 2, 3]
                    size = abs(light_area / area) * z0 * z1 * z2 / (q * q * q) * ew[0] * eh[0]
                    k = min(en - 1, max(0, int(.5 * math.log2(max(size, 1e-9)) + .5)))
                    at = texel(u, v, e0[k], ew[k], eh[k])
                    for c in range(3):
                        glow[j, i, c] = emi[at, c] * power


@nb.njit(cache=True, fastmath=True, parallel=True)
def add_lights(place, seen, normal, lights, tint, first, which, gx, gy, ox, oy, cell, out):
    """lights: x y z, direction x y z, range, cos inner, cos outer, kind (0 spot, 1 rectangle, 2 point), candela."""
    rows, columns = seen.shape
    for j in nb.prange(rows):
        for i in range(columns):
            if not seen[j, i]:
                continue
            x, y, z = place[j, i, 0], place[j, i, 1], place[j, i, 2]
            cx, cy = int((x - ox) // cell), int((y - oy) // cell)
            if cx < 0 or cy < 0 or cx >= gx or cy >= gy:
                continue
            for s in range(first[cy * gx + cx], first[cy * gx + cx + 1]):
                k = which[s]
                dx, dy, dz, reach = lights[k, 0] - x, lights[k, 1] - y, lights[k, 2] - z, lights[k, 6]
                d2 = dx * dx + dy * dy + dz * dz
                if d2 > reach * reach:
                    continue
                d = math.sqrt(d2) + 1e-6
                facing = (dx * normal[j, i, 0] + dy * normal[j, i, 1] + dz * normal[j, i, 2]) / d
                if facing <= 0:
                    continue
                aim = -(dx * lights[k, 3] + dy * lights[k, 4] + dz * lights[k, 5]) / d
                if lights[k, 9] == 0:
                    beam = min(1., (aim - lights[k, 8]) / max(lights[k, 7] - lights[k, 8], 1e-3))
                    if beam <= 0:
                        continue
                    beam *= beam
                elif lights[k, 9] == 1:
                    if aim <= 0:
                        continue
                    beam = aim
                else:
                    beam = 1.
                fade = 1 - (d2 / (reach * reach)) ** 2        # Unreal's soft end at the attenuation radius
                power = beam * fade * fade * facing * lights[k, 10] / max(d2, .25)
                for c in range(3):
                    out[j, i, c] += power * tint[k, c]


def kelvin(t):
    """Color of a temperature, linear."""
    t /= 100
    red = 255 if t <= 66 else 329.7 * (t - 60) ** -.1332
    green = 99.47 * math.log(t) - 161.12 if t <= 66 else 288.12 * (t - 60) ** -.0755
    blue = 255 if t >= 66 else 0 if t <= 19 else 138.52 * math.log(t - 10) - 305.04
    return (np.clip([red, green, blue], 0, 255) / 255) ** 2.2


def load_lights(camera, area="", reach=1100):
    rows, tint = [], []
    for r in table("parking_lights.csv" if area else "lights.csv"):
        if r.get("area", "") != area or r["shown"] not in ("always", "shadow quality 1 or more"):
            continue
        where = np.array([float(r["x_cm"]), -float(r["y_cm"]), float(r["z_cm"])]) / 100
        radius, power = float(r["radius_cm"]) / 100, float(r["intensity"])
        if power <= 0 or np.linalg.norm(where - camera) > reach + radius:
            continue
        turn = np.array(blender_matrix(0, 0, 0, float(r["pitch"]), float(r["yaw"]), float(r["roll"]), 1, 1, 1))
        inner, outer = float(r["inner_cone_deg"] or 0), float(r["outer_cone_deg"] or 44)
        rows.append([*where, *turn[:3, 0], radius, math.cos(math.radians(inner)), math.cos(math.radians(max(outer, inner + 1))),
                     {"spot": 0, "rect": 1, "point": 2}[r["type"]], power / (4 * math.pi if r["unit"] == "lumen" else 1)])
        color = (np.array([float(r[c]) for c in "rgb"]) / 255) ** 2.2
        tint.append(color * (kelvin(float(r["temperature_k"])) if r["temperature_k"] else 1))
    return np.array(rows).reshape(-1, 11), np.array(tint).reshape(-1, 3)


def light_scene(place, seen, normal, lights, tint):
    out = np.zeros((*seen.shape, 3), "f4")
    if not len(lights):
        return out
    cell = 20.                                                # a grid says which lights can reach each spot
    low = lights[:, :2].min(0) - lights[:, 6].max()
    gx, gy = ((lights[:, :2].max(0) + lights[:, 6].max() - low) // cell + 1).astype(int)
    cells = [[] for _ in range(gx * gy)]
    for k, light in enumerate(lights):
        a, b = (((light[:2] + side * light[6] - low) // cell).astype(int) for side in (-1, 1))
        for y in range(a[1], b[1] + 1):
            for x in range(a[0], b[0] + 1):
                cells[y * gx + x].append(k)
    first = np.cumsum([0] + [len(c) for c in cells]).astype("i8")
    which = np.array([k for c in cells for k in c] or [0], "i8")
    add_lights(place, seen, normal.astype("f8"), lights, tint, first, which, gx, gy, low[0], low[1], cell, out)
    return out


def clip_near(q, uv, normal):
    """Cuts the triangles that cross the plane just in front of the camera."""
    front = q[..., 2] > NEAR
    whole = front.all(1)
    out_q, out_uv, out_n = [q[whole]], [uv[whole]], [normal[whole]]
    for a in np.where(~whole)[0]:
        shape = []
        for k in range(3):
            n = (k + 1) % 3
            if front[a, k]:
                shape.append((q[a, k], uv[a, k]))
            if front[a, k] != front[a, n]:
                w = (NEAR - q[a, k, 2]) / (q[a, n, 2] - q[a, k, 2])
                shape.append((q[a, k] + (q[a, n] - q[a, k]) * w, uv[a, k] + (uv[a, n] - uv[a, k]) * w))
        for k in range(1, len(shape) - 1):
            out_q.append(np.array([[shape[0][0], shape[k][0], shape[k + 1][0]]]))
            out_uv.append(np.array([[shape[0][1], shape[k][1], shape[k + 1][1]]]))
            out_n.append(normal[a:a + 1])
    return np.concatenate(out_q), np.concatenate(out_uv), np.concatenate(out_n)


def render(export, camera, target, day, output, width=1600, height=900, sharp=2, zoom=.72, reach=2200, plants=650, area=""):
    """sharp = draws at N times the size and reduces it. reach / plants = how far, in metres, to look for models."""
    width, height = width * sharp, height * sharp
    camera = np.array(camera, float)
    ahead = np.array(target, float) - camera
    ahead /= np.linalg.norm(ahead)
    right = np.cross(ahead, [0, 0, 1])
    right /= np.linalg.norm(right)
    up, focal = np.cross(right, ahead), width * zoom
    color, glow, normal = (np.zeros((height, width, 3), "f4") for _ in range(3))
    depth, pictures, models, drawn = np.zeros((height, width)), {}, {}, 0
    plain = mipmaps(Image.new("RGBA", (1, 1), (120, 120, 120, 255)))

    def picture(model, texture):
        doc = model.doc
        path = os.path.normpath(model.folder / doc["images"][doc["textures"][texture["index"]]["source"]]["uri"])
        if path not in pictures:
            image = Image.open(path).convert("RGBA")
            if max(image.size) > 2048:
                image = image.resize((image.width // 2, image.height // 2), Image.BOX)
            pictures[path] = mipmaps(image)
        return pictures[path]

    if area:
        pieces = (r for r in table("parking_pieces.csv") if r["area"] == area)
    else:
        pieces = chain(table("placements.csv"), (r for r in table("object_pieces.csv") if r["shown"] == "always"))
    for r in pieces:
        if "/Colli/" in r["package"]:                         # invisible collision walls
            continue
        m = np.array(blender_matrix(*(float(r[k]) for k in ("x_cm", "y_cm", "z_cm", "pitch", "yaw", "roll",
                                                             "scale_x", "scale_y", "scale_z"))))
        away = m[:3, 3] - camera
        moved = bool(np.abs(m[:3, 3]).sum())
        far = 15000 if r["model"].startswith("Tokyo_") else plants      # the two towers are seen from afar
        if moved and (np.linalg.norm(away) > far or away @ ahead < -15):
            continue
        file = variant(r["package"], r["materials"])
        if file not in models:
            path = export / "models" / (file + ".glb")
            models[file] = Model(path) if path.exists() else None
        model = models[file]
        if model is None:
            continue
        if not moved:
            low, high = model.box()
            if np.linalg.norm(np.maximum(np.maximum(low - camera, camera - high), 0)) > reach * (4 if r["model"].startswith("zz") else 1):
                continue
        for part in model.doc["meshes"][0]["primitives"]:
            material = model.doc["materials"][part["material"]]
            master = material["extras"]["master"]
            if material["alphaMode"] == "BLEND" or master == "Ma_mirror" or master.startswith("Ma_Colli"):
                continue
            index = model.array(part["indices"]).reshape(-1, 3)
            points = z_up(model.array(part["attributes"]["POSITION"]).astype("f8")) @ m[:3, :3].T + m[:3, 3]
            q = np.c_[(points - camera) @ right, (points - camera) @ up, (points - camera) @ ahead][index]
            z = q[..., 2].clip(0)
            side, top = z * width / 2 / focal + 1e-3, z * height / 2 / focal + 1e-3
            keep = ((q[..., 2] > NEAR).any(1) & (q[..., 0] < side).any(1) & (q[..., 0] > -side).any(1)
                    & (q[..., 1] < top).any(1) & (q[..., 1] > -top).any(1))
            flat = (z_up(model.array(part["attributes"]["NORMAL"])) @ m[:3, :3].T)[index].mean(1)
            if not master.startswith(("MM_", "Masb_ImpTree")):    # leaves have two sides, everything else has one
                keep &= ((points[index].mean(1) - camera) * flat).sum(1) < 0
            if not keep.any():
                continue
            look = material["pbrMetallicRoughness"]
            channels = [look.get("baseColorTexture", {}).get("texCoord", 0), 0]
            uv = np.concatenate([model.array(part["attributes"][f"TEXCOORD_{c}"])[index].astype("f8") for c in channels], -1)
            q, uv, flat = clip_near(q[keep], uv[keep], flat[keep])
            flat = flat / np.maximum(np.linalg.norm(flat, axis=1, keepdims=True), 1e-9)
            if "baseColorTexture" in look:
                base = picture(model, look["baseColorTexture"])
            elif master == "M_Car_BodyPaint":
                paint = tuple(round(255 * v ** (1 / 2.2)) for v in look["baseColorFactor"][:3])
                base = pictures.setdefault(paint, mipmaps(Image.new("RGBA", (1, 1), (*paint, 255))))
            else:
                base = plain
            light, strength = NO_PICTURE, 0.
            if "emissiveTexture" in material:
                light = picture(model, material["emissiveTexture"])
                strength = (.6 if "tower" in master else 1. if "Win" in master else 3. if "tnl" in master or "Anim" in master
                            else .8 if "Kanban" in master else 1.5)
            screen = np.stack([width / 2 + focal * q[..., 0] / q[..., 2], height / 2 - focal * q[..., 1] / q[..., 2]], -1)
            rooms = sum(map(ord, material["name"])) + 1 if master == "M_NightBuildingA" else 0
            draw(screen, 1 / q[..., 2], uv, flat, *base, material["alphaMode"] == "MASK", master in SECOND_UV, *light, strength, rooms,
                 color, normal, glow, depth)
            drawn += len(q)

    # light, sky, haze and water
    y, x = np.mgrid[0:height, 0:width] + .5
    ray = ((x - width / 2) / focal)[..., None] * right + ((height / 2 - y) / focal)[..., None] * up + ahead
    length = np.linalg.norm(ray, axis=-1)
    away = 1 / np.maximum(depth, 1e-9)
    place, seen = camera + ray * away[..., None], depth > 0
    flip = (normal * ray).sum(-1) > 0
    normal[flip] *= -1
    surface, own = (color / 255) ** 2.2, (glow / 255) ** 2.2
    rise = ray[..., 2] / length
    height_in_sky = np.clip(rise, 0, 1)[..., None]
    water = (~seen & (ray[..., 2] < 0))[..., None]
    mirror = (1 - np.clip(-rise, 0, 1))[..., None] ** 5
    seen3, count = seen[..., None], 0
    if day:
        sun = np.array([.45, .35, .82]) / np.linalg.norm([.45, .35, .82])
        direct = np.clip(normal @ sun, 0, 1)[..., None] * np.array([2.5, 2.35, 2.1])
        radiance = surface * (direct + np.array([.75, .85, 1.05]) * (.65 + .35 * normal[..., 2:]))
        horizon, sea, distance = np.array([.72, .80, .90]), np.array([.06, .13, .17]), 5200
        fade = np.exp(-height_in_sky * 4)
        sky = np.array([.30, .48, .80]) * (1 - fade) + np.array([.78, .86, .95]) * fade
    else:
        lights, tint = load_lights(camera, area)
        count = len(lights)
        ambient = np.array([.35, .42, .62]) * (.6 + .4 * normal[..., 2:])
        radiance = surface * (light_scene(place, seen, normal, lights, tint) / math.pi + ambient * .35) + own * 14
        horizon, sea, distance = np.array([.36, .33, .36]), np.array([.035, .05, .075]), 1800
        sky = np.array([.05, .065, .12]) * 1.6 + np.array([.42, .34, .30]) * np.exp(-height_in_sky * 9)
    haze = 1 - np.exp(-length * away / distance)[..., None]
    radiance = np.where(seen3, radiance * (1 - haze) + horizon * haze, np.where(water, sea + horizon * mirror * .8, sky))

    def reduce(a):
        return a.reshape(height // sharp, sharp, width // sharp, sharp, 3).mean((1, 3))

    if day:
        image = reduce(radiance)
    else:
        bright = np.percentile(radiance.max(-1)[seen], 72) if seen.any() else 1        # automatic exposure
        image = reduce((radiance * .16 * np.clip(1.5 / max(bright, 1e-3), .22, 1.25)).clip(0, 14))
        halo = Image.fromarray((np.clip(image - 1.1, 0, 5) / 5 * 255).astype("u1"))
        for blur, amount in ((3, .5), (11, .4), (34, .35)):
            image = image + np.asarray(halo.filter(ImageFilter.GaussianBlur(blur)), "f4") / 255 * amount * 1.6
        image = image * (2.51 * image + .03) / (image * (2.43 * image + .59) + .14)      # ACES film curve
    Image.fromarray((np.clip(image, 0, 1) ** (1 / 2.2) * 255 + .5).astype("u1")).save(output, quality=92)
    print(f"{output}: {drawn} triangles, {count} lights")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("output", nargs="?", default="preview.png")
    parser.add_argument("--export", type=Path, help="the --out folder of extract_models.py")
    parser.add_argument("--route", default="C1 inner")
    parser.add_argument("--point", type=int, default=200, help="row of the route in routes.csv, one every 5 m")
    parser.add_argument("--camera", type=float, nargs=3)
    parser.add_argument("--target", type=float, nargs=3)
    parser.add_argument("--area", default="", help="a parking area instead of the expressway; needs --camera and --target")
    parser.add_argument("--day", action="store_true")
    parser.add_argument("--height", type=float, default=1.6, help="camera height above the road, in metres")
    parser.add_argument("--back", type=float, default=0, help="metres behind the point")
    parser.add_argument("--side", type=float, default=0, help="metres to the right")
    parser.add_argument("--look", type=int, default=9, help="how many points ahead to look at")
    parser.add_argument("--reach", type=float, default=2200, help="how far to look for models, in metres")
    parser.add_argument("--fast", action="store_true", help="four times fewer samples")
    parser.add_argument("--list", action="store_true")
    args = parser.parse_args()
    routes = {}
    for r in table("routes.csv"):
        routes.setdefault(r["route"].split(" (")[0], []).append((float(r["x_m"]), -float(r["y_m"]), float(r["z_m"])))
    if args.list:
        for name, points in routes.items():
            print(f"{name}: points 0 to {len(points) - 1}")
        return
    if not args.export or not (args.export / "models").is_dir():
        parser.error("--export must be the folder where extract_models.py left the models")
    if args.camera and args.target:
        camera, target = args.camera, args.target
    elif args.camera or args.target or args.area:
        parser.error("use --camera and --target together, and always with --area")
    else:
        if args.route not in routes:
            parser.error("unknown route. Use --list to see the names")
        line = np.array(routes[args.route])
        here, ahead = line[args.point % len(line)], line[(args.point + 1) % len(line)]
        ahead = (ahead - here) / np.linalg.norm(ahead - here)
        camera = here - ahead * args.back + [0, 0, args.height] + np.array([ahead[1], -ahead[0], 0]) * args.side
        target = line[(args.point + args.look) % len(line)] + [0, 0, 1.3]
    render(args.export, camera, target, args.day, args.output, sharp=1 if args.fast else 2, reach=args.reach, area=args.area)


if __name__ == "__main__":
    main()
