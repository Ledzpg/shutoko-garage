"""Neon of the car: type and color at the front, on the sides and at the rear."""

from __future__ import annotations

import time
import tkinter as tk

from PIL import Image, ImageChops, ImageColor, ImageDraw, ImageFilter, ImageTk

from utils import car_looks
from utils.i18n import t, tr

from .kit import BODY, Btn, Check, Paint, Tabs, Text, col, dark, frame
from .paint_picker import Swatches

MOVES = {"steady": "steady", "bounce": "running back and forth", "left": "running to the left", "right": "running to the right"}


def type_text(kind: int) -> str:
    """What a type does, in words. The game only shows its number."""
    if not kind:
        return tr("Off")
    shape, color, move, ends, side = car_looks.NEON_TYPES[kind - 1]
    if color != "own":
        how = tr("changes through 16 colors") if color == "flash" else tr("fades in and starts over")
    else:
        how = tr(MOVES[move])
    if shape == "tube":
        return t("Type {n}: tube, {how}", n=kind, how=how)
    return t("Type {n}: {a} spots at the front and rear, {b} a side, {how}", n=kind, a=ends, b=side, how=how)


class Glow(Paint):
    """The car from above, nose to the left, with its light on the ground, moving the way the game moves it."""

    CYCLE, FRAME = 1.0, 33                         # seconds of a cycle in the game; milliseconds between drawings
    TUBE = .3                                      # a tube that moves is this long, compared with its side
    # from where the game starts counting to where it ends: left to right, and rear to front on the sides
    BARS = {"front": ((66, 146, 66, 66),), "rear": ((314, 146, 314, 66),), "sides": ((288, 156, 92, 156), (288, 56, 92, 56))}

    def __init__(self, master) -> None:
        super().__init__(master, 380, 214, "bg")
        self.lights, self._image, self._photo, self._shown, self._timer = {}, None, None, None, None
        self._start = time.perf_counter()

    def set(self, lights) -> None:
        if lights != self.lights:
            self.lights, self._start = lights, time.perf_counter()
        self.redraw()

    def lamps(self, at) -> list:
        """What is lit ``at`` seconds after the start: (bar, from, to, color), with the ends as parts of the bar.
        Without a time, everything that the type lights up."""
        out = []
        for place, bars in self.BARS.items():
            kind, color = self.lights.get(place, (0, 0))
            if not kind:
                continue
            shape, colors, move, ends, side = car_looks.NEON_TYPES[kind - 1]
            count = 1 if shape == "tube" else side if place == "sides" else ends
            turn = 0 if at is None else at / self.CYCLE % 1
            rgb = ImageColor.getrgb(car_looks.NEON_COLORS[color][1])
            if colors == "strobe" and at is not None:
                rgb = tuple(int(v * turn ** (1 / 2.2)) for v in rgb)
            elif colors == "flash":
                rgb = ImageColor.getrgb(car_looks.NEON_FLASH[int(turn * len(car_looks.NEON_FLASH))])
            spots = [((i + .5) / count,) * 2 for i in range(count)] if shape == "spots" else [(0, 1)]
            if move != "steady" and at is not None:
                part = {"right": turn, "left": 1 - turn, "bounce": 1 - abs(1 - at / self.CYCLE % 2)}[move]
                if shape == "spots":
                    spots = spots[int(part * count):][:1]
                else:
                    middle = self.TUBE / 2 + part * (1 - self.TUBE)
                    spots = [(middle - self.TUBE / 2, middle + self.TUBE / 2)]
            size = 11 if shape == "tube" else min(9, (80 if place != "sides" else 196) / count * .45)
            out += [(bar, a, b, size, rgb) for bar in bars for a, b in spots]
        return out

    def moves(self) -> bool:
        types = [car_looks.NEON_TYPES[kind - 1] for kind, _ in self.lights.values() if kind]
        return any(colors != "own" or move != "steady" for _, colors, move, *_ in types)

    def awake(self) -> bool:
        """Only spends time on it while it can be seen and this is the window in use, not the game."""
        try:
            top = self.winfo_toplevel()
            y = self.winfo_rooty() - top.winfo_rooty()
            return bool(self.winfo_viewable()) and -self.winfo_height() < y < top.winfo_height() and self.focus_displayof() is not None
        except (KeyError, tk.TclError):            # a menu of the system is open
            return False

    def draw(self) -> None:
        """The part that stays still. The light goes over it in ``_light``."""
        w, h = self.px(self.w), self.px(212)
        k = self._zoom = min(w / 380, h / 212)
        area = (int((w - 380 * k) / 2), int((h - 212 * k) / 2))
        size = (int(380 * k), int(212 * k))
        box = lambda a, b, c, d: tuple(int(v * k) for v in (a, b, c, d))
        back = Image.new("RGB", (w, h), "#0b1118" if dark() else "#28323e")
        mask = Image.new("L", (w * 2, h * 2), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), self.px(12) * 2, 255)
        mask = mask.resize((w, h), Image.LANCZOS)
        out = Image.new("RGB", (w, h), col("bg"))
        out.paste(back, (0, 0), mask)
        self._image = ImageTk.PhotoImage(out)
        self.create_image(0, 0, image=self._image, anchor="nw")
        part = (*area, area[0] + size[0], area[1] + size[1])
        self._ground, self._corners, self._mask = back.crop(part), out.crop(part), mask.crop(part)
        self._car = Image.new("RGBA", size, 0)
        pen = ImageDraw.Draw(self._car)
        body, glass, edge = "#39434f", "#141b23", "#55616f"
        pen.rounded_rectangle(box(70, 62, 310, 150), int(26 * k), body, edge, max(1, int(1.5 * k)))
        pen.rounded_rectangle(box(142, 72, 262, 140), int(16 * k), glass)
        pen.rounded_rectangle(box(162, 77, 240, 135), int(9 * k), body)
        self._photo, self._shown = ImageTk.PhotoImage(out.crop(part)), None
        self.create_image(*area, image=self._photo, anchor="nw")
        self._tick()

    def _light(self, lamps) -> None:
        k = self._zoom / 2                         # half the size is enough for something this blurred
        light = Image.new("RGB", (self._photo.width() // 2, self._photo.height() // 2), 0)
        pen = ImageDraw.Draw(light)
        for (x0, y0, x1, y1), a, b, r, rgb in lamps:
            (ax, ay), (bx, by) = [((x0 + (x1 - x0) * f) * k, (y0 + (y1 - y0) * f) * k) for f in (a, b)]
            r *= k
            if a != b:
                pen.line((ax, ay, bx, by), rgb, max(1, round(2 * r)))
            for x, y in {(ax, ay), (bx, by)}:
                pen.ellipse((x - r, y - r, x + r, y + r), rgb)
        both = ImageChops.add(light.filter(ImageFilter.GaussianBlur(12 * k)), light.filter(ImageFilter.GaussianBlur(3 * k)))
        out = ImageChops.add(self._ground, both.resize(self._ground.size, Image.BILINEAR))
        out.paste(self._car, (0, 0), self._car)
        self._photo.paste(Image.composite(out, self._corners, self._mask))

    def _tick(self) -> None:
        if self._timer is not None:
            self.after_cancel(self._timer)
            self._timer = None
        live = self.moves()
        awake = live and self.awake()
        lamps = self.lamps(time.perf_counter() - self._start if awake else None)
        if lamps != self._shown:
            self._shown = lamps
            self._light(lamps)
        if live:
            self._timer = self.after(self.FRAME if awake else 250, self._tick)

    def destroy(self) -> None:
        if self._timer is not None:
            self.after_cancel(self._timer)
            self._timer = None
        super().destroy()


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
        own = kind and car_looks.NEON_TYPES[kind - 1][1] != "flash"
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
        elif car_looks.NEON_TYPES[kind - 1][1] == "flash":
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
