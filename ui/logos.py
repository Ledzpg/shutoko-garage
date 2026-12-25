"""Logos of beaten teams and opponents on the sides of the car: which ones, in which design."""

from __future__ import annotations

import functools
import math
import tkinter as tk

from PIL import Image, ImageTk

from utils import car_looks, car_names, car_specs, opponents as O, paths
from utils.i18n import t, tr

from .kit import BODY, BOLD, Btn, Check, Overlay, Paint, Scroll, Tabs, Text, col, frame

KINDS = (("Team", "Teams"), ("Boss", "Bosses"), ("Wand", "Wanderers"))
LOGO_CM = 12.5                    # size on the car, at the smallest scale


@functools.lru_cache(maxsize=1)
def _sheet():
    with Image.open(paths.resource("img", "logos.webp")) as im:
        return im.convert("RGBA")


@functools.lru_cache(maxsize=900)
def picture(logo: str, size: int, down: bool = False):
    about = car_looks.logo_sheet()
    c, i = about["cell"], about["names"].index(logo)
    x, y = i % about["columns"] * c, i // about["columns"] * c
    im = _sheet().crop((x, y, x + c, y + c)).resize((size, size), Image.LANCZOS)
    return ImageTk.PhotoImage(im.rotate(180) if down else im)


class Sides(Paint):
    """The two sides of the car, between the wheels, with the logos to scale."""

    SPAN, TALL = 300, 118         # cm shown

    def __init__(self, master, code) -> None:
        super().__init__(master, 752, 190, "pn")
        self.spec, self.spots, self.down = car_specs.get(code) or {}, [], False

    def set(self, spots, down) -> None:
        self.spots, self.down = spots, down
        self.redraw()

    def draw(self) -> None:
        w = (self.w - 16) / 2
        for i, (side, label) in enumerate((("left", tr("Left side")), ("right", tr("Right side")))):
            x0, k, road = i * (w + 16), w / self.SPAN, 170.0
            self.box(x0, 0, w, 186, 12, "bg")
            self.text(x0 + 14, 16, label, 14, "mu", BOLD)
            x = lambda cm: x0 + w / 2 + cm * k
            y = lambda cm: road - cm * k
            sill, belt = self.spec.get("clearance", 135) / 10 + 6, min(82, self.spec.get("height", 1300) / 10 * .64)
            self.create_rectangle(self.px(x0 + 1), self.px(y(belt)), self.px(x0 + w - 1), self.px(y(sill)), fill=col("rs"), width=0)
            for cm in (-62, 62):
                self.create_line(self.px(x(cm)), self.px(y(belt)), self.px(x(cm)), self.px(y(sill)), fill=col("bd"))
            base = self.spec.get("wheelbase", 2500) / 20
            for cm in (-base, base):
                for r, color in ((36, "bg"), (31, "mu"), (20, "rs")):
                    a, b, c, d = max(x0 + 1, x(cm - r)), y(31 + r), min(x0 + w - 1, x(cm + r)), y(31 - r)
                    if color == "bg":
                        self.create_rectangle(self.px(a), self.px(y(48)), self.px(c), self.px(y(0)), fill=col(color), width=0)
                    self._disc(x(cm), y(31), r * k, x0 + 1, x0 + w - 1, col(color))
            self.create_line(self.px(x0 + 12), self.px(road), self.px(x0 + w - 12), self.px(road), fill=col("ln"))
            size = self.px(LOGO_CM * k)
            for logo, where, along, height in self.spots:
                if where == side:
                    self.create_image(self.px(x(along)), self.px(y(height)), image=picture(logo, size, self.down))

    def _disc(self, cx, cy, r, left, right, color) -> None:
        """A circle cut at the edges of the picture."""
        pts = []
        for n in range(48):
            a = n * math.tau / 48
            pts += [self.px(min(right, max(left, cx + r * math.cos(a)))), self.px(cy + r * math.sin(a))]
        self.create_polygon(*pts, fill=color, width=0)


class LogoGrid(Paint):
    """Logos to pick from, by group. The number is the order on the car."""

    CELL, HEAD = 66, 34

    def __init__(self, master, logos, chosen, limit, changed) -> None:
        super().__init__(master, 680, 200, "pn", focusable=True)
        self.groups = [(tr(title), [n for n in logos if n.startswith(kind)]) for kind, title in KINDS]
        self.logos, self.chosen, self.limit, self.changed = logos, chosen, limit, changed
        self.over, self.cells = None, {}
        self.bind("<Button-1>", lambda e: (self.take_focus(), self.flip(self._at(e))))
        self.bind("<Motion>", lambda e: self.point(self._at(e)))
        self.bind("<Leave>", lambda e: self.point(None))
        self.bind("<space>", lambda e: self.flip(self.over))
        for key, step in (("<Left>", -1), ("<Right>", 1), ("<Up>", -10), ("<Down>", 10)):
            self.bind(key, lambda e, s=step: self._move(s))
        tk.Canvas.configure(self, cursor="hand2")

    def _at(self, e):
        x, y = e.x / self.k, e.y / self.k
        return next((n for n, (a, b) in self.cells.items() if a <= x < a + self.CELL and b <= y < b + self.CELL), None)

    def _move(self, step) -> str:
        i = self.logos.index(self.over) + step if self.over in self.logos else 0
        self.point(self.logos[max(0, min(len(self.logos) - 1, i))])
        return "break"

    def point(self, logo) -> None:
        if logo != self.over:
            self.over = logo
            self.redraw()
            self.changed()

    def flip(self, logo) -> None:
        if logo is None:
            return
        if logo in self.chosen:
            self.chosen.remove(logo)
        elif len(self.chosen) < self.limit:
            self.chosen.append(logo)
        self.redraw()
        self.changed()

    def draw(self) -> None:
        self.cells, y, across = {}, 0, max(1, int(self.w // self.CELL))
        for title, logos in self.groups:
            if not logos:
                continue
            self.text(2, y + 17, title, 16, "mu", BOLD)
            y += self.HEAD
            for i, logo in enumerate(logos):
                a, b = i % across * self.CELL, y + i // across * self.CELL
                self.cells[logo] = a, b
                on = logo in self.chosen
                if on or logo == self.over:
                    self.box(a + 2, b + 2, self.CELL - 4, self.CELL - 4, 10, "rs", "ac" if on else "bd", 2 if on else 1)
                self.create_image(self.px(a + self.CELL / 2), self.px(b + self.CELL / 2), image=picture(logo, self.px(48)))
                if on:
                    self.box(a + self.CELL - 25, b + 3, 22, 18, 9, "ac")
                    self.text(a + self.CELL - 14, b + 12, str(self.chosen.index(logo) + 1), 13, "on", BOLD, "center")
            y += ((len(logos) - 1) // across + 1) * self.CELL + 12
        self.size(height=y)


class LogoPicker(Overlay):
    def __init__(self, app, logos, chosen, limit, done) -> None:
        super().__init__(app, tr("Which logos"), 760, 700)
        self.done, self.limit, self.logos = done, limit, logos
        self.paragraph(tr("Only teams and opponents already beaten in this save. For a team, every member has to be beaten."), size=15)
        self.status = self.paragraph("", "ink", 16)
        area = Scroll(self.body, "pn")
        area.pack(fill="both", expand=True)
        self.grid_ = LogoGrid(area, logos, list(chosen), limit, self.write)
        self.grid_.pack(fill="x")
        self.ok = self.button(tr("Use these logos"), self.use, "primary")
        self.button(tr("Cancel"), self.close)
        self.button(tr("Fill in order"), self.fill, side="left")
        self.button(tr("Clear"), self.clear, side="left")
        self.write()

    def write(self) -> None:
        n, over = len(self.grid_.chosen), self.grid_.over
        text = t("{n} of {m} places", n=n, m=self.limit)
        if over:
            text += "  ·  " + O.logo_name(over)
        self.status.set(text)
        self.ok.set(enabled=n > 0)

    def fill(self) -> None:
        g = self.grid_
        g.chosen += [n for n in self.logos if n not in g.chosen][:self.limit - len(g.chosen)]
        g.redraw()
        self.write()

    def clear(self) -> None:
        self.grid_.chosen.clear()
        self.grid_.redraw()
        self.write()

    def use(self) -> None:
        chosen = list(self.grid_.chosen)
        self.close()
        self.done(chosen)


class LogoDesign(Overlay):
    """Puts together the vinyls that an opponent asks for. ``done(spots, down, replace)`` when accepted."""

    def __init__(self, app, car, need, done) -> None:
        super().__init__(app, tr("Logos on the sides of the car"), 800)
        self.done, self.need = done, need
        won = O.beaten_logos(app.save)
        self.logos = [n for n in won if car_looks.accepts(car.code, n)]
        self.on_body = len(car.s["BodyStickers_0"]["Map"])
        self.on_wing = car_looks.vinyl_count(car) - self.on_body
        self.design, self.picked = "row", None
        self.paragraph(t("Logos of teams and opponents you have beaten, at the smallest size the game has (10%). This opponent asks for {n} vinyls.", n=need), size=15)
        if len(self.logos) < len(won):
            self.paragraph(t("Logos left out because the game does not accept them on a {maker}: {n}.", maker=car_names.maker(car.code), n=len(won) - len(self.logos)), size=15)
        names = {"row": "10 a side, 1 row", "block": "10 a side, 2 rows", "full": "20 a side", "one": "20 on the left", "stack": "All on one spot"}
        self.tabs = Tabs(self.body, [(k, tr(v)) for k, v in names.items()], self.choose, True, "pn", 15, 42)
        self.tabs.pack(fill="x", pady=(0, 12))
        self.view = Sides(self.body, car.code)
        self.view.pack(fill="x", pady=(0, 12))
        row = frame(self.body, "pn")
        row.pack(fill="x", pady=(0, 6))
        self.which = Btn(row, tr("Choose the logos"), self.pick, "quiet", 44, None, 16, 18, "pn")
        self.which.pack(side="left")
        self.count = Text(row, "", 15, "mu", bg="pn", width=480)
        self.count.pack(side="left", fill="x", expand=True, padx=(16, 0))
        self.down = Check(self.body, tr("Upside down (turned 180°)"), False, self.write)
        self.down.pack(fill="x", pady=(4, 0))
        self.replace = Check(self.body, t("Take off the {n} vinyls already on the body", n=self.on_body), self.on_wing + self.on_body >= need, self.write)
        if self.on_body:
            self.replace.pack(fill="x", pady=(4, 0))
        self.warn = self.paragraph("", "wn", 15, (6, 0))
        self.go = self.button(tr("Put them on the car"), self.use, "primary")
        self.button(tr("Cancel"), self.close)
        self.write()

    @property
    def places(self) -> int:
        """How many different logos the design can show."""
        sides, columns, rows = car_looks.DESIGNS[self.design]
        return len(sides) * columns * len(rows)

    def chosen(self) -> list[str]:
        return (self.picked or self.logos)[:self.places]

    def choose(self, design) -> None:
        self.design = design
        self.write()

    def pick(self) -> None:
        def done(logos):
            self.picked = logos
            self.write()
        LogoPicker(self.app, self.logos, self.chosen(), self.places, done)

    def write(self) -> None:
        self.spots = car_looks.layout(self.design, self.chosen())
        self.view.set(self.spots, self.down.value)
        n, places = len(self.chosen()), self.places
        self.count.set(t("{n} logos, repeated to fill the {m} places", n=n, m=places) if n < places else
                       t("Logos used: {n} of {m} available", n=n, m=len(self.logos)))
        kept = 0 if self.replace.value else self.on_body
        fits = kept + len(self.spots) <= car_looks.BODY_SLOTS
        self.warn.set("" if fits else t("The game takes {n} vinyls on the body, and this would make {m}.", n=car_looks.BODY_SLOTS, m=kept + len(self.spots)))
        self.go.set(enabled=fits)

    def use(self) -> None:
        spots, down, replace = self.spots, self.down.value, bool(self.on_body and self.replace.value)
        self.close()
        self.done(spots, down, replace)
