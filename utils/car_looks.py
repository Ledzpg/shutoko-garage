"""Neon, stickers and body parts of a car: only what is needed to put them on, in the format of the save."""

from __future__ import annotations

import copy
import functools
import json
import os
import re

from . import car_colors, car_names, car_specs, i18n, tire_limits


NEON_OFF, NEON_COLOR = "ENeonLightType::TypeNone", 13
NEON_SIDES = ("Front", "Left", "Right", "Rear")
WINDOW_SLOTS, BODY_SLOTS, WING_SLOTS, WING_FIRST = 10, 40, 10, 40       # layers 40 to 49 are the rear wing's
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
# The hood is reached from the game's "roof, seen from the front", where "down" runs to the front of the car. It is looked at from
# 80 degrees up, so what is written is a point of a plane above the hood, leaning (HOOD_X, HOOD_Z) for each cm "down".
_HOOD = (0.4710482885535645, 0.527364686294788, -0.5273646628463635, 0.47104830949797416)
HOOD_BASE, HOOD_LEAN = (10.004696, 138.402676), (0.99368, -0.11226)
_PLACES = {"left": (1, (0.0, -77.52, 54.8), (0.0, 0.0, 0.0), _LEFT, _LEFT_DOWN),
           "right": (3, (0.0, 77.52, 54.8), (0.0, 180.0, 0.0), *((-y, x, w, -z) for x, y, z, w in (_LEFT, _LEFT_DOWN))),
           "hood": (7, (HOOD_BASE[0], 0.0, HOOD_BASE[1]), (0.0, 90.0, 80.0), _HOOD, _HOOD)}
# Exact rear wing decal quaternions and cameras confirmed against a real Z33 save (positions 9 to 12).
_WING_TOP = (-0.5247856047549929, 0.4739198996744086, 0.4739199208093113, 0.5247855813516897)
_WING_TOP_DOWN = (0.5247855813516897, 0.4739199208093113, -0.4739198996744086, 0.5247856047549929)
_WING_LEFT = (-0.5178545907849953, -0.48148379520174395, 0.5178545693127823, 0.48148377210753807)
_WING_LEFT_DOWN = (0.48148377210753807, 0.5178545693127823, 0.48148379520174395, 0.5178545907849953)
_WING_RIGHT = (-0.4814837952017433, 0.5178545907849957, -0.48148377210753873, 0.5178545693127817)
_WING_RIGHT_DOWN = (0.5178545693127817, -0.48148377210753873, -0.5178545907849957, 0.4814837952017433)
_WING_REAR = (-0.7066389494312424, 0.025718036194067262, 0.025718037340988337, 0.7066389179180258)
_WING_REAR_DOWN = (0.7066389179180258, 0.025718037340988337, -0.025718036194067262, 0.7066389494312424)
_WING_PLACES = {
    "wing_top": (9, (0.0, 0.0, 0.0), (0.0, -90.0, 80.0), _WING_TOP, _WING_TOP_DOWN),
    "wing_left": (10, (0.0, 0.0, 0.0), (0.0, 0.0, 0.0), _WING_LEFT, _WING_LEFT_DOWN),
    "wing_right": (11, (0.0, 0.0, 0.0), (0.0, 180.0, 0.0), _WING_RIGHT, _WING_RIGHT_DOWN),
    "wing_rear": (12, (0.0, 0.0, 0.0), (0.0, -90.0, 0.0), _WING_REAR, _WING_REAR_DOWN),
}
# Orthonormal (right, down, proj) axes of each wing decal face in car coordinates (cm).
_WING_AXES = {
    "wing_top": ((0.0, 1.0, 0.0), (-0.994827, 0.0, -0.101581), (0.101581, 0.0, -0.994827)),
    "wing_left": ((-1.0, 0.0, 0.0), (0.0, -0.072694, -0.997354), (0.0, 0.997354, -0.072694)),
    "wing_right": ((1.0, 0.0, 0.0), (0.0, 0.072694, -0.997354), (0.0, -0.997354, -0.072694)),
    "wing_rear": ((0.0, 1.0, 0.0), (-0.072694, 0.0, -0.997354), (0.997354, 0.0, -0.072694)),
}
# Half a turn about the line of sight of each face, as pitch, yaw and roll.
_WING_TURN = {"wing_top": (-11.6626, 180.0, 0.0), "wing_left": (0.0, -180.0, 171.6626), "wing_right": (0.0, -180.0, -171.6626), "wing_rear": (-8.3374, 0.0, 180.0)}
# Where the game starts a vinyl on each side of the rear wing, from the middle of the wing (GetVinylBaseTransform and GetBasePostionScale).
# Its editor goes back to this point, plus what the user moved, whenever the view turns. So the rest has to be in the user position.
_WING_BASE = {"wing_top": (1.747, 0.0, -17.107), "wing_left": (0.0, -42.875, 3.125), "wing_right": (0.0, 42.875, 3.125), "wing_rear": (0.0, 0.0, 0.0)}
# From the middle of the part in its file to the middle the garage of the game measures. From one car (Z33); only the editor depends on it.
_WING_GARAGE = (0.64, 0.0, 11.25)
SIDE_HEIGHT, SMALLEST = 54.8, 0.1      # cm, and the smallest scale of the game's editor
VINYL_CM = 50.0                        # width of a 512 pixel picture at scale 1


def _wing_moved(face: str, way) -> tuple[float, float, float]:
    """A way in the car as the game's user position on that face: (into the car, down, to the right)."""
    right, down, into = _WING_AXES[face]
    return tuple(sum(a * b for a, b in zip(way, axis)) for axis in (into, down, right))


def _vinyl(name: str, layer: int, place: str, along: float, below: float, down: bool = False,
           scale: float = SMALLEST, pixels=(1024, 1024), color=(1.0, 1.0, 1.0), wing=None) -> dict:
    """A vinyl ``along`` cm to the right of the middle of that place and ``below`` cm under it. ``pixels``: size of its picture.
    ``wing``: for the rear wing, (where the game starts, where the sticker goes), as points of the car."""
    xyz = lambda kind, x, y, z: _struct(kind, {"x": x, "y": y, "z": z})
    number = lambda v: _plain("FloatProperty", "Float", v)
    flag = lambda v: _plain("BoolProperty", "Bool", v)
    kind, base, camera, *faces = (_PLACES | _WING_PLACES)[place]
    if wing:
        base, point = wing
        upos = _wing_moved(place, tuple(p - b for p, b in zip(point, base)))
        trans = tuple(b + u for b, u in zip(base, upos))
        urot = xyz("Rotator", *_WING_TURN[place]) if down else xyz("Rotator", 0.0, 0.0, 0.0)
    else:
        trans, upos = (base[0], base[1] + below, base[2] + along), (0.0, below, along)
        urot = xyz("Rotator", 0.0, -180.0, 172.91359467305102 if place == "left" else -172.91359467305102) if down else xyz("Rotator", 0.0, 0.0, 0.0)
    return {"key": {"Int": layer}, "value": {"Struct": {"Struct": {
        "StickerId_0": _plain("NameProperty", "Name", name),
        "Transform_0": _struct("/Script/CoreUObject.Transform", {
            "Rotation_0": _struct("Quat", dict(zip("xyzw", faces[down]))),
            "Translation_0": xyz("Vector", *trans),
            "Scale3D_0": xyz("Vector", 1.0, scale * pixels[1] / 512, scale * pixels[0] / 512)}, True),
        "UserPosition_0": xyz("Vector", *upos),
        "UserRotation_0": urot,
        "UserScale_0": xyz("Vector", 1.0, scale, scale), "IsReverse_0": flag(False),
        "PositionType_0": _plain("IntProperty", "Int", kind), "Layer_0": _plain("IntProperty", "Int", layer),
        "Color_0": _struct("LinearColor", {**dict(zip("rgb", color)), "a": 1.0}),
        "CameraMoveRotation_0": xyz("Rotator", *camera), "UserRotationAngle_0": number(180.0 if down else 0.0),
        "Color_Metal_0": number(0.0), "Color_Mat_0": number(0.0),
        "Mirroring_0": _struct("/Script/TokyoXtremeRacer.SMyCarStickerMirroring", {
            "IsUse_0": flag(False), "IsMainMirroring_0": flag(False), "PairedIndex_0": _plain("IntProperty", "Int", 0)}, True)}}}}


def _on_window(name: str, slot: int) -> dict:
    index = f"Index{slot}"
    return {"key": {"Enum": f"EWindowStickerIndex::{index}"}, "value": {"Struct": {"Struct": {
        "StickerId_0": _plain("NameProperty", "Name", name), "Index_0": _enum("EWindowStickerIndex", index)}}}}


def window_stickers(car) -> dict[int, str]:
    """place on the windows -> sticker. The game writes "None" on the empty ones."""
    found = {int(e["key"]["Enum"].rsplit("Index", 1)[-1]): _inner(e)["StickerId_0"]["Name"] for e in _map(car, "WindowStickers_0")}
    return {slot: name for slot, name in found.items() if name != "None"}


def set_window_stickers(car, stickers: dict[int, str]) -> None:
    """All the places at once, as the game does."""
    car.s["WindowStickers_0"]["Map"][:] = [_on_window(stickers.get(i) or "None", i) for i in range(WINDOW_SLOTS)] if stickers else []


def add_window_sticker(car, name: str) -> bool:
    """On the first free place of the window. False when there is none."""
    now, places = window_stickers(car), window_places(car.code)
    slot = next((i for i in range(WINDOW_SLOTS) if i not in now and (not places or i in places)), None)
    if slot is None:
        return False
    set_window_stickers(car, now | {slot: name})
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
# name: (sides, logos on each side, rows they can be split into, the usual one first). The body holds 40, whatever the design.
DESIGNS = {"ten": (("left", "right"), 10, (1, 2, 3, 4)), "twenty": (("left", "right"), 20, (2, 3, 4)),
           "one": (("left",), 20, (2, 3, 4)), "forty": (("left",), 40, (4,)), "stack": (("left",), 20, ())}
# Height of each row in cm. They stay on the doors, between the wheels of any car.
ROWS = {1: (36.0,), 2: (43.0, 29.0), 3: (50.0, 36.0, 22.0), 4: (64.0, 50.0, 36.0, 22.0)}
STEP = 14.0


@functools.lru_cache(maxsize=1)
def logo_sheet() -> dict:
    """What is in ``img/logos.webp``: cell size, columns, the ids in order, and the team of each team logo."""
    with open(os.path.join(os.path.dirname(__file__), "logos.json"), encoding="utf-8") as f:
        return json.load(f)


def places(design: str, same: bool = False) -> int:
    """How many different logos a design can show. ``same`` repeats one side on the other."""
    sides, each, _ = DESIGNS[design]
    return 1 if design == "stack" else each if same else each * len(sides)


def rows_for(design: str, code: str = "") -> tuple:
    """The numbers of rows there is room for on this car. Empty when the design does not fit on it."""
    _, each, splits = DESIGNS[design]
    known = profile(code)
    if not known or not splits:
        return splits
    have = sorted(int(key.split("/")[1]) for key in known["side"]["logos"] if key.startswith(f"{each}/"))
    return tuple(n for n in splits if n in have) or tuple(have)


def designs_for(code: str) -> list[str]:
    return [design for design, (_, _, splits) in DESIGNS.items() if not splits or rows_for(design, code)]


def layout(design: str, logos: list[str], rows: int = 0, same: bool = False, code: str = "", side: str = "left") -> list[tuple]:
    """[(logo, side, along, height)] of a design. Logos repeat, in order, when there are fewer of them than places.
    Each row starts at the front of the car, so one side is the mirror of the other.
    ``code``: the car, for the free bodywork measured on it. ``side``: for the designs that only use one."""
    sides, each, splits = DESIGNS[design]
    sides = sides if len(sides) > 1 else (side,)
    known = (profile(code) or {}).get("side")
    if design == "stack":
        along, up = known["stack"] if known else (0.0, 22.0)
        return [(logos[0], side, along if side == "left" else -along, up)] * each
    splits = rows_for(design, code)
    rows = rows if rows in splits else splits[0]
    free = known["logos"][f"{each}/{rows}"] if known else (0.0, STEP, ROWS[rows])
    spots, (middle, step, heights) = ([], free) if len(free) == 3 else (free, (0.0, 0.0, ()))
    for r, height in enumerate(heights):
        columns = each // rows + (r < each % rows)
        spots += [((c - (columns - 1) / 2) * step, height) for c in range(columns)]
    return [(logos[(i + (0 if same else s * each)) % len(logos)], side, along + middle if side == "left" else -along - middle, up)
            for s, side in enumerate(sides) for i, (along, up) in enumerate(spots)]


def lined_up(car) -> dict | None:
    """The logos on the sides of the car, to change them, or None when there are none: {"design": "own" when they are not in one
    of the arrangements, "rows", "side", "places": [(side, along, height)], "logos": {place: logo}, "turned": {place: upside down},
    "same": both sides alike, "layers": the ones they are on}."""
    found, layers, names = [], [], set(logo_sheet()["names"])
    for e in sorted(_map(car, "BodyStickers_0"), key=lambda e: e["key"]["Int"]):
        v = _inner(e)
        name, side = v["StickerId_0"]["Name"], {1: "left", 3: "right"}.get(v["PositionType_0"]["Int"])
        at, size, angle = v["UserPosition_0"]["Struct"]["Vector"], v["UserScale_0"]["Struct"]["Vector"], v["UserRotationAngle_0"]["Float"] % 360
        turned = abs(angle - 180) < 1
        if side and name in names and max(abs(size["z"] - SMALLEST), abs(size["y"] - SMALLEST)) < .002 and (turned or min(angle, 360 - angle) < 1):
            found.append((name, side, at["z"], SIDE_HEIGHT - at["y"], turned))
            layers.append(e["key"]["Int"])
    if not found:
        return None
    best = _arrangement(car.code, found) if len({f[4] for f in found}) == 1 else None
    if best:
        turned = dict.fromkeys(range(len(best["places"])), found[0][4])
    else:
        best = {"design": "own", "rows": 0, "side": "left", "same": False, "places": [f[1:4] for f in found], "logos": {i: f[0] for i, f in enumerate(found)}}
        turned = {i: f[4] for i, f in enumerate(found)}
    return best | {"layers": layers, "turned": turned}


def _arrangement(code: str, found: list) -> dict | None:
    """Which design every one of the logos is a part of. Both sides alike wins, and then the design with fewer places."""
    best = None
    for design in designs_for(code):
        sides, each, _ = DESIGNS[design]
        for rows in rows_for(design, code) or (0,):
            for side in ("left",) if len(sides) > 1 else ("left", "right"):
                for known in (code, ""):                     # "": the places from before each car was measured
                    places = [s[1:] for s in layout(design, ["x"], rows, False, known, side)]
                    options = [(places, False)]
                    if len(sides) > 1:                       # up to 1.0.13 both sides ran from left to right
                        left = places[:each]
                        middle = (min(a for _, a, _ in left) + max(a for _, a, _ in left)) / 2
                        options.append(([*left, *(("right", a - 2 * middle, up) for _, a, up in left)], True))
                    for tried, old in options:
                        if design == "stack":
                            one = len(found) > 1 and len({f[0] for f in found}) == 1 and all(_in_places([f], tried) for f in found)
                            logos, same = {i: found[0][0] for i in range(len(found))} if one else {}, False
                        else:
                            logos = _in_places(found, tried)
                            same = len(sides) > 1 and all(logos.get(i) == logos.get(i + each) for i in range(each))
                        if len(logos) < len(found) or old and not same:
                            continue
                        if not best or (same, -len(places)) > (best["same"], -len(best["places"])):
                            best = {"design": design, "rows": rows, "side": side, "places": places, "logos": logos, "same": same}
    return best


def _in_places(found, places) -> dict[int, str]:
    """{place: logo} of the ones that are in one of the places."""
    logos: dict = {}
    for name, where, along, up, _ in found:
        i = next((i for i, (side, a, u) in enumerate(places) if side == where and abs(a - along) < .6 and abs(u - up) < .6 and i not in logos), None)
        if i is not None:
            logos[i] = name
    return logos


def add_logos(car, spots: list[tuple], down=False, replace=()) -> bool:
    """Put logos on the body. False, and nothing changed, when they do not fit in the layers the game has for it.
    ``down``: upside down, for all of them or one by one. ``replace``: True to take off every vinyl that is there, or the layers of the ones to take off."""
    vinyls = car.s["BodyStickers_0"]["Map"]
    kept = [] if replace is True else [e for e in vinyls if e["key"]["Int"] not in (replace or ())]
    taken = {e["key"]["Int"] for e in kept} | {_inner(e)["Layer_0"]["Int"] for e in kept}
    free = [i for i in range(BODY_SLOTS) if i not in taken]
    if len(spots) > len(free):
        return False
    turned = [down] * len(spots) if isinstance(down, bool) else down
    vinyls[:] = [*kept, *(_vinyl(name, i, side, along, SIDE_HEIGHT - height, turn) for i, (name, side, along, height), turn in zip(free, spots, turned))]
    return True


# ---------- brand stickers ----------
@functools.lru_cache(maxsize=1)
def brands() -> dict:
    """What is in ``img/brands.webp``. "body": [id, brand, takes a color, box of the drawing (left, top, right, bottom, 0 to 1)],
    in cells twice as wide as tall; then "glass": [id, brand], four times as wide as tall."""
    with open(os.path.join(os.path.dirname(__file__), "brands.json"), encoding="utf-8") as f:
        return json.load(f)


@functools.lru_cache(maxsize=1)
def body_brands() -> dict:
    return {row[0]: row for row in brands()["body"]}


@functools.lru_cache(maxsize=1)
def glass_brands() -> dict:
    return {row[0]: row for row in brands()["glass"]}


@functools.lru_cache(maxsize=1)
def _shapes() -> dict:
    with open(os.path.join(os.path.dirname(__file__), "car_shapes.json"), encoding="utf-8") as f:
        return json.load(f)


def shape(code: str) -> dict:
    """Measures of the car in cm, from the game's models. ``hood``: (rear end, front end, half the width, height at the front, at the rear),
    counted from the middle of the car. ``seen``: where the hood comes out from under the windshield, in the center and near the edges. ``belt``: under the side windows. ``sill``: over the side skirt. ``arch``: from the middle to the wheel openings."""
    found, spec = _shapes().get(code, {}), car_specs.get(code) or {}
    axle = spec.get("wheelbase", 2500) / 20
    return {"hood": found.get("hood"), "seen": found.get("seen"), "belt": found.get("belt", 72.0), "sill": found.get("sill", 25.0), "axle": axle, "arch": axle - 37.0,
            "tail": max(spec.get("length", 4400) / 20, axle + 50.0), "length": spec.get("length", 4400) / 20}


@functools.lru_cache(maxsize=1)
def _profiles() -> dict:
    with open(os.path.join(os.path.dirname(__file__), "sticker_places.json"), encoding="utf-8") as f:
        return json.load(f)


def profile(code: str) -> dict | None:
    """Where this car takes stickers, measured on the game's models: bare bodywork, clear of windows, wheel openings, handles, door gaps,
    lamps and vents, whatever body parts are fitted. None for the cars of the opponents, whose look the game does not let anyone change.

    "side", with "along" to the rear and heights over the road: "door": the grid of stickers of one size on the front door, (rows, columns, middle and height
    of the first one of the bottom row, width, height, step along, step up, and the line of the row when it is not the bottom one); "stack": one spot; "logos": {"how many/rows": (middle, step, [height of each row]),
    or every spot, when they have to go around something}.
    "hood", for each hood (N, A, B, C), in cm down the picture the game projects: "center": (middle, width, [(from, to)]);
    "sides": (width, (from, to), (outer edge at the start, at the end)). Vents and creases are not avoided on the hood.
    "from" and "line": how far ahead of the middle of the car the hood is, every 10 cm."""
    return _profiles().get(code)


def fitted(car) -> dict[str, str]:
    """body part -> N, A, B or C."""
    kinds = {e["key"]["Enum"].rsplit("::", 1)[-1]: _inner(e)["EquipType_0"]["Enum"].rsplit("::", 1)[-1] for e in _map(car, "DressUpInfo_0")}
    return {part: kinds.get(part, "")[:1] if kinds.get(part) in ("A", "B", "C") else "N" for part in ("FrontBumper", "RearBumper", "SideSkirt", "Bonnet", "RearSpoiler", "Muffler")}


def hood_place(code: str, kind: str = "N") -> dict | None:
    hoods = (profile(code) or {}).get("hood") or {}
    return hoods.get(kind) or hoods.get("N")


def wing_place(code: str, kind: str = "N") -> dict | None:
    """Free areas of this exact spoiler (N, A, B or C). No fallback to N: another spoiler has its own shape and material."""
    return ((profile(code) or {}).get("wing") or {}).get(kind)


def _wing_base(code: str, face: str, kind: str) -> tuple[float, float, float]:
    x, z = wing_place(code, kind)["middle"]
    return tuple(a + b + c for a, b, c in zip((x, 0.0, z), _WING_GARAGE, _WING_BASE[face]))


def wing_status(code: str, kind: str = "N") -> str:
    """'ok', 'material' (no decal shader on this spoiler), 'small' (too small for a sticker) or 'none'."""
    if wing_place(code, kind):
        return "ok"
    return ((profile(code) or {}).get("wing_why") or {}).get(kind) or "none"


def window_places(code: str) -> dict[int, tuple]:
    """place in the save -> (window, across, up, width, height) in cm. Empty when the game's files have none for this car."""
    return {i: tuple(p) for i, p in enumerate(_shapes().get(code, {}).get("glass", [])) if p}


# zone: {design: (how many logos it can have, the usual number)}. On the doors the number is for each side.
BRAND_DESIGNS = {"doors": {"both": (range(5, 9), 8), "column": (range(2, 6), 5), "row": (range(2, 5), 4)},
                 "hood": {"center": (range(2, 6), 4), "sides": (range(2, 6), 4)},
                 "wing": {"single": (range(1, 2), 1), "row": (range(2, 6), 3), "with_sides": (range(1, 6), 3), "endplates": (range(1, 2), 1)}}
def brand_designs(code: str, zone: str, hood: str = "N") -> dict:
    """The designs of BRAND_DESIGNS there is room for. For ``zone == "wing"``, ``hood`` is the fitted spoiler (N/A/B/C)."""
    if zone == "wing":
        wp = wing_place(code, hood)
        if not wp:
            return {}
        has_blade = bool(wp.get("top") or wp.get("rear"))
        has_sides = bool(wp.get("left") and wp.get("right"))
        allow = {*(("single", "row") if has_blade else ()), *(("with_sides",) if has_blade and has_sides else ()), *(("endplates",) if not has_blade and has_sides else ())}
        return {k: v for k, v in BRAND_DESIGNS["wing"].items() if k in allow}
    if zone == "doors":                      # small doors take a row or a column less
        rows, columns = _door_grid(code)[:2]
        return {"both": (range(max(2, rows + columns - 4), rows + columns), rows + columns - 1),
                "column": (range(2, rows + 1), rows), "row": (range(2, columns + 1), columns)}
    return dict(BRAND_DESIGNS[zone])


_ZONES = {"doors": (1, 3), "hood": (5, 6, 7, 8), "wing": (9, 10, 11, 12)}


def _wing_point(face: str, rect, along: float, down: float) -> tuple[float, float, float]:
    cx, cy, cz = rect[:3]
    right, dv, _ = _WING_AXES[face]
    return (cx + along * right[0] + down * dv[0], cy + along * right[1] + down * dv[1], cz + along * right[2] + down * dv[2])


def _wing_blade(wp: dict) -> tuple[str, list] | tuple[None, None]:
    if wp.get("top"):
        return "wing_top", wp["top"]
    if wp.get("rear"):
        return "wing_rear", wp["rear"]
    return None, None


def _on_wing(code: str, design: str, first, second, kind: str = "N") -> list[tuple]:
    """[(name, face, x3d, y3d, z3d, scale)] on the rear wing."""
    wp = wing_place(code, kind)
    if not wp:
        return []
    out = []
    face, blade = _wing_blade(wp)
    if design in ("single", "row", "with_sides") and blade:
        w, h = blade[3], blade[4]
        n = len(first)
        gap = min(2.0, w * 0.03) if n > 1 else 0.0
        sw = (w - gap * (n - 1)) / n
        for i, name in enumerate(first):
            u = -w / 2 + i * (sw + gap) + sw / 2
            a_s, d_s, sc = _fit(name, u, 0.0, sw, h)
            x, y, z = _wing_point(face, blade, a_s, d_s)
            out.append((name, face, x, y, z, sc))
    if design in ("with_sides", "endplates") and wp.get("left") and wp.get("right"):
        for side_key, wface, nm in (("left", "wing_left", first[0]), ("right", "wing_right", second[0])):
            rect = wp[side_key]
            a_s, d_s, sc = _fit(nm, 0.0, 0.0, rect[3], rect[4])
            x, y, z = _wing_point(wface, rect, a_s, d_s)
            out.append((nm, wface, x, y, z, sc))
    return out


def wing_logo_max(code: str, kind: str = "N") -> int:
    """Maximum number of 10 cm logos (0 to 10) that fit in a single row on this spoiler's blade."""
    wp = wing_place(code, kind)
    if not wp:
        return 0
    _, blade = _wing_blade(wp)
    if not blade or blade[4] < 9.8:
        return 0
    w = blade[3]
    return min(WING_SLOTS, max(0, int((w + 0.2) // 10.0)))


def wing_logo_layout(code: str, logos: list[str], count: int, kind: str = "N") -> list[tuple]:
    """[(name, face, x3d, y3d, z3d, scale)] for ``count`` 10 cm logos centered in one row on the spoiler blade."""
    wp = wing_place(code, kind)
    if not wp or count <= 0:
        return []
    face, blade = _wing_blade(wp)
    if not blade:
        return []
    w = blade[3]
    step = min(14.0, (w - 9.8) / max(1, count - 1)) if count > 1 else 0.0
    out = []
    for i in range(count):
        along = (i - (count - 1) / 2) * step
        x, y, z = _wing_point(face, blade, along, 0.0)
        out.append((logos[i % len(logos)], face, x, y, z, SMALLEST))
    return out


def add_wing_logos(car, spots: list[tuple], down: bool = False, replace: bool = False) -> bool:
    """Put logos on the rear wing (layers 40 to 49). False, and nothing changed, when they do not fit."""
    vinyls = car.s["RearWingStickers_0"]["Map"]
    kept = [] if replace else vinyls
    taken = {e["key"]["Int"] for e in kept} | {_inner(e)["Layer_0"]["Int"] for e in kept}
    free = [i for i in range(WING_FIRST, WING_FIRST + WING_SLOTS) if i not in taken]
    if len(spots) > len(free):
        return False
    kind = fitted(car)["RearSpoiler"]
    vinyls[:] = [*kept, *(_vinyl(name, layer, face, 0.0, 0.0, down, scale, (1024, 1024), wing=(_wing_base(car.code, face, kind), (x, y, z)))
                          for layer, (name, face, x, y, z, scale) in zip(free, spots))]
    return True


def _box(name: str) -> tuple:
    """(left, top, width, height) of the drawing in cm, at scale 1, from the middle of the sticker."""
    left, top, right, bottom = body_brands()[name][3:]
    return (left - .5) * VINYL_CM, (top - .5) * VINYL_CM / 2, (right - left) * VINYL_CM, (bottom - top) * VINYL_CM / 2


def _fit(name: str, along: float, down: float, width: float, height: float) -> tuple:
    """(along, down, scale) that centers the drawing on a spot, as large as it fits. The game's editor goes down to SMALLEST."""
    left, top, w, h = _box(name)
    scale = max(SMALLEST, min(width / w, height / h))
    return along - (left + w / 2) * scale, down - (top + h / 2) * scale, scale


def _stack(names, along: float, top: float, bottom: float, width: float, narrow: float = 1.0, tallest: float = 1.7) -> list[tuple]:
    """Logos one under the other, all of the same width. ``narrow``: width of the last one, compared to the first."""
    n, span = len(names), bottom - top
    gap = .16 * span / n if n > 1 else 0.0
    ratio = [_box(name)[2] / _box(name)[3] for name in names]
    widths = lambda w: [w * (1 + (narrow - 1) * i / max(1, n - 1)) for i in range(n)]
    heights = lambda w: [min(x / r, tallest * span / n) for x, r in zip(widths(w), ratio)]
    while sum(heights(width)) + gap * (n - 1) > span:
        width *= .98
    tall = heights(width)
    space = min(gap * 1.6, (span - sum(tall)) / max(1, n - 1))
    y, out = (top + bottom - sum(tall) - space * (n - 1)) / 2, []
    for name, w, h in zip(names, widths(width), tall):
        out.append((name, *_fit(name, along, y + h / 2, w, h)))
        y += h + space
    return out


def _share(names: int, bands) -> list[int]:
    """How many of the names go in each stretch, so that all of them have about the same room."""
    counts = [0] * len(bands)
    for _ in range(names):
        i = max(range(len(bands)), key=lambda i: (bands[i][1] - bands[i][0]) / (counts[i] + 1))
        counts[i] += 1
    return counts


def _spread(names, bands, along: float, width: float, narrow: float = 1.0, tallest: float = 1.7) -> list[tuple]:
    """As ``_stack``, over the free stretches [(top, bottom)], all with the same size."""
    n, counts = len(names), _share(len(names), bands)
    each = min((b - a) / c for (a, b), c in zip(bands, counts) if c)
    gap, ratio = .16 * each, [_box(name)[2] / _box(name)[3] for name in names]
    widths = lambda w: [w * (1 + (narrow - 1) * i / max(1, n - 1)) for i in range(n)]
    heights = lambda w: [min(x / r, tallest * each) for x, r in zip(widths(w), ratio)]
    groups, i = [], 0
    for band, c in zip(bands, counts):
        if c:
            groups.append((band, range(i, i + c)))
        i += c
    fits = lambda tall: all(sum(tall[i] for i in g) + gap * (len(g) - 1) <= b - a for (a, b), g in groups)
    while not fits(heights(width)):
        width *= .98
    wide, tall, out = widths(width), heights(width), []
    for (a, b), g in groups:
        used = sum(tall[i] for i in g)
        space = min(gap * 1.6, (b - a - used) / max(1, len(g) - 1))
        y = (a + b - used - space * (len(g) - 1)) / 2
        for i in g:
            out.append((names[i], *_fit(names[i], along, y + tall[i] / 2, wide[i], tall[i])))
            y += tall[i] + space
    return out


def _door_grid(code: str) -> tuple:
    """The grid of the front door, as in ``profile``. Cars that were not measured use the one of the car they are made from."""
    known = profile(code) or profile("XZU402" if code == "OtTRUCK" else re.split(r"(?:Cu|Ep)[A-Z]", code)[0])
    if known:
        return tuple(known["side"]["door"])
    s = shape(code)
    front, low, high = -s["arch"] + 24, s["sill"] + 4, s["belt"] - 6
    step = (high - low) / 5
    return 5, 4, front + 11, low + step * .42, 22.0, step * .83, 25.0, step


def row_on_top(code: str) -> bool:
    """The row of brands goes under the window instead of along the bottom of the door."""
    return len(_door_grid(code)) > 8


def _doors(code: str, design: str, names) -> list[tuple]:
    """(name, along, height, scale) on one side, all in places of the same size: a column by the front line of the door, from the top,
    and a row along the bottom. Here "along" is counted to the rear."""
    rows, columns, x, z, width, height, along, up, *line = _door_grid(code)
    line = line[0] if line else 0            # the truck has its row at the top: the wheel is under the door
    tall = {"row": 0, "column": len(names)}.get(design, len(names) - columns)         # how many go over the bottom row
    if design == "column":
        spots = [(0, rows - 1 - i) for i in range(tall)]
    elif line:
        spots = [(0, line - i) for i in range(tall + 1)] + [(i, line) for i in range(1, len(names) - tall)]
    else:
        spots = [(0, i) for i in range(tall, 0, -1)] + [(i, 0) for i in range(len(names) - tall)]
    out = [(name, *_fit(name, x + i * along, -(z + j * up), width, height)) for name, (i, j) in zip(names, spots)]
    return [(name, x, -down, scale) for name, x, down, scale in out]


def _ahead(place: dict, below: float) -> float:
    """From cm down the picture the game projects on the hood to cm ahead of the middle of the car."""
    line, at = place["line"], max(0.0, (below - place["from"]) / 10)
    i = min(int(at), len(line) - 2)
    return line[i] + (line[i + 1] - line[i]) * (at - i)


def _below(place: dict, ahead: float) -> float:
    low, high = place["from"], place["from"] + 10 * (len(place["line"]) - 1)
    for _ in range(30):
        middle = (low + high) / 2
        low, high = (middle, high) if _ahead(place, middle) < ahead else (low, middle)
    return (low + high) / 2


def _on_hood(code: str, design: str, names, side: int = 0, kind: str = "N") -> list[tuple]:
    """(name, along, cm ahead of the middle of the car, scale). ``side``: -1 or 1 for the edges."""
    place = hood_place(code, kind)
    if place:
        if design == "center":
            middle, width, bands = place[design]
            spots = _spread(names, bands, middle, width, .62, 1.15)
        else:                                # along the edge of the hood, each drawing up against it
            width, (top, bottom), (start, end) = place[design]
            spots, each = [], (bottom - top) / len(names)
            for i, name in enumerate(names):
                left, _, wide, _ = _box(name)
                _, down, scale = _fit(name, 0.0, top + each * (i + .5), width, min(each * .84, width * .5))
                edge = start + (end - start) * (i + .5) / len(names)
                spots.append((name, edge - (left + wide) * scale if side > 0 else -edge - left * scale, down, scale))
        return [(name, along, _ahead(place, below), scale) for name, along, below, scale in spots]
    s = shape(code)
    front, half = s["hood"][1:3]
    back = s["seen"][design == "sides"]
    top, bottom = back + .1 * (front - back), front - (.16 if design == "center" else .24) * (front - back)
    if design == "center":
        return _stack(names, 0.0, top, bottom, 1.15 * half, .62, 1.15)
    return _stack(names, side * .6 * half, top + 2, bottom, .46 * half, .9, 1.1)


def brand_layout(code: str, zone: str, design: str, first, second=None, hood: str = "N") -> list[tuple]:
    """[(name, place, along, up, scale)], in the order of the names. ``first`` goes on the left side of the car and ``second`` on the right one, or the same on both.
    ``up`` is the height above the road on the doors, and cm ahead of the middle of the car on the hood. ``hood``: which one is fitted (or spoiler for ``zone == "wing"``).
    When ``zone == "wing"``, returns [(name, face, x3d, y3d, z3d, scale)]."""
    second = first if second is None else second
    if zone == "wing":
        return _on_wing(code, design, first, second, hood)
    if zone == "doors":                      # what runs to the rear goes to the right on the left side, and to the left on the right one
        out = [(name, "left", along, up, scale) for name, along, up, scale in _doors(code, design, first)]
        for name, along, up, scale in _doors(code, design, second):
            shift = (_box(name)[0] * 2 + _box(name)[2]) * scale        # the drawing is not in the middle of the sticker
            out.append((name, "right", -along - shift, up, scale))
        return out
    if design == "center":
        return [(name, "hood", *rest) for name, *rest in _on_hood(code, design, first, 0, hood)]
    return [(name, "hood", *rest) for names, side in ((first, 1), (second, -1)) for name, *rest in _on_hood(code, design, names, side, hood)]


def _brands_on(car, zone: str) -> list:
    key = "RearWingStickers_0" if zone == "wing" else "BodyStickers_0"
    return [e for e in _map(car, key) if _inner(e)["StickerId_0"]["Name"] in body_brands() and _inner(e)["PositionType_0"]["Int"] in _ZONES[zone]]


def brand_count(car, zone: str) -> int:
    return len(_brands_on(car, zone))


def _linear(color: str) -> tuple:
    """#rrggbb as the linear light the game stores."""
    values = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in values)


def _shown_color(value: dict) -> str:
    """The linear light the game stores, as #rrggbb."""
    out = []
    for key in "rgb":
        v = max(0.0, min(1.0, value.get(key, 1.0)))
        out.append(round(255 * (v * 12.92 if v <= .0031308 else 1.055 * v ** (1 / 2.4) - .055)))
    return "#{:02x}{:02x}{:02x}".format(*out)


def _hood_height(code: str, ahead: float) -> float:
    back, front, _, low, high = shape(code)["hood"]
    return high - (high - low) * .5 * max(0.0, (ahead - back) / (front - back))


def body_stickers(car, known) -> tuple[list[tuple], int]:
    """([(name, place, along, up, width, color, turned)] in the order they were put on, how many cannot be told).
    ``up`` is the height over the road, or cm ahead of the middle of the car on the hood. ``known(name)``: whether there is a picture."""
    out, missing = [], 0
    kinds = {kind: place for place, (kind, *_) in _PLACES.items()}
    hood = hood_place(car.code, fitted(car)["Bonnet"])
    for e in sorted(_map(car, "BodyStickers_0"), key=lambda e: _inner(e)["Layer_0"]["Int"]):
        v = _inner(e)
        name, place = v["StickerId_0"]["Name"], kinds.get(v["PositionType_0"]["Int"])
        at, size, turn = (v[k]["Struct"][kind] for k, kind in (("UserPosition_0", "Vector"), ("UserScale_0", "Vector"), ("CameraMoveRotation_0", "Rotator")))
        angle = v["UserRotationAngle_0"]["Float"] % 360
        seen = _PLACES[place][2] if place else ()
        if not place or not known(name) or min(angle, abs(angle - 180), 360 - angle) > 1 or any(abs(a - b) > 1 for a, b in zip(turn.values(), seen)) and (place != "right" or any(turn.values())) \
                or place == "hood" and not shape(car.code)["hood"]:
            missing += 1
            continue
        up = SIDE_HEIGHT - at["y"]
        if place == "hood" and hood:
            up = _ahead(hood, at["y"])
        elif place == "hood":
            up = 100.0
            for _ in range(4):
                up = (at["y"] - (_hood_height(car.code, up) - HOOD_BASE[1]) * HOOD_LEAN[1]) / HOOD_LEAN[0] + HOOD_BASE[0]
        width = size["z"] * (VINYL_CM if name in body_brands() else 2 * VINYL_CM)
        out.append((name, place, round(at["z"], 2), round(up, 2), round(width, 3),
                    _shown_color(v["Color_0"]["Struct"]["LinearColor"]), abs(angle - 180) <= 1))
    return out, missing


def wing_stickers(car, known) -> tuple[list[tuple], int]:
    """([(name, face, x3d, y3d, z3d, width, color, turned)] in layer order, how many cannot be told)."""
    out, missing = [], 0
    kinds = {kind: face for face, (kind, *_) in _WING_PLACES.items()}
    areas = wing_place(car.code, fitted(car)["RearSpoiler"]) or {}
    for e in sorted(_map(car, "RearWingStickers_0"), key=lambda e: _inner(e)["Layer_0"]["Int"]):
        v = _inner(e)
        name, face = v["StickerId_0"]["Name"], kinds.get(v["PositionType_0"]["Int"])
        if not face or not known(name):
            missing += 1
            continue
        angle, turn = v["UserRotationAngle_0"]["Float"] % 360, v["CameraMoveRotation_0"]["Struct"]["Rotator"]
        if min(angle, abs(angle - 180), 360 - angle) > 1 or any(abs((turn[k] - b + 180) % 360 - 180) > 1 for k, b in zip("xyz", _WING_PLACES[face][2])):
            missing += 1
            continue
        at, moved, size = (v[k] if k else v["Transform_0"]["Struct"]["Struct"]["Translation_0"] for k in ("", "UserPosition_0", "UserScale_0"))
        at, moved, size = (tuple(p["Struct"]["Vector"][k] for k in "xyz") for p in (at, moved, size))
        right, below, into = _WING_AXES[face]
        spot = [at[i] - moved[i] + moved[0] * into[i] + moved[1] * below[i] + moved[2] * right[i] for i in range(3)]
        area = areas.get(face.removeprefix("wing_")) or (areas.get("top") if face == "wing_rear" else None)
        if area:                             # the picture falls on the wing along the line of sight, whatever the depth it starts from
            deep = sum((area[i] - spot[i]) * into[i] for i in range(3))
            spot = [spot[i] + deep * into[i] for i in range(3)]
        width = size[2] * (VINYL_CM if name in body_brands() else 2 * VINYL_CM)
        out.append((name, face, *(round(p, 2) for p in spot), round(width, 3),
                    _shown_color(v["Color_0"]["Struct"]["LinearColor"]), abs(angle - 180) <= 1))
    return out, missing


def add_brands(car, zone: str, spots, color: str | None = None, replace: bool = True, clear: bool = False) -> bool:
    """Put brand stickers on. ``replace`` takes off the ones already there, ``clear`` takes off every vinyl of that map.
    False, and nothing changed, when they do not fit in the layers the game has for that map."""
    is_wing = zone == "wing"
    vinyls = car.s["RearWingStickers_0" if is_wing else "BodyStickers_0"]["Map"]
    old = _brands_on(car, zone) if replace else []
    kept = [] if clear else [e for e in vinyls if not any(e is o for o in old)]
    taken = {e["key"]["Int"] for e in kept} | {_inner(e)["Layer_0"]["Int"] for e in kept}
    first, slots = (WING_FIRST, WING_SLOTS) if is_wing else (0, BODY_SLOTS)
    free = [i for i in range(first, first + slots) if i not in taken]
    if len(spots) > len(free):
        return False
    if is_wing:
        kind = fitted(car)["RearSpoiler"]
        new = [_vinyl(name, layer, face, 0.0, 0.0, False, scale, (512, 256),
                      _linear(color) if color and body_brands()[name][2] else (1.0, 1.0, 1.0), (_wing_base(car.code, face, kind), (x, y, z)))
               for layer, (name, face, x, y, z, scale) in zip(free, spots)]
        vinyls[:] = [*kept, *new]
        return True
    new, hood = [], hood_place(car.code, fitted(car)["Bonnet"])
    for layer, (name, place, along, up, scale) in zip(free, spots):
        if place == "hood" and hood:
            below = _below(hood, up)
        elif place == "hood":                # from the point of the hood to the plane above it
            below = (up - HOOD_BASE[0]) * HOOD_LEAN[0] + (_hood_height(car.code, up) - HOOD_BASE[1]) * HOOD_LEAN[1]
        else:
            below = SIDE_HEIGHT - up
        tint = _linear(color) if color and body_brands()[name][2] else (1.0, 1.0, 1.0)
        new.append(_vinyl(name, layer, place, along, below, False, scale, (512, 256), tint))
    vinyls[:] = [*kept, *new]
    return True


def recolor_brands(car, zone: str, color: str) -> None:
    """Another color for the brand stickers already there. The ones with colors of their own stay as they are."""
    for e in _brands_on(car, zone):
        v = _inner(e)
        if body_brands()[v["StickerId_0"]["Name"]][2]:
            v["Color_0"]["Struct"]["LinearColor"].update(zip("rgb", _linear(color)))


def brand_pick() -> list[str]:
    """Logos to start from: one of each brand, those that take a color first."""
    seen, out = set(), []
    for name, brand, *_ in sorted(brands()["body"], key=lambda r: not r[2]):
        if brand not in seen:
            seen.add(brand)
            out.append(name)
    return out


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


def paint_for(source, code: str) -> dict | None:
    """The paint of a car as another model can have it. None when it cannot."""
    choice = car_colors.read(source)
    if source.code == code:
        return choice
    main, sub = car_colors.look(source.code, choice)
    if main is None or not car_colors.allows_custom(code):
        return None
    return car_colors.own(code, main, (sub or main) if car_colors.two_tone(code) else None)


def _copy_paint(source, car) -> list[str]:
    choice = paint_for(source, car.code)
    if choice is None:
        return ["paint"]
    for field, value in car_colors.fields(choice).items():
        car.set(field, value)
    return []


def _fits(car, side: str, limits: dict) -> bool:
    """Whether its rim and tire can go as they are to a car of the same model: sizes the game or an older version left, not just any."""
    inch, width, aspect = (car.get(f"tire:{side}:{field}") for field in ("Inchi_0", "Width_0", "AspectRatio_0"))
    return (inch in tire_limits.inch_options(limits) and .85 * limits["width"] <= width <= tire_limits.width_options(limits)[-1]
            and abs(aspect - tire_limits.aspect_for(limits, width, inch)) <= 10)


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
        if source.code == car.code and _fits(source, side, limits):
            for field in ("Inchi_0", "Width_0", "AspectRatio_0", "Pulling_0"):
                car.set(f"tire:{side}:{field}", source.get(f"tire:{side}:{field}"))
            low, high = tire_limits.rotor_range(limits, source.get(f"tire:{side}:Inchi_0"))
            car.set(f"disc:{side}:RotorScale_0", max(low, min(high, car.get(f"disc:{side}:RotorScale_0"))))
            continue
        inch = _nearest([i for i in tire_limits.inch_options(limits) if i in WHEEL_INCHES or name == "Normal"], source.get(f"tire:{side}:Inchi_0"))
        width = _nearest(tire_limits.width_options(limits), source.get(f"tire:{side}:Width_0"))
        if inch is None:
            continue
        _set_rim(car, side, limits, inch, width)
        car.set(f"tire:{side}:Pulling_0", source.get(f"tire:{side}:Pulling_0"))
    return missing


def _copy_stickers(source, car) -> list[str]:
    """On another model the vinyls are fitted to its bodywork, see ``look_fit``."""
    from . import look_fit
    kinds, notes, left_out = fitted(car), [], 0
    body, wing = look_fit.carry(source, car.code, kinds), look_fit.carry_wing(source, car.code, kinds["RearSpoiler"])
    places = window_places(car.code)
    glass = [e for e in _map(source, "WindowStickers_0")]
    there = [e for e in glass if source.code == car.code or not places or _inner(e)["StickerId_0"]["Name"] == "None" or int(e["key"]["Enum"].rsplit("Index", 1)[-1]) in places]
    for key, found, window in (("BodyStickers_0", body.entries, False), ("RearWingStickers_0", wing.entries, False), ("WindowStickers_0", there, True)):
        kept = [e for e in found if accepts(car.code, _inner(e)["StickerId_0"]["Name"], window)]
        car.s[key] = copy.deepcopy(source.s[key])
        car.s[key]["Map"] = copy.deepcopy(kept)
        left_out += len(found) - len(kept)
    for word, n in (("stickers", left_out), ("roof", body.roof), ("bare", body.bare), ("place", body.left_out - body.roof - body.bare + len(glass) - len(there)), ("wing", wing.left_out)):
        if n:
            notes.append(f"{word}:{n}")
    return notes


def _copy_neon(source, car) -> list[str]:
    for place, (kind, color) in neon(source).items():
        if kind or neon(car)[place][0]:
            set_neon(car, [place], kind, color)
    return []


def _copy_aura(source, car) -> list[str]:
    if car.has("aura") and source.has("aura"):
        car.set("aura", source.get("aura"))
    return []


def _copy_parts(source, car) -> list[str]:
    """Bumpers, skirts, hood, wing and muffler: each model has its own."""
    if source.code != car.code:
        return ["parts"] if any(kind != "N" for kind in fitted(source).values()) else []
    theirs = {e["key"]["Enum"]: _inner(e) for e in _map(source, "DressUpInfo_0")}
    for e in _map(car, "DressUpInfo_0"):
        info, new = _inner(e), theirs.get(e["key"]["Enum"])
        if new:
            kind, owned = new["EquipType_0"]["Enum"], info["HaveTypes_0"]["Array"]["Base"]["Enum"]
            info["EquipType_0"]["Enum"] = kind
            if kind not in owned and not kind.endswith("::Normal"):
                owned.append(kind)
    return []


COPIES = {"parts": _copy_parts, "paint": _copy_paint, "wheels": _copy_wheels, "neon": _copy_neon, "aura": _copy_aura, "stickers": _copy_stickers}


def copy_look(source, car, parts) -> list[str]:
    """Give a car the look of another one. Returns what could not go along: "paint", "wheels", "parts", or, with how many,
    "stickers:3" (not taken by the game on this maker), "roof:1" and "bare:1" (no paint where they would go), "place:2" (no good place for them)
    and "wing:1"."""
    return [note for part in COPIES if part in parts for note in COPIES[part](source, car)]
