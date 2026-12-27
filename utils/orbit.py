"""Pictures of the cars from all around: every 12 degrees around the car, plus the exact rear and front, every 15 degrees from the road up,
and one from above.

They are too large to ship with the program (8 to 35 MB for each car), so each file comes from the releases of the project the first time
its car is opened, and stays in the folder of the program. Nothing about the user or the save is sent.

Axes of the car, in cm: x to the front, y to its right, z up, from the road under the middle between the axles."""

from __future__ import annotations

import array
import functools
import hashlib
import io
import itertools
import json
import os
import struct
import sys
import threading
import urllib.request
import zipfile
import zlib
from math import cos, hypot, radians, sin

from . import car_views, i18n, paths

SITE = "https://github.com/Ledzpg/shutoko-garage/releases/download/360-v1/"
FOLDER = "giro360"
PREF = "download360"
KEEP = 900_000_000                           # bytes of cars that stay in the folder: the ones not seen for longer go first
AROUND = tuple(sorted({*range(0, 360, 12), 90, 270}))        # the angles there are pictures of: 0 is the left side, 90 the rear, 270 the front
RISE, HIGHEST = 15, 75                       # degrees between the heights, and the last one before the one from above
STEP = 4                                     # cm between the points of the depths


@functools.lru_cache(maxsize=1)
def files() -> dict:
    """car -> [bytes, sha256] of its file."""
    with open(os.path.join(os.path.dirname(__file__), "orbit_files.json"), encoding="utf-8") as f:
        return json.load(f)


@functools.lru_cache(maxsize=1)
def _windows() -> dict:
    with open(os.path.join(os.path.dirname(__file__), "window_places.json"), encoding="utf-8") as f:
        return json.load(f)


def windows(code: str) -> dict[int, tuple]:
    """place on the windows -> (degrees around, degrees leaning, x, y, z, width, height)."""
    return {int(i): tuple(p) for i, p in _windows().get(code, {}).items()}


# ---------- the files ----------
def _folder() -> str:
    folder = paths.user_file(FOLDER)
    os.makedirs(folder, exist_ok=True)
    return folder


def path(code: str) -> str:
    return os.path.join(_folder(), car_views.file_of(code) + ".zip")


def offered(code: str) -> bool:
    return car_views.file_of(code) in files()


def ready(code: str) -> bool:
    try:
        return offered(code) and os.path.getsize(path(code)) == files()[car_views.file_of(code)][0]
    except OSError:
        return False


def megabytes(code: str) -> int:
    """What there is to download for a car."""
    return max(1, round(files()[car_views.file_of(code)][0] / 1e6))


def allowed() -> bool:
    """Whether the pictures may be downloaded: it can be turned off in the menu of the program."""
    return i18n.get_pref(PREF) != "off"


def allow(yes: bool) -> None:
    i18n.set_pref(PREF, "on" if yes else "off")


def _tidy(keep: str) -> None:
    """Takes away the cars not seen for longer, when the folder is over its size. Only files with the name of a car."""
    have = []
    for name in files():
        try:
            about = os.stat(os.path.join(_folder(), name + ".zip"))
            have.append((about.st_mtime, about.st_size, name))
        except OSError:
            pass
    total = sum(size for _, size, _ in have)
    for _, size, name in sorted(have):
        if total <= KEEP:
            break
        if name != keep:
            try:
                os.remove(os.path.join(_folder(), name + ".zip"))
                total -= size
            except OSError:
                pass


def fetch(code: str, progress=lambda share: None, stopped=lambda: False) -> bool:
    """Brings the file of a car, if it is not there yet. False when it cannot, as without internet, or when it was ``stopped``."""
    if ready(code):
        return True
    if not offered(code):
        return False
    name = car_views.file_of(code)
    size, digest = files()[name]
    part = None
    try:
        part = f"{path(code)}.{os.getpid()}-{threading.get_ident()}.part"
        ask = urllib.request.Request(f"{SITE}{name}.zip", headers={"User-Agent": "shutoko-garage"})
        have, check = 0, hashlib.sha256()
        with urllib.request.urlopen(ask, timeout=15) as answer, open(part, "wb") as out:
            while have <= size and not stopped():
                block = answer.read(1 << 17)
                if not block:
                    break
                out.write(block)
                check.update(block)
                have += len(block)
                progress(min(1.0, have / size))
        if have != size or check.hexdigest() != digest:
            return False
        os.replace(part, path(code))
        _tidy(name)
        return True
    except Exception:                        # it is an extra: the views that ship with the program are still there
        return False
    finally:
        if part and os.path.exists(part):
            try:
                os.remove(part)
            except OSError:
                pass


# ---------- the angles ----------
def key(around: int, up: int) -> str:
    return "a000_e90" if up >= 90 else f"a{around % 360:03d}_e{up:02d}"


def snap(around: float, up: float) -> tuple[int, int]:
    """The closest angles there is a picture of."""
    return min(AROUND, key=lambda a: abs((a - around + 180) % 360 - 180)), 90 if up > (HIGHEST + 90) / 2 else max(0, min(HIGHEST, round(up / RISE) * RISE))


def beside(around: int, steps: int) -> int:
    """The angle that comes ``steps`` pictures after one of them."""
    return AROUND[(AROUND.index(around) + steps) % len(AROUND)]


def axes(around: float, up: float) -> tuple:
    """(to the right, down, into the car) of who looks. 0 degrees around is the left side, 90 the rear, 180 the right side, 270 the front."""
    a, e = radians(around), radians(up)
    ahead = -sin(a), -cos(a)
    return ((-cos(a), sin(a), 0.0), (ahead[0] * sin(e), ahead[1] * sin(e), -cos(e)), (-ahead[0] * cos(e), -ahead[1] * cos(e), -sin(e)))


# ---------- what is in a file ----------
class Car:
    """The file of a car, open."""

    def __init__(self, code: str) -> None:
        self.code, self.lock = code, threading.Lock()
        with open(path(code), "rb") as f:    # whole in memory, so that the file is never in use
            self.zip = zipfile.ZipFile(io.BytesIO(f.read()))
        self.about = json.loads(self.zip.read("info.json"))
        self.scale, self.wheels, self.views = self.about["scale"], self.about["wheels"], self.about["views"]
        try:
            os.utime(path(code))             # seen now
        except OSError:
            pass
        self.rings = {}

    def read(self, name: str) -> bytes:
        with self.lock:
            return self.zip.read(name)

    def ring(self, up: int, around: int = 0) -> tuple[float, float, float]:
        """(how far it goes to each side, highest, lowest), in cm, of all the pictures from a height: the car turns without moving away.
        From above there is a single picture, that is turned, and it takes what it needs at each angle."""
        if up == 90:
            a, one = radians(around), self.views["a000_e90"]
            long, wide = (max(abs(at), abs(at + way * n / self.scale)) for at, way, n in ((one["x0"], 1, one["size"][0]), (one["y1"], -1, one["size"][1])))
            high = long * abs(sin(a)) + wide * abs(cos(a))
            return long * abs(cos(a)) + wide * abs(sin(a)), high, -high
        if up not in self.rings:
            seen = [v for name, v in self.views.items() if name.endswith(f"_e{up:02d}")]
            shadow = 14 if up == 0 else 0
            self.rings[up] = (max(max(-v["x0"], v["x0"] + v["size"][0] / self.scale) for v in seen), max(v["y1"] for v in seen),
                              min(v["y1"] - v["size"][1] / self.scale for v in seen) - shadow)
        return self.rings[up]

    @functools.cached_property
    def reach(self) -> float:
        """The farthest corner of the picture from above."""
        wide, high, _ = self.ring(90)
        return hypot(wide, high)

    @functools.cached_property
    def ends(self) -> tuple[float, float, float]:
        """(front, rear, half the width) of the car, in cm."""
        side, top = self.views["a000_e00"], self.views["a000_e90"]
        return -side["x0"], -(side["x0"] + side["size"][0] / self.scale), top["size"][1] / self.scale / 2

    def depth(self, view: str) -> tuple:
        """(cm to the right and down of the first point, columns, rows, how far each one is, in mm)."""
        data = array.array("h", zlib.decompress(self.read(view + "_depth.bin")))
        if sys.byteorder == "big":
            data.byteswap()
        return *data[:4], data[4:]

    def cut_depths(self, view: str) -> dict:
        """part -> (columns, rows, pixels between them, how far each one is), for the parts that go through each other."""
        name = self.views[view].get("cut_depth")
        if not name:
            return {}
        data, out, at = zlib.decompress(self.read(name)), {}, 2
        for _ in range(struct.unpack_from("<H", data)[0]):
            n = data[at]
            part = data[at + 1:at + 1 + n].decode()
            wide, tall, step, _unit = struct.unpack_from("<HHBf", data, at + 1 + n)
            at += 1 + n + 9
            out[part] = wide, tall, step, data[at:at + 2 * wide * tall]
            at += 2 * wide * tall
        return out

    def order(self, view: str, parts: tuple) -> tuple:
        """The parts that show in a view, from the back to the front."""
        have = {cut[0] for cut in self.views[view].get("cuts", ())}
        parts = tuple(p for p in parts if p in have)
        front = {}                           # (a, b) -> cm2 of a in front of b
        for a, b, ab, ba in self.views[view].get("pairs", ()):
            front[a, b], front[b, a] = ab, ba
        return min(itertools.permutations(parts), key=lambda line: sum(front.get(two, 0) for two in itertools.combinations(line, 2)))
