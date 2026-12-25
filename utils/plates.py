"""Licence plate rules, taken from the game's plate screen.

A plate is a dict with the names used in the save. The kind of car decides the first digits, the plate color
and, together with the use (private or business), the letters.
"""

from __future__ import annotations

import functools
import json
import os
import random

from .i18n import tr

_PATH = os.path.join(os.path.dirname(__file__), "plate_rules.json")
NORMAL, KEI, COMPACT, SMALL_TRUCK, TRUCK = range(5)
CLASS = ("ClassNumber100_0", "ClassNumber010_0", "ClassNumber001_0")
NUMBER = ("IndividualNumber1000_0", "IndividualNumber0100_0", "IndividualNumber0010_0", "IndividualNumber0001_0")
KEYS = ("Area_0", "PlaceNameIndex_0", "PlateCategory_0") + CLASS + ("CharactorIndex_0",) + NUMBER + ("IndividualNumberHyphen_0",)
DOT = 10
_FIRST = {NORMAL: (3,), KEI: (5, 7), COMPACT: (5, 7), SMALL_TRUCK: (4, 6), TRUCK: (1,)}
_PXY = (17, 18, 19)


@functools.lru_cache(maxsize=1)
def _data() -> dict:
    with open(_PATH, encoding="utf-8") as f:
        return json.load(f)


def kind(code: str) -> int:
    return _data()["kinds"].get(code, NORMAL)


@functools.lru_cache(maxsize=1)
def areas() -> dict:
    """Name in the save -> (index, prefecture, place, prefecture and place in Japanese), in the game's order."""
    return {a[1]: (a[0], a[2], a[3], a[4], a[5]) for a in _data()["areas"]}


def area_label(area: str) -> str:
    a = areas().get(area)
    return area.replace("_", ", ") if a is None else a[2] if a[1] == a[2] else f"{a[2]}, {a[1]}"


def business(plate: dict) -> bool:
    return plate["PlateCategory_0"] in (2, 3)


def backlit(plate: dict) -> bool:
    return plate["PlateCategory_0"] in (1, 3)


def category(is_business: bool, is_backlit: bool) -> int:
    return 2 * is_business + is_backlit


def class_choices(car_kind: int) -> tuple:
    """Allowed values of the three positions of the class number."""
    return (_FIRST[car_kind], tuple(range(20)) if car_kind == NORMAL else tuple(range(10)) + _PXY, tuple(range(20)))


def number_choices(plate: dict) -> tuple:
    """Allowed values of the four digits: dots only come before the first digit, and zero never starts a number."""
    d = [plate[k] for k in NUMBER]
    digits, zero = tuple(range(1, 10)), (0,)
    out = [digits + (DOT,)]
    for i in (1, 2):
        after_dot = d[i - 1] == DOT
        out.append(digits + (DOT,) if after_dot else zero + digits)
    out.append(digits if d[2] == DOT else zero + digits)
    return tuple(out)


def letters(car_kind: int, is_business: bool) -> list[tuple[int, str]]:
    want = ("K" if car_kind == KEI else "N") + ("C" if is_business else "N")
    return [(i, a) for i, (a, where) in enumerate(_data()["letters"]) if want in where]


def letter(index: int) -> str:
    table = _data()["letters"]
    return table[index][0] if 0 <= index < len(table) else "?"


def symbol(value: int) -> str:
    """Character of a class number position."""
    table = _data()["digits"]
    return table[value] if 0 <= value < len(table) else "・" if value == 20 else " "


def digit(value: int) -> str:
    return "・" if value == DOT else str(value) if 0 <= value < 10 else " "


def class_text(plate: dict) -> str:
    return "".join(symbol(plate[k]) for k in CLASS)


def number_text(plate: dict) -> str:
    d = [digit(plate[k]) for k in NUMBER]
    return d[0] + d[1] + (" " if plate[NUMBER[0]] == DOT else "-") + d[2] + d[3]


def read(car) -> dict:
    return {k: car.get("plate:" + k) for k in KEYS}


def fields(plate: dict) -> dict:
    return {"plate:" + k: v for k, v in plate.items()}


def fix(car_kind: int, plate: dict) -> dict:
    """The closest plate the game accepts for this kind of car."""
    p = dict(plate)
    place = areas().get(p["Area_0"])
    if place is None:
        p["Area_0"], place = next(((k, a) for k, a in areas().items() if a[0] == p["PlaceNameIndex_0"]), ("Tokyo_Shinagawa", areas()["Tokyo_Shinagawa"]))
    p["PlaceNameIndex_0"] = place[0]
    if p["PlateCategory_0"] not in range(4):
        p["PlateCategory_0"] = 0
    if car_kind == KEI and p["PlateCategory_0"] == 3:
        p["PlateCategory_0"] = 2                 # the game has no backlit plate for business kei cars
    for key, allowed in zip(CLASS, class_choices(car_kind)):
        if p[key] not in allowed:
            p[key] = allowed[0]
    valid = [i for i, _ in letters(car_kind, business(p))]
    if p["CharactorIndex_0"] not in valid:
        p["CharactorIndex_0"] = valid[0]
    for i, key in enumerate(NUMBER):
        allowed = number_choices(p)[i]
        if p[key] not in allowed:
            p[key] = allowed[0]
    p["IndividualNumberHyphen_0"] = int(p[NUMBER[1]] == DOT)
    return p


def problems(car_kind: int, plate: dict) -> list[str]:
    """What the game would not accept, in words."""
    good, out = fix(car_kind, plate), []
    if any(good[k] != plate[k] for k in ("Area_0", "PlaceNameIndex_0")):
        out.append(tr("the region"))
    if good["PlateCategory_0"] != plate["PlateCategory_0"]:
        out.append(tr("the type"))
    if any(good[k] != plate[k] for k in CLASS):
        out.append(tr("the class number"))
    if good["CharactorIndex_0"] != plate["CharactorIndex_0"]:
        out.append(tr("the letter"))
    if any(good[k] != plate[k] for k in NUMBER):
        out.append(tr("the number"))
    return out


def draw(car_kind: int, area: str) -> dict:
    """A plate for a new car, with a random number."""
    pick = random.choice
    p = {"Area_0": area, "PlaceNameIndex_0": 0, "PlateCategory_0": 0, "IndividualNumberHyphen_0": 0,
         "CharactorIndex_0": pick(letters(car_kind, False))[0]}
    for key, allowed in zip(CLASS, class_choices(car_kind)):
        p[key] = pick([v for v in allowed if v < 10])
    for key in NUMBER:
        p[key] = random.randint(1, 9)
    return fix(car_kind, p)
