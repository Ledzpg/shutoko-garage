"""Choosing the paint of a car: factory colors, the game's custom palette and any other color."""

from __future__ import annotations

import colorsys
import tkinter as tk

from PIL import Image, ImageDraw, ImageTk

from utils import car_colors, car_names
from utils.i18n import t, tr

from . import paint_sample
from .kit import BOLD, TITLE, Btn, Overlay, Paint, Tabs, Text, col, entry, frame, num

COLUMNS = 11                    # the palette has eleven groups of six shades


def level(value: float) -> str:
    """Metallic and matte the way the game writes them."""
    return num(value, 1 if abs(value * 10 - round(value * 10)) < 1e-3 else 2)


class Sample(Paint):
    """Piece of bodywork in the chosen paint."""

    def __init__(self, master, height=130, bg="bg") -> None:
        super().__init__(master, 100, height, bg)
        self.main, self.sub, self._image = ("#808080", 0.0, 0.0), None, None

    def set(self, main, sub=None) -> None:
        if (main, sub) != (self.main, self.sub):
            self.main, self.sub = main, sub
            self.redraw()

    def draw(self) -> None:
        w, h = self.winfo_width(), self.px(self.lh)
        if w < 20:
            return
        self._image = ImageTk.PhotoImage(paint_sample.render((w, h), col(self.back), self.main, self.sub, self.px(10)), master=self)
        self.create_image(0, 0, image=self._image, anchor="nw")


class Swatches(Paint):
    """Grid of colors on one canvas. items: (key, color, second color or None)."""

    GAP = 4

    def __init__(self, master, columns, command, on_hover=None, height=30, bg="bg") -> None:
        super().__init__(master, 100, height, bg, focusable=True)
        self.items, self.columns, self.cell, self.command, self.on_hover = [], columns, height, command, on_hover
        self.value = self.over = None
        self.bind("<Button-1>", self._click)
        self.bind("<Motion>", lambda e: self._hover(self._at(e.x, e.y)))
        self.bind("<Leave>", lambda e: self._hover(None))
        for key, d in (("<Left>", -1), ("<Right>", 1), ("<Up>", -columns), ("<Down>", columns)):
            self.bind(key, lambda e, d=d: self._move(d))
        tk.Canvas.configure(self, cursor="hand2")

    def set(self, items, value) -> None:
        self.items, self.value = list(items), value
        rows = -(-len(self.items) // self.columns)
        self.size(height=max(1, rows * (self.cell + self.GAP) - self.GAP))
        self.redraw()

    def _step(self) -> float:
        return (self.w + self.GAP) / self.columns

    def _at(self, x, y):
        c, r = int(x / self.k / self._step()), int(y / self.k / (self.cell + self.GAP))
        i = r * self.columns + c
        return i if 0 <= c < self.columns and 0 <= i < len(self.items) else None

    def _hover(self, i) -> None:
        if i != self.over:
            self.over = i
            self.redraw()
            if self.on_hover:
                self.on_hover(None if i is None else self.items[i][0])

    def _click(self, e):
        self.take_focus()
        i = self._at(e.x, e.y)
        if i is not None:
            self.command(self.items[i][0])

    def _move(self, d):
        keys = [i[0] for i in self.items]
        i = keys.index(self.value) + d if self.value in keys else 0
        if 0 <= i < len(keys):
            self.command(keys[i])
        return "break"

    def draw(self) -> None:
        step, h = self._step(), self.cell
        for i, (key, main, sub) in enumerate(self.items):
            x, y = (i % self.columns) * step, (i // self.columns) * (h + self.GAP)
            w = step - self.GAP
            on = key == self.value
            if on or i == self.over:
                self.box(x, y, w, h, 7, None, "ink" if on else "bd", line=2)
            inset = 4 if on else 0
            self.box(x + inset, y + inset, w - 2 * inset, h - 2 * inset, 4 if on else 7, main, None if on or i == self.over else "ln")
            if sub and sub != main:
                a, b, c, d = self.px(x + w - inset - 3), self.px(y + inset + 3), self.px(x + inset + 3), self.px(y + h - inset - 3)
                self.create_polygon(a, b, a, d, c, d, fill=sub, outline="")
        if self.ring:
            self.box(0, 0, self.w, self.lh, 7, None, "up", line=1)


class Slider(Paint):
    """Name, track and value from 0 to 1 in tenths, like the game's."""

    def __init__(self, master, label, command, bg="bg", width=100, step=.1) -> None:
        super().__init__(master, width, 40, bg, focusable=True)
        self.label, self.command, self.step, self.value, self.enabled = label, command, step, 0.0, True
        self.bind("<Button-1>", lambda e: (self.take_focus(), self._to(e.x)))
        self.bind("<B1-Motion>", lambda e: self._to(e.x))
        self.bind("<Left>", lambda e: self._change(self.value - self.step))
        self.bind("<Right>", lambda e: self._change(self.value + self.step))
        tk.Canvas.configure(self, cursor="hand2")

    def _track(self):
        return 92, self.w - 48

    def _to(self, x) -> None:
        a, b = self._track()
        self._change((x / self.k - a) / max(1, b - a))

    def _change(self, value):
        value = round(max(0.0, min(1.0, round(value / self.step) * self.step)), 3)
        if abs(value - self.value) > 1e-6:
            self.set(value)
            self.command(value)
        return "break"

    def set(self, value) -> None:
        if value != self.value:
            self.value = value
            self.redraw()

    def draw(self) -> None:
        a, b = self._track()
        x, y = a + (b - a) * self.value, 20
        self.text(0, y, self.label, 16, "ink", BOLD)
        self.box(a, y - 3, b - a, 6, 3, "hv")
        if x - a > 6:
            self.box(a, y - 3, x - a, 6, 3, "ink")
        self.box(x - 9, y - 9, 18, 18, 9, "ink", "up" if self.ring else "pn", line=2)
        self.text(self.w, y, level(self.value), 17, "ink", TITLE, "e")


class Field(Paint):
    """Every hue across and every saturation down, at the chosen brightness."""

    def __init__(self, master, command, height=150, bg="pn") -> None:
        super().__init__(master, 100, height, bg, focusable=True)
        self.command, self.hue, self.sat, self.val, self._image = command, 0.0, 1.0, 1.0, None
        self.bind("<Button-1>", lambda e: (self.take_focus(), self._to(e)))
        self.bind("<B1-Motion>", self._to)
        for key, dh, ds in (("<Left>", -.01, 0), ("<Right>", .01, 0), ("<Up>", 0, -.02), ("<Down>", 0, .02)):
            self.bind(key, lambda e, dh=dh, ds=ds: self._go(self.hue + dh, self.sat + ds))
        tk.Canvas.configure(self, cursor="crosshair")

    def _to(self, e) -> None:
        self._go(e.x / max(1, self.winfo_width()), e.y / max(1, self.winfo_height()))

    def _go(self, hue, sat):
        self.hue, self.sat = max(0.0, min(.999, hue)), max(0.0, min(1.0, sat))
        self.redraw()
        self.command()
        return "break"

    def set(self, hue, sat, val) -> None:
        self.hue, self.sat, self.val = hue, sat, val
        self.redraw()

    def draw(self) -> None:
        w, h = self.winfo_width(), self.winfo_height()
        if w < 20:
            return
        ramp = Image.linear_gradient("L")
        hsv = Image.merge("HSV", (ramp.rotate(90).resize((w, h)), ramp.resize((w, h)), Image.new("L", (w, h), max(30, round(self.val * 255)))))
        mask = Image.new("L", (w * 2, h * 2), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), self.px(8) * 2, fill=255)
        base = Image.new("RGB", (w, h), col(self.back))
        base.paste(hsv.convert("RGB"), (0, 0), mask.resize((w, h)))
        self._image = ImageTk.PhotoImage(base, master=self)
        self.create_image(0, 0, image=self._image, anchor="nw")
        x, y, r = self.hue * w, self.sat * h, self.px(7)
        for d, c in ((1, "#000000"), (0, "#ffffff")):
            self.create_oval(x - r - d, y - r - d, x + r + d, y + r + d, outline=c, width=2)
        if self.ring:
            self.box(0, 0, self.w, self.h, 8, None, "up", line=2)


class OtherColors(Overlay):
    """Any color, by picking, by red, green and blue or by its code."""

    def __init__(self, app, main, done) -> None:
        super().__init__(app, tr("Other colors"), 560)
        self.done = done
        self.color, self.metal, self.matte = main
        self.sample = Sample(self.body, 120, "pn")
        self.sample.pack(fill="x", pady=(0, 12))
        self.field = Field(self.body, self._picked)
        self.field.pack(fill="x")
        self.bright = Slider(self.body, tr("Brightness"), self._bright, "pn", step=.01)
        self.bright.pack(fill="x", pady=(8, 0))
        row = frame(self.body, "pn")
        row.pack(fill="x", pady=(8, 8))
        self.boxes = {}
        for key, width in (("R", 76), ("G", 76), ("B", 76), ("HEX", 124)):
            Text(row, key, 16, "mu", BOLD, "pn", 38 if key == "HEX" else 14).pack(side="left", padx=(0 if key == "R" else 14, 8))
            e = self.boxes[key] = entry(row, "bg", width, 40, 16)
            e.pack(side="left")
            for event in ("<Return>", "<FocusOut>"):
                e.bind(event, lambda ev, k=key: self._typed(k))
        self.metallic = Slider(self.body, tr("Metallic"), lambda v: self._level("metal", v), "pn")
        self.metallic.pack(fill="x")
        self.matt = Slider(self.body, tr("Matte"), lambda v: self._level("matte", v), "pn")
        self.matt.pack(fill="x")
        self.button(tr("Use this color"), self.use, "primary")
        self.button(tr("Cancel"), self.close)
        self.metallic.set(self.metal)
        self.matt.set(self.matte)
        self._from_color()

    def _level(self, which, value) -> None:
        setattr(self, which, value)
        self.show()

    def _from_color(self) -> None:
        r, g, b = (int(self.color[i:i + 2], 16) / 255 for i in (1, 3, 5))
        hue, sat, val = colorsys.rgb_to_hsv(r, g, b)
        self.field.set(hue if sat and val else self.field.hue, sat if val else self.field.sat, val)
        self.bright.set(round(val, 2))
        self.show()

    def _picked(self) -> None:
        self.color = "#%02x%02x%02x" % tuple(round(v * 255) for v in colorsys.hsv_to_rgb(self.field.hue, self.field.sat, self.field.val))
        self.show()

    def _bright(self, value) -> None:
        self.field.val = value
        self.field.redraw()
        self._picked()

    def _typed(self, key) -> None:
        text = self.boxes[key].get().strip().lstrip("#").lower()
        try:
            if key == "HEX":
                if len(text) != 6:
                    raise ValueError
                color = f"#{int(text, 16):06x}"
            else:
                i = 1 + 2 * "RGB".index(key)
                value = int(text)
                if not 0 <= value <= 255:
                    raise ValueError
                color = self.color[:i] + f"{value:02x}" + self.color[i + 2:]
        except ValueError:
            self.bell()
            self.show()
            return
        if color != self.color:
            self.color = color
            self._from_color()

    def show(self) -> None:
        self.sample.set((self.color, self.metal, self.matte))
        values = {k: str(int(self.color[i:i + 2], 16)) for k, i in (("R", 1), ("G", 3), ("B", 5))} | {"HEX": self.color[1:].upper()}
        for key, e in self.boxes.items():
            if e.get() != values[key]:
                e.delete(0, "end")
                e.insert(0, values[key])

    def use(self) -> None:
        self.close()
        self.done((self.color, self.metal, self.matte))


class PaintPicker:
    """Sample, tabs and swatches. ``command(choice)`` gets the choices described in utils.car_colors."""

    def __init__(self, app, master, command, wide=False, bg="bg") -> None:
        self.app, self.command, self.code, self.choice, self.slot, self.base = app, command, None, None, "main", None
        f = self.frame = frame(master, bg)
        left = right = f
        if wide:
            f.grid_columnconfigure((0, 1), weight=1, uniform="p")
            left, right = frame(f, bg), frame(f, bg)
            left.grid(row=0, column=0, sticky="new", padx=(0, 20))
            right.grid(row=0, column=1, sticky="new", padx=(20, 0))
        if wide:
            self.sample = Sample(left, 176, bg)
            self.words, self._place = frame(left, bg), {"fill": "x"}
            self.words.pack(fill="x", pady=(10, 0))
        else:                                   # the car itself is on the screen: a small piece of the finish is enough
            head = frame(left, bg)
            head.pack(fill="x")
            self.sample = Sample(head, 60, bg)
            self.sample.size(width=132)
            self.words, self._place = frame(head, bg), {"side": "left", "padx": (0, 14)}
            self.words.pack(side="left", fill="x", expand=True)
        self.name = Text(self.words, "", 20, family=TITLE, bg=bg)
        self.name.pack(fill="x")
        self.detail = Text(self.words, "", 15, "mu", bg=bg)
        self.detail.pack(fill="x", pady=(2, 0))
        self.none = Text(right, tr("This car has a single look in the game, so there is no color to choose."), 16, "mu", bg=bg)
        self.kinds = frame(right, bg)
        self.kind = Tabs(self.kinds, (("factory", tr("Factory")), ("own", tr("Custom"))), lambda k: self.refresh(), True, bg, 15, 42)
        self.kind.pack(fill="x")
        self.stock = Swatches(right, 8, self._factory, self._point, 40, bg)
        self.own = frame(right, bg)
        self.part = Tabs(self.own, (("main", tr("Main color")), ("sub", tr("Second color"))), self._part, True, bg, 15, 38)
        self.palette = Swatches(self.own, COLUMNS, self._own, None, 24, bg)
        self.palette.pack(fill="x")
        self.other = Btn(self.own, tr("Other colors"), self._other, "quiet", 40, size=15, bg=bg)
        self.other.pack(anchor="w", pady=(10, 4))
        self.metal = Slider(self.own, tr("Metallic"), lambda v: self._level(1, v), bg)
        self.metal.pack(fill="x")
        self.matte = Slider(self.own, tr("Matte"), lambda v: self._level(2, v), bg)
        self.matte.pack(fill="x")
        self._top = 0 if wide else 12

    # -- state --
    def set(self, code, choice) -> None:
        """Show another car, or the paint the car has now."""
        fresh = code != self.code
        self.code, self.choice = code, choice
        if choice["factory"] is not None:
            self.base = choice["factory"]
        if fresh:
            self.slot = "main"
            self.part.choose("main", False)
            self.kind.choose("own" if choice["factory"] is None and car_colors.allows_custom(code) else "factory", False)
        elif choice["factory"] is None and car_colors.allows_custom(code):
            self.kind.choose("own", False)
        self.refresh()

    def _paint(self) -> tuple:
        """The paint the custom controls start from."""
        main, sub = car_colors.look(self.code, self.choice)
        now = (sub or main) if self.slot == "sub" else main
        if self.choice["factory"] is not None and now:
            now = (now[0], 0.0, 0.0)
        return now or ("#ffffff", 0.0, 0.0)

    def _send(self, choice) -> None:
        self.choice = choice
        self.refresh()
        self.command(choice)

    def _factory(self, color_id) -> None:
        if self.choice["factory"] != color_id:
            self.base = color_id
            self._send({"factory": color_id, "main": None, "sub": None})

    def _use(self, paint) -> None:
        start = self._paint() if self.choice["factory"] is not None else None
        if self.slot == "sub":
            slot = self.slot
            self.slot = "main"
            main = self._paint()
            self.slot = slot
            self._send(car_colors.own(self.code, main, paint, self.base))
        else:
            self._send(car_colors.own(self.code, paint, None if start else self.choice["sub"], self.base))

    def _own(self, color) -> None:
        self._use((color, *self._paint()[1:]))

    def _level(self, i, value) -> None:
        paint = list(self._paint())
        paint[i] = value
        self._use(tuple(paint))

    def _other(self) -> None:
        OtherColors(self.app, self._paint(), self._use)

    def _part(self, slot) -> None:
        self.slot = slot
        self.refresh()

    def _point(self, color_id) -> None:
        """The name follows the pointer over the factory colors."""
        c = car_colors.find(self.code, self.choice["factory"] if color_id is None else color_id)
        if self.choice["factory"] is not None or color_id is not None:
            self.name.set(c.name if c else "")
        else:
            self._title()

    def _title(self) -> None:
        c = self.choice
        if c["factory"] is not None:
            found = car_colors.find(self.code, c["factory"])
            self.name.set(found.name if found else tr("The car's own look") if not car_colors.factory(self.code) else tr("Factory color"))
            self.detail.set(tr("Factory color") if found else "")
            return
        self.name.set(tr("Custom color") + " #" + c["main"][0][1:].upper() + (" / #" + c["sub"][0][1:].upper() if c["sub"] else ""))
        self.detail.set(f"{tr('Metallic')} {level(c['main'][1])}, {tr('matte')} {level(c['main'][2])}")

    def refresh(self) -> None:
        code, colors, custom = self.code, car_colors.factory(self.code), car_colors.allows_custom(self.code)
        main, sub = car_colors.look(code, self.choice)
        if main:
            self.sample.set(main, sub)
            self.sample.pack(before=self.words, **self._place)
        else:
            self.sample.pack_forget()
        self._title()
        for w in (self.none, self.kinds, self.stock, self.own, self.part):
            w.pack_forget()
        if not colors:
            self.none.pack(fill="x", pady=(self._top, 0))
            return
        if custom:
            self.kinds.pack(fill="x", pady=(self._top, 12))
        if self.kind.value == "factory" or not custom:
            self.stock.set([(c.id, c.main, c.sub) for c in colors], self.choice["factory"])
            self.stock.pack(fill="x", pady=(0 if custom else self._top, 0))
            return
        if car_colors.two_tone(code) or self.choice["sub"]:
            self.part.pack(fill="x", pady=(0, 10), before=self.palette)
        paint = self._paint()
        shades = car_colors.palette()
        rows = [shades[g * car_colors.SHADES + s] for s in range(car_colors.SHADES) for g in range(COLUMNS)]
        self.palette.set([(c, c, None) for c in rows], paint[0] if self.choice["factory"] is None else None)
        self.metal.set(paint[1])
        self.matte.set(paint[2])
        self.own.pack(fill="x")


class ColorDialog(Overlay):
    """The paint of a car that is not in the garage yet. ``done(choice)`` with what was chosen."""

    def __init__(self, app, code, choice, done) -> None:
        super().__init__(app, t("Color of the {car}", car=car_names.name(code)), 860)
        self.choice, self.done = choice, done
        picker = PaintPicker(app, self.body, lambda c: setattr(self, "choice", c), True, "pn")
        picker.frame.pack(fill="x")
        picker.set(code, choice)
        self.button(tr("Use this color"), self.use, "primary")
        self.button(tr("Cancel"), self.close)

    def use(self) -> None:
        self.close()
        self.done(self.choice)


__all__ = ["PaintPicker", "OtherColors", "Sample", "ColorDialog"]
