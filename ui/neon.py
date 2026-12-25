"""Neon of the car: type and color at the front, on the sides and at the rear."""

from __future__ import annotations

import colorsys

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageTk

from utils import car_looks
from utils.i18n import t, tr

from .kit import BODY, Btn, Check, Paint, Tabs, Text, col, dark, frame
from .paint_picker import Swatches

MOVES = {"steady": "steady", "around": "running around the car", "left": "running to the left", "right": "running to the right"}
RAINBOW = [colorsys.hsv_to_rgb(i / 12, .9, 1) for i in range(12)]


def type_text(kind: int) -> str:
    """What a type does, in words. The game only shows its number."""
    if not kind:
        return tr("Off")
    shape, color, move, ends, side = car_looks.NEON_TYPES[kind - 1]
    if color != "own":
        how = tr("changes through 16 colors") if color == "flash" else tr("flashes in several colors")
    else:
        how = tr(MOVES[move])
    if shape == "tube":
        return t("Type {n}: tube, {how}", n=kind, how=how)
    return t("Type {n}: {a} spots at the front and rear, {b} a side, {how}", n=kind, a=ends, b=side, how=how)


class Glow(Paint):
    """The car from above, nose to the left, with its light on the ground."""

    def __init__(self, master) -> None:
        super().__init__(master, 380, 214, "bg")
        self.lights, self._image = {}, None

    def set(self, lights) -> None:
        self.lights = lights
        self.redraw()

    def draw(self) -> None:
        w, h = self.px(self.w), self.px(212)
        back = Image.new("RGB", (w, h), "#0b1118" if dark() else "#28323e")
        k = min(w / 380, h / 212)
        ox, oy = (w - 380 * k) / 2, (h - 212 * k) / 2
        box = lambda a, b, c, d: tuple(int(v) for v in (ox + a * k, oy + b * k, ox + c * k, oy + d * k))
        light = Image.new("RGB", (w, h), 0)
        pen = ImageDraw.Draw(light)
        bars = {"front": [(66, 66, 66, 146)], "rear": [(314, 66, 314, 146)], "sides": [(92, 56, 288, 56), (92, 156, 288, 156)]}
        for place, lines in bars.items():
            kind, color = self.lights.get(place, (0, 0))
            if not kind:
                continue
            shape, own, _move, ends, side = car_looks.NEON_TYPES[kind - 1]
            count = 24 if shape == "tube" else side if place == "sides" else ends
            for a, b, c, d in lines:
                for i in range(count):
                    f = (i + .5) / count
                    x, y = a + (c - a) * f, b + (d - b) * f
                    r = 11 if shape == "tube" else min(9, ((c - a) + (d - b)) / count * .3)
                    rgb = tuple(int(v * 255) for v in RAINBOW[int(f * 12) % 12]) if own != "own" else car_looks.NEON_COLORS[color][1]
                    pen.ellipse(box(x - r, y - r, x + r, y + r), fill=rgb)
        soft = light.filter(ImageFilter.GaussianBlur(12 * k))
        back = ImageChops.add(ImageChops.add(back, soft), light.filter(ImageFilter.GaussianBlur(3 * k)))
        pen = ImageDraw.Draw(back)
        body, glass, edge = "#39434f", "#141b23", "#55616f"
        pen.rounded_rectangle(box(70, 62, 310, 150), int(26 * k), body, edge, max(1, int(1.5 * k)))
        pen.rounded_rectangle(box(142, 72, 262, 140), int(16 * k), glass)
        pen.rounded_rectangle(box(162, 77, 240, 135), int(9 * k), body)
        mask = Image.new("L", (w * 2, h * 2), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), self.px(12) * 2, 255)
        out = Image.new("RGB", (w, h), col("bg"))
        out.paste(back, (0, 0), mask.resize((w, h), Image.LANCZOS))
        self._image = ImageTk.PhotoImage(out)
        self.create_image(0, 0, image=self._image, anchor="nw")


class NeonPicker:
    """``command(places, type, color)`` with places among front, sides and rear."""

    PLACES = (("front", "Front"), ("sides", "Sides"), ("rear", "Rear"))

    def __init__(self, master, command) -> None:
        self.command, self.car_id, self.lights, self.place = command, None, {}, "front"
        f = self.frame = frame(master)
        f.grid_columnconfigure((0, 1), weight=1, uniform="n")
        self.view = Glow(f)
        self.view.grid(row=0, column=0, sticky="new", padx=(0, 20))
        side = frame(f)
        side.grid(row=0, column=1, sticky="nsew", padx=(20, 0))
        self.same = Check(side, tr("The same at the front, on the sides and at the rear"), True, self._same, "bg", 16)
        self.same.pack(fill="x", pady=(0, 10))
        self.where = Tabs(side, [(k, tr(v)) for k, v in self.PLACES], self._place, True, size=15, height=42)
        self.kind = Btn(side, "", self._pick, "quiet", 48, 300, 15, 14, align="left", family=BODY, arrow=True)
        self.kind.pack(fill="x")
        self.colors = Swatches(side, 9, self._color, self._point, 34)
        self.colors.pack(fill="x", pady=(12, 0))
        self.name = Text(side, "", 15, "mu")
        self.name.pack(fill="x", pady=(8, 0))

    @property
    def places(self) -> tuple:
        return tuple(car_looks.NEON_PLACES) if self.same.value else (self.place,)

    def set(self, car_id, lights) -> None:
        if car_id != self.car_id or len(set(lights.values())) > 1:   # another car, or places that already differ
            self.same.value = len(set(lights.values())) == 1
            self.same.redraw()
        self.car_id, self.lights = car_id, lights
        self.show()

    def show(self) -> None:
        if self.same.value:
            self.where.pack_forget()
        else:
            self.where.pack(fill="x", pady=(0, 10), before=self.kind)
        kind, color = self.lights[self.place]
        self.view.set(self.lights)
        self.kind.set(type_text(kind))
        own = kind and car_looks.NEON_TYPES[kind - 1][1] == "own"
        if own:
            self.colors.pack(fill="x", pady=(12, 0), before=self.name)
            self.colors.set([(i, c, None) for i, (_, c) in enumerate(car_looks.NEON_COLORS)], color)
        else:
            self.colors.pack_forget()
        self._point(None)

    def _point(self, color) -> None:
        kind, now = self.lights[self.place]
        if not kind:
            self.name.set(tr("Choose a type to turn it on."))
        elif car_looks.NEON_TYPES[kind - 1][1] != "own":
            self.name.set(tr("This type picks the colors by itself."))
        else:
            self.name.set(tr(car_looks.NEON_COLORS[now if color is None else color][0]))

    def _same(self) -> None:
        if self.same.value and len(set(self.lights.values())) > 1:
            self.command(tuple(car_looks.NEON_PLACES), *self.lights[self.place])
        else:
            self.show()

    def _place(self, place) -> None:
        self.place = place
        self.show()

    def _pick(self) -> None:
        kind, color = self.lights[self.place]

        def done(key) -> None:
            new = int(key)
            self.command(self.places, new, color if kind else car_looks.NEON_COLOR)
        self.frame.winfo_toplevel().pick(tr("Neon type"), [(str(i), type_text(i)) for i in range(16)], str(kind), done)

    def _color(self, color) -> None:
        kind, _ = self.lights[self.place]
        if kind:
            self.command(self.places, kind, color)
