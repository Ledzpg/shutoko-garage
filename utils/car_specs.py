"""Spec sheet of every car, taken from the game's own data (``car_specs.json``)."""

from __future__ import annotations

import json
import os
import re

_PATH = os.path.join(os.path.dirname(__file__), "car_specs.json")
_data: dict | None = None

ENGINE = {1: "Straight 3", 2: "Straight 4", 3: "Straight 6", 4: "Flat 4 (boxer)", 6: "V6", 7: "V8", 8: "Rotary", 10: "V10"}
BODY = ("Kei car", "Convertible", "Coupe", "Hatchback", "Sedan", "Minivan", "Hardtop", "Station wagon", "SUV")
DRIVE = {0: "Front (FF)", 1: "Rear (FR)", 2: "Rear, mid engine (MR)", 4: "All wheels (4WD)"}
FRONT_SUSPENSION = ("Strut", "MacPherson", "Double wishbone", "Multi-link")
REAR_SUSPENSION = ("Strut", "MacPherson", "Double wishbone", "Torsion beam", "Rigid axle", "Wishbone", "Multi-link")
CENTER = {2: "DCCD", 3: "ACD", 4: "ATTESA E-TS"}


def get(code: str) -> dict | None:
    global _data
    if _data is None:
        try:
            with open(_PATH, encoding="utf-8") as f:
                _data = json.load(f)
        except (OSError, ValueError):
            _data = {}
    return _data.get(code)


def tire(code: str, side: str) -> tuple[int, int, int] | None:
    """(width, profile, rim) of the original tires; side is 'front' or 'rear'."""
    s = get(code)
    m = re.fullmatch(r"(\d+)/(\d+) R(\d+)", s[side + "_tire"]) if s else None
    return tuple(int(x) for x in m.groups()) if m else None
