"""Factory colors of each car and the paint choices the game gives.

The table comes from the game's files. Its names are mostly Japanese and the game never shows them, so the
English names here are our own translation. A paint choice is a dict::

    {"factory": 3, "main": None, "sub": None}                          a factory color, by its number
    {"factory": None, "main": ("#0065cc", 0.7, 0.0), "sub": None}      own color: (color, metallic, matte)
"""

from __future__ import annotations

import functools
import json
import os
from typing import NamedTuple

_PATH = os.path.join(os.path.dirname(__file__), "car_colors.json")
SLOTS = {"main": "MainColor_0", "sub": "SubColor_0"}
SHADES = 6                 # the palette comes in groups of six shades of the same color


class Color(NamedTuple):
    id: int
    name: str
    main: str
    sub: str | None = None


@functools.lru_cache(maxsize=1)
def _data() -> dict:
    with open(_PATH, encoding="utf-8") as f:
        return json.load(f)


def palette() -> list[str]:
    """The game's ready-made custom colors."""
    return _data()["palette"]


def factory(code: str) -> list[Color]:
    """Factory colors in the order of the game's screen. Empty for cars with a fixed look."""
    return [Color(*c) for c in _data()["cars"].get(code, ())]


def find(code: str, color_id) -> Color | None:
    return next((c for c in factory(code) if c.id == color_id), None)


def allows_custom(code: str) -> bool:
    return code in _data()["cars"] and code not in _data()["factory_only"]


def two_tone(code: str) -> bool:
    return any(c.sub and c.sub != c.main for c in factory(code))


def first_choice(code: str) -> dict:
    """The color of the car's picture, or the only look of a rival's car."""
    colors = factory(code)
    return {"factory": _data()["picture"].get(code, colors[0].id if colors else 0), "main": None, "sub": None}


def own(code: str, main, sub=None, base=None) -> dict:
    """An own color. Two-tone cars always get a second one, taken from the factory color it starts from."""
    if sub is None and two_tone(code):
        start = find(code, base) or next(c for c in factory(code) if c.sub)
        sub = (start.sub or start.main, 0.0, 0.0)
    return {"factory": None, "main": tuple(main), "sub": tuple(sub) if sub else None}


def look(code: str, choice: dict):
    """(main, sub) as (color, metallic, matte), to draw the choice. None when the color is not known."""
    if choice["factory"] is None:
        return choice["main"], choice["sub"]
    c = find(code, choice["factory"])
    if c is None:
        return None, None
    # the game's table has no metallic value for factory colors; the name says it
    metal = .55 if any(w in c.name for w in ("Metallic", "Mica", "Pearl", "Silver", "Flake")) and "White" not in c.name else 0.0
    matte = 1.0 if "Matte" in c.name else 0.0
    return (c.main, metal, matte), (c.sub, 0.0, 0.0) if c.sub and c.sub != c.main else None


def read(car) -> dict:
    """The paint choice stored in a car."""
    if car.get("paint:IsGenuine_0"):
        return {"factory": car.get("paint:MainBodyColor_0"), "main": None, "sub": None}
    slots = {k: tuple(car.get(f"paint:{s}:{key}") for key in ("Color_0", "Color_Metal_0", "Color_Mat_0"))
             if car.get(f"paint:{s}:IsEnable_0") or k == "main" else None for k, s in SLOTS.items()}
    return {"factory": None, **slots}


def fields(choice: dict) -> dict:
    """The values to write in a car, the way the game writes them."""
    stock = choice["factory"] is not None
    out = {"paint:IsGenuine_0": stock, "paint:MainBodyColor_0": choice["factory"] if stock else -1, "paint:SubBodyColor_0": -1}
    for key, slot in SLOTS.items():
        paint = None if stock else choice[key]
        color, metal, matte = paint or ("#ffffff", 0.0, 0.0)
        out |= {f"paint:{slot}:IsEnable_0": paint is not None, f"paint:{slot}:Color_0": color,
                f"paint:{slot}:Color_Metal_0": float(metal), f"paint:{slot}:Color_Mat_0": float(matte)}
    return out
