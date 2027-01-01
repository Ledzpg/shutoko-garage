"""Designs in a file, to share them. Only the look goes in: nothing about the player, the save or the settings of the car.

Everything read from a file is checked against what the game has, and the car is rebuilt from the values that pass, so a file made by
hand or damaged cannot put anything strange in the save."""

from __future__ import annotations

import copy
import json
import math
import re
from typing import NamedTuple

from . import auras, car_colors, car_looks, car_names, car_specs, car_views, limits, look_fit, patch_constants, plates
from .i18n import tr

FORMAT, VERSION, SUFFIX = "shutoko-garage-design", 1, ".sgdesign"
LONGEST, NAME, AUTHOR = 2_000_000, 60, 40        # bytes in a file, letters in the two texts
KINDS = {"N": "Normal", "A": "A", "B": "B", "C": "C"}
_WHEEL = ("Inchi_0", "Width_0", "AspectRatio_0", "Pulling_0")


class LookError(ValueError):
    """The file cannot be used. The text is ready to show."""


class Look(NamedTuple):
    name: str
    author: str
    code: str
    car: object                              # a car with this look, to copy from
    skipped: int                             # things the game does not have, left out
    plate: dict | None


def clean(text, longest: int) -> str:
    text = "".join(c for c in str(text) if c.isprintable()) if isinstance(text, str) else ""
    return " ".join(text.split())[:longest]


# ---------- writing ----------
def _round(values) -> list:
    return [round(float(v), 9) for v in values]


def _vinyl(entry: dict) -> dict:
    v = car_looks._inner(entry)
    form, pair = v["Transform_0"]["Struct"]["Struct"], v["Mirroring_0"]["Struct"]["Struct"]
    many = lambda box, kind, keys: _round(box["Struct"][kind][k] for k in keys)
    out = {"id": v["StickerId_0"]["Name"], "slot": entry["key"]["Int"], "layer": v["Layer_0"]["Int"], "place": v["PositionType_0"]["Int"],
           "at": many(form["Translation_0"], "Vector", "xyz"), "turn": many(form["Rotation_0"], "Quat", "xyzw"), "size": many(form["Scale3D_0"], "Vector", "xyz"),
           "moved": many(v["UserPosition_0"], "Vector", "xyz"), "turned": many(v["UserRotation_0"], "Rotator", "xyz"), "scale": many(v["UserScale_0"], "Vector", "xyz"),
           "angle": round(v["UserRotationAngle_0"]["Float"], 6), "camera": many(v["CameraMoveRotation_0"], "Rotator", "xyz"),
           "color": many(v["Color_0"], "LinearColor", "rgb"), "metal": round(v["Color_Metal_0"]["Float"], 6), "matte": round(v["Color_Mat_0"]["Float"], 6)}
    if v["IsReverse_0"]["Bool"]:
        out["reverse"] = True
    if pair["IsUse_0"]["Bool"]:
        out["pair"] = [pair["IsMainMirroring_0"]["Bool"], pair["PairedIndex_0"]["Int"]]
    return out


def describe(car, name: str = "", author: str = "", plate: bool = False) -> dict:
    wheels = {}
    for side, (model, color) in car_looks.wheels(car).items():
        wheels[side] = {"model": model, "color": color} | {k[:-2]: car.get(f"tire:{side}:{k}") for k in _WHEEL}
    out = {"format": FORMAT, "version": VERSION, "name": clean(name, NAME), "author": clean(author, AUTHOR), "car": car.code,
           "paint": car_colors.read(car), "wheels": wheels, "parts": car_looks.fitted(car), "neon": car_looks.neon(car), "aura": car.get("aura"),
           "body": [_vinyl(e) for e in car_looks._map(car, "BodyStickers_0")], "wing": [_vinyl(e) for e in car_looks._map(car, "RearWingStickers_0")],
           "windows": car_looks.window_stickers(car)}
    if plate:
        out["plate"] = plates.read(car)
    return out


def write(car, path: str, name: str = "", author: str = "", plate: bool = False) -> None:
    text = json.dumps(describe(car, name, author, plate), ensure_ascii=False, separators=(",", ":"))
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


# ---------- reading ----------
def _whole(value, low: int, high: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or not low <= value <= high:
        raise ValueError
    return value


def _number(value, low: float, high: float) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or not low <= value <= high:
        raise ValueError
    return float(value)


def _numbers(values, many: int, low: float, high: float) -> list:
    if not isinstance(values, list) or len(values) != many:
        raise ValueError
    return [_number(v, low, high) for v in values]


def _entry(row: dict, wing: bool) -> dict:
    """A vinyl of the file in the format of the save. ValueError, KeyError or TypeError when something is not right."""
    first = car_looks.WING_FIRST if wing else 0
    last = first + (car_looks.WING_SLOTS if wing else car_looks.BODY_SLOTS) - 1
    name, slot, layer = row["id"], _whole(row["slot"], first, last), _whole(row["layer"], first, last)
    if name not in look_fit.vinyls():
        raise ValueError
    entry = car_looks._vinyl(name, slot, "left", 0.0, 0.0, color=_numbers(row["color"], 3, 0, 1))
    v = car_looks._inner(entry)
    form, pair = v["Transform_0"]["Struct"]["Struct"], v["Mirroring_0"]["Struct"]["Struct"]
    v["Layer_0"]["Int"], v["PositionType_0"]["Int"] = layer, _whole(row["place"], 9 if wing else 1, 12 if wing else 8)
    turn, scale, size = _numbers(row["turn"], 4, -1.01, 1.01), _numbers(row["scale"], 3, -100, 100), _numbers(row["size"], 3, -400, 400)
    wide, tall = look_fit.vinyls()[name][:2]
    if not .9 < sum(t * t for t in turn) < 1.1 or min(map(abs, scale)) < .005:
        raise ValueError
    agree = lambda *pixels: all(abs(abs(size[i]) - abs(scale[i]) * n / 512) <= .02 * abs(size[i]) + .01 for i, n in zip((2, 1), pixels))
    if not agree(wide, tall) and not agree(1024, 1024):
        raise ValueError                     # the two sizes the game writes: the second case is a vinyl left as it came, never resized
    for box, kind, keys, values in ((form["Translation_0"], "Vector", "xyz", _numbers(row["at"], 3, -900, 900)), (form["Rotation_0"], "Quat", "xyzw", turn),
                                    (form["Scale3D_0"], "Vector", "xyz", size), (v["UserPosition_0"], "Vector", "xyz", _numbers(row["moved"], 3, -900, 900)),
                                    (v["UserRotation_0"], "Rotator", "xyz", _numbers(row["turned"], 3, -7200, 7200)), (v["UserScale_0"], "Vector", "xyz", scale),
                                    (v["CameraMoveRotation_0"], "Rotator", "xyz", _numbers(row["camera"], 3, -7200, 7200))):
        box["Struct"][kind].update(zip(keys, values))
    v["UserRotationAngle_0"]["Float"] = _number(row["angle"], -7200, 7200)
    v["Color_Metal_0"]["Float"], v["Color_Mat_0"]["Float"] = _number(row["metal"], 0, 1), _number(row["matte"], 0, 1)
    v["IsReverse_0"]["Bool"] = row.get("reverse") is True
    if "pair" in row:
        main, other = row["pair"]
        pair["IsUse_0"]["Bool"], pair["IsMainMirroring_0"]["Bool"], pair["PairedIndex_0"]["Int"] = True, main is True, _whole(other, 0, 49)
    return entry


def _vinyls(rows, wing: bool) -> tuple[list, int]:
    out, bad, slots, layers = [], 0, set(), set()
    for row in rows if isinstance(rows, list) else ():
        try:
            entry = _entry(row, wing)
            slot, layer = entry["key"]["Int"], car_looks._inner(entry)["Layer_0"]["Int"]
            if slot in slots or layer in layers:
                raise ValueError
        except (ValueError, KeyError, TypeError):
            bad += 1
            continue
        slots.add(slot)
        layers.add(layer)
        out.append(entry)
    look_fit.unpair(out)
    return out, bad


def _paint(code: str, said) -> dict | None:
    try:
        if said["factory"] is not None:
            chosen = {"factory": _whole(said["factory"], 0, 9999), "main": None, "sub": None}
            return chosen if car_colors.find(code, chosen["factory"]) or chosen == car_colors.first_choice(code) else None
        slots = {}
        for key in ("main", "sub"):
            color = said[key]
            if color is None and key == "sub":
                slots[key] = None
                continue
            text, metal, matte = color
            if not re.fullmatch(r"#[0-9a-fA-F]{6}", text):
                return None
            slots[key] = text.lower(), _number(metal, 0, 1), _number(matte, 0, 1)
        return {"factory": None, **slots}
    except (KeyError, TypeError, ValueError):
        return None


def _has_part(code: str, part: str, kind: str) -> bool:
    mark = {"FrontBumper": "FB_", "RearBumper": "RB_", "SideSkirt": "SS_", "Bonnet": "BN_", "RearSpoiler": "RS_", "Muffler": "_MF_"}[part]
    return kind == "N" or any(mark in name and name.endswith("_" + kind) for _, name, *_ in car_views.about()["cars"].get(code, {}).get("cuts", ()))


def read(path: str, like) -> Look:
    """A design, as a car to copy from. ``like``: any car of the save, for the parts of a car that are not in the file."""
    try:
        with open(path, "rb") as f:
            raw = f.read(LONGEST + 1)
    except OSError as err:
        raise LookError(err.strerror or str(err)) from err
    try:
        if len(raw) > LONGEST:
            raise ValueError
        said = json.loads(raw.decode("utf-8-sig"))
        if not isinstance(said, dict) or said.get("format") != FORMAT:
            raise ValueError
        version = _whole(said.get("version"), 1, 9999)
    except (ValueError, RecursionError) as err:
        raise LookError(tr("This file is not a design of Shutoko Garage.")) from err
    if version > VERSION:
        raise LookError(tr("This design was made in a newer version of Shutoko Garage. Update the program to use it."))
    code = said.get("car")
    if not isinstance(code, str) or code not in patch_constants.Cars:
        raise LookError(tr("This design is for a car this version of the program does not know."))
    return _build(said, code, like)


def skipped(car) -> int:
    """How much of the look of a car is not something the game has."""
    return _build(json.loads(json.dumps(describe(car))), car.code, car).skipped


def _build(said: dict, code: str, like) -> Look:
    """The car of a design that was read. What does not pass is left out and counted."""
    bad = 0
    car = type(like)(copy.deepcopy(like.entry))
    s = car.s
    s["CarNameId_0"]["Name"] = code

    paint = _paint(code, said.get("paint"))
    if paint:
        for field, value in car_colors.fields(paint).items():
            car.set(field, value)
    else:                                    # as it left the factory
        bad += 1
        for field, value in car_colors.fields(car_colors.first_choice(code)).items():
            car.set(field, value)

    for side, axle in car_looks.AXLES.items():
        about, wheel = (said.get("wheels") or {}).get(side) if isinstance(said.get("wheels"), dict) else None, s[f"{axle}WheelInfo_0"]["Struct"]["Struct"]
        model, color = "Normal", 0
        try:
            model, color = about["model"], about["color"]
            if model not in car_looks.FACTORY:
                _whole(color, 0, len(car_looks.wheel_models()[model]["colors"]) - 1)
            for key, low, high in zip(_WHEEL, (12, 100, 15, -100), (26, 500, 100, 100)):
                car.set(f"tire:{side}:{key}", _whole(about[key[:-2]], low, high))
        except (KeyError, TypeError, ValueError):
            model, bad = "Normal", bad + 1
        stock = dict(zip(("Width_0", "AspectRatio_0", "Inchi_0"), car_specs.tire(code, side) or ()), Pulling_0=0)
        for key in _WHEEL:                   # a size the game does not have on this car: the factory one
            field = f"tire:{side}:{key}"
            kept = code == like.code and car.get(field) == like.get(field)      # already in the save
            if key in stock and car.has(field) and not kept and not limits.allowed(car, field, car.get(field)):
                car.set(field, stock[key])
                bad += 1
        wheel["WheelId_0"]["Name"], wheel["ColorId_0"]["Name"] = model, "None" if model in car_looks.FACTORY else str(color)

    kinds = said.get("parts") if isinstance(said.get("parts"), dict) else {}
    for e in car_looks._map(car, "DressUpInfo_0"):
        part = e["key"]["Enum"].rsplit("::", 1)[-1]
        kind = kinds.get(part, "N")
        if part in ("FrontBumper", "RearBumper", "SideSkirt", "Bonnet", "RearSpoiler", "Muffler"):
            if not isinstance(kind, str) or kind not in KINDS or not _has_part(code, part, kind):
                kind, bad = "N", bad + 1
            car_looks._inner(e)["EquipType_0"]["Enum"] = "ECustomCarPartsType::" + KINDS[kind]

    lights = said.get("neon") if isinstance(said.get("neon"), dict) else {}
    for place in car_looks.NEON_PLACES:
        kind = color = 0
        try:
            kind, color = lights.get(place, (0, 0))
            _whole(kind, 0, len(car_looks.NEON_TYPES)), _whole(color, 0, len(car_looks.NEON_COLORS) - 1)
        except (TypeError, ValueError):
            kind, color, bad = 0, 0, bad + 1
        if "Neons_0" in s:
            car_looks.set_neon(car, [place], kind, color)

    aura = said.get("aura")
    if aura not in (None, "None") and not (isinstance(aura, str) and auras.known(aura)):
        aura, bad = None, bad + 1
    if car.has("aura"):
        car.set("aura", aura or "None")

    for key, rows, wing in (("BodyStickers_0", said.get("body"), False), ("RearWingStickers_0", said.get("wing"), True)):
        s[key]["Map"][:], wrong = _vinyls(rows, wing)
        bad += wrong
    glass = {}
    for slot, name in (said.get("windows") if isinstance(said.get("windows"), dict) else {}).items():
        if slot in {str(i) for i in range(car_looks.WINDOW_SLOTS)} and isinstance(name, str) and (name in patch_constants.Stickers or name in car_looks.glass_brands()):
            glass[int(slot)] = name
        else:
            bad += 1
    car_looks.set_window_stickers(car, glass)

    plate = said.get("plate")
    if plate is not None and not (isinstance(plate, dict) and set(plate) == set(plates.KEYS) and isinstance(plate["Area_0"], str) and plate["Area_0"] in plates.areas()
                                  and all(isinstance(plate[k], int) for k in plates.KEYS[1:]) and not _plate_problems(code, plate)):
        plate, bad = None, bad + 1
    return Look(clean(said.get("name"), NAME), clean(said.get("author"), AUTHOR), code, car, bad, plate)


def _plate_problems(code: str, plate: dict) -> bool:
    try:
        return bool(plates.problems(plates.kind(code), plate))
    except (KeyError, IndexError, TypeError):
        return True


def file_name(name: str, code: str) -> str:
    """A name for the file, without what Windows does not take."""
    text = re.sub(r'[<>:"/\\|?*]', "", clean(name, NAME)).strip(" .")
    return (f"{text} ({code})" if text else car_names.name(code).replace("/", "-")) + SUFFIX
