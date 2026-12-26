"""Brand stickers, in the tuning style of the early 2000s: on the doors, on the hood and on the windows."""

from __future__ import annotations

import tkinter as tk

from utils import car_looks, car_views, opponents as O
from utils.i18n import t, tr

from .car_view import Dressed, contrast, spot_on, wing_spot_on
from .kit import BODY, BOLD, Btn, Check, Overlay, Paint, Scroll, Tabs, Text, col, frame
from .logos import KINDS
from .paint_picker import OtherColors, Swatches
from .stickers import is_logo, known, picture

COLORS = ("#ffffff", "#0b0b0b", "#d3101f", "#ffd400", "#1257d6", "#b9bfc7", "#1f9d3a")
GLASS = "#1b2127"
FAINT = 1.9                       # under this contrast a sticker can hardly be told from the car


def clearest(ground) -> str:
    """White or black, whichever shows better on the car, or another color when neither does on all of it."""
    best = max(COLORS[:2], key=lambda c: contrast(c, ground))
    return best if contrast(best, ground) >= 3 else max(COLORS, key=lambda c: contrast(c, ground))


def brand_name(name: str) -> str:
    row = car_looks.body_brands().get(name) or car_looks.glass_brands().get(name)
    return row[1] if row else O.logo_name(name) if is_logo(name) else name


# ---------- the car, with the stickers to scale ----------
class CarView(Paint):
    """One side of the car, or its hood. A click on a sticker says which one."""

    def __init__(self, master, dressed, zone: str, pick, room: float) -> None:
        super().__init__(master, 812, max(150, min(280 if zone == "doors" else 330, room)), "pn")
        self.dressed, self.code, self.zone, self.pick = dressed, dressed.code, zone, pick
        self.places, self.empty, self.kept, self.side, self.near, self.over, self.areas = [], (), [], "left", False, None, []
        self.bind("<Motion>", lambda e: self._point(self._at(e)))
        self.bind("<Leave>", lambda e: self._point(None))
        self.bind("<Button-1>", self._click)

    def set(self, places, kept, side="left", near=False, empty=()) -> None:
        """``empty``: which of the places have no sticker, and are only outlined. ``kept``: stickers that are on the car and stay there. ``near``: only the part of the side around the stickers, larger."""
        self.places, self.empty, self.kept, self.side, self.near = places, empty, kept, side, near
        self.redraw()

    def _at(self, e):
        x, y = e.x / self.k, e.y / self.k
        return next((i for i, a, b, c, d in self.areas if a <= x <= c and b <= y <= d), None)

    def _point(self, i) -> None:
        if i != self.over:
            self.over = i
            tk.Canvas.configure(self, cursor="hand2" if i is not None else "")
            self.redraw()

    def _click(self, e) -> None:
        i = self._at(e)
        if i is not None:
            self.pick(i)

    @property
    def spots(self) -> list:
        return [s for i, s in enumerate(self.places) if i not in self.empty]

    def _mark(self, i, *area) -> None:
        """Where a click finds the place ``i``, with a line around it when it is empty or under the mouse."""
        self.areas.append((i, *area))
        corners = [self.px(v) for v in area]
        if i in self.empty:                  # dark and light, to show on any color
            self.create_rectangle(*corners, outline="#000000", width=self.px(1))
            self.create_rectangle(*corners, outline="#ffffff", width=self.px(1), dash=(5, 4))
        if i == self.over:
            self.create_rectangle(*corners, outline=col("ac"), width=self.px(2))

    def _wing_box(self, view: str) -> tuple[float, float, float, float]:
        from math import cos, radians, sin
        wp = car_looks.wing_place(self.code, self.dressed.spoiler) or {}
        wide, tall = car_views.measure(self.code, view)
        left, top = car_views.corner(self.code, view)
        e = radians(26)
        pts = []
        for k_face in ("top", "rear", "left", "right"):
            rect = wp.get(k_face)
            if not rect:
                continue
            cx, cy, cz, rw, rh = rect
            if view == "rear" and k_face in ("top", "rear"):
                u, v = cy, cx * sin(e) + cz * cos(e)
                pts.append((u - rw / 2 - 18, v + rh / 2 + 16, u + rw / 2 + 18, v - rh / 2 - 16))
            elif view == "left" and k_face == "left":
                u, v = -cx, cz
                pts.append((u - rw / 2 - 24, v + rh / 2 + 18, u + rw / 2 + 24, v - rh / 2 - 18))
            elif view == "right" and k_face == "right":
                u, v = cx, cz
                pts.append((u - rw / 2 - 24, v + rh / 2 + 18, u + rw / 2 + 24, v - rh / 2 - 18))
        if not pts:
            return left, top, left + wide, top - tall
        x0 = max(left, min(p[0] for p in pts))
        y0 = min(top, max(p[1] for p in pts))
        x1 = min(left + wide, max(p[2] for p in pts))
        y1 = max(top - tall, min(p[3] for p in pts))
        return round(x0, 1), round(y0, 1), round(x1, 1), round(y1, 1)

    def draw(self) -> None:
        self.box(0, 0, self.w, self.h, 12, "bg")
        view, self.areas = (self.side if self.zone in ("doors", "wing") else "hood"), []
        if not car_views.has(self.code, view):
            self.text(self.w / 2, self.h / 2, tr("There is no picture of this car."), 16, "mu", BODY, "center")
            return
        if self.zone == "wing":
            part = self._wing_box(view)
            pw, ph = max(10.0, part[2] - part[0]), max(10.0, part[1] - part[3])
            k = min((self.w - 32) / pw, (self.h - 24) / ph)
            x0, y0 = (self.w - pw * k) / 2, (self.h - ph * k) / 2
            left, top = part[0], part[1]
            self.dressed.put_wing(self, view, x0, y0, k, part=part, wing=[*self.kept, *self.spots])
            for i, spot in enumerate(self.places):
                on = wing_spot_on(self.code, spot)
                if not on or on[0] != view:
                    continue
                _, across, up, width, height = on
                a, b, c, d = car_looks.body_brands()[spot[0]][3:]
                cx, cy = x0 + (across - left) * k, y0 + (top - up) * k
                self._mark(i, cx + (a - .5) * width * k - 3, cy + (b - .5) * height * k - 3, cx + (c - .5) * width * k + 3, cy + (d - .5) * height * k + 3)
            return
        wide, tall = car_views.measure(self.code, view)
        left, top = car_views.corner(self.code, view)
        k = min((self.w - 32) / wide, (self.h - (26 if self.zone == "doors" else 10)) / tall)
        x0, y0 = (self.w - wide * k) / 2, self.h - 18 - tall * k if self.zone == "doors" else 0
        if self.near and self.zone == "doors":
            k *= 1.55
            y0, across = self.h - 18 - tall * k, [on[1] for on in (spot_on(self.code, s, self.dressed.hood) for s in self.places) if on and on[0] == view]
            x0 = self.w / 2 - ((min(across) + max(across)) / 2 - left) * k if across else 16
            x0 = min(16, max(self.w - 16 - wide * k, x0))
        self.dressed.put(self, view, x0, y0, k, body=[*self.kept, *self.spots])
        for i, spot in enumerate(self.places):
            on = spot_on(self.code, spot, self.dressed.hood)
            if not on or on[0] != view:
                continue
            _, across, up, width, height = on
            a, b, c, d = car_looks.body_brands()[spot[0]][3:]
            cx, cy = x0 + (across - left) * k, y0 + (top - up) * k
            self._mark(i, cx + (a - .5) * width * k - 3, cy + (b - .5) * height * k - 3, cx + (c - .5) * width * k + 3, cy + (d - .5) * height * k + 3)


# ---------- choosing ----------
class BrandGrid(Paint):
    """Brands to pick from. With ``limit`` above 1, the number is the order on the car."""

    W, H, HEAD = 162, 74, 34

    def __init__(self, master, groups, chosen, limit, back, color, changed) -> None:
        super().__init__(master, 680, 200, "pn", focusable=True)
        self.groups, self.names = groups, [n for _, names in groups for n in names]
        self.chosen, self.limit, self.back_color, self.color, self.changed = chosen, limit, back, color, changed
        self.over, self.cells = None, {}
        self.bind("<Button-1>", lambda e: (self.take_focus(), self.flip(self._at(e))))
        self.bind("<Motion>", lambda e: self.point(self._at(e)))
        self.bind("<Leave>", lambda e: self.point(None))
        self.bind("<space>", lambda e: self.flip(self.over))
        for key, step in (("<Left>", -1), ("<Right>", 1), ("<Up>", -4), ("<Down>", 4)):
            self.bind(key, lambda e, s=step: self._move(s))
        tk.Canvas.configure(self, cursor="hand2")

    def _at(self, e):
        x, y = e.x / self.k, e.y / self.k
        return next((n for n, (a, b, w) in self.cells.items() if a <= x < a + w and b <= y < b + self.H), None)

    def _move(self, step) -> str:
        i = self.names.index(self.over) + step if self.over in self.names else 0
        self.point(self.names[max(0, min(len(self.names) - 1, i))])
        return "break"

    def point(self, name) -> None:
        if name != self.over:
            self.over = name
            self.redraw()
            self.changed()

    def flip(self, name) -> None:
        if name is None:
            return
        if self.limit == 1:
            self.chosen[:] = [name]
        elif name in self.chosen:
            self.chosen.remove(name)
        elif len(self.chosen) < self.limit:
            self.chosen.append(name)
        self.redraw()
        self.changed()

    def draw(self) -> None:
        self.cells, y, across = {}, 0, max(1, int(self.w // self.W))
        step = self.w / across
        for title, names in self.groups:
            if not names:
                continue
            if title:
                self.text(2, y + 17, title, 16, "mu", BOLD)
                y += self.HEAD
            for i, name in enumerate(names):
                a, b = i % across * step, y + i // across * self.H
                self.cells[name] = a, b, step
                on = name in self.chosen
                self.box(a + 3, b + 3, step - 6, self.H - 6, 10, self.back_color, "ac" if on else "up" if name == self.over else "ln", 3 if on else 1)
                image = picture(name, self.px(56) if is_logo(name) else self.px(min(step - 22, 134)), self.color)
                self.create_image(self.px(a + step / 2), self.px(b + self.H / 2), image=image)
                if on and self.limit > 1:
                    self.box(a + step - 29, b + 5, 23, 19, 9, "ac")
                    self.text(a + step - 17.5, b + 14.5, str(self.chosen.index(name) + 1), 13, "on", BOLD, "center")
            y += ((len(names) - 1) // across + 1) * self.H + 10
        self.size(height=y)


class BrandPicker(Overlay):
    """``done(names)`` with the chosen ones, in order. ``empty``: text of a button that chooses nothing."""

    def __init__(self, app, title, groups, chosen, limit, back, color, done, empty="") -> None:
        super().__init__(app, title, 760, 700)
        self.done, self.limit = done, limit
        self.status = self.paragraph("", "ink", 16)
        area = Scroll(self.body, "pn")
        area.pack(fill="both", expand=True)
        self.grid_ = BrandGrid(area, groups, list(chosen), limit, back, color, self.write)
        self.grid_.pack(fill="x")
        self.ok = self.button(tr("Use this one") if limit == 1 else tr("Use these brands"), self.use, "primary")
        self.button(tr("Cancel"), self.close)
        if limit > 1:
            self.button(tr("Clear"), self.clear, side="left")
        elif empty:
            self.button(empty, lambda: self.finish([]), side="left")
        self.write()

    def write(self) -> None:
        n, over = len(self.grid_.chosen), self.grid_.over
        parts = [t("{n} of {m} places", n=n, m=self.limit)] if self.limit > 1 else [brand_name(x) for x in self.grid_.chosen if not over]
        self.status.set("  ·  ".join(parts + ([brand_name(over)] if over else [])) or tr("Choose a brand"))
        self.ok.set(enabled=n > 0)

    def clear(self) -> None:
        self.grid_.chosen.clear()
        self.grid_.redraw()
        self.write()

    def use(self) -> None:
        self.finish(list(self.grid_.chosen))

    def finish(self, names) -> None:
        self.close()
        self.done(names)


# ---------- doors and hood ----------
class BrandDesign(Overlay):
    """Brand stickers on the doors or on the hood. ``done(spots, color, replace, clear)`` when accepted, without spots when it is only for the color."""

    TITLES = {"doors": "Brands on the doors", "hood": "Brands on the hood", "wing": "Brands on the rear wing"}
    DESIGNS = {"column": "Stacked", "row": "Along the bottom", "both": "Full set", "center": "In the center", "sides": "On both edges",
               "single": "One in the center", "wing_row": "In a row", "with_sides": "With the endplates", "endplates": "On the endplates"}

    def __init__(self, app, car, zone: str, done) -> None:
        super().__init__(app, tr(self.TITLES[zone]), 860)
        self.done, self.car, self.zone = done, car, zone
        self.is_wing = zone == "wing"
        self.slots = car_looks.WING_SLOTS if self.is_wing else car_looks.BODY_SLOTS
        self.map_key = "RearWingStickers_0" if self.is_wing else "BodyStickers_0"
        self.dressed = Dressed(car)
        self.empty, self.layout = {"left": set(), "right": None}, None         # places without a sticker, for the design and count of ``layout``
        start = car_looks.brand_pick()
        self.picked = {"left": start[:], "right": start[4:] + start[:4]}
        self.on_body, self.there = len(car.s[self.map_key]["Map"]), car_looks.brand_count(car, zone)
        mine = [s for s in (self.dressed.wing if self.is_wing else self.dressed.body) if self.mine(s)]
        for side in self.picked:
            here = list(dict.fromkeys(s[0] for s in mine if self.is_wing or s[1] in (side, "hood")))
            self.picked[side] = here + [n for n in self.picked[side] if n not in here]
        self.tinted = [s for s in mine if car_looks.body_brands()[s[0]][2]]
        self.color, self.back_color = self.tinted[0][6 if self.is_wing else 5] if self.tinted else "", self.dressed.paint[0][0]
        self.paragraph(tr("The companies that exist in the game, with the size and place worked out from this car's measures. Click a sticker to change it or to leave its place empty."), size=15)
        self.part_kind = self.dressed.spoiler if self.is_wing else self.dressed.hood
        designs = self.designs = car_looks.brand_designs(car.code, zone, self.part_kind)
        label_of = lambda k: tr("Under the window" if k == "row" and zone == "doors" and car_looks.row_on_top(car.code) else self.DESIGNS["wing_row" if self.is_wing and k == "row" else k])
        self.tabs = Tabs(self.body, [(k, label_of(k)) for k in designs], self.choose, True, "pn", 15, 42)
        self.tabs.pack(fill="x", pady=(0, 10))
        self.view = CarView(self.body, self.dressed, zone, self.swap, app.winfo_height() / self.tabs.k - 480)
        self.view.pack(fill="x", pady=(0, 10))
        self.wing_views = Tabs(self.body, [("rear", tr("From behind")), ("left", tr("Left side")), ("right", tr("Right side"))],
                               lambda k: self.set_wing_view(k), True, "pn", 14, 36)
        row = frame(self.body, "pn")
        row.pack(fill="x", pady=(0, 8))
        self.which = {side: Btn(row, "", lambda s=side: self.pick(s), "quiet", 42, None, 15, 16, "pn") for side in ("left", "right")}
        self.count = Tabs(row, [("1", "1")], lambda k: self.write(), True, "pn", 15, 40)
        self.count.pack(side="right")
        self.count_label = Text(row, "", 15, "mu", bg="pn", width=170, justify="right")
        self.count_label.pack(side="right", padx=(8, 10))
        row = frame(self.body, "pn")
        row.pack(fill="x", pady=(0, 4))
        Text(row, tr("Color"), 15, "mu", bg="pn", width=56).pack(side="left", pady=(6, 0))
        self.swatches = Swatches(row, len(COLORS), self.paint, None, 32, "pn")
        self.swatches.size(width=290)
        self.swatches.pack(side="left", padx=(0, 12))
        Btn(row, tr("Other color"), self.other, "quiet", 36, None, 15, 14, "pn").pack(side="left")
        Text(row, tr("Brands drawn in more than one color keep their own."), 14, "mu", bg="pn", width=200).pack(side="left", fill="x", expand=True, padx=(14, 0), pady=(6, 0))
        self.same = Check(self.body, tr("The same brands on both sides"), True, self.write)
        self.same.pack(fill="x", pady=(4, 0))
        self.replace = Check(self.body, t("Take off the {n} brand stickers already there", n=self.there), True, self.write)
        if self.there:
            self.replace.pack(fill="x", pady=(4, 0))
        clear_text = t("Take off all the {n} vinyls already on the rear wing", n=self.on_body) if self.is_wing else t("Take off all the {n} vinyls already on the body", n=self.on_body)
        self.clear = Check(self.body, clear_text, False, self.write)
        if self.on_body > self.there:
            self.clear.pack(fill="x", pady=(4, 0))
        self.warn = self.paragraph("", "wn", 15, (6, 0))
        self.go = self.button(tr("Put them on the car"), self.use, "primary")
        self.button(tr("Cancel"), self.close)
        if self.there:
            self.button(tr("Only take them off"), self.strip, side="left")
        if self.tinted:
            self.button(tr("Only change the color"), self.recolor, side="left")
        self.side = "rear" if self.is_wing else "left"
        self.choose(next(iter(designs)))

    def set_wing_view(self, view: str) -> None:
        self.side = view
        if self.wing_views.value != view:
            self.wing_views.value = view
            self.wing_views.redraw()
        self.write()

    def mine(self, spot) -> bool:
        if self.is_wing:
            return spot[0] in car_looks.body_brands()
        return spot[0] in car_looks.body_brands() and (spot[1] == "hood") == (self.zone == "hood")

    @property
    def two(self) -> bool:
        return self.zone == "doors" or self.design == "sides"

    def names(self, side) -> list[str]:
        """As many as the design holds, repeating in order when fewer were chosen."""
        picked, n = self.picked[side], int(self.count.value)
        return [picked[i % len(picked)] for i in range(n)]

    def choose(self, design) -> None:
        self.design = design
        if self.tabs.value != design:
            self.tabs.value = design
            self.tabs.redraw()
        numbers, usual = self.designs[design]
        self.count.options = [(str(n), str(n)) for n in numbers]
        self.count.value = str(usual)
        self.count.size(width=6 + 42 * len(numbers))
        self.count.redraw()
        self.count_label.set(tr("Stickers on each side") if self.two else tr("Stickers"))
        self.same.pack_forget()
        if self.two:
            self.same.pack(fill="x", pady=(4, 0), before=next((c for c in (self.replace, self.clear, self.warn) if c.winfo_manager()), self.warn))
        self.wing_views.pack_forget()
        if self.is_wing:
            if design == "endplates":
                opts = [("left", tr("Left side")), ("right", tr("Right side"))]
                self.side = self.side if self.side in ("left", "right") else "left"
            elif design == "with_sides":
                opts = [("rear", tr("From behind")), ("left", tr("Left side")), ("right", tr("Right side"))]
                self.side = self.side if self.side in ("rear", "left", "right") else "rear"
            else:
                opts = []
                self.side = "rear"
            if opts:
                self.wing_views.options = opts
                self.wing_views.value = self.side
                self.wing_views.size(width=6 + 112 * len(opts))
                self.wing_views.pack(anchor="w", pady=(0, 8), after=self.view)
                self.wing_views.redraw()
        self.write()

    def paint(self, color) -> None:
        self.color = color
        self.write()

    def other(self) -> None:
        OtherColors(self.app, (self.color, 0.0, 0.0), lambda main: self.paint(main[0]))

    def groups(self) -> list:
        rows = car_looks.brands()["body"]
        return [(tr("They take the color you choose"), [r[0] for r in rows if r[2]]), (tr("With their own colors"), [r[0] for r in rows if not r[2]])]

    def pick(self, side) -> None:
        def done(names) -> None:
            self.picked[side] = names
            if not self.is_wing:
                self.side = side
            self.write()
        limit = int(self.count.value)
        BrandPicker(self.app, tr("Which brands"), self.groups(), list(dict.fromkeys(self.names(side))), limit, self.back_color, self.color, done)

    def key(self, i) -> tuple:
        """(side, number) of a place, the same for both sides of the car when they carry the same brands."""
        n = int(self.count.value)
        if self.is_wing:
            return "left", i
        return "right" if i >= n and not self.same.value else "left", i % n

    def swap(self, i) -> None:
        """Another brand in the place of one sticker."""
        n = int(self.count.value)
        side, key = self.key(i)
        names, place, empty = self.names(side), (0 if self.is_wing and i >= n else i % n), key in self.empty[side]

        def done(chosen) -> None:
            if chosen:
                names[place] = chosen[0]
                self.picked[side] = names
                self.empty[side].discard(key)
            else:
                self.empty[side].add(key)
            self.write()
        BrandPicker(self.app, tr("Change the brand"), self.groups(), [] if empty else [names[place]], 1, self.back_color, self.color, done,
                    "" if empty else tr("Leave it empty"))

    def write(self) -> None:
        both = self.two and not self.same.value
        first, second = self.names("left"), self.names("right") if both else None
        if self.layout != (self.design, self.count.value):
            self.layout, self.empty = (self.design, self.count.value), {"left": set(), "right": None}
        if both and self.empty["right"] is None:                 # the right side starts like the left one
            self.empty["right"] = set(self.empty["left"])
        places = car_looks.brand_layout(self.car.code, self.zone, self.design, first, second, self.part_kind)
        empty = {i for i in range(len(places)) if (lambda side, number: number in self.empty[side])(*self.key(i))}
        self.spots = [s for i, s in enumerate(places) if i not in empty]
        if self.is_wing:
            drawn = lambda color: [(name, face, x, y, z, scale * car_looks.VINYL_CM, color, False) for name, face, x, y, z, scale in places]
            ground = self.dressed.ground(drawn(""), wing=True)
        else:
            drawn = lambda color: [(name, place, along, up, scale * car_looks.VINYL_CM, color, False) for name, place, along, up, scale in places]
            ground = self.dressed.ground(drawn(""))
        self.color = self.color or clearest(ground)
        if ground:
            self.back_color = "#{:02x}{:02x}{:02x}".format(*(round(sum(g[i] for g in ground) / len(ground)) for i in range(3)))
        for b in self.which.values():
            b.pack_forget()
        self.which["left"].set(tr("Brands on the left side") if both else tr("Choose the brands"))
        self.which["left"].pack(side="left")
        if both:
            self.which["right"].set(tr("Brands on the right side"))
            self.which["right"].pack(side="left", padx=(10, 0))
        elif not self.is_wing:
            self.side = "left"
        choices = [(c, c, None) for c in COLORS]
        if self.color not in COLORS:
            choices.append((self.color, self.color, None))
        self.swatches.columns = len(choices)                     # a color of the user's own gets a place after the others
        self.swatches.size(width=42 * len(choices) - 4)
        self.swatches.set(choices, self.color)
        base_list = self.dressed.wing if self.is_wing else self.dressed.body
        stay = [] if self.clear.value else [s for s in base_list if not (self.replace.value and self.mine(s))]
        self.view.set(drawn(self.color), stay, self.side, self.zone == "doors", empty)
        kept = 0 if self.clear.value else self.on_body - (self.there if self.replace.value else 0)
        total = kept + len(self.spots)
        faint = contrast(self.color, ground) < FAINT and any(car_looks.body_brands()[s[0]][2] for s in self.spots)
        limit_msg = (t("The game takes {n} vinyls on the rear wing, and this would make {m}.", n=self.slots, m=total) if self.is_wing else
                     t("The game takes {n} vinyls on the body, and this would make {m}.", n=self.slots, m=total))
        self.warn.set(limit_msg if total > self.slots else
                      tr("This color can hardly be seen on this car. Choose another one.") if faint else "")
        self.go.set(enabled=bool(self.spots) and total <= self.slots)

    def use(self) -> None:
        args = self.spots, self.color, bool(self.there and self.replace.value), self.clear.value
        self.close()
        self.done(*args)

    def strip(self) -> None:
        self.close()
        self.done([], None, True, False)

    def recolor(self) -> None:
        self.close()
        self.done([], self.color, False, False)


# ---------- windows ----------
class WindowView(Paint):
    """The windows of the car, with the places the game has for stickers on them."""

    LABELS = (("left", "Left side", 27), ("rear", "Rear window", 46), ("right", "Right side", 27))        # the last one is the share of the width

    def __init__(self, master, dressed, pick) -> None:
        super().__init__(master, 812, 300, "pn")
        self.dressed, self.places, self.pick, self.now, self.over, self.areas = dressed, car_views.glass(dressed.code), pick, {}, None, {}
        self.bind("<Motion>", lambda e: self._point(self._at(e)))
        self.bind("<Leave>", lambda e: self._point(None))
        self.bind("<Button-1>", lambda e: (lambda i: i is not None and self.pick(i))(self._at(e)))

    def set(self, now) -> None:
        self.now = now
        self.redraw()

    def _at(self, e):
        x, y = e.x / self.k, e.y / self.k
        hits = [(c * d, i) for i, (a, b, c, d) in self.areas.items() if a <= x <= a + c and b <= y <= b + d]
        return min(hits)[1] if hits else None

    def _point(self, i) -> None:
        if i != self.over:
            self.over = i
            tk.Canvas.configure(self, cursor="hand2" if i is not None else "")
            self.redraw()

    def draw(self) -> None:
        shown = [(side, tr(label), share, {i: p[1:] for i, p in self.places.items() if p[0] == side}) for side, label, share in self.LABELS]
        shown = [s for s in shown if s[3] and car_views.has(self.dressed.code, s[0])]
        gap, head, x0, self.areas = 14, 30, 0, {}
        room, tall = self.w - gap * (len(shown) - 1), self.h - head
        for side, label, share, spots in shown:
            wide = room * share / sum(s[2] for s in shown)
            a, c = min(u - w / 2 for u, _, w, _ in spots.values()), max(u + w / 2 for u, _, w, _ in spots.values())
            b, d = min(v - h / 2 for _, v, _, h in spots.values()), max(v + h / 2 for _, v, _, h in spots.values())
            whole = car_views.measure(self.dressed.code, side)[0]
            k = min(wide / (whole + 8 if side == "rear" else max(96, c - a + 30)), tall / (d - b + 24))
            left, top = (a + c) / 2 - wide / k / 2 if side != "rear" else -wide / k / 2, min((b + d) / 2 + tall / k * .42, car_views.corner(self.dressed.code, side)[1] + 5)
            self.text(x0 + 4, 14, label, 15, "mu", BOLD)
            self.box(x0, head, wide, tall, 10, "bg")
            self.dressed.put(self, side, x0, head, k, windows=self.now, part=tuple(round(v, 1) for v in (left, top, left + wide / k, top - tall / k)))
            for i, (u, v, w, h) in spots.items():
                self.areas[i] = x0 + (u - w / 2 - left) * k, head + (top - v - h / 2) * k, w * k, h * k
            for i in sorted(spots, key=lambda i: (i in self.now, -spots[i][2])):
                ax, ay, aw, ah = self.areas[i]
                name = self.now.get(i)
                if name and not known(name):
                    self.text(ax + aw / 2, ay + ah / 2, name, 12, "#ffffff", BODY, "center")
                if name and i != self.over:
                    continue
                self.create_rectangle(self.px(ax), self.px(ay), self.px(ax + aw), self.px(ay + ah), outline=col("ac") if i == self.over else "#aeb8c2",
                                      dash=() if i == self.over else (3, 3), width=self.px(2 if i == self.over else 1))
            x0 += wide + gap


class WindowDesign(Overlay):
    """Stickers on the windows, in the places the game has. ``done({place: sticker})`` when accepted."""

    def __init__(self, app, car, done) -> None:
        super().__init__(app, tr("Stickers on the windows"), 860)
        self.done, self.car = done, car
        self.places, self.now = car_looks.window_places(car.code), car_looks.window_stickers(car)
        self.paragraph(tr("Each car has its own places on the windows, and they are the ones below, to scale. Click a place to choose the sticker."), size=15)
        self.view = WindowView(self.body, Dressed(car), self.pick)
        self.view.pack(fill="x", pady=(0, 10))
        sides = [[i for i, p in self.places.items() if p[0] == side] for side in ("left", "right")]
        self.pairs = {**dict(zip(*sides)), **dict(zip(*sides[::-1]))}
        self.same = Check(self.body, tr("The same stickers on both sides"), True, None)
        if self.pairs:
            self.same.pack(fill="x", pady=(0, 6))
        self.paragraph(tr("The game has no place for stickers on the windshield of any car, and body vinyls do not stick to glass."), size=15, pady=(0, 0))
        self.warn = self.paragraph("", "wn", 15, (6, 0))
        self.button(tr("Put them on the car"), self.use, "primary")
        self.button(tr("Cancel"), self.close)
        self.empty = self.button(tr("Empty every place"), self.strip, side="left")
        self.write()

    def write(self) -> None:
        self.view.set(self.now)
        self.empty.set(enabled=bool(self.now))
        used = [self.view.places[i] for i in self.now if i in self.view.places]
        over = any(a[0] == b[0] and abs(a[1] - b[1]) < (a[3] + b[3]) / 2 - 2 and abs(a[2] - b[2]) < (a[4] + b[4]) / 2 - .1 * min(a[4], b[4])
                   for n, a in enumerate(used) for b in used[n + 1:])
        self.warn.set(tr("On this car the game itself puts two of the chosen places partly over each other.") if over else "")

    def groups(self) -> list:
        ok = lambda names: [n for n in names if car_looks.accepts(self.car.code, n, True)]
        won = ok(O.window_logos(self.app.save))
        return [(tr("Brands"), ok(car_looks.glass_brands())), *((tr(title), [n for n in won if n.startswith(kind)]) for kind, title in KINDS)]

    def pick(self, i) -> None:
        def done(names) -> None:
            for place in {i, self.pairs.get(i, i)} if self.same.value else {i}:
                self.now = {k: v for k, v in self.now.items() if k != place} | ({place: names[0]} if names else {})
            self.write()
        BrandPicker(self.app, tr("Which sticker"), self.groups(), [self.now[i]] if i in self.now else [], 1, GLASS, "", done, tr("Leave it empty"))

    def strip(self) -> None:
        self.now = {}
        self.write()

    def use(self) -> None:
        now = self.now
        self.close()
        self.done(now)
