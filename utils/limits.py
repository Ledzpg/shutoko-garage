"""The values the game has for each field of a car. Everything that comes from a file goes through here.

A value is taken when it is in the range or list of the game's menus, or is what this car leaves the factory with.
What is already in the save is never refused: callers only ask about what changes.
"""

from __future__ import annotations

import math

from . import auras, car_setup, car_specs, patch_constants, tire_limits
from .constants import UPGRADES_RAW_STRINGS

TUNE_KINDS = tuple(k.split("::")[-1] for k in UPGRADES_RAW_STRINGS)
PART_MAX = dict(zip(TUNE_KINDS, (9, 6, 6, 5, 5, 5, 5, 5, 5, 5, 3, 3)))
GEAR_RANGE, FINAL_RANGE = (0.5, 9.999), (2.0, 6.0)

# (label, help, field name with {} for the axle, min, max, step in the save)
SPRINGS = [
    ("Springs", "Higher leans less but feels the bumps more", "Spring", -5, 5, 1),
    ("Dampers", "Higher settles the car faster", "Dumper", -15, 15, 1),
    ("Damper balance", "Higher holds the extension more, lower the compression", "DumperBalance", 0, 100, 1),
    ("Anti-roll bar", "Softer keeps the car calmer when you brake in a corner", "Stabilizer", -5, 5, 1),
]
HEIGHT = [
    ("Ride height", "Small effect. Lower leans a little less", "RideHeight", -50, 50, 10),
    ("Camber", "The best value depends on the suspension of the car", "Camber", -100, 100, 10),
    ("Toe", "Points the wheels in (+) or out (−). 0 is the fastest", "Toe", -5, 5, 1),
    ("Wheel offset", "Mostly for the look, almost no effect on handling", "Offset", 0, 100, 10),
]
BRAKES = [("Brake balance", "Lower brakes less on that axle", "BrakeBalane", -10, 0, 1)]
DIFF = [
    ("Pre-load", "How much both wheels always pull together", "LSD{}InitialTorque", 0, 10, 1),
    ("Lock", "Higher puts more power down, but turns less", "LSD{}Ratio", 0, 10, 1),
    ("Type", "2 way also locks off the throttle", "LSDType{}", 0, 2, 1),
]

# field -> (min, max, step of the menu)
RANGE = {"set:" + (field.format(axle) if "{}" in field else field + axle): (low, high, step)
         for group in (SPRINGS, HEIGHT, BRAKES, DIFF) for _, _, field, low, high, step in group for axle in ("Front", "Rear")}
RANGE |= {"set:TorqueBalane": (0, 100, 1), "set:LSDCenterInitialTorque": (0, 10, 1), "set:LSDCenterRatio": (0, 10, 1),
          "set:TCS": (0, 1, 1), "set:ABS": (0, 1, 1)}


def _wheel(car, kind: str, side: str, key: str, value: int) -> bool:
    lim = tire_limits.get(car.code, side)
    stock = dict(zip(("Width_0", "AspectRatio_0", "Inchi_0"), car_specs.tire(car.code, side) or ()))
    if value == stock.get(key):
        return True
    if key == "Pulling_0":
        own = car_specs.original_settings(car.code) or {}
        return car_setup.PULLING_RANGE[0] <= value <= car_setup.PULLING_RANGE[1] or value in own.get("stretch", ())
    if key == "CaliperAngle_0":
        return 0 <= value <= 360
    if lim is None:                              # no data: the same room the editor gives
        low, high = {"Width_0": (135, 355), "Inchi_0": (12, 22), "AspectRatio_0": (20, 90)}.get(key, (50, 150))
        return low <= value <= high
    if key == "Width_0":
        return value in tire_limits.width_options(lim)
    if key == "Inchi_0":
        return value in tire_limits.inch_options(lim)
    inch, width = car.get(f"tire:{side}:Inchi_0"), car.get(f"tire:{side}:Width_0")
    if key == "AspectRatio_0":                   # the game computes it from the width and the rim
        return bool(width) and value == tire_limits.aspect_for(lim, width, inch)
    low, high = tire_limits.rotor_range(lim, inch)
    return low <= value <= high


def allowed(car, name: str, value) -> bool:
    """Whether the game has this value for the field. Paint and plate have their own rules (look_file, plates)."""
    kind, _, rest = name.partition(":")
    if kind in ("paint", "plate"):
        return True
    if name in ("code", "engine"):
        return isinstance(value, str) and value in patch_constants.Cars
    if name == "aura":
        return value == "None" or isinstance(value, str) and bool(auras.known(value))
    if kind == "compound":
        return value in car_setup.TIRE_TYPES
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        return False
    if name == "mileage":
        return value >= 0
    if kind == "gear" or name in ("final", "reverse"):
        low, high = FINAL_RANGE if name == "final" else GEAR_RANGE
        spec = car_specs.get(car.code) or {}
        stock = spec.get("gears", []) if kind == "gear" else [spec.get(name)]
        return low <= value <= high or any(s is not None and abs(value - s) < 1e-4 for s in stock)
    if not isinstance(value, int):
        return False
    if kind == "part":
        return 0 <= value <= PART_MAX[rest]
    if kind == "set":                            # no menu (downforce, traction control): the game leaves them at 0
        low, high = RANGE.get(name, (0, 0))[:2]
        return low <= value <= high or value == (car_specs.original_settings(car.code) or {}).get(rest)
    side, _, key = rest.partition(":")
    return _wheel(car, kind, side, key, value)


def refused(car, before=None) -> list[str]:
    """Fields of ``car`` with a value the game does not have, leaving out the ones that are as in ``before``."""
    return [n for n in car.field_names() if (before is None or car.get(n) != before.get(n)) and not allowed(car, n, car.get(n))]
