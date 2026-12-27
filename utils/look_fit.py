"""Vinyls of any kind, wherever the player put them, and how to carry a whole design over to another car.

The game projects every vinyl along a straight line onto the body, and it only shows on paint. ``paint_areas.json`` says, for each car
and set of body parts, where the paint is on each plane the game projects on, in cells of 2 cm. A design goes over in groups: the vinyls
of a plane move together while that works, and split into smaller groups, never through vinyls that overlap, when it does not. A place is
good when each vinyl shows on the new car at least as much as it showed on the old one."""

from __future__ import annotations

import base64
import copy
import functools
import json
import os
import zlib
from math import cos, hypot, radians, sin
from typing import NamedTuple

from . import car_looks, car_views

CELL = 2                                     # cm
TILT = 3.5432                                # degrees the game's camera looks down from, before its own rotation
FACE = {"left": (-1.0, 0.0), "right": (1.0, 0.0), "front": (0.0, -1.0), "rear": (0.0, 1.0)}      # to the right of who looks: (x, y)
PLANES = ("left", "right", "front", "rear", "top")
SMALLEST = car_looks.SMALLEST


def _dot(a, b) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _axes(plane: str) -> tuple:
    """(to the right, down, into the car) of a plane, in the axes of the car: x to the front, y to its right, z up."""
    if plane == "top":
        return (0.0, 1.0, 0.0), (-1.0, 0.0, 0.0), (0.0, 0.0, -1.0)
    x, y = FACE[plane]
    s, c = sin(radians(TILT)), cos(radians(TILT))
    ahead = (y, -x)                          # level, into the car
    return (x, y, 0.0), (-ahead[0] * s, -ahead[1] * s, -c), (ahead[0] * c, ahead[1] * c, -s)


AXES = {plane: _axes(plane) for plane in PLANES}


@functools.lru_cache(maxsize=1)
def _data() -> dict:
    with open(os.path.join(os.path.dirname(__file__), "paint_areas.json"), encoding="utf-8") as f:
        out = json.load(f)
    return out | {code: out[car_views.file_of(code)] for code in car_views.about()["cars"] if code not in out and car_views.file_of(code) in out}


@functools.lru_cache(maxsize=1)
def vinyls() -> dict:
    """id -> [width, height, takes a color, how full each of 8 x 8 parts is, place in ``img/vinyls.webp``]."""
    with open(os.path.join(os.path.dirname(__file__), "vinyls.json"), encoding="utf-8") as f:
        return json.load(f)


def measured(code: str) -> bool:
    return code in _data()


class Area:
    """The paint of a car on one plane, for the body parts that are fitted."""

    def __init__(self, code: str, plane: str, kinds: dict) -> None:
        self.mirrored = plane == "right"     # both sides are taken as equal
        about = _data()[code]["left" if self.mirrored else plane]
        self.left, self.top, self.wide, self.tall = about["at"]
        self.marks_u, self.marks_v = about["u"], about["v"]
        grids = {k: zlib.decompress(base64.b85decode(v)) for k, v in about["cells"].items()}
        pick = lambda part: grids.get(kinds.get(part, "N"), grids["N"])
        if plane == "front":
            hood = round((self.marks_v[1] + (self.marks_v[2] - self.marks_v[1]) / 3 - self.top) / CELL) * self.wide
            self.cells = pick("Bonnet")[:hood] + pick("FrontBumper")[hood:]
        elif plane == "rear":
            self.cells = pick("RearBumper")
        elif plane == "top":                 # the hood, up to the windshield, and the rear part
            cut = max(0, min(self.tall, round((self.marks_v[2] - self.top) / CELL))) * self.wide
            nose = max(0, min(self.tall, round((self.marks_v[0] + 24 - self.top) / CELL))) * self.wide
            self.cells = pick("FrontBumper")[:nose] + pick("Bonnet")[nose:cut] + pick("RearBumper")[cut:]
        else:
            a, b = (max(0, min(self.wide, round(((self.marks_u[i] + self.marks_u[i + 1]) / 2 - self.left) / CELL))) for i in (1, 3))
            one, two, three = pick("FrontBumper"), pick("SideSkirt"), pick("RearBumper")
            rows = range(0, self.wide * self.tall, self.wide)
            self.cells = b"".join(one[r:r + a] + two[r + a:r + b] + three[r + b:r + self.wide] for r in rows)

        hoods = about.get("hood")            # where the hood starts, for every 4 cm across; some cars have it in one piece with the body
        self.hood = hoods and (hoods["at"], hoods.get(kinds.get("Bonnet", "N"), hoods["N"]))

    def on_hood(self, u: float, v: float) -> bool:
        """Behind the gap between the bumper and the hood."""
        column = int((u - self.hood[0]) // 4)
        edge = self.hood[1][column] if 0 <= column < len(self.hood[1]) else None
        return edge is not None and v >= edge + 1

    def at(self, u: float, v: float) -> int:
        """0: nothing, 1: paint, 2: glass, 3: something else."""
        x, y = int(((-u if self.mirrored else u) - self.left) // CELL), int((v - self.top) // CELL)
        what = self.cells[y * self.wide + x] if 0 <= x < self.wide and 0 <= y < self.tall else 0
        return 1 if what == 4 else what

    def steep(self, u: float, v: float) -> bool:
        """Paint so slanted that the picture, thrown on it like by a projector, comes out more than 1.6 times as long."""
        x, y = int(((-u if self.mirrored else u) - self.left) // CELL), int((v - self.top) // CELL)
        return 0 <= x < self.wide and 0 <= y < self.tall and self.cells[y * self.wide + x] == 4


def height(code: str, x: float) -> float:
    """How high the car is along its middle, ``x`` cm ahead of its center."""
    line = _data()[code]["height"]
    at = min(max((-x - _data()[code]["top"]["at"][1]) / 5 - .5, 0.0), len(line) - 1.001)
    return line[int(at)] + (line[int(at) + 1] - line[int(at)]) * (at - int(at))


# ---------- reading ----------
class Vinyl(NamedTuple):
    entry: dict
    name: str
    plane: str
    u: float                                 # its middle on the plane, in cm to the right and down
    v: float
    right: tuple                             # which way its picture runs, on the plane
    down: tuple
    wide: float
    tall: float
    flip: bool

    @property
    def area(self) -> float:
        return self.wide * self.tall


def _get(info: dict, key: str) -> tuple:
    return tuple(info[key]["Struct"]["Vector"][k] for k in "xyz")


def _camera(info: dict) -> tuple | None:
    """(to the right, down, into the car) of the view a vinyl was put on from."""
    turn = info["CameraMoveRotation_0"]["Struct"]["Rotator"]
    if abs(turn.get("x", 0.0)) > .5:
        return None
    yaw = turn["y"]
    if info["PositionType_0"]["Int"] == 3 and abs(yaw) < 1:            # up to 1.0.13 this program wrote the right side as seen from the left
        yaw = 180.0
    up, around = radians(turn["z"] + TILT), radians(yaw)
    ahead = (-sin(around), cos(around))      # from the left side of the car, level
    into = (ahead[0] * cos(up), ahead[1] * cos(up), -sin(up))
    right = (-ahead[1], ahead[0], 0.0)
    down = (-ahead[0] * sin(up), -ahead[1] * sin(up), -cos(up))
    return right, down, into


def _spun(q: dict) -> tuple:
    """Where the picture of a vinyl runs: (to the right, down), as directions in the car."""
    x, y, z, w = (q[k] for k in "xyzw")
    n = (x * x + y * y + z * z + w * w) ** .5 or 1.0
    x, y, z, w = x / n, y / n, z / n, w / n
    return ((2 * (x * z + y * w), 2 * (y * z - x * w), 1 - 2 * (x * x + y * y)), (2 * (x * y - z * w), 1 - 2 * (x * x + z * z), 2 * (y * z + x * w)))


def plane_of(into) -> str | None:
    if into[2] < -.75:
        return "top"
    plane = max(FACE, key=lambda p: _dot(AXES[p][2], into))
    return plane if _dot(AXES[plane][2], into) > .85 else None


def _surface(code: str, plane: str, point, into) -> tuple:
    """Where the line of sight through a point meets the car, more or less."""
    if plane == "top":
        x, y, z = point
        for _ in range(6):
            t = (height(code, x) - point[2]) / into[2]
            x, y = point[0] + t * into[0], point[1] + t * into[1]
        return x, y, point[2] + t * into[2]
    i, far = (1, -80.0 if plane == "left" else 80.0) if plane in ("left", "right") else (0, _data()[code]["ends"][plane == "rear"])
    t = (far - point[i]) / into[i]
    return tuple(p + t * d for p, d in zip(point, into))


def read(car) -> tuple[list[Vinyl], int]:
    """The vinyls of the body, from the lowest layer to the highest, and how many are somewhere that cannot be told."""
    out, lost = [], 0
    for e in sorted(car_looks._map(car, "BodyStickers_0"), key=lambda e: car_looks._inner(e)["Layer_0"]["Int"]):
        one = locate(car.code, e)
        if one:
            out.append(one)
        else:
            lost += 1
    return out, lost


def locate(code: str, entry: dict) -> Vinyl | None:
    info = car_looks._inner(entry)
    name, camera = info["StickerId_0"]["Name"], _camera(info)
    about, plane = vinyls().get(name), camera and plane_of(camera[2])
    if not about or not plane or not measured(code):
        return None
    form = info["Transform_0"]["Struct"]["Struct"]
    moved, spot, size = _get(info, "UserPosition_0"), _get(form, "Translation_0"), _get(form, "Scale3D_0")
    point = tuple(s - m + moved[0] * i + moved[1] * d + moved[2] * r for s, m, r, d, i in zip(spot, moved, *camera))
    hit = _surface(code, plane, point, camera[2])
    right, down, _ = AXES[plane]
    across, below = _spun(form["Rotation_0"]["Struct"]["Quat"])
    flat = lambda way: (lambda a, b: (a / (hypot(a, b) or 1), b / (hypot(a, b) or 1)))(_dot(way, right), _dot(way, down))
    return Vinyl(entry, name, plane, _dot(hit, right), _dot(hit, down), flat(across), flat(below),
                 abs(size[2]) * car_looks.VINYL_CM, abs(size[1]) * car_looks.VINYL_CM, bool(info["IsReverse_0"]["Bool"]))


@functools.lru_cache(maxsize=1200)
def _dots(name: str, small: bool, flip: bool) -> tuple:
    """Points of the drawing, from -0.5 to 0.5 of its size."""
    full = [int(c, 16) for c in vinyls()[name][3]]
    if small:                                # 4 x 4 are enough
        full = [max(full[(2 * j + b) * 8 + 2 * i + a] for a in (0, 1) for b in (0, 1)) for j in range(4) for i in range(4)]
    n = 4 if small else 8
    least = max(2, max(full) * .3)
    dots = [((i + .5) / n - .5, (j + .5) / n - .5) for j in range(n) for i in range(n) if full[j * n + i] >= least]
    return tuple((-x if flip else x, y) for x, y in dots) or ((0.0, 0.0),)


def _points(one: Vinyl) -> list[tuple]:
    """The drawing as points on the plane, from the middle of the vinyl."""
    (a, b), (c, d), w, h = one.right, one.down, one.wide, one.tall
    return [(x * w * a + y * h * c, x * w * b + y * h * d) for x, y in _dots(one.name, max(w, h) < 8, one.flip)]


def _shown(area: Area, points, u: float, v: float) -> float:
    return sum(area.at(u + x, v + y) == 1 for x, y in points) / len(points)


# ---------- carrying a design over ----------
def _along(marks, new, at: float) -> float:
    """From a place between the landmarks of one car to the same place between those of another one."""
    if at <= marks[0]:
        return new[0] + at - marks[0]
    for a, b, c, d in zip(marks, marks[1:], new, new[1:]):
        if at <= b:
            return c + (d - c) * (at - a) / (b - a) if b - a > 1 else c
    return new[-1] + at - marks[-1]


def _half(one: Vinyl) -> tuple[float, float]:
    return (abs(one.right[0]) * one.wide + abs(one.down[0]) * one.tall) / 2, (abs(one.right[1]) * one.wide + abs(one.down[1]) * one.tall) / 2


def _box(group) -> tuple:
    boxes = [(o.u - a, o.v - b, o.u + a, o.v + b) for o in group for a, b in (_half(o),)]
    return min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)


def _split(group: list, gap: float) -> list[list]:
    """Groups of vinyls that are less than ``gap`` cm from each other."""
    left, out = list(group), []
    while left:
        now, todo = [], [left.pop(0)]
        while todo:
            one = todo.pop()
            now.append(one)
            a, b = _half(one)
            near = [o for o in left if abs(o.u - one.u) < a + _half(o)[0] + gap and abs(o.v - one.v) < b + _half(o)[1] + gap]
            left = [o for o in left if not any(o is n for n in near)]
            todo += near
        out.append(now)
    return out


@functools.lru_cache(maxsize=2)
def _tries(reach: int = 25) -> list[tuple]:
    """(cost, across, down, size), the closest to the original first."""
    out = []
    for size in (1.0, .92, .84, .76, .68, .6):
        steps = int(reach / 2.5)
        for i in range(-steps, steps + 1):
            for j in range(-steps, steps + 1):
                far = hypot(i, j) * 2.5
                if far <= reach:
                    out.append((far + (1 - size) * 70, i * 2.5, j * 2.5, size))
    return sorted(out)


_STRIPES = ("ShapeSquare", "ShapeOblong", "ShapeParallelogram", "Line", "Gradation", "Pattern")


def _stripe(one: Vinyl) -> int | None:
    """0 or 1 for a long band that runs along or across the car: its ends can follow the panels of the other one."""
    a, b = _half(one)
    straight = abs(one.right[0]) > .998 or abs(one.right[1]) > .998
    if not straight or not one.name.startswith(_STRIPES) or max(a, b) < 25 or max(a, b) < 4 * min(a, b):
        return None
    return int(b > a)


class _Placed(NamedTuple):
    one: Vinyl
    u: float
    v: float
    wide: float                              # how many times larger, across and down the plane
    tall: float


def _covers(a: _Placed, x: float, y: float) -> bool:
    x, y = (x - a.u) / a.wide, (y - a.v) / a.tall
    return abs(x * a.one.right[0] + y * a.one.right[1]) < a.one.wide / 2 and abs(x * a.one.down[0] + y * a.one.down[1]) < a.one.tall / 2


class _Plane:
    """The vinyls of one side, on their way from one car to another."""

    def __init__(self, plane: str, source: tuple, target: tuple) -> None:
        self.plane = plane
        self.old, self.new = Area(source[0], plane, source[1]), Area(target[0], plane, target[1])
        sign = -1 if self.old.mirrored else 1
        order = lambda marks: [sign * m for m in marks][::sign]
        self.u, self.v = (order(self.old.marks_u), order(self.new.marks_u)), (self.old.marks_v, self.new.marks_v)
        span = lambda marks, a, b: max(1.0, abs(marks[b] - marks[a]))
        (a, b), (c, d) = self.u, self.v
        if plane in ("left", "right"):       # between the wheels, from the sill to the window
            self.scale, self.whole = min(span(b, 2, 3) / span(a, 2, 3), span(d, 1, 2) / span(c, 1, 2)), span(b, 0, -1) / span(a, 0, -1)
        elif plane == "top":
            self.scale = self.whole = min(span(b, 0, -1) / span(a, 0, -1), span(d, 0, -1) / span(c, 0, -1))
        else:
            self.scale = self.whole = min(span(b, 0, -1) / span(a, 0, -1), span(d, 1, 2) / span(c, 1, 2))
        self.placed, self.dropped, self.had = [], [], {}
        self.slanted = {}                    # how much of each vinyl is on slanted paint on the first car
        self.on_hood = set()                 # the ones that do not run over the gap to the bumper, and should not on the other car

    def points(self, one: Vinyl) -> tuple:
        if id(one.entry) not in self.had:
            points = _points(one)
            self.had[id(one.entry)] = points, _shown(self.old, points, one.u, one.v)
            self.slanted[id(one.entry)] = sum(self.old.steep(one.u + a, one.v + b) for a, b in points) / len(points)
            if self.old.hood and self.new.hood and one.v < self.old.marks_v[1] and _stripe(one) is None:
                if sum(self.old.on_hood(one.u + a, one.v + b) for a, b in points) >= .95 * len(points):
                    self.on_hood.add(id(one.entry))
        return self.had[id(one.entry)]

    def stretched(self, one: Vinyl, u: float, v: float, wide: float, tall: float) -> bool:
        """Whether it would come out stretched there, when it is not on the first car."""
        points, _ = self.points(one)
        return _stripe(one) is None and sum(self.new.steep(u + a * wide, v + b * tall) for a, b in points) / len(points) > self.slanted[id(one.entry)] + .25

    def carry(self, group: list) -> None:
        for gap in (1e9, 14.0, 4.0, -.5):
            parts = _split(group, gap)
            if len(parts) > 1:
                for part in sorted(parts, key=lambda p: -sum(o.area for o in p)):
                    self.carry(part)
                return
            # seen from above, the hood, the roof and the trunk only move together when it is by a little.
            # Bands that run over all of them always do
            apart = self.plane == "top" and gap > 14 and len(_split(group, 14.0)) > 1 and not any(_stripe(o) is not None for o in group)
            if self.settle(group, False, most=5.0 if apart else 1e9):
                return
        self.settle(group, True)

    def settle(self, group: list, last: bool, reach: int = 25, most: float = 1e9) -> bool:
        left, top, right, bottom = _box(group)
        u, v = (left + right) / 2, (top + bottom) / 2
        to = _along(*self.u, u), _along(*self.v, v)
        size = self.whole if right - left > .6 * abs(self.u[0][-1] - self.u[0][0]) else self.scale
        size = max(.5, min(1.6, size))
        smallest = min(min(_get(car_looks._inner(o.entry), "UserScale_0")[1:], key=abs) for o in group)
        floor = SMALLEST / max(abs(smallest), 1e-3)                    # the game's editor stops there
        many, best = len(group) > 1, None
        order = sorted(group, key=lambda o: (-self.points(o)[1], -o.area))
        whole = sum(o.area for o in group)
        fixed = floor * size > size and not many
        seen = set()
        banded = any(_stripe(o) is not None for o in group)            # keeping bands in line comes first
        bands = {}
        for one in group:                    # (middle, times as long) of the bands, on the other car
            way = _stripe(one)
            if way is not None:
                marks, middle, half = (self.u, self.v)[way], (one.u, one.v)[way], _half(one)[way]
                a, b = _along(*marks, middle - half), _along(*marks, middle + half)
                if .4 * size <= (b - a) / half / 2 <= 2.4 * size:
                    bands[id(one)] = way, (a + b) / 2 - to[way], (b - a) / half / 2 / size
        for cost, du, dv, less in _tries(reach):
            if cost > most:
                break
            if banded and self.plane == "top" and abs(du) > 2.5:
                continue                     # out of line with the ones on the other panels
            s = size * less
            real = max(s, min(floor, 1.0)) if fixed or not many else s
            if many and s < floor:
                real = max(s, min(1.0, floor))
            if (du, dv, round(real, 3)) in seen:
                continue
            seen.add((du, dv, round(real, 3)))
            if reach > 25 and (to[1] + dv > self.v[1][1]) != (v > self.v[0][1]):
                continue                     # from the bumper to the roof is too far
            miss = 0.0
            spots = []
            for i, one in enumerate(order):
                points, had = self.points(one)
                x, y, wide, tall = to[0] + du + (one.u - u) * real, to[1] + dv + (one.v - v) * real, real, real
                if id(one) in bands:
                    way, middle, longer = bands[id(one)]
                    if way:
                        y, tall = to[1] + dv + middle * less, real * longer
                    else:
                        x, wide = to[0] + du + middle * less, real * longer
                hood = id(one.entry) in self.on_hood and not banded
                now = sum(self.new.at(x + a * wide, y + b * tall) == 1 and (not hood or self.new.on_hood(x + a * wide, y + b * tall))
                          for a, b in points) / len(points)
                lack = had - now - (.02 if had > .97 else .07)
                if self.stretched(one, x, y, wide, tall):
                    lack = max(lack, .4)
                if lack > 0:
                    if not last:
                        break
                    miss += lack * one.area / whole
                    if best and miss * 200 + cost >= best[0]:
                        break
                spots.append(_Placed(one, x, y, wide, tall))
            if len(spots) < len(order) or self.collides(spots):
                continue
            if not last or miss == 0:
                self.placed += spots
                return True
            if best is None or miss * 200 + cost < best[0]:
                best = miss * 200 + cost, spots
        if last:
            self.keep(best[1] if best else [], group)
        return last

    def keep(self, spots, group) -> None:
        """The best there is: the vinyls that would still fall somewhere else stay out."""
        lost = []
        for spot in spots:
            points, had = self.points(spot.one)
            now = sum(self.new.at(spot.u + a * spot.wide, spot.v + b * spot.tall) == 1 for a, b in points) / len(points)
            slack = .3 if _stripe(spot.one) is not None else .05 if had > .9 and max(spot.one.wide, spot.one.tall) < 30 else .13
            if had - now <= slack and now > .05 and not self.stretched(spot.one, spot.u, spot.v, spot.wide, spot.tall):
                self.placed.append(spot)
            else:
                lost.append(spot.one)
        lost += [] if spots else group
        for one in lost:                     # a logo that was whole may still have a place by itself
            whole, large = self.points(one)[1] >= .9, max(one.wide, one.tall)
            if whole and large <= 45 and len(group) > 1 and self.settle([one], False):
                continue
            # bumpers have large parts without paint, and the painted strip may be well above or below them
            if whole and large <= 70 and self.plane in ("front", "rear") and _stripe(one) is None and self.settle([one], False, 45):
                continue
            self.dropped.append(one)

    def unpainted(self, one: Vinyl) -> str | None:
        """ "roof" or "bare" when the place it had falls on a part the game does not put vinyls on."""
        u, v, size = _along(*self.u, one.u), _along(*self.v, one.v), max(.5, min(1.6, self.scale))
        under = [self.new.at(u + a * size, v + b * size) for a, b in self.points(one)[0]]
        if sum(what in (2, 3) for what in under) < .5 * len(under):
            return None
        return "roof" if self.plane == "top" and self.new.marks_v[2] <= v <= self.new.marks_v[3] else "bare"

    def collides(self, spots) -> bool:
        """Whether they would cover vinyls they were clear of."""
        for new in spots:
            (a, b), points = _half(new.one), self.points(new.one)[0]
            for other in self.placed:
                c, d = _half(other.one)
                if abs(new.u - other.u) >= a * new.wide + c * other.wide or abs(new.v - other.v) >= b * new.tall + d * other.tall:
                    continue
                if abs(new.one.u - other.one.u) < a + c and abs(new.one.v - other.one.v) < b + d:
                    continue                 # they already touched
                if any(_covers(other, new.u + x * new.wide, new.v + y * new.tall) for x, y in points):
                    return True
        return False


def _write(spot: _Placed, new_code: str) -> dict:
    """The vinyl on its new place, in the format of the save."""
    entry = copy.deepcopy(spot.one.entry)
    info = car_looks._inner(entry)
    form = info["Transform_0"]["Struct"]["Struct"]
    right, down, into = _camera(info)
    size = info["UserScale_0"]["Struct"]["Vector"], form["Scale3D_0"]["Struct"]["Vector"]
    level = abs(spot.one.right[0]) > .7      # a band is only longer one way, and it is straight
    for box in size:
        box["z"] *= spot.wide if level else spot.tall
        box["y"] *= spot.tall if level else spot.wide
    moved, at = info["UserPosition_0"]["Struct"]["Vector"], form["Translation_0"]["Struct"]["Vector"]
    for _ in range(8):                       # the line of sight is a little off the plane of the car
        now = locate(new_code, entry)
        du, dv = spot.u - now.u, spot.v - now.v
        if hypot(du, dv) < .01:
            break
        axes = AXES[spot.one.plane]
        way = tuple(du * r + dv * d for r, d in zip(*axes[:2]))
        for box in (moved, at):
            box["y"] += _dot(way, down)
            box["z"] += _dot(way, right)
    return entry


class Result(NamedTuple):
    entries: list
    left_out: int                            # there is no good place for them on the car
    roof: int = 0                            # of these, the ones that would go on a roof without paint
    bare: int = 0                            # and on another part without it


def carry(car, code: str, kinds: dict) -> Result:
    """The vinyls of ``car`` on another model with those body parts."""
    vinyls_on = car_looks._map(car, "BodyStickers_0")
    if car.code == code:
        return Result(copy.deepcopy(vinyls_on), 0)
    if not measured(car.code) or not measured(code):
        return Result([], len(vinyls_on))
    found, lost = read(car)
    have = car_looks.fitted(car)
    done, out, bare = [], lost, []
    for plane in PLANES:
        group = [o for o in found if o.plane == plane]
        if not group:
            continue
        work = _Plane(plane, (car.code, have), (code, kinds))
        shown = [o for o in group if work.points(o)[1] > .02]          # nobody sees the others, not even on the first car
        out += len(group) - len(shown)
        if shown:
            work.carry(shown)
        done += work.placed
        out += len(work.dropped)
        bare += filter(None, map(work.unpainted, work.dropped))
    entries = [_write(spot, code) for spot in done]
    entries.sort(key=lambda e: car_looks._inner(e)["Layer_0"]["Int"])
    unpair(entries)
    return Result(entries, out, bare.count("roof"), bare.count("bare"))


def carry_wing(car, code: str, kind: str) -> Result:
    """The vinyls of the rear wing on another one: each keeps its place within the flat part it is on."""
    vinyls_on, mine = car_looks._map(car, "RearWingStickers_0"), car_looks.fitted(car)["RearSpoiler"]
    if (car.code, mine) == (code, kind):
        return Result(copy.deepcopy(vinyls_on), 0)
    old, new = car_looks.wing_place(car.code, mine) or {}, car_looks.wing_place(code, kind) or {}
    faces = {number: face for face, (number, *_) in car_looks._WING_PLACES.items()}
    out = []
    for e in vinyls_on:
        entry = copy.deepcopy(e)
        info = car_looks._inner(entry)
        face, camera = faces.get(info["PositionType_0"]["Int"], ""), _camera(info)
        a, b = old.get(face.removeprefix("wing_")), new.get(face.removeprefix("wing_"))
        if not a or not b or not camera or info["StickerId_0"]["Name"] not in vinyls():
            continue
        form = info["Transform_0"]["Struct"]["Struct"]
        at, moved = _get(form, "Translation_0"), _get(info, "UserPosition_0")
        spot = tuple(p - m + moved[0] * i + moved[1] * d + moved[2] * r for p, m, r, d, i in zip(at, moved, *camera))
        away = tuple(p - q for p, q in zip(spot, a))
        right, down, into = car_looks._WING_AXES[face]
        size = min(b[3] / a[3], b[4] / a[4])
        smallest = min(abs(v) for v in _get(info, "UserScale_0")[1:])
        size = max(size, min(1.0, SMALLEST / max(smallest, 1e-3)))
        across, below, name = _dot(away, right) * size, _dot(away, down) * size, info["StickerId_0"]["Name"]
        scale = [abs(v) * size for v in _get(form, "Scale3D_0")]
        wide, tall = scale[2] * car_looks.VINYL_CM, scale[1] * car_looks.VINYL_CM
        if abs(across) + wide / 2 > b[3] / 2 + 3 and wide <= a[3] or abs(below) + tall / 2 > b[4] / 2 + 3 and tall <= a[4]:
            continue                         # it was not over the edge before
        point = car_looks._wing_point(face, b, across, below)
        base = car_looks._wing_base(code, face, kind)
        user = car_looks._wing_moved(face, tuple(p - q for p, q in zip(point, base)))
        info["UserPosition_0"]["Struct"]["Vector"].update(zip("xyz", user))
        form["Translation_0"]["Struct"]["Vector"].update(zip("xyz", (q + u for q, u in zip(base, user))))
        for box in (info["UserScale_0"], form["Scale3D_0"]):
            for k in "yz":
                box["Struct"]["Vector"][k] *= size
        out.append(entry)
    unpair(out)
    return Result(out, len(vinyls_on) - len(out))


def unpair(entries: list) -> None:
    """Vinyls the game mirrors from one side to the other stay a pair only while both are there, in matching places."""
    by = {e["key"]["Int"]: car_looks._inner(e) for e in entries}
    pair = lambda info: info["Mirroring_0"]["Struct"]["Struct"]
    for number, info in by.items():
        mine = pair(info)
        if not mine["IsUse_0"]["Bool"]:
            continue
        other = by.get(mine["PairedIndex_0"]["Int"])
        same = other is not None and pair(other)["IsUse_0"]["Bool"] and all(
            abs(abs(_get(info, key)[i]) - abs(_get(other, key)[i])) < .5 for key, axes in (("UserPosition_0", (1, 2)), ("UserScale_0", (1, 2))) for i in axes)
        if not same:
            for one in filter(None, (mine, other and pair(other))):
                one["IsUse_0"]["Bool"], one["IsMainMirroring_0"]["Bool"], one["PairedIndex_0"]["Int"] = False, False, 0
