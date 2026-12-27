"""The car with every vinyl on it, from the five sides the game puts them on: both sides, the front, the rear and the top.

Front, rear and top are seen along the line the game projects vinyls on, so what is drawn is where it falls. The front and the rear
also show the vinyls put on from the other sides, such as the ones on the hood: ``img/planes/depth.zip`` tells how far each point of
the picture is, and from there where it is on the plane of the vinyl."""

from __future__ import annotations

import array
import functools
import io
import json
import os
import sys
import zipfile
from math import ceil, cos, hypot, radians, sin

from PIL import Image, ImageChops, ImageTk

from utils import car_looks, car_views, look_fit, paths
from utils.i18n import t, tr

from . import car_view, stickers
from .kit import BODY, C, Paint, Tabs, Text, frame

SCALE = 1.6                                  # pixels for each cm in the files of the three planes
SIDES = (("left", "Left side"), ("right", "Right side"), ("front", "Front"), ("rear", "Rear"), ("top", "From above"))
Resampling = Image.Resampling
STEP = 2                                     # cm between the points of the depths
RAISED = {"front": 9, "rear": 26}            # degrees over the horizon, in the pictures of the Look tab
NOWHERE = -30000


@functools.lru_cache(maxsize=1)
def _about() -> dict:
    with open(os.path.join(os.path.dirname(look_fit.__file__), "car_planes.json"), encoding="utf-8") as f:
        out = json.load(f)
    return out | {code: out[car_views.file_of(code)] for code in car_views.about()["cars"] if code not in out and car_views.file_of(code) in out}


def has(code: str, side: str) -> bool:
    return side in _about().get(code, {}).get("views", ()) if side not in ("left", "right") else car_views.has(code, side)


def measure(code: str, side: str) -> tuple[float, float]:
    if side in ("left", "right"):
        return car_views.measure(code, side)
    return tuple(v / SCALE for v in _about()[code]["views"][side][1:3])


@functools.lru_cache(maxsize=2)
def _layers(name: str) -> tuple:
    with zipfile.ZipFile(paths.resource("img", "planes", f"{name}.zip")) as z:
        out = []
        for part, mode in (("color", "RGBA"), ("mask", "RGB"), ("shine", "L")):
            with Image.open(io.BytesIO(z.read(f"{part}.webp"))) as im:
                out.append(im.convert(mode))
    return tuple(out)


@functools.lru_cache(maxsize=8)
def _pieces(code: str, side: str, k: float, parts: tuple) -> tuple:
    """(color, alpha, main paint, second paint, glass, shine, where vinyls show) at ``k`` pixels for each cm."""
    about = _about()[code]
    top, wide, tall, *_ = about["views"][side]
    color, mask, shine = _layers(car_views.file_of(code))
    box = (0, top, wide, top + tall)
    half = lambda box: tuple(v // 2 for v in box)
    color_, mask_, shine_ = color.crop(box), mask.crop(box), shine.crop(half(box))
    cuts = {name: rest for where, name, *rest in about["cuts"] if where == side}
    hood, wing = Image.new("L", (wide, tall)), Image.new("L", (wide, tall))
    names = [n if n in cuts or not n.startswith("RB_") or "_MF_" not in n else n[:-1] + "N" for n in parts]
    for name in names:
        if name in cuts:
            x, y, w, h, *at = cuts[name]
            area, at = (x, y, x + w, y + h), tuple(at)
            over = color.crop(area)
            clear = over.getchannel("A")
            color_.alpha_composite(over, at)
            mask_.paste(mask.crop(area), at, clear)
            shine_.paste(shine.crop(half(area)), half(at), clear.resize((w // 2, h // 2), Resampling.BOX))
            for kind, sheet in (("BN_", hood), ("RS_", wing)):
                sheet.paste(255 if name.startswith(kind) else 0, at, clear)
    size = max(1, round(wide / SCALE * k)), max(1, round(tall / SCALE * k))
    color_ = color_.convert("RGBa").resize(size, Resampling.LANCZOS, reducing_gap=2).convert("RGBA")
    main, second, glass = mask_.resize(size, Resampling.BILINEAR, reducing_gap=2).split()
    hood, wing = (im.resize(size, Resampling.BILINEAR) for im in (hood, wing))
    alpha = color_.getchannel("A")
    where = ImageChops.subtract(ImageChops.lighter(ImageChops.add(main, second), ImageChops.subtract(hood, glass)), wing)
    return color_.convert("RGB"), alpha, main, second, glass, shine_.resize(size, Resampling.BILINEAR), ImageChops.multiply(where, alpha)


def _raised_axes(side: str) -> tuple:
    e, s = radians(RAISED[side]), 1 if side == "rear" else -1
    return (0.0, float(s), 0.0), (-s * sin(e), 0.0, -cos(e)), (s * cos(e), 0.0, -sin(e))


@functools.lru_cache(maxsize=2)
def _depths(code: str) -> dict:
    """view -> (cm to the right and down of the first point, columns, rows, how far each one is, in mm)."""
    out = {}
    try:
        with zipfile.ZipFile(paths.resource("img", "planes", "depth.zip")) as z:
            data = z.read(car_views.file_of(code))
    except (OSError, KeyError):
        return out
    at = 0
    for view in ("front", "rear", "raised_front", "raised_rear"):
        head = array.array("h", data[at:at + 8])
        if sys.byteorder == "big":
            head.byteswap()
        u, v, wide, tall = head
        n, at = wide * tall, at + 8
        low, high, at = data[at:at + n], data[at + n:at + 2 * n], at + 2 * n
        far = []
        for row in range(0, n, wide):
            now = 0
            for i in range(row, row + wide):
                now = (now + low[i] + 256 * high[i]) & 0xffff
                far.append(now - 65536 if now > 32767 else now)
        out[view] = u, v, wide, tall, far
    return out


@functools.lru_cache(maxsize=24)
def _mesh(code: str, view: str, plane: str) -> list[tuple]:
    """[(column, row, where its corners are on the other plane)] of the parts of a view that look to that plane."""
    u0, v0, wide, tall, far = _depths(code)[view]
    right, down, into = _raised_axes(view[7:]) if view.startswith("raised") else look_fit.AXES[view]
    to_right, to_down, through = look_fit.AXES[plane]
    dot = look_fit._dot
    a, b = [[dot(way, to) for way in (right, down, into)] for to in (to_right, to_down)]
    look = [dot(way, through) for way in (right, down, into)]
    out = []
    for row in range(tall - 1):
        v = v0 + row * STEP
        for i in range(row * wide, row * wide + wide - 1):
            four = far[i], far[i + wide], far[i + wide + 1], far[i + 1]
            if min(four) < NOWHERE or max(four) - min(four) > 400:         # the edge of something in front of the rest
                continue
            u, (p, q, r, s) = u0 + (i - row * wide) * STEP, (z / 10 for z in four)
            across, below = (r + s - p - q) / 2 / STEP, (q + r - p - s) / 2 / STEP
            if (look[2] - look[0] * across - look[1] * below) / (1 + across * across + below * below) ** .5 < .15:
                continue
            spots = ((u, v, p), (u, v + STEP, q), (u + STEP, v + STEP, r), (u + STEP, v, s))
            out.append((i - row * wide, row, [sum(x * w for x, w in zip(spot, to)) for spot in spots for to in (a, b)]))
    return out


def _thrown(code: str, view: str, group: list, size: tuple, corner: tuple, k: float):
    """Vinyls of another plane as they are seen in a view, or None when none of them is."""
    plane, reach = group[0][0].plane, [hypot(one.wide, one.tall) / 2 for one, _ in group]
    left, top = min(o.u - r for (o, _), r in zip(group, reach)) - 1, min(o.v - r for (o, _), r in zip(group, reach)) - 1
    right, low = max(o.u + r for (o, _), r in zip(group, reach)) + 1, max(o.v + r for (o, _), r in zip(group, reach)) + 1
    cells = [c for c in _mesh(code, view, plane) if max(c[2][::2]) > left and min(c[2][::2]) < right and max(c[2][1::2]) > top and min(c[2][1::2]) < low]
    if not cells:
        return None
    fine = min(max(k, 1.5), 2048 / max(right - left, low - top))
    flat = Image.new("RGBA", (ceil((right - left) * fine), ceil((low - top) * fine)))
    for one, ink in group:
        _draw(flat, one, ink, (left, -top), fine, (one.u, -one.v, one.right, one.down))
    w, h = max(2, ceil(STEP * k)), max(4, 3 * ceil(STEP * k))              # a hood is seen almost edge on, so it takes finer rows
    x0, y0 = min(c[0] for c in cells), min(c[1] for c in cells)
    x1, y1 = max(c[0] for c in cells) + 1, max(c[1] for c in cells) + 1
    mesh = [(((x - x0) * w, (y - y0) * h, (x - x0 + 1) * w, (y - y0 + 1) * h),
             [(p - (top if i % 2 else left)) * fine for i, p in enumerate(quad)]) for x, y, quad in cells]
    seen = flat.convert("RGBa").transform(((x1 - x0) * w, (y1 - y0) * h), Image.Transform.MESH, mesh, Resampling.BILINEAR)
    seen = seen.resize((max(1, seen.width), max(1, seen.height // 3)), Resampling.BOX)
    u0, v0, *_ = _depths(code)[view]
    sx, sy = w / STEP / k, h / 3 / STEP / k
    grid = (sx, 0, (corner[0] - u0 - x0 * STEP) * k * sx, 0, sy, (-corner[1] - v0 - y0 * STEP) * k * sy)
    return seen.transform(size, Image.Transform.AFFINE, grid, Resampling.BILINEAR).convert("RGBA")


def _spread(one: look_fit.Vinyl) -> tuple:
    """(across, up, way of the picture to the right, way down) on the drawing of its side, in cm."""
    if one.plane in ("left", "right"):       # drawn level, while the game looks at it a little from above
        _, down, _ = look_fit.AXES[one.plane]
        far = -80.0 if one.plane == "left" else 80.0
        return one.u, (one.v - far * down[1]) / down[2], one.right, one.down
    return one.u, -one.v, one.right, one.down


def _draw(layer, one: look_fit.Vinyl, ink: str, corner: tuple, k: float, at=None) -> None:
    im = stickers.any_image(one.name, ink)
    if one.flip:
        im = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    x, y, (a, b), (c, d) = at or _spread(one)
    cx, cy, w, h = (x - corner[0]) * k, (corner[1] - y) * k, one.wide * k, one.tall * k
    if w < 1 or h < 1:
        return
    im = im.convert("RGBa")
    if w < im.width or h < im.height:
        im = im.resize((max(2, min(im.width, round(w))), max(2, min(im.height, round(h)))), Resampling.LANCZOS, reducing_gap=2)
    ex, ey = (abs(a) * w + abs(c) * h) / 2 + 1, (abs(b) * w + abs(d) * h) / 2 + 1
    x0, y0, x1, y1 = max(0, int(cx - ex)), max(0, int(cy - ey)), min(layer.width, int(cx + ex) + 1), min(layer.height, int(cy + ey) + 1)
    if x0 >= x1 or y0 >= y1:
        return
    det = a * d - b * c or 1.0
    sx, sy = im.width / w / det, im.height / h / det                 # from a pixel of the car to one of the picture
    px, py = x0 - cx, y0 - cy
    grid = (d * sx, -c * sx, (d * px - c * py) * sx + im.width / 2, -b * sy, a * sy, (-b * px + a * py) * sy + im.height / 2)
    layer.alpha_composite(im.transform((x1 - x0, y1 - y0), Image.Transform.AFFINE, grid, Resampling.BICUBIC).convert("RGBA"), (x0, y0))


def ink_of(entry: dict) -> str:
    return car_looks._shown_color(car_looks._inner(entry)["Color_0"]["Struct"]["LinearColor"])


class Design:
    """A car ready to draw from its five sides."""

    def __init__(self, car) -> None:
        self.dressed, self.code = car_view.Dressed(car), car.code
        self.vinyls, self.unknown = look_fit.read(car)
        self.inks = [ink_of(v.entry) for v in self.vinyls]
        self.sides = [side for side, _ in SIDES if has(car.code, side)]
        self.kept = {}

    def on(self, side: str) -> int:
        return sum(v.plane == side for v in self.vinyls)

    def layer(self, view: str, size: tuple, corner: tuple, k: float):
        """Every vinyl that shows in a view, from the lowest to the highest."""
        out, group = Image.new("RGBA", size), []
        thrown = view in _depths(self.code)

        def put() -> None:
            if group and group[0][0].plane == view:
                for one, ink in group:
                    _draw(out, one, ink, corner, k)
            elif group and thrown:
                seen = _thrown(self.code, view, group, size, corner, k)
                if seen:
                    out.alpha_composite(seen)
        for one, ink in zip(self.vinyls, self.inks):
            if group and group[0][0].plane != one.plane:
                put()
                group = []
            group.append((one, ink))
        put()
        return out

    def raised(self, side: str, k: float):
        """The front or the rear from a little higher, with the stickers on the glass and on the rear wing."""
        k = round(k, 3)
        if ("raised", side, k) not in self.kept:
            d = self.dressed
            color, _, first, second, _, _, wing, _ = car_view._pieces(self.code, side, k, d.parts)
            layer = self.layer("raised_" + side, color.size, car_views.corner(self.code, side), k)
            where = ImageChops.subtract(ImageChops.add(first, second), wing)
            im = car_view.render(self.code, side, k, d.paint, d.rims, (), d.windows, d.parts, tuple(d.wing), (layer, where))
            self.kept["raised", side, k] = ImageTk.PhotoImage(car_view.on_ground(im, k))
        return self.kept["raised", side, k]

    def picture(self, side: str, k: float):
        """At ``k`` pixels for each cm."""
        k = round(k, 3)
        if (side, k) not in self.kept:
            im = self.render(side, k)
            self.kept[side, k] = ImageTk.PhotoImage(car_view.on_ground(im, k) if side in ("left", "right") else im)
        return self.kept[side, k]

    def render(self, side: str, k: float):
        d = self.dressed
        if side in ("left", "right"):
            color, alpha, first, second, _, _, wing, _ = car_view._pieces(self.code, side, k, d.parts)
            where, corner = ImageChops.subtract(ImageChops.add(first, second), wing), car_views.corner(self.code, side)
        else:
            color, alpha, first, second, glass, shine, where = _pieces(self.code, side, k, d.parts)
            corner = _about()[self.code]["views"][side][3:5]
        if side in ("left", "right") and not look_fit.measured(self.code):       # only the ones this program puts on
            return car_view.render(self.code, side, k, d.paint, d.rims, tuple(d.body), d.windows, d.parts, tuple(d.wing))
        layer = self.layer(side, color.size, corner, k)
        if side in ("left", "right"):
            return car_view.render(self.code, side, k, d.paint, d.rims, (), d.windows, d.parts, tuple(d.wing), (layer, where))
        skin = car_views.has_skin(self.code)
        main, sub = (("#ffffff", 0.0, 0.0), None) if skin else d.paint
        coat = Image.composite(Image.new("RGB", color.size, stickers.rgb(main[0])), Image.new("RGB", color.size, "#ffffff"), first)
        coat.paste(stickers.rgb((sub or main)[0]), (0, 0), second)
        out = ImageChops.multiply(color, coat)
        show = ImageChops.multiply(layer.getchannel("A"), where)
        least = Image.composite(Image.new("RGB", color.size, "#5a5a5a"), Image.new("RGB", color.size, "#e6e6e6"), ImageChops.add(first, second))
        lit = ImageChops.multiply(ImageChops.lighter(color, least), layer.convert("RGB"))          # bare carbon is dark, and what is on it is not
        out.paste(car_view._dimmed(layer) if skin else lit, (0, 0), show)
        light = shine.point(lambda v: round(v * (1 - .75 * main[2])))
        out = ImageChops.add(out, Image.merge("RGB", (light,) * 3))
        out.putalpha(alpha)
        return out


class DesignStage(Paint):
    """One side of the car, as large as it fits. The one from above lies down, with the front to the left.
    ``raised``: front and rear from a little higher, where the stickers on the glass and on the rear wing show."""

    def __init__(self, master, raised: bool = False) -> None:
        super().__init__(master, 800, 300, "pn")
        self.raised = raised
        self.design, self.side, self.shown = None, "left", None

    def set(self, design, side: str) -> None:
        self.design, self.side = design, side
        self.redraw()

    def draw(self) -> None:
        high = max(220, min(360, round(self.w * .37)))
        self.size(height=high)
        if not self.design:
            return
        raised = self.raised and self.side in ("front", "rear")
        if not (car_views.has(self.design.code, self.side) if raised else self.side in self.design.sides):
            self.text(self.w / 2, high / 2, tr("There is no picture of this side of the car." if self.design.sides else "There is no picture of this car."), 16, "mu", BODY, "center")
            return
        wide, tall = (car_views.measure if raised else measure)(self.design.code, self.side)
        lying = self.side == "top"
        if lying:
            wide, tall = tall, wide
        k = min((self.w - 24) / wide, (high - 24) / tall, 2.8)
        real = round(k * self.k, 3)
        if raised:
            self.shown = self.design.raised(self.side, real)
        elif lying:
            key = "lying", real
            if key not in self.design.kept:
                self.design.kept[key] = ImageTk.PhotoImage(self.design.render("top", real).transpose(Image.Transpose.ROTATE_90))
            self.shown = self.design.kept[key]
        else:
            self.shown = self.design.picture(self.side, real)
        self.create_image(self.px(self.w / 2), self.px(high / 2), image=self.shown, anchor="center")


class CarPreview:
    """The car of the garage, with a choice of where to look from."""

    def __init__(self, master) -> None:
        self.frame = frame(master)
        card = frame(self.frame, "pn", 14, border_width=1, border_color=C["ln"])
        card.pack(fill="x")
        self.tabs = Tabs(card, [(k, tr(name)) for k, name in SIDES], lambda k: self.show(), True, "pn", 15, 38, column=True)
        self.tabs.size(width=132)
        self.tabs.pack(side="right", padx=(0, 16))
        self.stage = DesignStage(card, raised=True)
        self.stage.pack(side="left", fill="x", expand=True, padx=(12, 8), pady=8)
        self.note = Text(self.frame, "", 14, "mu")
        self.design = None

    def set(self, car) -> None:
        self.design = Design(car)
        self.show()

    def show(self) -> None:
        d, side = self.design, self.tabs.value
        self.stage.set(d, side)
        unknown = d.unknown if look_fit.measured(d.code) else d.dressed.unknown
        note = t("Vinyls in a position that cannot be drawn: {n}.", n=unknown) if unknown else ""
        self.note.set(note)
        if note:
            self.note.pack(fill="x", pady=(8, 0))
        else:
            self.note.pack_forget()
