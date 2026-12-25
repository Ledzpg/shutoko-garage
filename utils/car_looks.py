"""Neon, stickers and body parts of a car: only what is needed to put them on, in the format of the save."""

from __future__ import annotations

import copy
import functools
import json
import os

from . import car_colors, car_names, i18n, tire_limits


NEON_OFF, NEON_COLOR = "ENeonLightType::TypeNone", 13
NEON_SIDES = ("Front", "Left", "Right", "Rear")
WINDOW_SLOTS, BODY_SLOTS = 10, 40       # layers 40 to 49 are the rear wing's
STICKERS = ("BodyStickers_0", "RearWingStickers_0", "WindowStickers_0")
_ENUM = "/Script/TokyoXtremeRacer."


def _enum(kind: str, value: str) -> dict:
    return {"tag": {"data": {"Enum": [_ENUM + kind, "ByteProperty"]}}, "Enum": f"{kind}::{value}"}


def _plain(kind: str, key: str, value) -> dict:
    return {"tag": {"data": {"Other": kind}}, key: value}


def _struct(name, value: dict, own: bool = False) -> dict:
    kind = {"Struct": name} if name.startswith("/") else name
    return {"tag": {"data": {"Struct": {"struct_type": kind, "id": "00000000-0000-0000-0000-000000000000"}}},
            "Struct": {"Struct": value} if own else {name: value}}


def _inner(e: dict) -> dict:
    return e["value"]["Struct"]["Struct"]


def _map(car, key: str) -> list:
    return car.s.get(key, {}).get("Map", [])


# ---------- neon ----------
# The game's screen has three places; the save has four, because the sides are written one by one.
NEON_PLACES = {"front": ("Front",), "sides": ("Left", "Right"), "rear": ("Rear",)}
# DT_NeonType: (tube or spots, colors, movement, spots at the front and rear, spots on each side)
# BP_NeonUnit: "own" is the chosen color, "strobe" fades it in from nothing every cycle, "flash" goes through NEON_FLASH.
# "bounce" runs back and forth, "right" from the car's left to its right (on the sides, from the rear to the front),
# "left" the other way. A cycle is 1 + 5/60 of the saved Cycle, in seconds, and the game always saves 0.
NEON_TYPES = (("tube", "own", "steady", 1, 1), ("tube", "own", "bounce", 1, 1), ("tube", "own", "left", 1, 1), ("tube", "own", "right", 1, 1),
              ("tube", "flash", "steady", 1, 1), ("tube", "strobe", "steady", 1, 1), ("spots", "own", "steady", 7, 6), ("spots", "own", "bounce", 7, 6),
              ("spots", "own", "left", 7, 6), ("spots", "own", "right", 7, 6), ("spots", "flash", "steady", 7, 6), ("spots", "strobe", "steady", 7, 6),
              ("spots", "own", "steady", 4, 7), ("spots", "own", "steady", 5, 2), ("spots", "own", "steady", 6, 3))
# DT_NeonColor, turned from linear light into screen colors. The position in the list is the id in the save.
NEON_COLORS = (("White", "#ffffff"), ("Warm white", "#fff9e7"), ("Dark red", "#cd0505"), ("Red", "#ff4146"), ("Vermilion", "#ff5900"), ("Orange", "#ff984c"),
               ("Cream", "#ffe66e"), ("Yellow", "#ffe100"), ("Lime", "#bcff00"), ("Green", "#1ece61"), ("Cyan", "#00ffff"), ("Sky blue", "#00bcff"),
               ("Blue", "#0059ff"), ("Violet", "#8900ff"), ("Purple", "#bc00e1"), ("Magenta", "#ff3fbc"), ("Pink", "#ff8aae"))
NEON_FLASH = ("#bc00ff", "#d700ff", "#ff00e6", "#ff0000", "#ffa331", "#ffe200", "#ecff00", "#c6ff00",
              "#60ff00", "#00ff20", "#00ffb0", "#00fff0", "#00d4ff", "#0099ff", "#4c00ff", "#8d00ff")


def neon(car) -> dict:
    """place -> (type 1 to 15, or 0 when off; color id)."""
    lights = {e["key"]["Enum"].split("::")[-1]: _inner(e) for e in _map(car, "Neons_0")}
    out = {}
    for place, sides in NEON_PLACES.items():
        light = lights.get(sides[0])
        kind = light["Type_0"]["Enum"].removeprefix("ENeonLightType::Type") if light else ""
        color = light["ColorId_0"]["Name"] if light else ""
        out[place] = (int(kind) if kind.isdigit() else 0, int(color) if color.isdigit() and int(color) < len(NEON_COLORS) else 0)
    return out


def has_neon(car) -> bool:
    return any(_inner(e)["Type_0"]["Enum"] != NEON_OFF for e in _map(car, "Neons_0"))


def set_neon(car, places, kind: int, color: int) -> None:
    """Light up (type 1 to 15) or turn off (0) some places. The game never writes a flashing speed other than 0."""
    lights = car.s["Neons_0"]["Map"]
    if not lights:                                   # the game writes the four of them at once
        lights += [{"key": {"Enum": f"ENeonLightPositionType::{side}"}, "value": {"Struct": {"Struct": {
            "Position_0": _enum("ENeonLightPositionType", side), "Type_0": _enum("ENeonLightType", "TypeNone"),
            "ColorId_0": _plain("NameProperty", "Name", "0"), "Cycle_0": _plain("IntProperty", "Int", 0)}}}} for side in NEON_SIDES]
    owned = car.s["HaveNeons_0"]["Array"]["Base"]["Enum"] if "HaveNeons_0" in car.s else []
    for side in (s for place in places for s in NEON_PLACES[place]):
        name = f"ENeonLightPositionType::{side}"
        light = next(_inner(e) for e in lights if e["key"]["Enum"] == name)
        light["Type_0"]["Enum"] = f"ENeonLightType::Type{kind}" if kind else NEON_OFF
        light["ColorId_0"]["Name"] = str(color if kind else 0)
        if kind and name not in owned:
            owned.append(name)


def add_neon(car) -> None:
    """A light in the places that are off."""
    set_neon(car, [place for place, (kind, _) in neon(car).items() if not kind], 1, NEON_COLOR)


# ---------- stickers and vinyls ----------
def sticker_ids(car) -> list[str]:
    return [_inner(e)["StickerId_0"]["Name"] for key in STICKERS for e in _map(car, key)]


def vinyl_count(car) -> int:
    return sum(len(_map(car, key)) for key in STICKERS[:2])


# Where the game puts a vinyl on each side of any car (BP_DecalVinylSticker): base point + base rotation x (0, down, along).
# "Along" runs to the right of whoever looks at that side: to the rear on the left side, to the front on the right one.
# Upside down is a turn of 180 degrees about the line of sight, written both in the final and in the user rotation.
_LEFT = (-0.5152186887125624, -0.48430333985066254, 0.5152186671787972, 0.4843033169422921)
_LEFT_DOWN = (0.48430329442136777, 0.515218646009224, 0.484303362371583, 0.5152187098821351)
_PLACES = {"left": (1, -1, _LEFT, _LEFT_DOWN), "right": (3, 1, *((-y, x, w, -z) for x, y, z, w in (_LEFT, _LEFT_DOWN)))}
SIDE_OUT, SIDE_HEIGHT, SMALLEST = 77.52, 54.8, 0.1      # cm, cm, and the smallest scale of the game's editor


def _vinyl(name: str, layer: int, side: str, along: float, height: float, down: bool = False) -> dict:
    """A vinyl at the smallest size, ``along`` cm to the right of the middle of that side and ``height`` cm above the road."""
    xyz = lambda kind, x, y, z: _struct(kind, {"x": x, "y": y, "z": z})
    number = lambda v: _plain("FloatProperty", "Float", v)
    flag = lambda v: _plain("BoolProperty", "Bool", v)
    place, out, *faces = _PLACES[side]
    below = SIDE_HEIGHT - height
    return {"key": {"Int": layer}, "value": {"Struct": {"Struct": {
        "StickerId_0": _plain("NameProperty", "Name", name),
        "Transform_0": _struct("/Script/CoreUObject.Transform", {
            "Rotation_0": _struct("Quat", dict(zip("xyzw", faces[down]))),
            "Translation_0": xyz("Vector", 0.0, out * SIDE_OUT + below, SIDE_HEIGHT + along),
            "Scale3D_0": xyz("Vector", 1.0, 2 * SMALLEST, 2 * SMALLEST)}, True),
        "UserPosition_0": xyz("Vector", 0.0, below, along),
        "UserRotation_0": xyz("Rotator", 0.0, -180.0, -out * 172.91359467305102) if down else xyz("Rotator", 0.0, 0.0, 0.0),
        "UserScale_0": xyz("Vector", 1.0, SMALLEST, SMALLEST), "IsReverse_0": flag(False),
        "PositionType_0": _plain("IntProperty", "Int", place), "Layer_0": _plain("IntProperty", "Int", layer),
        "Color_0": _struct("LinearColor", {"r": 1.0, "g": 1.0, "b": 1.0, "a": 1.0}),
        "CameraMoveRotation_0": xyz("Rotator", 0.0, 0.0, 0.0), "UserRotationAngle_0": number(180.0 if down else 0.0),
        "Color_Metal_0": number(0.0), "Color_Mat_0": number(0.0),
        "Mirroring_0": _struct("/Script/TokyoXtremeRacer.SMyCarStickerMirroring", {
            "IsUse_0": flag(False), "IsMainMirroring_0": flag(False), "PairedIndex_0": _plain("IntProperty", "Int", 0)}, True)}}}}


def add_window_sticker(car, name: str) -> bool:
    """On the first free place of the window. False when the ten places are taken."""
    stickers = car.s["WindowStickers_0"]["Map"]
    taken = {e["key"]["Enum"].split("::")[-1] for e in stickers}
    slot = next((f"Index{i}" for i in range(WINDOW_SLOTS) if f"Index{i}" not in taken), None)
    if slot is None:
        return False
    stickers.append({"key": {"Enum": f"EWindowStickerIndex::{slot}"}, "value": {"Struct": {"Struct": {
        "StickerId_0": _plain("NameProperty", "Name", name), "Index_0": _enum("EWindowStickerIndex", slot)}}}})
    return True


def add_vinyl(car, name: str) -> bool:
    return add_logos(car, [(name, "left", 0.0, 50.0)])


# The game takes these off the cars of other makers (BPFL_VinylSticker.CheckPeelOffStickersForMyCars).
_NOT_ON_NISSAN = {"Daihatsu", "Mazda", "Mitsubishi", "Subaru", "Suzuki", "Toyota", "Honda", "Lexus"}
_ONLY_ON = {"Boss017": _NOT_ON_NISSAN, "Boss018": _NOT_ON_NISSAN, "Boss038": _NOT_ON_NISSAN, "Boss042": _NOT_ON_NISSAN, "Wand0040": _NOT_ON_NISSAN,
            "Team048": _NOT_ON_NISSAN, "Banner_Boss_0017_1": _NOT_ON_NISSAN, "Banner_Boss_0018_1": _NOT_ON_NISSAN, "Banner_Boss_0042_2": _NOT_ON_NISSAN,
            "Artfactory_Shado_017": _NOT_ON_NISSAN, "sk_23": {"Toyota"}, "sk_24": {"Toyota"}, "sk_35": {"Honda"}, "sk_40": {"Honda"}}


def accepts(code: str, sticker: str, window: bool = False) -> bool:
    """Whether the game leaves this sticker on a car of this maker."""
    maker = car_names.maker(code)
    if sticker == "Team048" and not window and maker == "Daihatsu":      # the game's own list has a typo there
        return False
    return sticker not in _ONLY_ON or maker in _ONLY_ON[sticker]


# ---------- logos of beaten teams and opponents ----------
# name: (sides, logos in a row, height of each row in cm). They stay on the doors, between the wheels of any car.
DESIGNS = {"row": (("left", "right"), 10, (36.0,)), "block": (("left", "right"), 5, (43.0, 29.0)),
           "full": (("left", "right"), 10, (43.0, 29.0)), "one": (("left",), 10, (43.0, 29.0)), "stack": (("left",), 1, (22.0,))}
STEP, STACK = 14.0, 20


@functools.lru_cache(maxsize=1)
def logo_sheet() -> dict:
    """What is in ``img/logos.webp``: cell size, columns, the ids in order, and the team of each team logo."""
    with open(os.path.join(os.path.dirname(__file__), "logos.json"), encoding="utf-8") as f:
        return json.load(f)


def layout(design: str, logos: list[str]) -> list[tuple]:
    """[(logo, side, along, height)] of a design. Logos repeat, in order, when there are fewer of them than places."""
    sides, columns, rows = DESIGNS[design]
    if design == "stack":
        return [(logos[0], "left", 0.0, rows[0])] * STACK
    spots = [(side, (c - (columns - 1) / 2) * STEP, height) for side in sides for height in rows for c in range(columns)]
    return [(logos[i % len(logos)], *spot) for i, spot in enumerate(spots)]


def add_logos(car, spots: list[tuple], down: bool = False, replace: bool = False) -> bool:
    """Put logos on the body. False, and nothing changed, when they do not fit in the layers the game has for it."""
    vinyls = car.s["BodyStickers_0"]["Map"]
    kept = [] if replace else vinyls
    taken = {e["key"]["Int"] for e in kept} | {_inner(e)["Layer_0"]["Int"] for e in kept}
    free = [i for i in range(BODY_SLOTS) if i not in taken]
    if len(spots) > len(free):
        return False
    vinyls[:] = [*kept, *(_vinyl(name, i, side, along, height, down) for i, (name, side, along, height) in zip(free, spots))]
    return True


# ---------- body parts ----------
def has_aero(car) -> bool:
    return any(not _inner(e)["EquipType_0"]["Enum"].endswith("::Normal") for e in _map(car, "DressUpInfo_0"))


def add_aero(car, part: str = "SideSkirt") -> bool:
    for e in _map(car, "DressUpInfo_0"):
        if e["key"]["Enum"].endswith("::" + part):
            info, first = _inner(e), "ECustomCarPartsType::A"
            info["EquipType_0"]["Enum"] = first
            owned = info["HaveTypes_0"]["Array"]["Base"]["Enum"]
            if first not in owned:
                owned.append(first)
            return True
    return False


def changed(car, before) -> list[str]:
    """Which parts of the look differ between two cars, in the words of the interface."""
    groups = (("Neon", ("Neons_0", "HaveNeons_0")), ("Wheels", ("FrontWheelInfo_0", "RearWheelInfo_0", "HaveWheels_0")), ("Stickers", STICKERS), ("Body parts", ("DressUpInfo_0", "NewDressUpInfo_0")))
    return [word for word, keys in groups if any(car.s.get(k) != before.s.get(k) for k in keys)]


# ---------- the look of a car on another one ----------
WHEEL_INCHES = range(13, 23)                 # sizes every wheel of the shop is made in


def own_wheels(car) -> bool:
    """Whether the car is on the wheels it left the factory with. Those only exist for that car."""
    return all(_inner_of(car, f"{side}WheelInfo_0")["WheelId_0"]["Name"] in ("Normal", "None") for side in ("Front", "Rear"))


def _inner_of(car, key: str) -> dict:
    return car.s[key]["Struct"]["Struct"]


def _nearest(options, value):
    return min(options, key=lambda o: (abs(o - value), -o)) if options else None


# ---------- wheels ----------
FACTORY = ("Normal", "None")                 # names of the wheels a car left the factory with
AXLES = {"front": "Front", "rear": "Rear"}


@functools.lru_cache(maxsize=1)
def wheel_models() -> dict:
    """id in the save -> {maker, colors: [[English, Portuguese]]}, by maker. The place of a color in the list is its id."""
    with open(os.path.join(os.path.dirname(__file__), "wheels.json"), encoding="utf-8") as f:
        return json.load(f)


def wheel_name(model: str) -> str:
    about = wheel_models().get(model)
    return f"{about['maker']} {model}" if about else model


def wheel_color(model: str, color: int) -> str:
    colors = wheel_models()[model]["colors"] if model in wheel_models() else []
    return colors[color][i18n.language() == "pt_BR"] if 0 <= color < len(colors) else ""


def wheels(car) -> dict:
    """axle -> (model, color). The model is "Normal" for the wheels the car left the factory with."""
    out = {}
    for side, axle in AXLES.items():
        wheel = _inner_of(car, f"{axle}WheelInfo_0")
        name, color = wheel["WheelId_0"]["Name"], wheel["ColorId_0"]["Name"]
        out[side] = ("Normal", 0) if name in FACTORY else (name, int(color) if color.isdigit() else 0)
    return out


def set_wheels(car, sides, model: str, color: int = 0, saved=None) -> None:
    """Put a model on some axles. The rim only changes when the new wheel is not made in that size.
    With the car as it is in the file, wheels that were only tried on do not stay among the ones it owns."""
    owned = car.s["HaveWheels_0"]["Array"]["Base"]["Name"]
    before = wheels(car)
    for side in sides:
        wheel = _inner_of(car, f"{AXLES[side]}WheelInfo_0")
        wheel["WheelId_0"]["Name"], wheel["ColorId_0"]["Name"] = model, "None" if model in FACTORY else str(color)
        limits, inch = tire_limits.get(car.code, side), car.get(f"tire:{side}:Inchi_0")
        if not limits or inch is None:
            continue
        if model not in FACTORY:
            new = inch if inch in WHEEL_INCHES else _nearest([i for i in tire_limits.inch_options(limits) if i in WHEEL_INCHES], inch)
        else:                                # the factory wheel is only made in the size it came with
            new = inch if before[side][0] in FACTORY else limits["inch"]
        if new not in (None, inch):
            _set_rim(car, side, limits, new, car.get(f"tire:{side}:Width_0"))
    if model not in FACTORY and model not in owned:
        owned.append(model)
    if saved is not None:
        kept = {*saved.s["HaveWheels_0"]["Array"]["Base"]["Name"], *(name for name, _ in wheels(car).values())}
        owned[:] = [name for name in owned if name in kept]


def _set_rim(car, side: str, limits: dict, inch: int, width: int) -> None:
    low, high = tire_limits.rotor_range(limits, inch)
    stock = (inch, width) == (limits["inch"], limits["width"])
    for field, value in ((f"tire:{side}:Inchi_0", inch), (f"tire:{side}:Width_0", width),
                         (f"tire:{side}:AspectRatio_0", limits["aspect"] if stock else tire_limits.aspect_for(limits, width, inch)),
                         (f"disc:{side}:RotorScale_0", max(low, min(high, car.get(f"disc:{side}:RotorScale_0"))))):
        car.set(field, value)


def _copy_paint(source, car) -> list[str]:
    choice = car_colors.read(source)
    if source.code != car.code:
        if not car_colors.allows_custom(car.code):
            return ["paint"]
        main, sub = car_colors.look(source.code, choice)
        if main is None:
            return ["paint"]
        choice = car_colors.own(car.code, main, (sub or main) if car_colors.two_tone(car.code) else None)
    for field, value in car_colors.fields(choice).items():
        car.set(field, value)
    return []


def _copy_wheels(source, car) -> list[str]:
    """Model and color as they are; rim and tire as close as the other car takes, keeping its wheel diameter."""
    owned = car.s["HaveWheels_0"]["Array"]["Base"]["Name"]
    missing = []
    for side, axle in (("front", "Front"), ("rear", "Rear")):
        wheel = _inner_of(source, f"{axle}WheelInfo_0")
        name = wheel["WheelId_0"]["Name"]
        if name in ("Normal", "None") and source.code != car.code:
            missing = ["wheels"]
            continue
        car.s[f"{axle}WheelInfo_0"] = copy.deepcopy(source.s[f"{axle}WheelInfo_0"])
        if name not in ("Normal", "None") and name not in owned:
            owned.append(name)
        limits = tire_limits.get(car.code, side)
        if not limits:
            continue
        inch = _nearest([i for i in tire_limits.inch_options(limits) if i in WHEEL_INCHES or name == "Normal"], source.get(f"tire:{side}:Inchi_0"))
        width = _nearest(tire_limits.width_options(limits), source.get(f"tire:{side}:Width_0"))
        if inch is None:
            continue
        _set_rim(car, side, limits, inch, width)
        car.set(f"tire:{side}:Pulling_0", source.get(f"tire:{side}:Pulling_0"))
    return missing


def _copy_stickers(source, car) -> list[str]:
    left_out = 0
    for key, window in (("BodyStickers_0", False), ("WindowStickers_0", True)):
        found = _map(source, key)
        kept = [e for e in found if accepts(car.code, _inner(e)["StickerId_0"]["Name"], window)]
        car.s[key] = copy.deepcopy(source.s[key])
        car.s[key]["Map"] = copy.deepcopy(kept)
        left_out += len(found) - len(kept)
    if source.code == car.code:
        car.s["RearWingStickers_0"] = copy.deepcopy(source.s["RearWingStickers_0"])
    return ([f"stickers:{left_out}"] if left_out else []) + (["wing"] if source.code != car.code and _map(source, "RearWingStickers_0") else [])


def _copy_neon(source, car) -> list[str]:
    for place, (kind, color) in neon(source).items():
        if kind or neon(car)[place][0]:
            set_neon(car, [place], kind, color)
    return []


COPIES = {"paint": _copy_paint, "wheels": _copy_wheels, "neon": _copy_neon, "stickers": _copy_stickers}


def copy_look(source, car, parts) -> list[str]:
    """Give a car the look of another one. Returns what could not go along: "paint", "wheels", "stickers:3", "wing"."""
    return [note for part in COPIES if part in parts for note in COPIES[part](source, car)]
