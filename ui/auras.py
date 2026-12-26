"""Choice of the aura: first the type, then the color, with the aura moving over the car.

The game builds an aura live, with thousands of particles. What moves here is a drawing made with the textures of each effect and the
colors of the game's own table."""

from __future__ import annotations

import functools
import time
import tkinter as tk

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageTk

from utils import auras, car_views, paths
from utils.i18n import tr

from . import car_view
from .kit import BODY, BOLD, Overlay, Paint, Text, col, frame

WIDE, TALL = 400, 200                              # of a frame in the files, with the light above and its age below
BOX = (62, 92, 276, 78)                            # where the car is in it
GROUND = "#1b2027"


@functools.lru_cache(maxsize=2)
def _frames(kind: str) -> tuple:
    out = []
    with Image.open(paths.resource("img", "auras", f"{kind}.webp")) as im:
        for i in range(im.n_frames):
            im.seek(i)
            out.append(im.convert("L"))
    return tuple(out)


@functools.lru_cache(maxsize=None)
def _still(kind: str):
    with Image.open(paths.resource("img", "auras", f"{kind}.webp")) as im:
        im.seek(6)
        return im.convert("L")


@functools.lru_cache(maxsize=24)
def _tables(aura: str) -> tuple:
    tints = [auras.tint(aura, v / 255) for v in range(256)]
    return tuple([t[i] for t in tints] for i in range(3))


HOT = [max(0, v - 170) for v in range(256)]        # the strongest light is almost white


def paint(light, age, aura: str):
    glow = light.point(HOT)
    return Image.merge("RGB", [ImageChops.add(ImageChops.multiply(age.point(table), light), glow) for table in _tables(aura)])


def rainbow(aura) -> bool:
    return "Rainbow" in auras.colors(aura)


def dot(aura: str, size: int, back: str):
    """The color of an aura as a disc: whole, in two halves or a rainbow."""
    s = size * 4
    im = Image.new("RGB", (s, s), back)
    pen = ImageDraw.Draw(im)
    if rainbow(aura):
        for i in range(36):
            pen.pieslice((0, 0, s - 1, s - 1), i * 10 - 90, i * 10 - 79, auras.tint(aura, i / 36))
    else:
        pen.pieslice((0, 0, s - 1, s - 1), 135, 315, auras.tint(aura, 0.0))
        pen.pieslice((0, 0, s - 1, s - 1), 315, 495, auras.tint(aura, 1.0))
    return im.resize((size, size), Image.Resampling.LANCZOS)


class Stage(Paint):
    """The car with its aura, moving."""

    CYCLE = 2.0

    def __init__(self, master, car) -> None:
        super().__init__(master, 440, 220, "pn")
        self.car, self.aura, self._timer, self._shown, self._photo = car, None, None, None, None
        self._start = time.perf_counter()

    def set(self, aura) -> None:
        self.aura, self._shown = aura, None
        self.redraw()

    def draw(self) -> None:
        w, h = self.px(self.lw), self.px(self.lh)
        s = w / WIDE
        mask = Image.new("L", (w * 2, h * 2), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), self.px(12) * 2, 255)
        self._mask, self._corners = mask.resize((w, h), Image.Resampling.LANCZOS), Image.new("RGB", (w, h), col(self.back))
        self._ground = Image.new("RGB", (w, h), GROUND)
        dressed = car_view.Dressed(self.car)
        there = car_views.has(dressed.code, "left")
        wide, tall = car_views.measure(dressed.code, "left") if there else BOX[2:]
        k = min(BOX[2] * s / wide, 104 * s / tall)
        cw, ch = round(wide * k), round(tall * k)
        x, y = (w - cw) // 2, round(h - 24 * s - ch)
        if there:
            pic = car_view.render(dressed.code, "left", k, dressed.paint, dressed.rims, tuple(dressed.body), dressed.windows, dressed.parts, tuple(dressed.wing))
            alpha = pic.getchannel("A")
            dim = ImageChops.multiply(pic.convert("RGB"), Image.new("RGB", pic.size, "#a8a8a8"))
            self._ground.paste(dim, (x, y), alpha)
        else:
            alpha = Image.new("L", (cw, ch), 0)
            ImageDraw.Draw(alpha).rounded_rectangle((0, ch * .4, cw - 1, ch * .85), ch * .2, 255)
            self._ground.paste("#3a4048", (x, y), alpha)
        whole = Image.new("L", (w, h), 0)
        whole.paste(alpha, (x, y))
        soft = whole.filter(ImageFilter.GaussianBlur(4 * s))
        self._rim = ImageChops.lighter(ImageChops.multiply(soft, ImageChops.invert(whole)), ImageChops.subtract(whole, soft))
        # the frames are stretched so that their car becomes this one
        fx, fy = cw / BOX[2], ch / BOX[3]
        self._place = round(x - BOX[0] * fx), round(y - BOX[1] * fy), round(WIDE * fx), round(TALL * fy)
        self._photo, self._shown = ImageTk.PhotoImage(self._corners), None
        self.create_image(0, 0, image=self._photo, anchor="nw")
        self._tick()

    def _picture(self, i):
        out = self._ground
        if self.aura:
            size = self._ground.size
            full = _frames(auras.kind(self.aura))[i]
            x, y, w, h = self._place
            both = []
            for top, base in ((0, 0), (TALL, 128)):
                layer = Image.new("L", size, base)
                layer.paste(full.crop((0, top, WIDE, top + TALL)).resize((w, h), Image.Resampling.BILINEAR), (x, y))
                both.append(layer)
            if rainbow(self.aura):                     # the whole range of colors along the car
                across = Image.linear_gradient("L").rotate(90).resize(size)
                both[1] = Image.blend(both[1], across, .75)
                rim = paint(self._rim, across, self.aura)
            else:
                rim = paint(self._rim, Image.new("L", size, 0), self.aura)
            out = ImageChops.add(ImageChops.add(out, rim), paint(*both, self.aura))
        return Image.composite(out, self._corners, self._mask)

    def awake(self) -> bool:
        try:
            return bool(self.winfo_viewable()) and self.focus_displayof() is not None
        except (KeyError, tk.TclError):
            return False

    def _tick(self) -> None:
        if self._timer is not None:
            self.after_cancel(self._timer)
            self._timer = None
        count = len(_frames(auras.kind(self.aura))) if self.aura else 1
        i = int((time.perf_counter() - self._start) / self.CYCLE % 1 * count)
        awake = self.awake()
        if self._shown is None or awake and i != self._shown:
            self._shown = i
            self._photo.paste(self._picture(i))
        if self.aura:
            self._timer = self.after(25 if awake else 250, self._tick)

    def destroy(self) -> None:
        if self._timer is not None:
            self.after_cancel(self._timer)
            self._timer = None
        super().destroy()


class Choices(Paint):
    """Cards in columns. ``items``: (key, text); ``picture(key, w, h, back)`` draws what goes on the left of each."""

    def __init__(self, master, command, columns, width, cell, icon, picture) -> None:
        super().__init__(master, width, cell, "pn", focusable=True)
        self.command, self.columns, self.cell, self.icon, self.picture = command, columns, cell, icon, picture
        self.items, self.value, self.over, self._keep = [], None, None, {}
        self.bind("<Button-1>", self._click)
        self.bind("<Motion>", lambda e: self._hover(self._at(e.x, e.y)))
        self.bind("<Leave>", lambda e: self._hover(None))
        for key, d in (("<Left>", -1), ("<Right>", 1), ("<Up>", -columns), ("<Down>", columns)):
            self.bind(key, lambda e, d=d: self._move(d))
        tk.Canvas.configure(self, cursor="hand2")

    def set(self, items, value) -> None:
        if items != self.items:
            self.items, self._keep = items, {}
            self.size(height=max(1, -(-len(items) // self.columns) * (self.cell + 5) - 5))
        self.value = value
        self.redraw()

    def _at(self, x, y):
        c, r = int(x / self.k / ((self.w + 6) / self.columns)), int(y / self.k / (self.cell + 5))
        i = r * self.columns + c
        return i if 0 <= c < self.columns and 0 <= i < len(self.items) else None

    def _hover(self, i) -> None:
        if i != self.over:
            self.over = i
            self.redraw()

    def _click(self, e) -> None:
        self.take_focus()
        i = self._at(e.x, e.y)
        if i is not None:
            self.command(self.items[i][0])

    def _move(self, d):
        keys = [k for k, _ in self.items]
        i = keys.index(self.value) + d if self.value in keys else 0
        if 0 <= i < len(keys):
            self.command(keys[i])
        return "break"

    def draw(self) -> None:
        step = (self.w + 6) / self.columns
        for i, (key, text) in enumerate(self.items):
            x, y, w, on = i % self.columns * step, i // self.columns * (self.cell + 5), step - 6, key == self.value
            back = "hv" if on or i == self.over else "rs"
            self.box(x, y, w, self.cell, 9, back, "up" if on else None, line=2)
            iw, ih = self.icon
            mark = (key, back, self.k, col(back))
            if mark not in self._keep:
                im = self.picture(key, self.px(iw), self.px(ih), col(back))
                self._keep[mark] = im and ImageTk.PhotoImage(im)
            if self._keep[mark]:
                self.create_image(self.px(x + 7), self.px(y + (self.cell - ih) / 2), image=self._keep[mark], anchor="nw")
            left = iw + 15 if self._keep[mark] else 14
            size, font, room = 15, BOLD if on else BODY, w - left - 6
            while size > 13 and self.measure(text, size, font) > room:
                size -= 1
            if self.measure(text, size, font) > room:                  # in two lines
                size = 12
            self.text(x + left, y + self.cell / 2, text, size, "ink", font, width=room)
        if self.ring:
            self.box(0, 0, self.w, self.lh, 9, None, "up", line=1)


def _thumb(key, w, h, back):
    """A type as a small picture, with its first color over the shape of a car."""
    if key == "None":
        return None
    aura, full = auras.of(key)[0], _still(key)
    area = (40, 24, 372, 190)
    cut = lambda top: full.crop((area[0], area[1] + top, area[2], area[3] + top)).resize((w * 2, h * 2), Image.Resampling.LANCZOS)
    out = Image.new("RGB", (w * 2, h * 2), GROUND)
    pen, f = ImageDraw.Draw(out), lambda *v: [(int((a - area[0]) * w * 2 / (area[2] - area[0])), int((b - area[1]) * h * 2 / (area[3] - area[1]))) for a, b in v]
    pen.polygon(f((62, 134), (110, 120), (170, 93), (240, 94), (300, 116), (338, 124), (336, 152), (62, 152)), "#3b424c")
    for x in (107, 288):
        pen.ellipse(f((x - 19, 132), (x + 19, 170)), "#262b32")
    light = cut(0).point([min(255, int(v * 1.5)) for v in range(256)])
    out = ImageChops.add(out, paint(light, cut(TALL), aura)).resize((w, h), Image.Resampling.LANCZOS)
    mask = Image.new("L", (w * 2, h * 2), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), h * .3, 255)
    return Image.composite(out, Image.new("RGB", (w, h), back), mask.resize((w, h), Image.Resampling.LANCZOS))


class AuraPicker(Overlay):
    """``done(aura)`` with the name the game uses, or "None"."""

    def __init__(self, app, car, current, done) -> None:
        super().__init__(app, tr("Aura"), 916)
        self.done = done
        self.value = auras.WRONG.get(current, current) or "None"
        self.lost = self.value != "None" and not auras.known(self.value)
        left, right = frame(self.body, "pn"), frame(self.body, "pn")
        left.pack(side="left", anchor="n")
        right.pack(side="right", anchor="n")
        self._title(left, "Type", 406)
        self.types = Choices(left, self._type, 2, 406, 47, (66, 35), _thumb)
        self.types.pack()
        self.stage = Stage(right, car)
        self.stage.pack()
        self.note = Text(right, "", 13, "mu", bg="pn", width=440)
        self.note.pack(pady=(4, 6))
        self.title = self._title(right, "Color", 440)
        self.colors = Choices(right, self._color, 3, 440, 30, (18, 18), lambda key, w, h, back: dot(key, w, back))
        self.colors.pack()
        self.ok = self.button(tr("Use this aura"), self._use, "primary")
        self.button(tr("Cancel"), self.close)
        self.refresh()

    @staticmethod
    def _title(master, text, width) -> Text:
        out = Text(master, tr(text), 16, family=BOLD, bg="pn", width=width)
        out.pack(pady=(0, 6))
        return out

    def _type(self, kind) -> None:
        if kind == "None":
            self.value = "None"
        elif kind != auras.kind(self.value):           # the same color, when this type has it
            options, mine = auras.of(kind), auras.colors(self.value)
            self.value = next((a for a in options if auras.colors(a) == mine), options[0]) if auras.known(self.value) else options[0]
        self.lost = False
        self.refresh()

    def _color(self, aura) -> None:
        self.value = aura
        self.refresh()

    def refresh(self) -> None:
        kind = auras.kind(self.value)
        self.types.set([("None", tr("None"))] + list(auras.TYPES), kind or (None if self.lost else "None"))
        self.stage.set(self.value if kind else None)
        self.colors.set([(a, auras.color_name(a)) for a in auras.of(kind)] if kind else [], self.value)
        self.title.set(tr("Color") if kind else "")
        self.note.set(tr("The game does not have the aura this car has now. Choose another one.") if self.lost else
                      tr("An approximate drawing, with the colors and textures of the game.") if kind else tr("Choose a type to see it on the car."))
        self.ok.set(enabled=not self.lost)

    def _use(self) -> None:
        self.close()
        self.done(self.value)
