"""What the pictures of the cars show: where each view is, the wheels, the hood and the windows. All in cm.

In a view, "across" runs to the right from the middle of the car and "up" is counted from the road, or, when the car is seen from above,
from where the road would be in the picture."""

from __future__ import annotations

import functools
import json
import os
from math import cos, hypot, radians, sin

SCALE = 2.4                                  # pixels for each cm in the files
HOOD_LOOK = 48                               # degrees over the horizon, in the picture of the hood
FILE = {"left": "side", "right": "side"}     # both sides come from the same picture


@functools.lru_cache(maxsize=1)
def about() -> dict:
    with open(os.path.join(os.path.dirname(__file__), "car_views.json"), encoding="utf-8") as f:
        return json.load(f)


def file_of(code: str) -> str:
    """The car whose files these are: some opponents drive one with nothing of its own but the color."""
    return about()["cars"].get(code, {}).get("file", code)


def has_skin(code: str) -> bool:
    """A paint job of its own, already in the pictures."""
    return bool(about()["cars"].get(code, {}).get("skin"))


def view_key(code: str, view: str) -> str:
    """Which picture in the file holds ``view`` (some cars carry their own right side instead of mirroring ``side``)."""
    if view == "right" and "right" in about()["cars"].get(code, {}).get("views", ()):
        return "right"
    return FILE.get(view, view)


def has(code: str, view: str = "left") -> bool:
    return view_key(code, view) in about()["cars"].get(code, {}).get("views", ())


def glass(code: str) -> dict[int, tuple]:
    """place on the windows -> (view, across, up, width, height), in cm of the picture of that view."""
    return {i: tuple(p) for i, p in enumerate(about()["cars"].get(code, {}).get("glass", ())) if p}


def corner(code: str, view: str) -> tuple[float, float]:
    """cm at the left and at the top of the picture of a view."""
    seen = view_key(code, view)
    _, wide, _, left, top = about()["cars"][code]["views"][seen]
    return (-(left + wide / SCALE) if view == "right" and seen != "right" else left), top


def measure(code: str, view: str) -> tuple[float, float]:
    """Width and height of the picture of a view, in cm."""
    return tuple(v / SCALE for v in about()["cars"][code]["views"][view_key(code, view)][1:3])


def hood_line(code: str, ahead: float, kind: str = "N") -> tuple[float, float]:
    """Height of the hood, in cm, and how much it changes for each cm to the front. ``kind``: which hood is fitted."""
    car = about()["cars"][code]
    back, front, middle, edge = car.get("hoods", {}).get(kind) or car["hood"]
    line = [(a + b) / 2 for a, b in zip(middle, edge)]
    step = (front - back) / (len(line) - 1)
    i = max(0, min(len(line) - 2, int((ahead - back) / step)))
    slope = (line[i + 1] - line[i]) / step
    return line[i] + slope * (ahead - back - i * step), slope


def on_hood(code: str, ahead: float, kind: str = "N") -> tuple[float, float]:
    """(up in the picture of the hood, how much of its height a sticker keeps there)."""
    e = radians(HOOD_LOOK)
    z, slope = hood_line(code, ahead, kind)
    return z * cos(e) - ahead * sin(e), abs(slope * cos(e) - sin(e)) / hypot(1, slope)
