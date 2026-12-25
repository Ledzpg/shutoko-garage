"""The opponents: what each one asks for, where and when they show up, and which car of the garage fits."""

from __future__ import annotations

import queue
import threading

from utils import car_looks, car_names, opponents as O
from utils import speed_metric as sm
from utils.car_catalog import CAR_CODES
from utils.i18n import t, tr
from utils.save_file import PART_MAX, SaveError

from .catalog import Photo, Specs
from .dialogs import Busy
from .kit import BODY, BOLD, TITLE, Btn, Check, Overlay, Paint, Scroll, Tabs, Text, col, entry, frame, line, maker_logo, num, panel
from .logos import LogoDesign
from .widgets import CarList

SHOWN = 8                        # cars of the garage on the page before "show all"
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
    """A garage car: logo, name, whether it fits and its Speed Metric."""

    COLORS = {O.OK: "up", O.FIX: "ink", "limit": "wn", O.NO: "mu"}

    def __init__(self, master, car, state, why, metric) -> None:
        super().__init__(master, 300, 54, "bg")
        self.car, self.state, self.why, self.metric = car, state, why, metric
        self.info = car_names.describe(car.code)

    def draw(self) -> None:
        logo = maker_logo(self.info["maker"], self.px(28), self.px(24), col("ink"))
        if logo:
            self.create_image(self.px(18), self.px(27), image=logo)
        right = self.measure("000,00", 18, TITLE) + 12 if self.metric else 0
        name = self.text(44, 5, self.info["name"], 17, "ink", TITLE, "nw", width=self.w - 44 - right)
        low = self.text(44, self.bbox(name)[3] / self.k + 1, self.why, 14, self.COLORS[self.state], BODY, "nw", width=self.w - 44 - right)
        if self.metric:
            self.text(self.w - 4, 27, num(self.metric, 2), 18, "ink", TITLE, "e")
        self.size(height=max(54, self.bbox(low)[3] / self.k + 7))


class AddCar(Overlay):
    """Choose the model and let the program put the car together."""

    def __init__(self, area, rival) -> None:
        super().__init__(area.app, t("A car for {name}", name=O.name(rival)), 600)
        self.area, self.rival, self.rule = area, rival, O.get(rival)["rule"]
        self.models = O.models(self.rule)
        self.metrics: dict = {}
        self.code = self.models[0]
        self.paragraph(O.requirement(rival)[0])
        row = frame(self.body, "pn")
        row.pack(fill="x", pady=(2, 10))
        self.choice = Btn(row, "", self.choose, "quiet", 50, 552, 17, 14, "pn", "left", family=BOLD)
        if len(self.models) > 1:
            self.choice.pack(fill="x")
        else:                                        # the sentence above already says which car it is
            row.pack_forget()
        limit = O.get(rival).get("limit")
        self.cap = Check(self.body, t("Stay under Speed Metric {n}", n=limit), area.cap.value)
        self.cap.pack(fill="x", pady=(2, 4))
        self.paragraph(tr("The game only enforces this limit in the MASTER-TUNE mode."), size=14)
        stock = self.rule[0] == "NoTune"
        self.paragraph(tr("The car goes in with every part at the original level, as this opponent asks.") if stock else
                       tr("The car goes in with the best parts the opponent accepts, gears worked out for them and the suggested suspension for that road. "
                          "Under a limit, the engine level and the final gear are the ones that get through the first 3 km fastest."), size=15)
        self.go = self.button(tr("Add to the garage"), self.start, "primary")
        self.button(tr("Cancel"), self.close)
        self.write()
        if len(self.models) > 1:
            self.rank = iter(self.models)
            self.after(60, self.measure_next)

    def measure_next(self) -> None:
        """The Speed Metric of each model, one at a time, so the window never stops."""
        if not self.winfo_exists():
            return
        code = next(self.rank, None)
        if code is None:
            self.models.sort(key=lambda c: -(self.metrics.get(c) or 0))
            return
        self.metrics[code] = O.estimate(self.rule, code)
        self.after(5, self.measure_next)

    def write(self) -> None:
        self.choice.set(t("{name}, change model", name=f"{car_names.name(self.code)} ({self.code})"))

    def choose(self) -> None:
        def detail(code):
            m = self.metrics.get(code)
            drive = sm.drive_label(code)
            return ", ".join(x for x in (code, drive, t("Speed Metric around {n}", n=int(m)) if m else None) if x)

        def done(code):
            self.code = code
            self.write()

        self.app.pick(tr("Choose the model"), [(c, car_names.name(c), detail(c), car_names.maker(c)) for c in self.models], self.code, done)

    def start(self) -> None:
        save, r = self.app.save, O.get(self.rival)
        if len(save.cars()) >= save.slots:
            self.app.error(tr("The car was not added"), t("There is room for {n} more car(s). Increase the garage slots in Player first.", n=0))
            return
        code, limit = self.code, r["limit"] if self.cap.value and "limit" in r else None
        self.close()
        self.area.build_car(self.rival, code, limit)


class Opponents:
    def __init__(self, app, master) -> None:
        self.app, self.rival, self.all_cars, self.wins, self.made_for = app, None, False, {}, None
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
        side.grid_rowconfigure(4, weight=1)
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
        self.list = CarList(side, self.open, width=300)
        self.list.empty = tr("No opponent matches the search.")
        self.list.grid(row=4, column=0, sticky="nsew")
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
        self.add = Btn(head, tr("Add the right car"), lambda: AddCar(self, self.rival), "primary", 44, radius=10)
        self.sheet = Btn(head, tr("See the car's sheet"), lambda: app.go("catalog", O.get(self.rival)["car"]), "quiet", 44, radius=10)
        self.sheet.grid(row=0, column=2, padx=(10, 0))
        line(mine, "bd").pack(fill="x")
        self.cap = Check(mine, "", O.limit_counts(app.save), self.cars, bg="bg")
        self.cap.pack(fill="x", pady=(10, 4))
        self.garage = frame(mine)
        self.garage.pack(fill="x")
        Text(page, tr("Requirements, places and conditions come from the game's files. The adjustments follow the same test the game does before a battle."), 14, "mu").grid(
            row=3, column=0, columnspan=2, sticky="ew", pady=(20, 0))

    # ---------- list ----------
    def fill(self) -> None:
        kind = self.kind.value
        rows = []
        for r in self.rows:
            beaten = self.wins.get(r["key"], (0,))[0] > 0
            if (kind == "rule" and not r["rule"]) or (kind == "wanderer" and r["kind"] != "wanderer") or (self.left_only.value and beaten):
                continue
            if car_names.matches(self.query.get(), r["find"]):
                rows.append(r | {"detail": (r["ask"] or r["car"]) + (", " + tr("beaten") if beaten else "")})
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
        self.facts.set([(tr("Car"), car), (tr("Where"), O.where(rival)),
                        (tr("Speed Metric limit"), t("{n}, in MASTER-TUNE only", n=r["limit"]) if "limit" in r else tr("none")),
                        (tr("Your record"), t("{a} won, {b} lost, {c} drawn", a=won, b=lost, c=drawn) if won or lost or drawn else tr("not raced yet"))])
        for w in self.when.winfo_children():
            w.destroy()
        lines = O.when(rival, self.app.save, self.wins) or [(tr("From the start, no condition."), True)]
        for text, done in lines:
            Mark(self.when, text, done).pack(fill="x")
        self.cap.pack_forget()
        if "limit" in r:
            self.cap.label = t("Count the limit of {n} (it only applies in the MASTER-TUNE mode)", n=r["limit"])
            self.cap.redraw()
            self.cap.pack(fill="x", pady=(10, 4), before=self.garage)
        self.sheet.set(enabled=r["car"] in CAR_CODES)
        self.add.grid(row=0, column=1, padx=(10, 0)) if O.needs_model(r.get("rule")) else self.add.grid_remove()
        self.cars()
        if moved:
            self.scroll.top()

    def state(self, car) -> tuple:
        """(state, text, Speed Metric) of a garage car against the opponent on screen."""
        r = O.get(self.rival)
        state, why = O.check(r.get("rule"), car, self.app.save)
        result = self.app.perf.of(car)
        metric = result["speed_metric"] if result else None
        over = self.cap.value and "limit" in r and metric is not None and metric > r["limit"]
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
        if not shown:
            Text(self.garage, tr("No car in the garage meets the requirement."), 16, "mu").pack(fill="x", pady=10)
        for car, state, why, metric in shown:
            row = frame(self.garage)
            row.pack(fill="x")
            row.grid_columnconfigure(0, weight=1)
            CarLine(row, car, state, why, metric).grid(row=0, column=0, sticky="ew")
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
            if not O.beaten_logos(save):
                self.app.error(tr("No logo to use yet"), tr("The logos are of teams and opponents beaten in this save, and there is none so far."))
                return

            def ready(spots, down, replace) -> None:
                self.app.remember(car_id, ("opponent", self.rival))
                car_looks.add_logos(car, spots, down, replace)
                self._limit(car, t("{n} logos on the sides", n=len(spots)))
            LogoDesign(self.app, car, rule[1], ready)
            return
        self.app.remember(car_id, ("opponent", self.rival))
        if state == O.FIX and not O.adjust(rule, car):
            self.app.error(tr("There is no room for it"), tr("This car already has the most stickers the game allows. Take one off in the game and try again."))
            return
        self._limit(car, why)

    def _limit(self, car, why) -> None:
        """Last step of an adjustment: under the Speed Metric limit too, when that box is ticked."""
        r, result = O.get(self.rival), self.app.perf.of(car)
        if self.cap.value and "limit" in r and result and result["speed_metric"] > r["limit"]:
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

    def build_car(self, rival, code, limit) -> None:
        r = O.get(rival)

        def ready(values) -> None:
            if values is None:
                self.app.error(tr("The car was not added"), t("The {car} cannot get under Speed Metric {n} with this requirement. Choose another model or turn the limit off.",
                                                               car=car_names.name(code), n=limit))
                return
            try:
                car_id = self.app.save.add_cars([code])[0]
            except SaveError as err:
                self.app.error(tr("The car was not added"), str(err))
                return
            car = self.app.save.car(car_id)
            for name, value in values.items():
                if car.has(name):
                    car.set(name, value)
            result = self.app.perf.of(car)
            self._changed(car_id, t("{car} added, with Speed Metric {n}.", car=car_names.name(code), n=num(result["speed_metric"], 2) if result else "–"))

        self.work(lambda stop: O.best_setup(r["rule"], code, limit, r["area"], stop), ready)

    def work(self, job, done) -> None:
        """Run a calculation without stopping the window."""
        busy, answers, save = Busy(self.app, tr("Working out the setup…"), tr("It takes a few seconds.")), queue.Queue(), self.app.save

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
