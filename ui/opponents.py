"""The opponents: what each one asks for, where and when they show up, and which car of the garage fits."""

from __future__ import annotations

import queue
import threading

from utils import car_colors, car_looks, car_names, opponents as O
from utils import speed_metric as sm
from utils.car_catalog import CAR_CODES
from utils.i18n import t, tr
from utils.save_file import PART_MAX, SaveError

from . import fields as F
from .car_picker import CarPicker
from .catalog import Photo, Specs
from .dialogs import Busy, Message
from .kit import BODY, BOLD, TITLE, Btn, Check, Overlay, Paint, Scroll, Tabs, Text, col, entry, frame, line, maker_logo, num, panel
from .logos import choose_logos
from .look_copy import PARTS, CopyFrom, note_text
from .paint_picker import ColorDialog, Sample
from .report import ExportPDF
from .widgets import CarList

SHOWN = 8                        # cars of the garage on the page before "show all"
HARD = "MASTER-TUNE【HARD】"        # as the menu of the game writes it, in every language
ORDER = {O.OK: 0, "limit": 1, O.FIX: 1, O.NO: 2}


class Mark(Paint):
    """A line of text with a sign in front: done, still to do, or not known."""

    def __init__(self, master, text, done, bg="bg") -> None:
        super().__init__(master, 200, 30, bg)
        self.label, self.done = text, done

    def draw(self) -> None:
        if self.done:
            self.create_line(*[self.px(v) for v in (3, 15, 7, 19, 15, 10)], fill=col("up"), width=self.px(2.4))
        elif self.done is None:
            self.create_oval(*[self.px(v) for v in (7, 12, 12, 17)], fill=col("mu"), width=0)
        else:
            self.create_oval(*[self.px(v) for v in (4, 9, 15, 20)], outline=col("mu"), width=self.px(1.6))
        end = self.text(26, 4, self.label, 16, "ink", BODY, "nw", width=self.w - 26)
        self.size(height=self.bbox(end)[3] / self.k + 4)


class CarLine(Paint):
    """A garage car: logo, name, whether it fits and its Speed Metric. All in red when it is over the limit."""

    COLORS = {O.OK: "up", O.FIX: "ink", "limit": "no", O.NO: "mu"}

    def __init__(self, master, car, state, why, metric, warn=None) -> None:
        super().__init__(master, 300, 54, "bg")
        if state == "limit" and warn:
            self.bind("<Button-1>", lambda e: warn())
            Paint.configure(self, cursor="hand2")
        self.car, self.state, self.why, self.metric = car, state, why, metric
        self.info = car_names.describe(car.code)

    def draw(self) -> None:
        ink = "no" if self.state == "limit" else "ink"
        logo = maker_logo(self.info["maker"], self.px(28), self.px(24), col(ink))
        if logo:
            self.create_image(self.px(18), self.px(27), image=logo)
        right = self.measure("000,00", 18, TITLE) + 12 if self.metric else 0
        name = self.text(44, 5, self.info["name"], 17, ink, TITLE, "nw", width=self.w - 44 - right)
        low = self.text(44, self.bbox(name)[3] / self.k + 1, self.why, 14, self.COLORS[self.state], BODY, "nw", width=self.w - 44 - right)
        if self.metric:
            self.text(self.w - 4, 27, num(self.metric, 2), 18, ink, TITLE, "e")
        self.size(height=max(54, self.bbox(low)[3] / self.k + 7))


class AddCar(Overlay):
    """What the program is about to put together, before it does."""

    def __init__(self, area, rival, code, others) -> None:
        super().__init__(area.app, t("A car for {name}", name=O.name(rival)), 600)
        self.area, self.rival, self.code = area, rival, code
        r = O.get(rival)
        rule = r.get("rule")
        self.paragraph(O.requirement(rival)[0])
        if others:                                   # otherwise the sentence above already says which car it is
            Btn(self.body, t("{name}, change model", name=f"{car_names.name(code)} ({code})"), self.change, "quiet", 50, 552, 17, 14, "pn", "left",
                family=BOLD).pack(fill="x", pady=(2, 10))
        self.paint = area.paints.get(code) or car_colors.first_choice(code)
        look = frame(self.body, "pn")
        look.pack(fill="x", pady=(2, 12))
        look.grid_columnconfigure(1, weight=1)
        self.sample = Sample(look, 92, "pn")
        self.sample.size(width=132)
        self.sample.grid(row=0, column=0, rowspan=2, padx=(0, 14))
        self.color = Text(look, "", 16, family=BOLD, bg="pn")
        self.color.grid(row=0, column=1, sticky="ew")
        Btn(look, tr("Choose the color"), self.pick_color, "quiet", 42, 200, 15, 12, "pn").grid(row=0, column=2, pady=2)
        self.copied = Text(look, "", 15, "mu", bg="pn")
        self.copied.grid(row=1, column=1, sticky="ew")
        self.copy = Btn(look, tr("Copy the look of a car"), self.pick_look, "quiet", 42, 200, 15, 12, "pn")
        self.copy.grid(row=1, column=2, pady=2)
        self.show_look()
        self.cap = None
        if area.strict and "limit" in r:             # the game would refuse the car: nothing to choose
            self.paragraph(t("This save is in {mode}: the car goes in with Speed Metric {n} at most, the limit of this opponent.", mode=HARD, n=r["limit"]), "ink", 15)
        elif "limit" in r:
            self.cap = Check(self.body, t("Stay under Speed Metric {n}", n=r["limit"]), area.cap.value)
            self.cap.pack(fill="x", pady=(2, 4))
            self.paragraph(t("The game only enforces this limit in {mode}, and this save is not in it.", mode=HARD), size=14)
        if rule and rule[0] == "NoTune":
            self.paragraph(tr("The car goes in with every part at the original level, as this opponent asks."), size=15)
        else:
            self.paragraph(tr("The car goes in with the best parts that this opponent accepts and that you have already unlocked in the perks, gears worked out for them "
                              "and the suggested suspension for that road. With a Speed Metric limit it keeps the original gears, and the program picks the engine level "
                              "and the final gear that cover the first 3 km fastest."), size=15)
            levels = O.allowed(rule, area.app.save.open_levels())
            self.paragraph(tr("Highest levels:") + " " + ", ".join(f"{tr(F.PARTS[k])} {n or tr('stock')}" for k, n in levels.items()), "ink", 15)
        self.go = self.button(tr("Add to the garage"), self.start, "primary")
        self.button(tr("Cancel"), self.close)

    @property
    def source(self):
        """The car the look comes from, if one was chosen and is still in the garage."""
        return self.area.app.save.car(self.area.look[0]) if self.area.look else None

    def show_look(self) -> None:
        source, parts = self.source, self.area.look[1] if self.area.look else ()
        copied = car_looks.paint_for(source, self.code) if source and "paint" in parts else None
        paint = copied or self.paint
        main, sub = car_colors.look(self.code, paint)
        if main:
            self.sample.set(main, sub)
        found = car_colors.find(self.code, paint["factory"]) if paint["factory"] is not None else None
        self.color.set(t("Color of the {car}", car=car_names.name(source.code)) if copied else found.name if found else
                       tr("Factory color") if paint["factory"] is not None else tr("Custom color") + " #" + paint["main"][0][1:].upper())
        names = {k: tr(name).split(":")[0].lower() for k, name in PARTS}
        self.copied.set(t("From the {car}: {what}", car=car_names.name(source.code), what=", ".join(names[k] for k in names if k in parts)) if source else
                        tr("Wheels and the rest as they come from the dealership"))

    def pick_color(self) -> None:
        def done(paint) -> None:
            self.paint = self.area.paints[self.code] = paint
            if self.area.look:                       # the color chosen here wins over the copied one
                source, parts = self.area.look
                parts = [p for p in parts if p != "paint"]
                self.area.look = (source, parts) if parts else None
            self.show_look()
        ColorDialog(self.app, self.code, self.paint, done)

    def pick_look(self) -> None:
        if self.area.look:                           # the same button takes the copy back
            def drop() -> None:
                self.area.look = None
                self.show_look()
            Message(self.app, tr("Copy the look of a car"), self.copied.value, [(tr("Choose again"), self.ask_look, "primary"), (tr("Copy nothing"), drop, "quiet"),
                                                                              (tr("Cancel"), None, "quiet")])
            return
        self.ask_look()

    def ask_look(self) -> None:
        def done(car_id, parts) -> None:
            self.area.look = car_id, parts
            self.show_look()
        CopyFrom(self.app, self.code, self.area.look, done)

    def change(self) -> None:
        self.close()
        self.area.new_car(self.code)

    def start(self) -> None:
        r = O.get(self.rival)
        limit = r.get("limit") if self.area.strict or self.cap and self.cap.value else None
        look = self.area.look if self.source else None
        self.close()
        self.area.build_car(self.rival, self.code, limit, self.paint, look)


class Opponents:
    def __init__(self, app, master) -> None:
        self.app, self.rival, self.all_cars, self.wins, self.made_for = app, None, False, {}, None
        self.paints, self.look = {}, None            # for the car being added: color of each model, and (car, parts) to copy the look from
        self.rated = None, {}                        # Speed Metric of each model, for the part levels in use
        self.rows = []
        for key, r in O.everyone().items():
            kind = O.kind(key)
            car = car_names.name(r["car"]) if r["car"] in CAR_CODES else r["car"]
            self.rows.append({"key": key, "name": r["name"], "kind": kind, "rule": "rule" in r, "car": car, "maker": car_names.maker(r["car"]), "ask": O.short(key),
                              "find": f"{r['name']} {r['driver'] or ''} {car} {r['car']} {r.get('team', '')} {O.short(key)}".lower()})
        self.rows.sort(key=lambda r: (("wanderer", "boss", "team").index(r["kind"]), r["name"]))
        f = self.frame = frame(master)
        f.grid_columnconfigure(2, weight=1)
        f.grid_rowconfigure(0, weight=1)
        side = frame(f)
        side.grid(row=0, column=0, sticky="nsew", padx=12, pady=(14, 12))
        side.grid_rowconfigure(5, weight=1)
        side.grid_columnconfigure(0, weight=1)
        self.count = Text(side, "", 15, "mu", width=300)
        self.count.grid(row=0, column=0, sticky="ew", padx=8, pady=(0, 8))
        self.query = entry(side, width=300)
        self.query.configure(placeholder_text=tr("Search name, car or requirement"))
        self.query.grid(row=1, column=0, sticky="ew")
        self.query.bind("<KeyRelease>", lambda e: self.fill())
        self.kind = Tabs(side, (("rule", tr("Demanding")), ("wanderer", tr("Wanderers")), ("all", tr("Everyone"))), lambda k: self.fill(), True, size=15, height=44)
        self.kind.grid(row=2, column=0, sticky="ew", pady=8)
        self.left_only = Check(side, tr("Only the ones I have not beaten"), False, self.fill, bg="bg")
        self.left_only.grid(row=3, column=0, sticky="ew", padx=8, pady=(0, 8))
        Btn(side, tr("Export PDF"), self.export, "quiet", 40, size=15).grid(row=4, column=0, sticky="ew", pady=(0, 10))
        self.list = CarList(side, self.open, width=300)
        self.list.empty = tr("No opponent matches the search.")
        self.list.grid(row=5, column=0, sticky="nsew")
        line(f).grid(row=0, column=1, sticky="ns")

        self.scroll = Scroll(f)
        self.scroll.grid(row=0, column=2, sticky="nsew", padx=(30, 8))
        self.scroll.grid_columnconfigure(0, weight=1)
        page = frame(self.scroll)
        page.grid(row=0, column=0, sticky="new", padx=(0, 14), pady=(20, 30))
        page.grid_columnconfigure((0, 1), weight=1, uniform="c")
        top = frame(page)
        top.grid(row=0, column=0, columnspan=2, sticky="ew")
        top.grid_columnconfigure(1, weight=1)
        self.photo = Photo(top, 360)
        self.photo.grid(row=0, column=0, sticky="nw")
        info = frame(top)
        info.grid(row=0, column=1, sticky="new", padx=(30, 0))
        self.name = Text(info, "", 36, family=TITLE)
        self.name.pack(fill="x")
        self.sub = Text(info, "", 16, "mu")
        self.sub.pack(fill="x", pady=(2, 14))
        card = panel(info)
        card.pack(fill="x")
        Text(card.inside, tr("Requirement"), 15, "mu", bg="pn").pack(fill="x")
        self.ask = Text(card.inside, "", 21, family=TITLE, bg="pn")
        self.ask.pack(fill="x", pady=(2, 0))
        self.note = Text(card.inside, "", 15, "mu", bg="pn")

        self.facts = Specs(page, tr("Data"))
        self.facts.grid(row=1, column=0, sticky="new", padx=(0, 20), pady=(26, 0))
        when = frame(page)
        when.grid(row=1, column=1, sticky="new", padx=(20, 0), pady=(26, 0))
        Text(when, tr("When this opponent shows up"), 21, family=TITLE).pack(fill="x", pady=(0, 6))
        line(when, "bd").pack(fill="x", pady=(0, 6))
        self.when = frame(when)
        self.when.pack(fill="x")

        mine = frame(page)
        mine.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(28, 0))
        head = frame(mine)
        head.pack(fill="x", pady=(0, 6))
        head.grid_columnconfigure(0, weight=1)
        self.mine = Text(head, "", 21, family=TITLE)
        self.mine.grid(row=0, column=0, sticky="ew")
        self.add = Btn(head, tr("Add the right car"), self.new_car, "primary", 44, radius=10)
        self.sheet = Btn(head, tr("See the car's sheet"), lambda: app.go("catalog", O.get(self.rival)["car"]), "quiet", 44, radius=10)
        self.sheet.grid(row=0, column=2, padx=(10, 0))
        line(mine, "bd").pack(fill="x")
        self.strict = False                          # the save is in the regulation that enforces the limits
        self.cap = Check(mine, "", False, self.cars, bg="bg")
        self.cap.pack(fill="x", pady=(10, 4))
        self.mode = Text(mine, "", 16, "ink")
        self.garage = frame(mine)
        self.garage.pack(fill="x")
        Text(page, tr("Requirements, places and conditions come from the game's files. The adjustments follow the same test the game does before a battle."), 14, "mu").grid(
            row=3, column=0, columnspan=2, sticky="ew", pady=(20, 0))

    # ---------- list ----------
    def export(self) -> None:
        ExportPDF(self.app, self.kind.value, self.app.VERSION)

    def fill(self) -> None:
        kind = self.kind.value
        rows = []
        for r in self.rows:
            beaten = self.wins.get(r["key"], (0,))[0] > 0
            if (kind == "rule" and not r["rule"]) or (kind == "wanderer" and r["kind"] != "wanderer") or (self.left_only.value and beaten):
                continue
            if car_names.matches(self.query.get(), r["find"]):
                rows.append(r | {"detail": r["ask"] or r["car"], "done": beaten})
        self.list.fill(rows, self.rival, keep=False)
        self.count.set(t("{n} opponent(s)", n=len(rows)))

    def refresh(self) -> None:
        """Called when the screen is opened, and after an undo."""
        self.wins = O.record(self.app.save)
        self.fill()
        first = self.rival or next((r["key"] for r in self.rows if r["rule"] and not self.wins.get(r["key"], (0,))[0]), self.rows[0]["key"])
        self.open(first)
        self.list.select(first)

    # ---------- page ----------
    def open(self, rival) -> None:
        moved = rival != self.rival
        self.rival = self.list.current = rival
        if moved:
            self.all_cars = False
        r = O.get(rival)
        self.strict = O.limit_counts(self.app.save)
        self.photo.set(r["car"])
        self.name.set(r["name"])
        kind = {"wanderer": tr("wanderer"), "boss": tr("boss")}.get(O.kind(rival)) or t("team {name}", name=r.get("team", "–"))
        self.sub.set(", ".join(x for x in (r["driver"], kind) if x))
        ask, note = O.requirement(rival)
        self.ask.set(ask)
        self.note.set(note)
        self.note.pack(fill="x", pady=(6, 0)) if note else self.note.pack_forget()
        won, lost, drawn = self.wins.get(rival, (0, 0, 0))
        car = car_names.name(r["car"]) if r["car"] in CAR_CODES else r["car"]
        metric, hard = O.metric(rival, self.app.save)
        self.facts.set([(tr("Car"), car), (tr("Where"), O.where(rival)),
                        (tr("Speed Metric of this car"), num(metric, 2) if hard is None else t("{a} ({b} in {mode})", a=num(metric, 2), b=num(hard, 2), mode=HARD)),
                        (tr("Speed Metric limit"), (str(r["limit"]) if self.strict else t("{n}, only in {mode}", n=r["limit"], mode=HARD)) if "limit" in r else tr("none")),
                        (tr("Your record"), t("{a} won, {b} lost, {c} drawn", a=won, b=lost, c=drawn) if won or lost or drawn else tr("not raced yet"))])
        for w in self.when.winfo_children():
            w.destroy()
        lines = O.when(rival, self.app.save, self.wins) or [(tr("From the start, no condition."), True)]
        for text, done in lines:
            Mark(self.when, text, done).pack(fill="x")
        self.cap.pack_forget()
        self.mode.pack_forget()
        if self.strict and "limit" in r:
            self.mode.set(t("This save is in {mode}: against this opponent, only cars with Speed Metric up to {n}.", mode=HARD, n=r["limit"]))
            self.mode.pack(fill="x", pady=(12, 6), before=self.garage)
        elif "limit" in r:
            self.cap.label = t("Count the limit of {n} (it only applies in {mode}, and this save is not in it)", n=r["limit"], mode=HARD)
            self.cap.redraw()
            self.cap.pack(fill="x", pady=(10, 4), before=self.garage)
        self.sheet.set(enabled=r["car"] in CAR_CODES)
        rule = r.get("rule")
        self.add.set(tr("Add the right car") if rule else tr("Add car"))
        self.add.grid(row=0, column=1, padx=(10, 0)) if O.can_build(rule, self.app.save.open_levels()) else self.add.grid_remove()
        self.cars()
        if moved:
            self.scroll.top()

    @property
    def limit(self):
        """The Speed Metric limit to respect against the opponent on screen, or None."""
        return O.get(self.rival).get("limit") if self.strict or self.cap.value else None

    def warn(self, name, metric, buttons) -> None:
        """This car is over the limit. metric is already written; buttons as in Message."""
        Message(self.app, tr("This car can't be used"),
                t("{car} has Speed Metric {a}, and {rival} only accepts up to {b} in {mode}. The opponent turns down the battle against a car over the limit.",
                  car=name, a=metric, rival=O.name(self.rival), b=self.limit, mode=HARD), buttons)

    def warn_mine(self, car_id, metric) -> None:
        car = self.app.save.car(car_id)
        fix = [(tr("Adjust this car"), lambda: self.adjust(car_id), "primary")] if O.tunable(car) else []
        self.warn(car_names.name(car.code), num(metric, 2), fix + [(tr("Close"), None, "quiet" if fix else "primary")])

    def state(self, car) -> tuple:
        """(state, text, Speed Metric) of a garage car against the opponent on screen."""
        r = O.get(self.rival)
        state, why = O.check(r.get("rule"), car, self.app.save)
        result = self.app.perf.of(car)
        metric = result["speed_metric"] if result else None
        over = self.limit is not None and metric is not None and metric > self.limit
        if state == O.NO:
            return state, tr("Does not fit") + ": " + why, metric
        if over:
            return "limit", ", ".join(x for x in (why and t("Needs: {what}", what=why), t("over the limit of {n}", n=r["limit"])) if x), metric
        return (state, tr("Ready to battle") if state == O.OK else t("Needs: {what}", what=why), metric)

    def cars(self) -> None:
        for w in self.garage.winfo_children():
            w.destroy()
        found = [(c, *self.state(c)) for c in self.app.save.cars()]
        found.sort(key=lambda x: ORDER[x[1]])
        ready = sum(x[1] == O.OK for x in found)
        self.mine.set(t("Your cars: {n} ready", n=ready) if ready else tr("Your cars: none ready"))
        shown = found if self.all_cars else [x for x in found if x[1] != O.NO][:SHOWN]
        shown += [x for x in found if x[1] == "limit" and x not in shown]       # over the limit: always on view, in red
        if not shown:
            Text(self.garage, tr("No car in the garage meets the requirement."), 16, "mu").pack(fill="x", pady=10)
        for car, state, why, metric in shown:
            row = frame(self.garage)
            row.pack(fill="x")
            row.grid_columnconfigure(0, weight=1)
            CarLine(row, car, state, why, metric, lambda c=car.id, m=metric: self.warn_mine(c, m)).grid(row=0, column=0, sticky="ew")
            fixable = state == O.FIX or state == "limit" and O.tunable(car)
            logos = state == O.OK and (O.get(self.rival).get("rule") or [""])[0] == "VinylNum"
            text, action = (tr("Change the logos"), lambda c=car.id: self.adjust(c)) if logos else (tr("Adjust this car"), lambda c=car.id: self.adjust(c)) if fixable else (tr("Open in the garage"), lambda c=car.id: self.to_garage(c))
            Btn(row, text, action, "raised" if fixable else "quiet", 42, 176, 15).grid(row=0, column=1, padx=(16, 0))
            line(self.garage).pack(fill="x")
        rest = len(found) - len(shown)
        if rest or self.all_cars and len(found) > 1:
            Btn(self.garage, tr("Show only the ones that fit") if self.all_cars else t("Show the other {n}", n=rest), self.toggle, "ghost", 42, size=15).pack(anchor="w", pady=(8, 0))

    def toggle(self) -> None:
        self.all_cars = not self.all_cars
        self.cars()

    def to_garage(self, car_id) -> None:
        self.app.go("garage")
        area = self.app.areas["garage"]
        area.open(car_id)
        area.list.select(car_id)

    # ---------- changing cars ----------
    def adjust(self, car_id) -> None:
        save, r = self.app.save, O.get(self.rival)
        car = save.car(car_id)
        rule = r.get("rule")
        state, why = O.check(rule, car, save)
        if rule and rule[0] == "VinylNum":
            def ready(spots, down, replace) -> None:
                self.app.remember(car_id, ("opponent", self.rival))
                car_looks.add_logos(car, spots, down, replace)
                self._limit(car, t("{n} logos on the sides", n=len(spots)))
            choose_logos(self.app, car, ready, rule[1])
            return
        self.app.remember(car_id, ("opponent", self.rival))
        if state == O.FIX and not O.adjust(rule, car, save.open_levels()):
            self.app.error(tr("There is no room for it"), tr("This car already has the most stickers the game allows. Take one off in the game and try again."))
            return
        self._limit(car, why)

    def _limit(self, car, why) -> None:
        """Last step of an adjustment: under the Speed Metric limit too, when that box is ticked."""
        r, result = O.get(self.rival), self.app.perf.of(car)
        if self.limit is not None and result and result["speed_metric"] > self.limit:
            levels = {k: car.get("part:" + k) or 0 for k in PART_MAX}
            gears, final = car.gears()
            self.work(lambda stop: O.under_limit(car.code, levels, gears, final, r["limit"], stop), lambda found: self._lowered(car, found, why))
            return
        self._changed(car.id, t("{car}: done ({what}).", car=car_names.name(car.code), what=why))

    def _lowered(self, car, found, why) -> None:
        if found is None:
            self._changed(car.id, "")
            self.app.error(tr("It does not get under the limit"), tr("Even with the original engine this car stays over the limit of this opponent. Choose another car."))
            return
        car.set("part:PowerUnit", found["PowerUnit"])
        car.set("final", found["final"])
        self._changed(car.id, t("{car}: now with Speed Metric {n}.", car=car_names.name(car.code), n=num(found["speed_metric"], 2)))

    def _changed(self, car_id, text) -> None:
        if "garage" in self.app.areas:
            area = self.app.areas["garage"]
            area.load(area.car.id if area.car else car_id)
        self.app.pending()
        self.app.say(text) if text else None
        self.open(self.rival)

    def new_car(self, current=None) -> None:
        """Ask which car to create, unless the opponent only takes one model, and show what goes in."""
        save, rival = self.app.save, self.rival
        if current is None:                          # not a change of model: starts over
            self.paints, self.look = {}, None
        if len(save.cars()) >= save.slots:
            self.app.error(tr("The car was not added"), tr("The garage is full. Increase the garage slots in Player first."))
            return
        rule, top = O.get(rival).get("rule"), save.open_levels()
        models = O.models(rule)
        levels = tuple(O.allowed(rule, top).values())
        if levels != self.rated[0]:
            self.rated = levels, {}
        known = self.rated[1]

        def rate(stop) -> None:
            for code in models:
                if code not in known:
                    known[code] = O.estimate(rule, code, top) or 0

        def lines(code) -> list:
            m = known[code]
            text = t("Speed Metric ~{n}, limit {limit}", n=int(m), limit=self.limit) if over(code) else t("Speed Metric ~{n}", n=int(m)) if m else ""
            return [x for x in (", ".join(x for x in (code, sm.drive_label(code)) if x), text) if x]

        def over(code) -> bool:
            return self.limit is not None and known[code] > self.limit

        def warn(code, go, other=True) -> None:
            self.warn(car_names.name(code), f"~{int(known[code])}", [(tr("Create within the limit"), go, "primary"),
                                                                      (tr("Choose another car") if other else tr("Cancel"), None, "quiet")])

        def choose(_) -> None:
            if len(models) == 1:
                go = lambda: AddCar(self, rival, models[0], False)
                warn(models[0], go, False) if over(models[0]) else go()
                return
            cars = sorted(models, key=lambda c: -known[c])
            CarPicker(self.app, tr("Which car do you want to create?"), [(c, lines(c), over(c)) for c in cars], current,
                      lambda code: AddCar(self, rival, code, True), warn)

        choose(None) if all(c in known for c in models) else self.work(rate, choose, tr("Working out the Speed Metric of each car…"))

    def build_car(self, rival, code, limit, paint=None, look=None) -> None:
        r, top = O.get(rival), self.app.save.open_levels()
        rule = r.get("rule")

        def ready(values) -> None:
            if values is None:
                text = t("The {car} cannot get under Speed Metric {n} with this requirement, not even with the original engine.", car=car_names.name(code), n=limit)
                again = [(tr("Choose another car"), lambda: self.new_car(code), "primary")] if len(O.models(rule)) > 1 else []
                Message(self.app, tr("The car was not added"), text, again + [(tr("Close"), None, "quiet" if again else "primary")])
                return
            try:
                car_id = self.app.save.add_cars([code], paint)[0]
            except SaveError as err:
                self.app.error(tr("The car was not added"), str(err))
                return
            car = self.app.save.car(car_id)
            for name, value in values.items():
                if car.has(name):
                    car.set(name, value)
            source, notes = self.app.save.car(look[0]) if look else None, []
            if source:
                notes = [note_text(n) for n in car_looks.copy_look(source, car, look[1])]
            if O.check(rule, car, self.app.save)[0] == O.FIX and rule[0] != "VinylNum" and not O.adjust(rule, car, top):
                notes.append(tr("no room for the sticker this opponent asks for: take a vinyl off and use Adjust this car"))
            # plate, neon, sticker...: the logos are chosen by the player afterwards
            result = self.app.perf.of(car)
            self._changed(car_id, t("{car} added, with Speed Metric {n}.", car=car_names.name(code), n=num(result["speed_metric"], 2) if result else "–"))
            if self.limit is not None and result and result["speed_metric"] > self.limit:
                self.warn_mine(car_id, result["speed_metric"])
            if notes:
                Message(self.app, tr("Added, with some exceptions"), "\n".join(n[0].upper() + n[1:] + "." for n in notes), [(tr("OK"), None, "primary")])

        self.work(lambda stop: O.best_setup(rule, code, top, limit, r["area"], stop), ready)

    def work(self, job, done, title=None) -> None:
        """Run a calculation without stopping the window."""
        busy, answers, save = Busy(self.app, title or tr("Working out the setup…"), tr("It takes a few seconds.")), queue.Queue(), self.app.save

        def run() -> None:
            try:
                answers.put((job(lambda: False), None))
            except Exception as err:           # shown to the user: the window must not wait for ever
                answers.put((None, err))

        def look() -> None:
            if answers.empty():
                self.app.after(60, look)
                return
            found, err = answers.get()
            busy.finish()
            if err is not None:
                self.app.error(tr("The calculation failed"), str(err))
            elif self.app.save is save:
                done(found)

        threading.Thread(target=run, daemon=True).start()
        look()
