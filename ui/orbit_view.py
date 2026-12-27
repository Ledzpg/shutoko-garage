"""The car as it is in the game, seen from any side: it turns with the mouse.

Each picture is put together like the ones of ``car_view``: the body, the parts that are fitted, the paint, the vinyls thrown on what is seen
of the car, the stickers of the windows and of the rear wing, and the wheels, all of them leaning as the car does."""

from __future__ import annotations

import io
import threading
import tkinter as tk
import zipfile
from collections import OrderedDict
from math import cos, hypot, radians, sin

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageMath, ImageStat, ImageTk

from utils import car_looks, car_views, look_fit, orbit
from utils.i18n import t, tr

from . import car_view, design_view, stickers
from .kit import Paint

Resampling = Image.Resampling
FIRST = 324, 15                              # where the car is first seen from: the front and the left side
SIDES = {"left": (0, 0), "right": (180, 0), "front": (270, 15), "rear": (90, 30), "top": (0, 90)}
FAR = 1 << 24
WORKERS = 2                                  # that make them
KEPT = 70                                    # pictures of the car that stay in memory
_dot = look_fit._dot


# ---------- one picture ----------
def _nearer(car: orbit.Car, view: str, have: tuple):
    """part -> how far each pixel of it is, for the ones of ``have`` that go through each other."""
    out = {}
    for name, (wide, tall, step, data) in car.cut_depths(view).items():
        if name in have:
            im = Image.frombytes("I", (wide, tall), data, "raw", "I;16S")
            out[name] = im.resize((wide * step, tall * step), Resampling.NEAREST)
    return out if len(out) > 1 else {}


def assemble(car: orbit.Car, view: str, k: float, parts: tuple) -> tuple:
    """(color, alpha, main paint, second paint, glass, shine, where the wheels go, rear wing, hood) at ``k`` pixels for each cm."""
    about, sheets = car.views[view], []
    for part, mode in (("color", "RGBA"), ("mask", "RGB"), ("shine", "RGBA")):
        with Image.open(io.BytesIO(car.read(f"{view}_{part}.webp"))) as im:
            sheets.append(im.convert(mode))
    color, mask, shine = sheets
    light, *_, rubber = shine.split()        # apart: a resize would take the light away where there is no tire
    shine = Image.merge("RGB", (light, rubber, light))
    wide, tall = about["size"]
    box = (0, 0, wide, tall)
    whole = color.crop(box), mask.crop(box), shine.crop(box)
    wing, hood = Image.new("L", (wide, tall)), Image.new("L", (wide, tall))
    cuts, order = {name: rest for name, *rest in about.get("cuts", ())}, car.order(view, parts)
    deep = _nearer(car, view, order)
    front = Image.new("I", (wide, tall), FAR) if deep else None
    for name in order:
        x, y, w, h, *at = cuts[name]
        at, area = tuple(at), (x, y, x + w, y + h)
        over = color.crop(area)
        clear = over.getchannel("A")
        if front:
            here = at + (at[0] + w, at[1] + h)
            mine, there = Image.new("I", (w, h), FAR), front.crop(here)
            if name in deep:
                mine.paste(deep[name].crop((0, 0, w, h)))
                mine = ImageMath.lambda_eval(lambda e: e["a"] + (e["a"] == -32768) * (FAR + 32768), a=mine)
                show = ImageMath.lambda_eval(lambda e: ((e["b"] == FAR) | (e["a"] == FAR) | (e["a"] < e["b"])) * 255, a=mine, b=there)
                clear = ImageChops.multiply(clear, show.convert("L"))
                over.putalpha(clear)
            front.paste(mine, here, clear.point(lambda v: 255 if v > 127 else 0))
        whole[0].alpha_composite(over, at)
        whole[1].paste(mask.crop(area), at, clear)
        whole[2].paste(shine.crop(area), at, clear)
        for kind, sheet in (("RS_", wing), ("BN_", hood)):
            sheet.paste(255 if name.startswith(kind) else 0, at, clear)
    size = max(1, round(wide / car.scale * k)), max(1, round(tall / car.scale * k))
    color = whole[0].convert("RGBa").resize(size, Resampling.LANCZOS, reducing_gap=2).convert("RGBA")
    mask, shine = whole[1].resize(size, Resampling.BILINEAR, reducing_gap=2), whole[2].resize(size, Resampling.BILINEAR, reducing_gap=2)
    wing, hood = (im.resize(size, Resampling.BILINEAR, reducing_gap=2) for im in (wing, hood))
    light, rubber, _ = shine.split()
    return (color.convert("RGB"), color.getchannel("A"), *mask.split(), light, rubber, wing, hood)


class Eye:
    """Where the car is looked at from, and where each point of it falls on the picture."""

    def __init__(self, around: int, up: int, corner: tuple, k: float) -> None:
        self.right, self.down, self.into = orbit.axes(around, up)
        self.corner, self.k = corner, k

    def at(self, point) -> tuple[float, float]:
        return (_dot(point, self.right) - self.corner[0]) * self.k, (_dot(point, self.down) + self.corner[1]) * self.k

    def lay(self, layer, im, point, right, down, wide: float, tall: float) -> None:
        """A flat picture, ``wide`` x ``tall`` cm, that runs along ``right`` and ``down`` in the car, with its middle on ``point``."""
        (a, b), (c, d) = ((_dot(way, self.right), _dot(way, self.down)) for way in (right, down))
        w, h, det = wide * self.k, tall * self.k, a * d - b * c
        if det < .04 or min(w, h) < 1:       # from behind, or edge on
            return
        im = im.convert("RGBa")
        small = max(2, min(im.width, round(w * hypot(a, b)))), max(2, min(im.height, round(h * hypot(c, d))))
        if small != im.size:
            im = im.resize(small, Resampling.LANCZOS, reducing_gap=2)
        x, y = self.at(point)
        ex, ey = (abs(a) * w + abs(c) * h) / 2 + 1, (abs(b) * w + abs(d) * h) / 2 + 1
        x0, y0, x1, y1 = max(0, int(x - ex)), max(0, int(y - ey)), min(layer.width, int(x + ex) + 1), min(layer.height, int(y + ey) + 1)
        if x0 >= x1 or y0 >= y1:
            return
        sx, sy, px, py = im.width / w / det, im.height / h / det, x0 - x, y0 - y
        grid = (d * sx, -c * sx, (d * px - c * py) * sx + im.width / 2, -b * sy, a * sy, (-b * px + a * py) * sy + im.height / 2)
        layer.alpha_composite(im.transform((x1 - x0, y1 - y0), Image.Transform.AFFINE, grid, Resampling.BICUBIC).convert("RGBA"), (x0, y0))


def _total(im) -> float:
    return ImageStat.Stat(im).sum[0]


def picture(car: orbit.Car, design, around: int, up: int, k: float, pieces: tuple):
    """The car from one of the angles there is a picture of, without its shadow. ``pieces``: from ``assemble``."""
    d, view, code = design.dressed, orbit.key(around, up), design.code
    color, alpha, first, second, clear, shine, rubber, wing, hood = pieces
    about = car.views[view]
    corner, size, skin = (about["x0"], about["y1"]), color.size, car_views.has_skin(code)
    eye = Eye(around, up, corner, k)
    main, sub = (("#ffffff", 0.0, 0.0), None) if skin else d.paint
    painted = ImageChops.add(first, second)
    coat = Image.composite(Image.new("RGB", size, stickers.rgb(main[0])), Image.new("RGB", size, "#ffffff"), first)
    coat.paste(stickers.rgb((sub or main)[0]), (0, 0), second)

    over = []                                # what does not go under the light of the paint: (layer, where it shows)
    if design.vinyls:
        layer = design.layer(view, size, corner, k, design_view.Seen(car.depth(view), (eye.right, eye.down, eye.into), orbit.STEP))
        shape = layer.getchannel("A")
        where = ImageChops.multiply(shape, ImageChops.subtract(painted, wing))
        if skin:
            over.append((car_view._dimmed(layer), where))
        else:
            coat.paste(layer.convert("RGB"), (0, 0), where)
            bare = ImageChops.subtract(ImageChops.subtract(hood, painted), clear)              # a hood of bare carbon
            if bare.getbbox():
                over.append((layer, ImageChops.multiply(shape, bare)))
    if d.wing and wing.getbbox():
        layer = Image.new("RGBA", size)
        for name, face, x, y, z, wide, ink, turned in d.wing:
            right, down, _ = car_looks._WING_AXES[face]
            im = stickers.image(name, ink)
            eye.lay(layer, im.rotate(180) if turned else im, (x, y, z), right, down, wide, wide * im.height / im.width)
        shape = ImageChops.multiply(layer.getchannel("A"), wing)
        on_paint = ImageChops.multiply(shape, painted)
        if _total(on_paint) >= .3 * _total(shape):
            coat.paste(layer.convert("RGB"), (0, 0), on_paint)
        else:
            over.append((layer, ImageChops.multiply(shape, ImageChops.subtract(alpha, clear))))
    out = ImageChops.multiply(color, coat)
    for layer, where in over:
        out.paste(layer.convert("RGB"), (0, 0), where)

    places = orbit.windows(code)
    on_glass = [(name, places[i]) for i, name in d.windows.items() if i in places and stickers.known(name)]
    if on_glass:
        layer = Image.new("RGBA", size)
        for name, (turn, lean, x, y, z, wide, tall) in sorted(on_glass, key=lambda g: -g[1][5]):
            a, e = radians(turn), radians(lean)
            eye.lay(layer, stickers.image(name), (x, y, z), (-sin(a), cos(a), 0.0), (-cos(a) * sin(e), -sin(a) * sin(e), -cos(e)),
                    tall if stickers.is_logo(name) else wide, tall)
        out.paste(layer.convert("RGB"), (0, 0), ImageChops.multiply(layer.getchannel("A"), clear))
    out = car_view.lit(out, shine, painted, main[2], k)

    side = -1 if eye.into[1] > 0 else 1      # the side of the car that is seen
    if abs(eye.into[1]) > .05:
        free, layer = ImageChops.multiply(ImageChops.subtract(alpha, painted), rubber), Image.new("RGBA", size)
        for (model, ink, inches), (ahead, tire, height, _, away) in zip(d.rims.values(), car.wheels):
            wide = 2 * min(inches * 1.27 + 1.3, tire - 2.5)
            im = car_view.wheel_picture(code, model, ink, max(4, round(wide * k)))
            if im is not None:
                eye.lay(layer, im, (ahead, side * away, height), (float(side), 0.0, 0.0), (0.0, 0.0, -1.0), wide, wide)
        out.paste(layer.convert("RGB"), (0, 0), ImageChops.multiply(layer.getchannel("A"), free))
    out.putalpha(alpha)
    return out


def scene(car: orbit.Car, design, around: int, up: int, k: float, pieces: tuple):
    """The car over its shadow. Every picture of a height has the same size, and the car stays in its place."""
    wide, high, low = car.ring(up, around)
    pad = round(8 * k)
    size, middle = (2 * round(wide * k) + 2 * pad, round((high - low) * k) + 2 * pad), round(wide * k) + pad
    about = car.views[orbit.key(around, up)]
    im = picture(car, design, 0 if up == 90 else around, up, k, pieces)
    if up == 90:                             # turned about the middle of the car
        reach = round(car.reach * k) + 2
        whole = Image.new("RGBA", (2 * reach, 2 * reach))
        whole.paste(im, (reach + round(about["x0"] * k), reach - round(about["y1"] * k)))
        im = whole.rotate(-around, Resampling.BICUBIC) if around else whole
        at = size[0] // 2 - im.width // 2, size[1] // 2 - im.height // 2
    else:
        at = middle + round(about["x0"] * k), pad + round((high - about["y1"]) * k)
    ground, (front, rear, half) = Image.new("L", size), car.ends
    right, down, _ = orbit.axes(around, max(up, 3))
    spots = [(x * (front if x > 0 else -rear) * .97, y * half * .9, 0.0) for x, y in ((1, .8), (.92, 1), (-.95, 1), (-1, .8), (-1, -.8), (-.95, -1), (.92, -1), (1, -.8))]
    ImageDraw.Draw(ground).polygon([(middle + _dot(p, right) * k, pad + (high + _dot(p, down)) * k) for p in spots], fill=135)
    whole = Image.new("RGBA", size, (0, 0, 0, 255))
    whole.putalpha(ground.filter(ImageFilter.GaussianBlur(max(1, 3.2 * k))))
    whole.alpha_composite(im, (max(0, at[0]), max(0, at[1])), (max(0, -at[0]), max(0, -at[1])))
    return whole


# ---------- on the screen ----------
class Turntable(Paint):
    """The car, that turns when it is dragged. ``turned(side)``: called when it turns by hand and when its pictures come. ``told()``: when ``note`` changes."""

    def __init__(self, master, turned, told) -> None:
        super().__init__(master, 800, 300, "pn", focusable=True)
        self.turned, self.told, self.design, self.car, self.note, self.ready = turned, told, None, None, "", False
        self.around, self.up, self.held = *map(float, FIRST), None
        self.lock, self.wake = threading.Condition(), None
        self.done, self.pieces, self.photo, self.shown = OrderedDict(), OrderedDict(), None, None
        self.wanted, self.version, self.workers, self.busy, self.job, self.near = None, 0, 0, set(), None, False
        self.getting = self.state = None     # the car whose file is on its way, and how it goes: a share, True or False
        self.bind("<Button-1>", self._hold)
        self.bind("<B1-Motion>", self._drag)
        self.bind("<ButtonRelease-1>", self._drop)
        self.bind("<Enter>", self._enter)
        for name, way in (("Left", (1, 0)), ("Right", (-1, 0)), ("Up", (0, 1)), ("Down", (0, -1))):
            self.bind(f"<{name}>", lambda e, way=way: self._step(*way))
        tk.Canvas.configure(self, cursor="fleur")

    # what to show
    def set(self, design) -> None:
        fresh = self.design is None or self.design.code != design.code
        with self.lock:
            self.design, self.version = design, self.version + 1
            self.done.clear()
        if fresh:
            with self.lock:
                self.car = None
                self.pieces.clear()
            self.shown = self.photo = None
            self.around, self.up, self.near = *map(float, FIRST), False
        if self.car is None:
            self._open()
        self.redraw()

    def _open(self) -> None:
        code = self.design.code
        self.ready, self.note = False, ""
        if orbit.ready(code):
            try:
                car = orbit.Car(code)
                with self.lock:
                    self.car = car
                self.ready, self.note = True, tr("Drag the car to turn it.")
            except (OSError, ValueError, KeyError, zipfile.BadZipFile):
                pass
        elif orbit.offered(code) and not orbit.allowed():
            self.getting = None
            self.note = t("To turn this car, turn on the 360° downloads in the More menu ({n} MB for this car).", n=orbit.megabytes(code))
        elif orbit.offered(code) and self.getting != code:
            self.getting, self.state = code, 0.0
            threading.Thread(target=self._fetch, args=(code,), daemon=True).start()
        if self.getting == code and not self.ready:
            self.note = self._how()
            self._watch()

    def renew(self) -> None:
        """The downloads were turned on or off."""
        if self.design is not None and self.car is None:
            self._open()
            self.told()

    def _how(self) -> str:
        return t("Downloading the pictures to turn this car ({size} MB): {n}%", size=orbit.megabytes(self.getting), n=int(100 * self.state)) if self.state is not None else ""

    def _fetch(self, code) -> None:
        def progress(share) -> None:
            if self.getting == code:
                self.state = share
        good = orbit.fetch(code, progress, lambda: self.getting != code)
        if self.getting == code:
            self.state = good

    def _watch(self) -> None:
        if self.job is None:
            self.job = self.after(200, self._look_at_it)

    def _look_at_it(self) -> None:
        self.job = None
        if self.getting is None:
            return
        if isinstance(self.state, bool):
            good, self.getting = self.state, None
            if good:
                self._open()
            else:
                self.note = tr("The pictures to turn this car could not be downloaded. They will be asked for again the next time it is opened.")
            if self.ready:
                self.turned(None)
                self.redraw()
            else:
                self.told()
            return
        if self.note != self._how():
            self.note = self._how()
            self.told()
        self._watch()

    def look(self, side) -> None:
        if side in SIDES:
            self.around, self.up = map(float, SIDES[side])
            self.redraw()

    # turning
    def _hold(self, e) -> None:
        self.take_focus()
        self.held = e.x, e.y, self.around, self.up

    def _drag(self, e) -> None:
        if not self.held:
            return
        x, y, around, up = self.held
        self.around = (around - (e.x - x) / self.k * .42) % 360
        self.up = max(0.0, min(90.0, up + (e.y - y) / self.k * .35))
        self._moved()

    def _drop(self, _e) -> None:
        self.held = None
        self.around, self.up = map(float, orbit.snap(self.around, self.up))

    def _step(self, turn: int, rise: int) -> str:
        around, up = orbit.snap(self.around, self.up)
        up = 90 if up == orbit.HIGHEST and rise > 0 else orbit.HIGHEST if up == 90 and rise < 0 else max(0, min(90, up + rise * orbit.RISE))
        self.around, self.up = float(orbit.beside(around, turn)), float(up)
        self._moved()
        return "break"

    def _moved(self) -> None:
        now = orbit.snap(self.around, self.up)
        if now != self.wanted:
            self.turned(next((side for side, at in SIDES.items() if at == now), None))
            self.redraw()

    def _enter(self, _e) -> None:
        self.near = True                     # the rest of the turn is made ready only for who may turn it
        with self.lock:
            self.lock.notify_all()

    # drawing
    def scale_of(self, around: int, up: int, wide: float, high: float) -> float:
        across, top, low = self.car.ring(up, around)
        return round(min((wide - 8) / (2 * across + 16), (high - 8) / (top - low + 16), 2.8) * self.k, 3)

    def draw(self) -> None:
        high = design_view.tall_of(self.w)
        self.size(height=high)
        if not self.car or not self.ready:
            return
        around, up = self.wanted = orbit.snap(self.around, self.up)
        with self.lock:
            self.room = self.w, high
            self.lock.notify_all()
            im, there = self._closest()
            idle, self.workers = WORKERS - self.workers, WORKERS
        for _ in range(idle):
            threading.Thread(target=self._work, daemon=True).start()
        if not there and self.wake is None:
            self.wake = self.after(15, self._again)
        if im is not None and im is not self.shown:
            self.shown, self.photo = im, ImageTk.PhotoImage(im)
        if self.photo:                       # the last one stays until the next is ready
            self.create_image(self.px(self.w / 2), self.px(high / 2), image=self.photo, anchor="center")
        if self.ring:
            self.box(1, 1, self.w - 2, high - 2, 10, None, "up", line=2)

    def _closest(self) -> tuple:
        """(the picture to show, whether it is the one that is wanted). While it is not ready, the closest there is, if the car is being dragged."""
        around, up = self.wanted
        im = self.done.get((around, up, self.scale_of(around, up, *self.room)))
        if im is not None:
            return im, True
        if not self.held:
            return None, False
        far = lambda one: abs((one[0] - around + 180) % 360 - 180) + 2 * abs(one[1] - up)
        close = min((one for one in self.done if one[2] == self.scale_of(*one[:2], *self.room)), key=far, default=None)
        return self.done.get(close), False

    def _again(self) -> None:
        self.wake = None
        if self.wanted and self.car:
            with self.lock:
                im, there = self._closest()
            if there or im is not None and im is not self.shown:
                self.redraw()
            else:
                self.wake = self.after(15, self._again)

    def _next(self) -> tuple | None:
        """The picture to make now: the one on the screen, and then the ones the car goes through when it turns."""
        if not self.car or not self.wanted:
            return None
        around, up = self.wanted
        line = [(around, up)]
        if self.near:
            line += [(orbit.beside(around, side * i), up) for i in range(1, len(orbit.AROUND) // 2 + 1) for side in (1, -1)]
            line += [(orbit.beside(around, i), other) for other in (up - orbit.RISE, up + orbit.RISE) if 0 <= other <= orbit.HIGHEST for i in (0, 1, -1)]
        for a, e in line:
            one = a, e, self.scale_of(a, e, *self.room)
            if one not in self.done and one not in self.busy:
                return one
        return None

    def _work(self) -> None:
        """Makes the pictures, away from the window, that goes on answering."""
        while True:
            with self.lock:
                one = self._next()
                if one is None:
                    if not self.lock.wait(20):
                        self.workers -= 1
                        return
                    continue
                self.busy.add(one)
                car, design, version = self.car, self.design, self.version
            around, up, k = one
            view, parts = orbit.key(around, up), design.dressed.parts
            try:
                pieces = self.pieces.get((view, k, parts))
                if pieces is None:
                    pieces = assemble(car, view, k, parts)
                im = scene(car, design, around, up, k, pieces)
            except Exception:                # a picture that cannot be made leaves the last one on the screen
                pieces, im = None, Image.new("RGBA", (1, 1))
            with self.lock:
                self.busy.discard(one)
                if car is self.car and pieces:
                    self.pieces[view, k, parts] = pieces
                    while len(self.pieces) > 4:
                        self.pieces.popitem(last=False)
                if version == self.version:
                    self.done[one] = im
                    while len(self.done) > KEPT:
                        self.done.popitem(last=False)

    def destroy(self) -> None:
        self.getting = None
        with self.lock:
            self.car = None
            self.lock.notify_all()
        for job in (self.job, self.wake):
            if job is not None:
                self.after_cancel(job)
        super().destroy()
