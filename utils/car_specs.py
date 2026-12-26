"""Spec sheet of every car, taken from the game's own data (``car_specs.json``)."""

from __future__ import annotations

import functools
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


@functools.lru_cache(maxsize=1)
def _locked() -> dict:
    with open(os.path.join(os.path.dirname(__file__), "locked_cars.json"), encoding="utf-8") as f:
        return json.load(f)


# the settings of a car in the order of the game (ECarSetting), with the values every car starts from
_START = {"LSDFrontInitialTorque": 5, "LSDFrontRatio": 5, "LSDRearInitialTorque": 5, "LSDRearRatio": 5, "LSDCenterInitialTorque": 5, "LSDCenterRatio": 5,
          "CamberFront": 0, "CamberRear": 0, "ToeFront": 0, "ToeRear": 0, "SpringFront": 0, "SpringRear": 0, "DumperFront": 0, "DumperRear": 0,
          "DumperBalanceFront": 50, "DumperBalanceRear": 50, "StabilizerFront": 0, "StabilizerRear": 0, "RideHeightFront": 0, "RideHeightRear": 0,
          "Downforce": 0, "TorqueBalane": 50, "BrakeBalaneFront": 0, "BrakeBalaneRear": 0, "TractionControl": 0, "ABS": 1, "OffsetFront": 0, "OffsetRear": 0,
          "LSDTypeFront": 0, "LSDTypeRear": 0, "TCS": 1, "Num": 0}


def original_settings(code: str) -> dict | None:
    """Settings a car the game keeps locked comes with, and the tire stretch as "stretch". None for the other cars.
    Follows the game's "Create Default Setting Info": the drive decides which differentials there are."""
    own, spec = _locked().get(code), get(code)
    if not own or not spec:
        return None
    out = dict(_START)
    for key, field in (("height", "RideHeight"), ("camber", "Camber"), ("offset", "Offset")):
        out[field + "Front"], out[field + "Rear"] = own[key]
    out["TorqueBalane"] = own["rear_torque"]
    if spec["drive"] != 4:
        missing = "Rear" if spec["drive"] == 0 else "Front"
        for key in ("TorqueBalane", "LSDCenterInitialTorque", "LSDCenterRatio", f"LSD{missing}InitialTorque", f"LSD{missing}Ratio", f"LSDType{missing}"):
            del out[key]
    return out | {"stretch": own["stretch"]}


def tire(code: str, side: str) -> tuple[int, int, int] | None:
    """(width, profile, rim) of the original tires; side is 'front' or 'rear'."""
    s = get(code)
    m = re.fullmatch(r"(\d+)/(\d+) R(\d+)", s[side + "_tire"]) if s else None
    return tuple(int(x) for x in m.groups()) if m else None
