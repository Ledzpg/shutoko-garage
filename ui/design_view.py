"""The car with every vinyl on it, from the five sides the game puts them on: both sides, the front, the rear and the top.

Front, rear and top are seen along the line the game projects vinyls on, so what is drawn is where it falls."""

from __future__ import annotations

import functools
import io
import json
import os
import zipfile

from PIL import Image, ImageChops, ImageTk

from utils import car_looks, car_views, look_fit, paths
from utils.i18n import t, tr

from . import car_view, stickers
from .kit import BODY, C, Paint, Tabs, Text, frame

SCALE = 1.6                                  # pixels for each cm in the files of the three planes
SIDES = (("left", "Left side"), ("right", "Right side"), ("front", "Front"), ("rear", "Rear"), ("top", "From above"))
Resampling = Image.Resampling


@functools.lru_cache(maxsize=1)
def _about() -> dict:
    with open(os.path.join(os.path.dirname(look_fit.__file__), "car_planes.json"), encoding="utf-8") as f:
        return json.load(f)


def has(code: str, side: str) -> bool:
    return side in _about().get(code, {}).get("views", ()) if side not in ("left", "right") else car_views.has(code, side)


def measure(code: str, side: str) -> tuple[float, float]:
    if side in ("left", "right"):
        return car_views.measure(code, side)
    return tuple(v / SCALE for v in _about()[code]["views"][side][1:3])


@functools.lru_cache(maxsize=2)
def _layers(code: str) -> tuple:
    with zipfile.ZipFile(paths.resource("img", "planes", f"{code}.zip")) as z:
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
    color, mask, shine = _layers(code)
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


def _spread(one: look_fit.Vinyl) -> tuple:
    """(across, up, way of the picture to the right, way down) on the drawing of its side, in cm."""
    if one.plane in ("left", "right"):       # drawn level, while the game looks at it a little from above
        _, down, _ = look_fit.AXES[one.plane]
        far = -80.0 if one.plane == "left" else 80.0
        return one.u, (one.v - far * down[1]) / down[2], one.right, one.down
    return one.u, -one.v, one.right, one.down


def _draw(layer, one: look_fit.Vinyl, ink: str, corner: tuple, k: float) -> None:
    im = stickers.any_image(one.name, ink)
    if one.flip:
        im = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    x, y, (a, b), (c, d) = _spread(one)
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
            color, alpha, first, second, _, _, wing = car_view._pieces(self.code, side, k, d.parts)
            where, corner = ImageChops.subtract(ImageChops.add(first, second), wing), car_views.corner(self.code, side)
        else:
            color, alpha, first, second, glass, shine, where = _pieces(self.code, side, k, d.parts)
            corner = _about()[self.code]["views"][side][3:5]
        if side in ("left", "right") and not look_fit.measured(self.code):       # only the ones this program puts on
            return car_view.render(self.code, side, k, d.paint, d.rims, tuple(d.body), d.windows, d.parts, tuple(d.wing))
        layer = Image.new("RGBA", color.size)
        for one, ink in zip(self.vinyls, self.inks):
            if one.plane == side:
                _draw(layer, one, ink, corner, k)
        if side in ("left", "right"):
            return car_view.render(self.code, side, k, d.paint, d.rims, (), d.windows, d.parts, tuple(d.wing), (layer, where))
        main, sub = d.paint
        coat = Image.composite(Image.new("RGB", color.size, stickers.rgb(main[0])), Image.new("RGB", color.size, "#ffffff"), first)
        coat.paste(stickers.rgb((sub or main)[0]), (0, 0), second)
        out = ImageChops.multiply(color, coat)
        show = ImageChops.multiply(layer.getchannel("A"), where)
        lit = ImageChops.multiply(ImageChops.lighter(color, Image.new("RGB", color.size, "#5a5a5a")), layer.convert("RGB"))
        out.paste(lit, (0, 0), show)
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
            self.shown = self.design.dressed.picture(self.side, real)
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
        note = ""
        if side in ("front", "rear") and d.on(side) + d.on("top"):
            note = tr("The vinyls on the body do not show from here. They are in the Designs tab.")
        else:
            unknown = d.unknown if look_fit.measured(d.code) else d.dressed.unknown
            if unknown:
                note = t("Vinyls in a position that cannot be drawn: {n}.", n=unknown)
        self.note.set(note)
        if note:
            self.note.pack(fill="x", pady=(8, 0))
        else:
            self.note.pack_forget()
