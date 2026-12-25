"""Wheels of the car: model and color, on both axles or on one of them."""

from __future__ import annotations

import functools
import os
import tkinter as tk

from PIL import Image, ImageTk

from utils import car_looks, car_views, paths, tire_limits
from utils.i18n import t, tr

from .kit import BODY, BOLD, Btn, Overlay, Paint, Scroll, Tabs, Text, frame

CELL, SHEET, COLUMNS = 200, 144, 10           # pictures of a model side by side; sheet with the first color of every model


@functools.lru_cache(maxsize=8)
def _file(name: str):
    with Image.open(paths.resource("img", "wheels", f"{name}.webp")) as im:
        return im.convert("RGBa")


def image(model: str, color: int, size: int):
    """A wheel, in the size of the file that is enough for ``size``, or None when there is no picture of it."""
    models = car_looks.wheel_models()
    if model not in models or not 0 <= color < len(models[model]["colors"]):
        return None
    try:
        if color == 0 and size <= SHEET:
            i = list(models).index(model)
            x, y, cell, im = i % COLUMNS * SHEET, i // COLUMNS * SHEET, SHEET, _file("all")
        else:
            x, y, cell, im = color * CELL, 0, CELL, _file(model)
    except OSError:
        return None
    return im.crop((x, y, x + cell, y + cell))


@functools.lru_cache(maxsize=400)
def picture(model: str, color: int, size: int):
    im = image(model, color, size)
    return im and ImageTk.PhotoImage(im.resize((size, size), Image.LANCZOS).convert("RGBA"))


@functools.lru_cache(maxsize=200)
def factory(code: str):
    """The wheel a car left the factory with, or None."""
    about = car_views.about()
    i, c, across = about["wheels"].get(code), about["wheel_cell"], about["wheel_columns"]
    return None if i is None else _file("factory").crop((i % across * c, i // across * c, i % across * c + c, i // across * c + c))


@functools.lru_cache(maxsize=60)
def factory_picture(code: str, size: int):
    im = factory(code)
    return im and ImageTk.PhotoImage(im.resize((size, size), Image.LANCZOS).convert("RGBA"))


def label(model: str) -> str:
    return tr("Original wheels of the car") if model in car_looks.FACTORY else car_looks.wheel_name(model)


class Pair(Paint):
    """The front and the rear wheel, with their sizes. A click picks which one to change."""

    SIZE = 170

    def __init__(self, master, command) -> None:
        super().__init__(master, 380, 232, "bg")
        self.command, self.code, self.wheels, self.sizes, self.where = command, "", {}, {}, ()
        self.bind("<Button-1>", lambda e: command(self._at(e)))
        tk.Canvas.configure(self, cursor="hand2")

    def _at(self, e) -> str:
        return "front" if e.x < self.winfo_width() / 2 else "rear"

    def set(self, code, wheels, sizes, where) -> None:
        self.code, self.wheels, self.sizes, self.where = code, wheels, sizes, where
        self.redraw()

    def draw(self) -> None:
        w = (self.w - 16) / 2
        size = min(self.SIZE, w - 20)
        for i, (side, name) in enumerate((("front", tr("At the front")), ("rear", tr("At the rear")))):
            x = i * (w + 16)
            self.box(x, 0, w, 230, 12, "pn", "ac" if side in self.where else "ln", 2 if side in self.where else 1)
            model, color = self.wheels.get(side, ("Normal", 0))
            image = factory_picture(self.code, self.px(size)) if model in car_looks.FACTORY else picture(model, color, self.px(size))
            if image:
                self.create_image(self.px(x + w / 2), self.px(10 + self.SIZE / 2), image=image)
            else:
                self.text(x + w / 2, 10 + self.SIZE / 2, label(model), 15, "mu", BODY, "center", width=w - 40, justify="center")
            self.text(x + 14, 207, name, 16, "ink", BOLD)
            self.text(x + w - 14, 207, self.sizes.get(side, ""), 14, "mu", BODY, "e")


class Pictures(Paint):
    """Little pictures to pick from. items: (key, model, color)."""

    def __init__(self, master, cell, command, on_hover, bg="bg") -> None:
        super().__init__(master, 100, cell, bg, focusable=True)
        self.cell, self.command, self.on_hover = cell, command, on_hover
        self.items, self.value, self.over = [], None, None
        self.bind("<Button-1>", self._click)
        self.bind("<Motion>", lambda e: self._hover(self._at(e)))
        self.bind("<Leave>", lambda e: self._hover(None))
        for key, step in (("<Left>", -1), ("<Right>", 1)):
            self.bind(key, lambda e, s=step: self._move(s))
        self.bind("<Up>", lambda e: self._move(-self.across))
        self.bind("<Down>", lambda e: self._move(self.across))
        tk.Canvas.configure(self, cursor="hand2")

    @property
    def across(self) -> int:
        return max(1, int(self.w // self.cell))

    def set(self, items, value) -> None:
        self.items, self.value = list(items), value
        self.redraw()

    def _at(self, e):
        c, r = int(e.x / self.k // self.cell), int(e.y / self.k // self.cell)
        i = r * self.across + c
        return i if 0 <= c < self.across and 0 <= i < len(self.items) else None

    def _hover(self, i) -> None:
        if i != self.over:
            self.over = i
            self.redraw()
            self.on_hover(None if i is None or i >= len(self.items) else self.items[i][0])

    def _click(self, e) -> None:
        self.take_focus()
        i = self._at(e)
        if i is not None:
            self.command(self.items[i][0])

    def _move(self, step) -> str:
        keys = [k for k, *_ in self.items]
        i = keys.index(self.value) + step if self.value in keys else 0
        if 0 <= i < len(keys):
            self.command(keys[i])
        return "break"

    def draw(self) -> None:
        c, across = self.cell, self.across
        self.size(height=max(1, -(-len(self.items) // across)) * c)
        for i, (key, model, color) in enumerate(self.items):
            x, y = i % across * c, i // across * c
            if key == self.value or i == self.over:
                self.box(x + 1, y + 1, c - 2, c - 2, 10, "rs", "ac" if key == self.value else "bd", 2 if key == self.value else 1)
            image = picture(model, color, self.px(c - 10))
            if image:
                self.create_image(self.px(x + c / 2), self.px(y + c / 2), image=image)
        if self.ring:
            self.box(0, 0, self.w, self.lh, 10, None, "up", line=1)


class ModelGrid(Paint):
    """Every wheel of the game, by maker."""

    CELL, TALL, HEAD = 104, 122, 36

    def __init__(self, master, current, command, on_hover) -> None:
        super().__init__(master, 832, 400, "pn", focusable=True)
        self.current, self.command, self.on_hover, self.over, self.cells = current, command, on_hover, None, {}
        self.bind("<Button-1>", lambda e: self._pick(self._at(e)))
        self.bind("<Motion>", lambda e: self.point(self._at(e)))
        self.bind("<Leave>", lambda e: self.point(None))
        for key in ("<Return>", "<space>"):
            self.bind(key, lambda e: self._pick(self.over))
        for key, step in (("<Left>", -1), ("<Right>", 1), ("<Up>", -8), ("<Down>", 8)):
            self.bind(key, lambda e, s=step: self._move(s))
        tk.Canvas.configure(self, cursor="hand2")

    def _at(self, e):
        x, y = e.x / self.k, e.y / self.k
        return next((m for m, (a, b) in self.cells.items() if a <= x < a + self.CELL and b <= y < b + self.TALL), None)

    def _pick(self, model) -> None:
        if model:
            self.command(model)

    def _move(self, step) -> str:
        models = list(self.cells)
        i = models.index(self.over) + step if self.over in models else models.index(self.current) if self.current in models else 0
        self.point(models[max(0, min(len(models) - 1, i))])
        return "break"

    def point(self, model) -> None:
        if model != self.over:
            self.over = model
            self.redraw()
            self.on_hover(model)

    def draw(self) -> None:
        self.cells, y, across, groups = {}, 0, max(1, int(self.w // self.CELL)), {}
        for model, about in car_looks.wheel_models().items():
            groups.setdefault(about["maker"], []).append(model)
        for maker, models in groups.items():
            self.text(4, y + 18, maker, 17, "ink", BOLD)
            y += self.HEAD
            for i, model in enumerate(models):
                a, b = i % across * self.CELL, y + i // across * self.TALL
                self.cells[model] = a, b
                on = model == self.current
                if on or model == self.over:
                    self.box(a + 2, b, self.CELL - 4, self.TALL - 4, 10, "rs", "ac" if on else "bd", 2 if on else 1)
                image = picture(model, 0, self.px(88))
                if image:
                    self.create_image(self.px(a + self.CELL / 2), self.px(b + 50), image=image)
                self.text(a + self.CELL / 2, b + 106, model, 13, "ink" if on or model == self.over else "mu", BODY, "center")
            y += ((len(models) - 1) // across + 1) * self.TALL + 14
        self.size(height=y)


class ModelPicker(Overlay):
    """``done(model)`` with an id of the game, or "Normal" for the wheels the car left the factory with."""

    def __init__(self, app, current, done) -> None:
        super().__init__(app, tr("Wheels"), 900, 740)
        self.done = done
        self.status = self.paragraph("", "mu", 16)
        area = Scroll(self.body, "pn")
        area.pack(fill="both", expand=True)
        self.current = current
        self.grid_ = ModelGrid(area, current, self.choose, self.write)
        self.grid_.pack(fill="x")
        self.button(tr("Cancel"), self.close)
        factory = self.button(tr("Original wheels of the car"), lambda: self.choose("Normal"), side="left")
        factory.set(enabled=current not in car_looks.FACTORY)
        self.write(None)

    def write(self, model) -> None:
        about = car_looks.wheel_models().get(model or self.current)
        name = label(model or self.current)
        n = len(about["colors"]) if about else 0
        self.status.set(name + ("" if not about else "  ·  " + (tr("1 color") if n == 1 else t("{n} colors", n=n))))

    def choose(self, model) -> None:
        self.close()
        self.done(model)


class WheelPicker:
    """``command(sides, model, color)`` with sides among front and rear."""

    PLACES = (("both", "Front + rear"), ("front", "At the front"), ("rear", "At the rear"))

    def __init__(self, master, command) -> None:
        self.command, self.car_id, self.wheels, self.place = command, None, {}, "both"
        f = self.frame = frame(master)
        f.grid_columnconfigure((0, 1), weight=1, uniform="w")
        self.view = Pair(f, self.tap)
        self.view.grid(row=0, column=0, sticky="new", padx=(0, 20))
        side = frame(f)
        side.grid(row=0, column=1, sticky="nsew", padx=(20, 0))
        self.where = Tabs(side, [(k, tr(v)) for k, v in self.PLACES], self.move, True, size=15, height=42)
        self.where.pack(fill="x", pady=(0, 10))
        self.model = Btn(side, "", self.pick, "quiet", 48, 300, 16, 14, align="left", family=BODY, arrow=True)
        self.model.pack(fill="x")
        self.colors = Pictures(side, 62, self.paint, self.point)
        self.name = Text(side, "", 15, "mu")
        self.name.pack(fill="x", pady=(8, 0))

    @property
    def sides(self) -> tuple:
        return tuple(car_looks.AXLES) if self.place == "both" else (self.place,)

    @property
    def now(self) -> tuple:
        """Model and color of the place being changed. With both, the front one."""
        return self.wheels[self.sides[0]]

    def set(self, car) -> None:
        self.code, self.wheels = car.code, car_looks.wheels(car)
        if car.id != self.car_id:
            self.car_id = car.id
            self.place = "both" if self.wheels["front"] == self.wheels["rear"] else "front"
            self.where.choose(self.place, False)
        self.sizes = {}
        for side in car_looks.AXLES:
            width, aspect, inch = (car.get(f"tire:{side}:{k}_0") for k in ("Width", "AspectRatio", "Inchi"))
            self.sizes[side] = f"{width}/{aspect} R{inch}" if inch else ""
        self.show()

    def show(self) -> None:
        model, color = self.now
        self.view.set(self.code, self.wheels, self.sizes, self.sides)
        self.model.set(label(model))
        about = car_looks.wheel_models().get(model)
        if about:
            self.colors.pack(fill="x", pady=(10, 0), before=self.name)
            self.colors.set([(i, model, i) for i in range(len(about["colors"]))], color)
        else:
            self.colors.pack_forget()
        self.point(None)

    def point(self, color) -> None:
        model, now = self.now
        if model in car_looks.FACTORY:
            self.name.set(tr("Choose a model to change them."))
        else:
            self.name.set(car_looks.wheel_color(model, now if color is None else color))

    def tap(self, side) -> None:
        self.where.choose(side, False)
        self.move(side)

    def move(self, place) -> None:
        self.place = place
        self.show()

    def pick(self) -> None:
        def done(model) -> None:
            if (model, 0) != self.now or self.place == "both":
                self.command(self.sides, model, 0)
        ModelPicker(self.frame.winfo_toplevel(), self.now[0], done)

    def paint(self, color) -> None:
        self.command(self.sides, self.now[0], color)
