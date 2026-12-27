"""Logos of beaten teams and opponents on the sides of the car: which ones, in which design."""

from __future__ import annotations

import copy
import tkinter as tk

from utils import car_looks, car_names, car_views, opponents as O
from utils.i18n import t, tr

from .car_view import Dressed
from .kit import BOLD, Btn, Check, Overlay, Paint, Scroll, Tabs, Text, frame
from .stickers import picture

KINDS = (("Team", "Teams"), ("Boss", "Bosses"), ("Wand", "Wanderers"))
TALLEST = 880                     # height of the window from which everything fits
LOGO_CM = 10.0                    # size on the car, at the smallest scale


class Sides(Paint):
    """The two sides of the car, between the wheels, with the logos to scale."""

    SPAN = 300                    # cm shown

    def __init__(self, master, dressed, pick, swap) -> None:
        super().__init__(master, 752, 190, "pn")
        self.swap = swap
        self.dressed, self.pick, self.body, self.places, self.empty, self.over, self.areas = dressed, pick, [], [], (), None, []
        self.bind("<Motion>", lambda e: self._point(self._at(e)))
        self.bind("<Leave>", lambda e: self._point(None))
        self.bind("<Button-1>", lambda e: self._click(self._at(e)))
        self.bind("<Button-3>", lambda e: self._change(self._at(e)))

    def set(self, body, places=(), empty=()) -> None:
        """``places``: (side, along, height) of each one a click can empty or fill. ``empty``: which of them have no logo."""
        self.body, self.places, self.empty = body, places, empty
        self.redraw()

    def _at(self, e):
        x, y = e.x / self.k, e.y / self.k
        return next((i for i, a, b, c, d in self.areas if a <= x <= c and b <= y <= d), None)

    def _point(self, i) -> None:
        if i != self.over:
            self.over = i
            tk.Canvas.configure(self, cursor="hand2" if i is not None else "")
            self.redraw()

    def _click(self, i) -> None:
        if i is not None:
            self.pick(i)

    def _change(self, i) -> None:
        if i is not None and i not in self.empty:
            self.swap(i)

    def _marks(self, side, x0, y0, k, top) -> None:
        """Where a click finds each place, with a line around the empty ones and the one under the mouse."""
        for i, (where, along, up) in enumerate(self.places):
            if where != side:
                continue
            x, y, half = x0 + (along + self.SPAN / 2) * k, y0 + (top - up) * k, LOGO_CM / 2 * k + 1
            area = x - half, y - half, x + half, y + half
            self.areas.append((i, *area))
            corners = [self.px(v) for v in area]
            if i in self.empty:              # dark and light, to show on any color
                self.create_rectangle(*corners, outline="#000000", width=self.px(1))
                self.create_rectangle(*corners, outline="#ffffff", width=self.px(1), dash=(4, 3))
            if i == self.over:
                self.create_rectangle(*corners, outline=col("ac"), width=self.px(2))

    def draw(self) -> None:
        self.areas = []
        w = (self.w - 16) / 2
        for i, (side, label) in enumerate((("left", tr("Left side")), ("right", tr("Right side")))):
            x0, k = i * (w + 16), w / self.SPAN
            self.box(x0, 0, w, 186, 12, "bg")
            if car_views.has(self.dressed.code, side):
                top = car_views.corner(self.dressed.code, side)[1]
                top = max(top + 2, 150 / k + min(-2, top - car_views.measure(self.dressed.code, side)[1]))
                self.dressed.put(self, side, x0, 34, k, body=self.body, part=tuple(round(v, 1) for v in (-self.SPAN / 2, top, self.SPAN / 2, top - 150 / k)))
                self._marks(side, x0, 34, k, top)
            self.text(x0 + 14, 16, label, 14, "mu", BOLD)


class WingLogos(Paint):
    """Rear wing seen from behind, cropped close, with the logos to scale."""

    def __init__(self, master, dressed) -> None:
        super().__init__(master, 752, 190, "pn")
        self.dressed, self.wing = dressed, []

    def set(self, wing) -> None:
        self.wing = wing
        self.redraw()

    def draw(self) -> None:
        from math import cos, radians, sin
        self.box(0, 0, self.w, 186, 12, "bg")
        if not car_views.has(self.dressed.code, "rear"):
            return
        wp = car_looks.wing_place(self.dressed.code, self.dressed.spoiler) or {}
        rect = wp.get("top") or wp.get("rear")
        wide, tall = car_views.measure(self.dressed.code, "rear")
        left, top = car_views.corner(self.dressed.code, "rear")
        if rect:
            cx, cy, cz, rw, rh = rect
            e = radians(26)
            v = cx * sin(e) + cz * cos(e)
            part = (max(left, cy - rw / 2 - 18), min(top, v + rh / 2 + 16),
                    min(left + wide, cy + rw / 2 + 18), max(top - tall, v - rh / 2 - 16))
        else:
            part = (left, top, left + wide, top - tall)
        pw, ph = max(10.0, part[2] - part[0]), max(10.0, part[1] - part[3])
        k = min((self.w - 32) / pw, 162 / ph)
        self.dressed.put_wing(self, "rear", (self.w - pw * k) / 2, (186 - ph * k) / 2, k, part=tuple(round(v, 1) for v in part), wing=self.wing)
        self.text(14, 16, tr("From behind"), 14, "mu", BOLD)


class LogoGrid(Paint):
    """Logos to pick from, by group. The number is the order on the car."""

    CELL, HEAD = 66, 34

    def __init__(self, master, logos, chosen, limit, changed) -> None:
        super().__init__(master, 680, 200, "pn", focusable=True)
        self.all, self.chosen, self.limit, self.changed = logos, chosen, limit, changed
        self.over, self.cells = None, {}
        self.arrange("kind")
        self.bind("<Button-1>", lambda e: (self.take_focus(), self.flip(self._at(e))))
        self.bind("<Motion>", lambda e: self.point(self._at(e)))
        self.bind("<Leave>", lambda e: self.point(None))
        self.bind("<space>", lambda e: self.flip(self.over))
        for key, step in (("<Left>", -1), ("<Right>", 1), ("<Up>", -10), ("<Down>", 10)):
            self.bind(key, lambda e, s=step: self._move(s))
        tk.Canvas.configure(self, cursor="hand2")

    def arrange(self, by: str) -> None:
        """All of them as they show up in the game, or in groups."""
        self.groups = [("", self.all)] if by == "game" else [(tr(title), [n for n in self.all if n.startswith(kind)]) for kind, title in KINDS]
        self.logos = [n for _, logos in self.groups for n in logos]
        self.redraw()

    def picked(self) -> list[str]:
        return [n for n in self.chosen if n]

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
        if logo in self.chosen:              # its number stays free for the next one
            self.chosen[:] = [None if n == logo else n for n in self.chosen]
            while self.chosen and self.chosen[-1] is None:
                self.chosen.pop()
        elif None in self.chosen:
            self.chosen[self.chosen.index(None)] = logo
        elif len(self.chosen) < self.limit:
            self.chosen.append(logo)
        self.redraw()
        self.changed()

    def draw(self) -> None:
        self.cells, y, across = {}, 0, max(1, int(self.w // self.CELL))
        for title, logos in self.groups:
            if not logos:
                continue
            if title:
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
    """``instead``: the logo to change for another one, picked with one click."""

    def __init__(self, app, logos, chosen, limit, done, instead=None) -> None:
        super().__init__(app, tr("Which logos") if not instead else t("Another logo in place of {name}", name=O.logo_name(instead)), 760, min(700, round(app.winfo_height() / app._get_window_scaling()) - 24))
        self.done, self.limit, self.logos, self.instead = done, limit, logos, instead
        self.paragraph(tr("Only teams and opponents already beaten in this save. For a team, every member has to be beaten."), size=15)
        self.status = self.paragraph("", "ink", 16)
        self.by = Tabs(self.body, [("kind", tr("In groups")), ("game", tr("As they show up in the game"))], lambda k: self.grid_.arrange(k), True, "pn", 15, 40)
        self.by.size(width=440)
        self.by.pack(anchor="w", pady=(0, 10))
        area = Scroll(self.body, "pn")
        area.pack(fill="both", expand=True)
        self.grid_ = LogoGrid(area, logos, list(chosen), limit, self.write)
        self.grid_.pack(fill="x")
        if instead:
            self.grid_.flip = self.swap
            self.button(tr("Cancel"), self.close)
            self.write()
            return
        self.ok = self.button(tr("Use these logos"), self.use, "primary")
        self.button(tr("Cancel"), self.close)
        self.button(tr("Fill in order"), self.fill, side="left")
        self.button(tr("Clear"), self.clear, side="left")
        self.write()

    def write(self) -> None:
        n, over = len(self.grid_.picked()), self.grid_.over
        if self.instead:
            self.status.set(O.logo_name(over) if over else tr("Click the logo you want. If it is already on the car, the two change places."))
            return
        text = t("{n} of {m} places", n=n, m=self.limit)
        if over:
            text += "  ·  " + O.logo_name(over)
        self.status.set(text)
        self.ok.set(enabled=n > 0)

    def fill(self) -> None:
        g = self.grid_
        rest = iter([n for n in g.logos if n not in g.chosen])
        g.chosen[:] = [n or next(rest, None) for n in [*g.chosen, *[None] * (self.limit - len(g.chosen))]]
        g.chosen[:] = g.picked()
        g.redraw()
        self.write()

    def clear(self) -> None:
        self.grid_.chosen.clear()
        self.grid_.redraw()
        self.write()

    def swap(self, logo) -> None:
        if logo:
            self.close()
            self.done(logo)

    def use(self) -> None:
        chosen = self.grid_.picked()
        self.close()
        self.done(chosen)


def choose_logos(app, car, done, need=None, on_wing=None) -> None:
    """Opens LogoDesign, or says why it cannot."""
    if O.beaten_logos(app.save):
        LogoDesign(app, car, need, done, on_wing)
    else:
        app.error(tr("No logo to use yet"), tr("The logos are of teams and opponents beaten in this save, and there is none so far."))


class LogoDesign(Overlay):
    """Lines up logos on the sides of a car (or on its rear wing, when opened from Look and the wing has room).
    ``need``: how many vinyls an opponent asks for, if it is for one. ``done(spots, down, replace)`` when accepted."""

    def __init__(self, app, car, need, done, on_wing=None) -> None:
        room = round(app.winfo_height() / app._get_window_scaling())
        super().__init__(app, tr("Logos on the sides of the car"), 800, None if room >= TALLEST else room - 24)
        if room < TALLEST:                   # a small window: the buttons stay in sight and the rest scrolls
            self.body = Scroll(self.body, "pn")
            self.body.pack(fill="both", expand=True)
        self.done, self.on_wing_cb = done, on_wing
        won = O.beaten_logos(app.save)
        self.logos = [n for n in won if car_looks.accepts(car.code, n)]
        refused = len(won) - len(self.logos)
        self.found = car_looks.lined_up(car)         # the logos already there, which this window changes
        self.logos = sorted({*self.logos, *(self.found["logos"].values() if self.found else ())}, key=O.logo_order)
        self.mine = self.found["layers"] if self.found else []
        self.others = [e["key"]["Int"] for e in car.s["BodyStickers_0"]["Map"] if e["key"]["Int"] not in self.mine]
        self.on_body = len(self.others)
        self.on_wing = len(car.s["RearWingStickers_0"]["Map"])
        self.design, self.picked, self.where_mode, self.empty, self.arranged = "ten", None, "sides", set(), None
        self.bare, self.mirrored = set(), False      # every place without a logo, chosen or left over
        rest = type(car)(copy.deepcopy(car.entry))
        rest.s["BodyStickers_0"]["Map"][:] = [e for e in rest.s["BodyStickers_0"]["Map"] if e["key"]["Int"] in self.others]
        self.dressed, self.whole = Dressed(rest), Dressed(car).body
        self.wing_max = car_looks.wing_logo_max(car.code, self.dressed.spoiler) if (need is None and on_wing is not None) else 0
        self.need = need
        about = tr("Logos of teams and opponents you have beaten, at the smallest size the game has (10%).")
        self.about_prefix = about
        self.tip = " " + tr("Click a logo on the car to leave its place empty: the next ones move along. Click an empty place to fill it. Right-click a logo to change only that one.")
        self.about = self.paragraph(about + " " + (t("This opponent asks for {n} vinyls.", n=need) if need else t("The game takes up to {n} vinyls on the body.", n=car_looks.BODY_SLOTS)) + self.tip, size=15)
        if refused:
            self.paragraph(t("Logos left out because the game does not accept them on a {maker}: {n}.", maker=car_names.maker(car.code), n=refused), size=15)
        self.where = Tabs(self.body, [("sides", tr("Sides")), ("wing", tr("Rear wing"))], self.set_where, True, "pn", 15, 40)
        if self.wing_max >= 1:
            self.where.size(width=260)
            self.where.pack(anchor="w", pady=(0, 10))
        names = {"ten": "10 a side", "twenty": "20 a side", "one": "20 on one side", "forty": "40 on one side", "stack": "All on one spot"}
        own = [("own", tr("As on the car"))] if self.found and self.found["design"] == "own" else []
        self.tabs = Tabs(self.body, own + [(k, tr(v)) for k, v in names.items() if k in car_looks.designs_for(car.code)], self.choose, True, "pn", 15, 42)
        self.tabs.pack(fill="x", pady=(0, 12))
        self.side = Tabs(self.body, [("left", tr("Left side")), ("right", tr("Right side"))], lambda k: self.write(), True, "pn", 15, 40)
        self.side.size(width=300)
        self.view = Sides(self.body, self.dressed, self.flip, self.change)
        self.view.pack(fill="x", pady=(0, 12))
        self.wing_view = WingLogos(self.body, self.dressed)
        row = frame(self.body, "pn")
        row.pack(fill="x", pady=(0, 6))
        self.which = Btn(row, tr("Choose the logos"), self.pick, "quiet", 44, None, 16, 18, "pn")
        self.which.pack(side="left")
        self.rows = Tabs(row, [("1", "1")], lambda k: self.write(), True, "pn", 15, 40)
        self.rows_label = Text(row, tr("Rows"), 15, "mu", bg="pn", width=60, justify="center")
        wing_opts = [(str(n), str(n)) for n in range(1, max(2, self.wing_max + 1))]
        self.wing_count = Tabs(row, wing_opts, lambda k: self.write(), True, "pn", 15, 40)
        self.wing_count.value = str(min(5, max(1, self.wing_max)))
        self.wing_count_label = Text(row, tr("Logos"), 15, "mu", bg="pn", width=60, justify="center")
        self.count = Text(row, "", 15, "mu", bg="pn", width=200)
        self.count.pack(side="left", fill="x", expand=True, padx=(16, 0))
        self.repeat = Check(self.body, tr("Repeat the logos until every place is filled"), True, self.write)
        self.same = Check(self.body, tr("The same logos on both sides"), False, self.write)
        self.same.pack(fill="x", pady=(4, 0))
        self.down = Check(self.body, tr("Upside down (turned 180°)"), False, self.write)
        self.down.pack(fill="x", pady=(4, 0))
        full = self.on_wing + self.on_body >= need if need else self.on_body + max(20, len(self.mine)) > car_looks.BODY_SLOTS
        self.renew = Check(self.body, t("Replace the {n} logos already on the sides", n=len(self.mine)), True, self.write)
        if self.mine:
            self.renew.pack(fill="x", pady=(4, 0))
        self.replace = Check(self.body, t("Take off the other {n} vinyls on the body", n=self.on_body) if self.mine else t("Take off the {n} vinyls already on the body", n=self.on_body), full, self.write)
        if self.on_body:
            self.replace.pack(fill="x", pady=(4, 0))
        self.wing_replace = Check(self.body, t("Take off the {n} vinyls already on the rear wing", n=self.on_wing), self.on_wing > 0, self.write)
        self.warn = self.paragraph("", "wn", 15, (6, 0))
        self.go = self.button(tr("Put them on the car"), self.use, "primary")
        self.button(tr("Cancel"), self.close)
        self.open()

    def open(self) -> None:
        """Starts from the logos already on the car, or from the first design when there are none."""
        f = self.found
        if not f:
            self.choose(self.tabs.options[0][0])
            return
        self.design = self.tabs.value = f["design"]
        self.side.value, self.same.value = f["side"], f["same"]
        self.down.value = f["design"] != "own" and f["turned"][0]
        each = len(f["places"]) // (1 if f["design"] == "own" else len(car_looks.DESIGNS[f["design"]][0]))
        logos = [f["logos"][i] for i in sorted(f["logos"]) if not f["same"] or i < each]
        whole = len(f["logos"]) == len(f["places"])
        n = next(n for n in range(1, len(logos) + 1) if logos == (logos[:n] * len(logos))[:len(logos)]) if whole and f["design"] != "own" else len(logos)
        self.picked, self.repeat.value = logos[:n], n < len(logos)
        self.choose(f["design"], f["rows"])
        ends = [max((i for i in f["logos"] if i // each == s), default=-1) for s in range(2)] if f["same"] else [max(f["logos"])]
        self.empty = {i for i in range(len(f["places"])) if i not in f["logos"] and i < ends[i // each if f["same"] else 0]}
        short = self.need and self.on_wing + self.on_body + len(f["logos"]) < self.need
        if short:                            # an opponent wants more: fill every place
            self.empty, places = set(), self.places
            self.picked = [*logos, *(n for n in self.logos if n not in logos)][:places]
            self.repeat.value = len(self.picked) < places
        for w in (self.same, self.down, self.repeat, self.tabs, self.side):
            w.redraw()
        self.write()

    def set_where(self, mode: str) -> None:
        self.where_mode = mode
        if self.where.value != mode:
            self.where.value = mode
            self.where.redraw()
        title_widget = self.card.grid_slaves(row=0, column=0)[0]
        if mode == "wing":
            title_widget.set(tr("Logos on the rear wing"))
            self.about.set(self.about_prefix + " " + t("The game takes up to {n} vinyls on the rear wing.", n=car_looks.WING_SLOTS))
            self.tabs.pack_forget()
            self.view.pack_forget()
            self.side.pack_forget()
            self.renew.pack_forget()
            if not self.down.winfo_manager():
                self.down.pack(fill="x", pady=(4, 0), before=self.warn)
            self.rows.pack_forget()
            self.rows_label.pack_forget()
            self.same.pack_forget()
            self.replace.pack_forget()
            self.wing_view.pack(fill="x", pady=(0, 12), after=self.where)
            self.wing_count.size(width=6 + 34 * self.wing_max)
            self.wing_count.pack(side="right")
            self.wing_count_label.pack(side="right", padx=(8, 4))
            self.wing_count.redraw()
            if self.on_wing:
                self.wing_replace.pack(fill="x", pady=(4, 0), before=self.warn)
            self.write()
        else:
            title_widget.set(tr("Logos on the sides of the car"))
            suffix = t("This opponent asks for {n} vinyls.", n=self.need) if self.need else t("The game takes up to {n} vinyls on the body.", n=car_looks.BODY_SLOTS)
            self.about.set(self.about_prefix + " " + suffix + self.tip)
            self.wing_view.pack_forget()
            self.wing_count.pack_forget()
            self.wing_count_label.pack_forget()
            self.wing_replace.pack_forget()
            anchor = self.where if self.wing_max >= 1 else None
            self.tabs.pack(fill="x", pady=(0, 12), **({"after": anchor} if anchor else {}))
            self.view.pack(fill="x", pady=(0, 12), after=self.tabs)
            if self.mine:
                self.renew.pack(fill="x", pady=(4, 0), before=self.warn)
            if self.on_body:
                self.replace.pack(fill="x", pady=(4, 0), before=self.warn)
            self.choose(self.design, int(self.rows.value))

    @property
    def places(self) -> int:
        if self.where_mode == "wing":
            return int(self.wing_count.value)
        if self.design == "own":
            return len(self.found["places"])
        return car_looks.places(self.design, self.same.value)

    @property
    def sides(self) -> int:
        return 1 if self.design == "own" else len(car_looks.DESIGNS[self.design][0])

    @property
    def free(self) -> int:
        """Places that can have a logo of their own: the ones left empty do not count."""
        if self.where_mode == "wing":
            return self.places
        return max(1, self.places - len({i % self.places for i in self.empty}))

    def chosen(self) -> list[str]:
        return (self.picked or self.logos)[:self.free]

    def flip(self, i) -> None:
        """Empty a place, or fill it again. With the same logos on both sides, the other side follows.
        When there is no logo left for the place clicked, the last one moves to it."""
        each, sides = self.places, 2 if self.same.value and self.sides > 1 else 1
        i %= each
        both = lambda places: {n + each * side for n in places for side in range(sides)}
        if i not in self.bare:
            self.empty |= both({i})
        else:
            self.empty -= both({i})
            self.write()
            if i in self.bare:               # the logos ended before it: empty from the last one up to it
                self.empty |= both(range(max(n for n in range(i) if n not in self.bare), i))
        self.write()

    def change(self, i) -> None:
        """Another logo in one place, and nothing else. Logos that repeat get a number each before."""
        same = self.same.value and self.sides > 1
        order = sum(n not in self.bare for n in range(i - i % self.places if same else 0, i))
        chosen = self.chosen()

        def done(logo) -> None:
            all_ = [chosen[n % len(chosen)] for n in range(self.free)] if self.repeat.value else list(chosen)
            if logo in all_ and len(set(all_)) == len(all_):
                all_[all_.index(logo)] = all_[order]
            all_[order] = logo
            self.picked = all_
            self.write()
        LogoPicker(self.app, self.logos, [chosen[order % len(chosen)]], 1, done, chosen[order % len(chosen)])

    def show_repeat(self) -> None:
        """The box only makes sense with fewer logos than places."""
        short = self.design != "stack" or self.where_mode == "wing"
        if short and len(self.chosen()) < self.free:
            self.repeat.pack(fill="x", pady=(4, 0), before=self.down if self.down.winfo_manager() else self.renew)
        else:
            self.repeat.pack_forget()

    def used(self, filled, places) -> str:
        """The line about how many logos go on, and how many places stay empty."""
        n = len(self.chosen())
        text = t("{n} logos, repeated to fill the {m} places", n=n, m=filled) if self.repeat.value and n < min(filled, self.free) else t("Logos used: {n} of {m} available", n=n, m=len(self.logos))
        return text + (". " + t("Empty places: {n}", n=places - filled) if filled < places else "")

    def choose(self, design, rows: int = 0) -> None:
        self.design = design
        splits = car_looks.rows_for(design, self.dressed.code) if design != "own" else ()
        self.side.pack_forget()
        if self.sides == 1 and design != "own":
            self.side.pack(anchor="w", pady=(0, 10), before=self.view)
        self.rows.pack_forget()
        self.rows_label.pack_forget()
        if splits:
            self.rows.value = str(rows if rows in splits else splits[0])
        if len(splits) > 1:
            self.rows.options = [(str(n), str(n)) for n in splits]
            self.rows.size(width=6 + 44 * len(splits))
            self.rows.pack(side="right")
            self.rows_label.pack(side="right", padx=(8, 4))
        self.rows.redraw()
        self.same.pack_forget()
        self.down.pack_forget()
        if design != "own":                  # there each one stays turned as it is
            self.down.pack(fill="x", pady=(4, 0), before=self.renew if self.mine else self.replace if self.on_body else self.warn)
        if self.sides > 1:
            self.same.pack(fill="x", pady=(4, 0), before=self.down)
        self.write()

    def pick(self) -> None:
        def done(logos):
            self.picked = logos
            if not self.need and self.repeat.value and len(logos) < self.free:
                self.repeat.value = False            # who chooses fewer wants the others empty; an opponent's count still has to be met
                self.repeat.redraw()
            self.write()
        LogoPicker(self.app, self.logos, self.chosen(), self.free, done)

    def write(self) -> None:
        self.show_repeat()
        if self.where_mode == "wing":
            cnt = int(self.wing_count.value)
            self.spots = car_looks.wing_logo_layout(self.dressed.code, self.chosen(), cnt, self.dressed.spoiler)
            if not self.repeat.value:
                self.spots = self.spots[:len(self.chosen())]
            stay = [] if (self.wing_replace.value and self.on_wing) else self.dressed.wing
            self.wing_view.set([*stay, *((name, face, x, y, z, LOGO_CM, "", bool(self.down.value)) for name, face, x, y, z, _ in self.spots)])
            self.count.set(self.used(len(self.spots), cnt))
            kept = 0 if self.wing_replace.value else self.on_wing
            fits = kept + len(self.spots) <= car_looks.WING_SLOTS
            self.warn.set("" if fits else t("The game takes {n} vinyls on the rear wing, and this would make {m}.", n=car_looks.WING_SLOTS, m=kept + len(self.spots)))
            self.go.set(enabled=fits)
            return
        arranged = self.design, self.rows.value
        if arranged != self.arranged:                # other places: the empty ones were of the previous arrangement
            self.arranged, self.empty = arranged, set()
        if self.same.value != self.mirrored:         # the left side is the one the other copies
            self.mirrored, sides = self.same.value, self.sides
            each = self.places if self.design == "own" else car_looks.DESIGNS[self.design][1]
            if self.mirrored:
                self.empty = {n + each * side for n in self.empty if n < each for side in range(sides)}
        f, rows = self.found, int(self.rows.value)
        if f and (self.design == "own" or (self.design, rows) == (f["design"], f["rows"] or rows) and (self.sides > 1 or self.side.value == f["side"]) and self.design != "stack"):
            places = [("", *p) for p in f["places"]]         # exactly where they are now
        else:
            places = car_looks.layout(self.design, self.chosen(), rows, self.same.value, self.dressed.code, self.side.value)
        self.spots, self.bare = self.fill(places)
        full = [i for i in range(len(places)) if i not in self.bare]
        self.turns = [f["turned"][i] for i in full] if self.design == "own" else [bool(self.down.value)] * len(self.spots)
        stay = [] if self.replace.value and self.on_body else self.dressed.body
        if self.mine and not self.renew.value:
            stay = self.whole if stay or not self.on_body else [s for s in self.whole if s not in self.dressed.body]
        self.view.set([*stay, *((name, side, along, up, LOGO_CM, "", turn) for (name, side, along, up), turn in zip(self.spots, self.turns))],
                      [] if self.design == "stack" else [p[1:] for p in places], self.bare)
        self.count.set(self.used(len(self.spots), len(places)) if self.design != "stack" else t("Logos used: {n} of {m} available", n=1, m=len(self.logos)))
        kept = (0 if self.replace.value else self.on_body) + (0 if self.renew.value else len(self.mine))
        fits = kept + len(self.spots) <= car_looks.BODY_SLOTS
        short = self.need and kept + len(self.spots) < self.need
        self.warn.set(t("The game takes {n} vinyls on the body, and this would make {m}.", n=car_looks.BODY_SLOTS, m=kept + len(self.spots)) if not fits else
                      t("This opponent asks for {n} vinyls, and this makes {m}.", n=self.need, m=kept + len(self.spots)) if short else "")
        self.go.set(enabled=fits and bool(self.spots))

    def fill(self, places) -> tuple[list, set]:
        """The logos in the places that take one, in order, and which places stay empty."""
        if self.design == "stack":
            return places, set()
        logos, each, spots, empty, given = self.chosen(), len(places) // self.sides, [], set(self.empty), 0
        for i, place in enumerate(places):
            if self.same.value and i % each == 0 and self.sides > 1:
                given = 0                    # the other side starts again from the first logo
            if i in self.empty:
                continue
            order = given
            if order >= len(logos) and not self.repeat.value:
                empty.add(i)
                continue
            spots.append((logos[order % len(logos)], *place[1:]))
            given += 1
        return spots, empty

    def use(self) -> None:
        if self.where_mode == "wing":
            spots, down, replace = self.spots, self.down.value, bool(self.on_wing and self.wing_replace.value)
            self.close()
            self.on_wing_cb(spots, down, replace)
            return
        spots, down = self.spots, self.turns
        replace = {*(self.others if self.replace.value else ()), *(self.mine if self.renew.value else ())}
        self.close()
        self.done(spots, down, replace)
