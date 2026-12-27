"""Valid wheel and tire sizes of each car, as the game's wheel screen allows them.

The numbers come from the game's car table (CDT_CarParameter)
and the rules from the game's own blueprints:

* rim (inch): from the car's stock rim + ``inch_minus`` to stock rim + ``inch_plus``, in steps of 1;
* width: from the stock width up to ``width_max``, in steps of 5 mm. Cars whose table has no maximum
  (0) are given 20 mm above stock, the value most cars have. Confirmed in the game for the KRPS13 and the FC3S:
  their Aero > Wheel screen goes from 205 to 225 mm;
* aspect ratio: not a free choice, the game keeps the stock outer radius and computes the profile from
  the chosen width and rim (truncated), so only that value is valid;
* brake rotor scale (%): from (stock rim + minus) / stock rim to (current rim + plus) / stock rim, in steps of 1.

A value already in the save that falls outside these ranges is still offered, so nothing is lost silently.
"""

from __future__ import annotations

import json
import os

_PATH = os.path.join(os.path.dirname(__file__), "tire_limits.json")
_DATA: dict | None = None
_CM_PER_INCH = 2.54
WIDTH_STEP = 5
DEFAULT_WIDTH_ROOM = 20


def _load() -> dict:
    global _DATA
    if _DATA is None:
        try:
            with open(_PATH, encoding="utf-8") as f:
                _DATA = json.load(f)
        except (OSError, ValueError):
            _DATA = {}
    return _DATA


def get(code: str | None, side: str) -> dict | None:
    """Limits of one axle ('front' or 'rear') of a car code, or None for an unknown car."""
    car = _load().get(code or "")
    return car[side] if car else None


def _with_current(values, current):
    values = list(values)
    if current is not None and current not in values:
        values.append(current)
    return sorted(values)


def width_options(lim: dict, current: int | None = None) -> list[int]:
    base = lim["width"]
    top = lim["width_max"] if lim["width_max"] > 0 else base + DEFAULT_WIDTH_ROOM
    return _with_current(range(base, max(top, base) + 1, WIDTH_STEP), current)


def inch_options(lim: dict, current: int | None = None) -> list[int]:
    return _with_current(range(lim["inch"] + lim["inch_minus"], lim["inch"] + lim["inch_plus"] + 1), current)


def stock_inch(code: str | None, side: str) -> int | None:
    """The rim the car comes with."""
    lim = get(code, side)
    return lim["inch"] if lim else None


def aspect_for(lim: dict, width: int, inch: int) -> int:
    """Profile (%) that keeps the stock outer radius for this width and rim, truncated like the game."""
    stock_radius = lim["width"] * lim["aspect"] * 0.001 + lim["inch"] * _CM_PER_INCH * 0.5
    return int((stock_radius - inch * _CM_PER_INCH * 0.5) / (width * 0.1) * 100.0)


def rotor_range(lim: dict, inch: int) -> tuple[int, int]:
    low = (lim["inch"] + lim["inch_minus"]) * 100 // lim["inch"]
    high = (inch + lim["inch_plus"]) * 100 // lim["inch"]
    return low, max(low, high)


def rotor_options(lim: dict, inch: int, current: int | None = None) -> list[int]:
    low, high = rotor_range(lim, inch)
    return _with_current(range(low, high + 1), current)
