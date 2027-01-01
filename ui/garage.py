"""Garage: the car list and the tabs that edit one car."""

from __future__ import annotations

import threading
from tkinter import filedialog

from utils import car_colors, car_looks, car_names, car_setup, engine_curve, limits, plates, setting_help, speed_metric as sm, symptoms, tire_limits, tune_profiles
from utils.car_catalog import parts_locked, settings_locked
from utils.i18n import t, tr
from utils.save_file import PART_MAX, Car, SaveError, TUNE_KINDS

from . import designs, fields as F
from .dialogs import Message, describe_step
from .kit import (BODY, BOLD, C, NUM, TITLE, Btn, Check, Levels, Overlay, Paint, Scroll, Stepper, Tabs, Text, Tip, Toggle, col,
                  entry, frame, line, maker_logo, num, on_width, panel, popup)
from .brands import BrandDesign, WindowDesign
from .design_view import CarPreview
from .logos import choose_logos
from .look_copy import CopyLook
from .neon import NeonPicker
from .paint_picker import PaintPicker
from .widgets import CarList, Compare, EngineChart, GearChart, GearHead, GearRow, Plate, Reels, Tiles, about_engine
from .wheels import WheelPicker

START_KMH = sm.ROLLING_START_KMH
GAIN = 0.05                      # seconds of launch that are worth mentioning


def difference(before, after, digits, smaller_is_better=False):
    """('+1,20', colour) between two numbers; empty when they are the same on screen."""
    if before is None or after is None or abs(round(after, digits) - round(before, digits)) < 10 ** -digits / 2:
        return "", "mu"
    d = round(after, digits) - round(before, digits)          # of the numbers on screen, so they always add up
    better = d < 0 if smaller_is_better else d > 0
    return ("+" if d > 0 else "−") + num(abs(d), digits), "up" if better else "wn"


class Perf:
    """Performance estimates of cars, remembered so nothing is calculated twice."""

    def __init__(self) -> None:
        self.memory: dict = {}

    def of(self, car, gears=None, final=None) -> dict | None:
        """gears, final: other ones to try on the car"""
        if car.swapped or not sm.has_car(car.code) or not car.gear_count:
            return None
        if gears is None:
            gears, final = car.gears()
        levels, grip, reverse = car.levels(), car.grip_setup(), car.get("reverse")
        key = (car.code, tuple(sorted(levels.items())), tuple(gears), final, reverse, tuple(sorted(grip.items(), key=str)))
        if key not in self.memory:
            if len(self.memory) > 600:
                self.memory.clear()
            self.memory[key] = sm.compute(car.code, levels, gears, final, setup=grip, reverse=reverse)
        return self.memory[key]


def launch_of(r: dict | None):
    return (r["rolling_time_nitro"] or r["rolling_time"]) if r else None


class Logo(Paint):
    def __init__(self, master, w=64, h=52, bg="bg") -> None:
        super().__init__(master, w, h, bg)
        self.maker = None

    def set(self, maker) -> None:
        if maker != self.maker:
            self.maker = maker
            self.redraw()

    def draw(self) -> None:
        img = maker_logo(self.maker, self.px(self.lw), self.px(self.lh), col("ink"))
        if img:
            self.create_image(self.px(self.lw / 2), self.px(self.lh / 2), image=img)


class ValueRow:
    """One line of a settings table: title, help and a control for each axle (or a single one)."""

    def __init__(self, page, master, title, hint, names, control="step", tip=None) -> None:
        self.page, self.names, self.control = page, names, control
        self.box = frame(master)
        self.box.pack(fill="x")
        self.box.grid_columnconfigure(0, weight=1)
        head = frame(self.box)
        head.grid(row=0, column=0, sticky="ew", pady=7)
        title_w = Text(head, tr(title), 16, family=BOLD)
        title_w.pack(fill="x")
        self.hint = Text(head, tr(hint), 14, "mu") if hint else None
        if self.hint:
            self.hint.pack(fill="x")
        self.cells = []
        for i, name in enumerate(names):
            if control == "toggle":
                w = Toggle(self.box, lambda n=name: page.change(n, 0 if page.car.get(n) else 1), tr("On"), tr("Off"))
            else:
                w = Stepper(self.box, lambda d, n=name: self.step(n, d), lambda s, n=name: self.typed(n, s))
            w.grid(row=0, column=1 + i, padx=(16, 0))
            self.cells.append(w)
            found = setting_help.help_for(tip[i] if tip else name.replace(":", "_"))
            if found:
                Tip(w, lambda text=found[1]: text)
                if i == 0:
                    Tip(title_w, lambda text=found[1]: text)
        line(self.box).grid(row=1, column=0, columnspan=1 + len(names), sticky="ew")

    # the values a cell may take: a list, or a (min, max, step) range
    def _choices(self, name):
        kind, _, rest = name.partition(":")
        if kind == "compound":
            return list(F.COMPOUNDS)
        if kind in ("tire", "disc"):
            key = rest.split(":")[1]
            if key == "Pulling_0":
                return car_setup.PULLING_RANGE + (1,)
            if key == "CaliperAngle_0":
                return 0, 360, 5
            if key == "AspectRatio_0":
                return None if tire_limits.get(self.page.car.code, rest.split(":")[0]) else (20, 90, 5)
            return F.options(self.page.car, name) or {"Width_0": (135, 355, 5), "Inchi_0": (12, 22, 1)}.get(key, (50, 150, 1))
        return F.limits(name)

    def step(self, name, d) -> None:
        now, choices = self.page.car.get(name), self._choices(name)
        if choices is None or now is None:
            return
        if isinstance(choices, list):
            i = choices.index(now) if now in choices else 0
            new = choices[max(0, min(len(choices) - 1, i + d))]
        else:
            lo, hi, st = choices
            new = now + d * st
            if isinstance(lo, float):
                new = round(new, 2)
            elif st > 1:                       # land on the values the game's own menu uses
                new = (now // st + d if now % st == 0 or d > 0 else now // st) * st
            new = min(max(new, min(lo, now)), max(hi, now))
        if new != now:
            self.page.change(name, new)

    def typed(self, name, text) -> None:
        choices = self._choices(name)
        rest = name.partition(":")[2]
        try:
            if name.startswith("compound") or rest in car_setup.LSD_TYPE_KEYS or choices is None:
                return
            text = text.replace("mm", "").replace("in", "").replace("pol.", "").replace("km", "")
            value = F.parse_number(text)
            if isinstance(choices, tuple) and isinstance(choices[0], float):
                value = value / 100
            else:
                value = int(round(value * car_setup.DISPLAY_SCALE.get(rest, 1)))
            if isinstance(choices, list):
                value = min(choices, key=lambda x: abs(x - value))
            else:
                value = min(max(value, choices[0]), choices[1])
        except ValueError:
            self.page.app.bell()
            return
        if value != self.page.car.get(name):
            self.page.change(name, value)

    def refresh(self) -> None:
        car, saved = self.page.car, self.page.saved
        present = False
        for w, name in zip(self.cells, self.names):
            value = car.get(name)
            changed = saved is not None and value != saved.get(name)
            if self.control == "toggle":
                if value is None:
                    w.grid_remove()
                    continue
                w.grid()
                w.show(bool(value), changed)
            elif value is None:
                w.set(tr("not fitted"), "mu", False)
            else:
                stock = name.endswith(":Inchi_0") and value == tire_limits.stock_inch(car.code, name.split(":")[1])
                w.set(F.show(name, value), "up" if stock else "ac" if changed else "ink", self._choices(name) is not None)
            present = present or value is not None
        if present:
            self.box.pack(fill="x") if not self.box.winfo_manager() else None
        else:
            self.box.pack_forget()


class Page:
    """A tab: something that is built once and refreshed when the car or a value changes."""

    def __init__(self, garage, master) -> None:
        self.garage, self.app = garage, garage.app
        self.frame = frame(master)
        self.rows: list[ValueRow] = []

    @property
    def car(self):
        return self.garage.car

    @property
    def saved(self):
        return self.garage.saved

    def change(self, name, value) -> None:
        self.garage.change({name: value})

    def heading(self, master, title, columns=(), pady=(0, 0)) -> None:
        box = frame(master)
        box.pack(fill="x", pady=pady)
        box.grid_columnconfigure(0, weight=1)
        Text(box, tr(title), 21, family=TITLE).grid(row=0, column=0, sticky="sew", pady=(0, 6))
        for i, c in enumerate(columns):
            Text(box, tr(c), 15, "mu", width=152, justify="center").grid(row=0, column=1 + i, padx=(16, 0), sticky="s", pady=(0, 6))
        line(box, "bd").grid(row=1, column=0, columnspan=1 + len(columns), sticky="ew")

    def table(self, master, title, rows, pady=(0, 22)) -> None:
        """rows of fields.SPRINGS and friends, with one column per axle"""
        holder = frame(master)
        holder.pack(fill="x", pady=pady)
        self.heading(holder, title, (F.FRONT, F.REAR))
        for label, hint, field, *_ in rows:
            names = ["set:" + (field.format(a) if "{}" in field else field + a) for a in (F.FRONT, F.REAR)]
            self.rows.append(ValueRow(self, holder, label, hint, names))

    def refresh(self) -> None:
        for r in self.rows:
            r.refresh()

    def numbers(self) -> None:
        """Called when the performance estimate changed."""


# ---------- gears ----------
class Gears(Page):
    def __init__(self, garage, master) -> None:
        super().__init__(garage, master)
        f = self.frame
        f.grid_columnconfigure(0, weight=1)
        left = frame(f)
        left.grid(row=0, column=0, sticky="nsew")
        self.chart = GearChart(left)
        self.chart.pack(fill="x", pady=(0, 10))
        self.list = frame(left)
        self.list.pack(fill="x")
        steps = frame(self.list)
        steps.pack(fill="x", pady=(0, 6))
        self.undo = Btn(steps, tr("Undo"), self.app.undo, "raised", 36, size=15, pad=14)
        self.undo.pack(side="left")
        self.redo = Btn(steps, tr("Redo"), self.app.redo, "raised", 36, size=15, pad=14)
        self.redo.pack(side="left", padx=(8, 14))
        self.last = Text(steps, "", 15, "mu", width=120)
        self.last.pack(side="left", fill="x", expand=True)
        Tip(self.undo, lambda: self.step_text(self.app.history) or tr("Nothing to undo."))
        Tip(self.redo, lambda: self.step_text(self.app.future, True) or tr("Nothing to redo."))
        self.head = GearHead(self.list)
        self.gears: list[GearRow] = []
        self.final = GearRow(self.list, tr("Final"), *F.FINAL_RANGE, lambda v: self.change("final", v))
        self.reverse = GearRow(self.list, tr("Reverse"), *F.GEAR_RANGE, lambda v: self.change("reverse", v))
        Tip(self.final, lambda: setting_help.help_for("final")[1])
        Tip(self.reverse, lambda: setting_help.help_for("reverse")[1])
        self.note = Text(left, tr("The thick part of the bar is the range the game recommends. A value outside it changes color."), 15, "mu")
        self.note.pack(fill="x", pady=(10, 0))
        self.warning = Text(left, "", 15, "wn")
        self.warning.pack(fill="x", pady=(6, 0))
        self.details = Details(left)
        self.details.pack(fill="x", pady=(18, 0))
        side = panel(f)
        side.grid(row=0, column=1, sticky="n", padx=(24, 0))
        self.search = GearSearch(self, side.inside)

    def step_text(self, stack, ahead=False) -> str:
        """The change that the next undo takes back, or that the next redo makes again."""
        step = self.app.next_step(stack)
        if step is None:
            return ""
        if "order" in step:
            return tr("Order of the cars")
        now = self.app.save.car(step["car"])
        if now is None:
            return ""
        then = Car(step["entries"][step["car"]])
        text = describe_step(now, then) if ahead else describe_step(then, now)
        return text if now.id == self.car.id else f"{car_names.name(now.code)}: {text}"

    def refresh(self) -> None:
        car, saved = self.car, self.saved
        last = self.step_text(self.app.history)
        self.undo.set(enabled=bool(last))
        self.redo.set(enabled=self.app.next_step(self.app.future) is not None)
        self.last.set(t("Last change: {what}", what=last) if last else "")
        while len(self.gears) < car.gear_count:
            i = len(self.gears)
            row = GearRow(self.list, F.ordinal(i + 1), *F.GEAR_RANGE, lambda v, i=i: self.change(f"gear:{i}", v))
            Tip(row, lambda: setting_help.help_for("gear1")[1])
            self.gears.append(row)
        for w in self.gears + [self.head, self.final, self.reverse]:
            w.pack_forget()
        new = self.search.suggestion()
        if new:
            self.head.pack(fill="x")
        ideal = sm.ideal_ranges(car.code) if sm.has_car(car.code) else None
        r = self.garage.result if self.garage.fresh else None
        for i, row in enumerate(self.gears[:car.gear_count]):
            name = f"gear:{i}"
            band = ideal[0][i] if ideal and i < len(ideal[0]) else None
            row.set(car.get(name), band, f"{int(r['gear_speeds'][i])} km/h" if r else row.speed if not self.garage.fresh else "",
                    saved is not None and car.get(name) != saved.get(name),
                    bool(new), new and new["gears"][i], f"{int(new['speeds'][i])} km/h" if new else "")
            row.pack(fill="x")
        self.final.set(car.get("final"), ideal[1] if ideal else None, "", saved is not None and car.get("final") != saved.get("final"),
                       bool(new), new and new["final"])
        self.final.pack(fill="x")
        back = f"{int(r['reverse_speed'])} km/h" if r and r.get("reverse_speed") else ""
        self.reverse.set(car.get("reverse"), None, back, saved is not None and car.get("reverse") != saved.get("reverse"), bool(new), new and car.get("reverse"),
                         f"{int(r['reverse_speed'] * car.get('final') / new['final'])} km/h" if new and back else "")
        self.reverse.pack(fill="x")
        gears, _ = car.gears()
        bad = next((i for i in range(len(gears) - 1) if gears[i] < gears[i + 1]), None)
        self.warning.set("" if bad is None else t("The {b} gear is shorter than the {a} gear.", a=F.ordinal(bad + 1), b=F.ordinal(bad + 2)))
        self.search.refresh()

    def numbers(self) -> None:
        self.refresh()
        self.garage.show_tiles()
        r, old = self.garage.result, self.garage.saved_result
        speeds = [int(v) for v in r["gear_speeds"]] if r else []
        before = [int(v) for v in old["gear_speeds"]] if old else None
        self.chart.set(speeds, before if r and before and before != speeds else None,
                       [int(v) for v in new["speeds"]] if r and (new := self.search.suggestion()) else None)
        self.details.show(r)


class Details(Paint):
    """Small print of the launch estimate."""

    def __init__(self, master) -> None:
        super().__init__(master, 300, 10)
        self.items: list = []

    def show(self, r) -> None:
        items = []
        if r:
            secs = lambda v: num(v, 2) + " s"
            info, g = r.get("start_info") or {}, r.get("grip_info")
            if r["rolling_time_nitro"]:
                items.append((tr("Launch without nitro"), secs(r["rolling_time"]) if r["rolling_time"] else "–"))
                items.append((tr("Nitro lasts"), num(r["nitro_seconds"], 0) + " s"))
            if info:
                items.append((tr("The launch starts in"), t("{n} gear, {rpm} rpm", n=F.ordinal(info["gear"]), rpm=num(info["rpm"], 0, True))))
            if r["has_turbo"]:
                if info.get("boost_bar") is not None:
                    items.append((tr("Turbo pressure at that moment"), num(info["boost_bar"], 2) + " bar"))
                if r["rolling_time_no_lag"] and r["rolling_time"]:
                    items.append((tr("Time lost to turbo lag"), secs(max(0, r["rolling_time"] - r["rolling_time_no_lag"]))))
            limit = r.get("traction_limited_until") or r.get("traction_limited_until_full_boost")
            if g:
                items.append((tr("Wheels run out of grip up to"), f"{round(limit)} km/h" if limit else tr("never")))
            if r.get("traction_first_gear_kmh") and g:
                items.append((tr("Shortest 1st gear that does not spin"), f"{round(r['traction_first_gear_kmh'])} km/h"))
        self.items = items
        self.size(height=34 + 27 * len(items) if items else 1)
        self.redraw()

    def draw(self) -> None:
        if not self.items:
            return
        self.text(0, 14, tr("Launch details"), 18, "ink", TITLE)
        for i, (a, b) in enumerate(self.items):
            y = 46 + i * 27
            self.text(0, y, a, 15, "mu")
            self.text(min(self.w, 470), y, b, 15, "ink", BOLD, "e")


class GearSearch:
    """'Find the best gears' card."""

    def __init__(self, page, master) -> None:
        self.page, self.job, self.found = page, None, {}
        W = 254
        Text(master, tr("Find the best gears"), 21, family=TITLE, bg="pn", width=W).pack(fill="x", pady=(0, 10))
        self.mode = Tabs(master, (("balanced", tr("Balanced")), ("max", tr("Highest Speed Metric"))), lambda k: self.changed(), True, "pn", 15, 50)
        self.mode.pack(fill="x")
        self.about = Text(master, "", 15, "mu", bg="pn", width=W)
        self.about.pack(fill="x", pady=(10, 10))
        self.more = Btn(master, tr("More options"), self.toggle, "plain", 34, size=15, pad=8, bg="pn", align="left")
        self.more.pack(anchor="w")
        self.extra = frame(master, "pn")
        self.holder = frame(self.extra, "pn")
        self.holder.pack(fill="x", pady=(4, 8))
        self.ideal = Check(self.holder, tr("Stay in the recommended range"), command=self.changed)
        self.ideal.pack(fill="x")
        self.auto = Check(self.holder, tr("1st gear chosen by the simulation"), command=self.changed)
        self.auto.pack(fill="x")
        self.boxes = {}
        for key, label, value in (("lo", "1st gear, at least (km/h)", "85"), ("hi", "1st gear, at most (km/h)", "90"),
                                  ("cap", "Speed Metric limit", ""), ("start", "Launch from (km/h)", num(START_KMH, 0))):
            row = frame(self.holder, "pn")
            Text(row, tr(label), 15, bg="pn").pack(side="left", fill="x", expand=True)
            e = entry(row, "bg", 78, 34, 15)
            e.insert(0, value)
            if key == "cap":
                e.configure(placeholder_text=tr("no limit"))
            e.pack(side="right", padx=(8, 0))
            e.bind("<KeyRelease>", lambda ev: self.changed())
            self.boxes[key] = (row, e)
        self.line = line(master)
        self.line.pack(fill="x", pady=(8, 14))
        self.compare = Compare(master)
        self.message = Text(master, "", 15, "mu", bg="pn", width=W)
        self.go = Btn(master, tr("Search gears"), self.click, "primary", 48, W, 17, bg="pn", radius=10)
        self.go.pack(fill="x")
        self.after = frame(master, "pn")
        Btn(self.after, tr("Search again"), self.start, "ghost", 38, W // 2 + 12, 15, 8, "pn").pack(side="left")
        Btn(self.after, tr("Close"), self.close, "ghost", 38, W // 2 - 16, 15, 8, "pn").pack(side="right")
        self.open = False
        self.key = None

    def toggle(self) -> None:
        self.open = not self.open
        if self.open:
            self.extra.pack(fill="x", before=self.line)
        else:
            self.extra.pack_forget()
        self.more.set(tr("Fewer options") if self.open else tr("More options"))

    def _rules(self):
        """What the search depends on besides the gears themselves."""
        car = self.page.car
        return (car.id, car.code, self.mode.value, self.ideal.value, self.auto.value, tuple(e.get() for _, e in self.boxes.values()),
                tuple(sorted(car.levels().items())), tuple(sorted(car.grip_setup().items(), key=str)))

    def changed(self) -> None:
        if self.job:
            self.job["cancel"] = True
        self.page.numbers()

    def refresh(self) -> None:
        balanced = self.mode.value == "balanced"
        self.about.set(tr("One set for the whole map: a quick launch when the battle starts and top speed for the Wangan, with the parts of this car. You see the comparison before anything changes.") if balanced
                       else tr("Looks for the biggest number, even if the car gets worse to drive."))
        manual = balanced and not self.auto.value
        for key, (row, _) in self.boxes.items():
            row.pack_forget()
            if key not in ("lo", "hi") or manual:
                row.pack(fill="x", pady=3)
        self.auto.pack_forget()
        if balanced:
            self.auto.pack(fill="x", after=self.ideal)
        if self.job:
            return
        car = self.page.car
        known = sm.has_car(car.code) and not car.swapped
        found = self.found.get(self._rules())
        for w in (self.compare, self.message, self.after, self.go):
            w.pack_forget()
        if not known:
            self.message.set(tr("The search is not available for this car (engine swap or unknown car)."))
            self.message.pack(fill="x")
        elif found is None:
            self.go.set(tr("Search gears"), "primary", True)
            self.go.pack(fill="x")
        elif isinstance(found, str):
            self.message.set(found)
            self.message.pack(fill="x", pady=(0, 10))
            self.after.pack(fill="x")
        else:
            self.compare.set(found["items"])
            self.compare.pack(fill="x", pady=(0, 6))
            if found["note"]:
                self.message.set(found["note"])
                self.message.pack(fill="x", pady=(0, 10))
            using = self._using(found)
            self.go.set(tr("Back to the previous gears") if using else tr("Use these gears"), "raised" if using else "primary", True)
            self.go.pack(fill="x")
            self.after.pack(fill="x", pady=(6, 0))

    def close(self) -> None:
        """Leave the suggestion behind; the gears of the car stay as they are."""
        self.found = {rules: found for rules, found in self.found.items() if rules[0] != self.page.car.id}
        self.page.numbers()

    def suggestion(self):
        """The gears found for the car as it is now, while they are not in use."""
        found = None if self.job else self.found.get(self._rules())
        return found if isinstance(found, dict) and not self._using(found) else None

    def _using(self, found) -> bool:
        gears, final = self.page.car.gears()
        return [round(g, 3) for g in gears] + [round(final, 3)] == found["gears"] + [found["final"]]

    def click(self) -> None:
        if self.job:
            self.job["cancel"] = True
            self.go.set(tr("Stopping…"), "raised", False)
            return
        found = self.found.get(self._rules())
        if not isinstance(found, dict):
            self.start()
            return
        gears, final = found["before"] if self._using(found) else (found["gears"], found["final"])
        self.page.garage.change({**{f"gear:{i}": g for i, g in enumerate(gears)}, "final": final})

    def _number(self, key):
        return F.parse_number(self.boxes[key][1].get())

    def start(self) -> None:
        if self.job:
            return
        car, balanced, window, cap = self.page.car, self.mode.value == "balanced", None, None
        rules = self._rules()
        try:
            start = self._number("start")
            if balanced and not self.auto.value:
                window = (self._number("lo"), self._number("hi"))
            if self.boxes["cap"][1].get().strip():
                cap = float(self._number("cap"))
            if not 0 <= start < 150 or window and not 0 < window[0] <= window[1] or cap is not None and cap <= 0:
                raise ValueError
        except ValueError:
            self._fail(tr("Check the numbers in the options: 1st gear speeds from the lowest to the highest, launch below 150 km/h."))
            return
        code, levels, grip, (gears, final) = car.code, car.levels(), car.grip_setup(), car.gears()
        job = self.job = {"cancel": False, "done": None}
        for w in (self.compare, self.message, self.after):
            w.pack_forget()
        self.go.set(tr("Searching… click to stop"), "raised", True)
        self.go.pack(fill="x")
        self.page.numbers()                    # an older suggestion leaves the screen
        within = self.ideal.value

        def work():
            try:
                best = sm.optimize(code, levels, gears, final, within_ideal=within, cancel=lambda: job["cancel"],
                                   balanced=balanced, first_gear_kmh=window, start_kmh=start, max_metric=cap, setup=grip)
                now = sm.compute(code, levels, gears, final, setup=grip)
                launches = [sm.launch_time(code, levels, g, f, start, grip)
                            for g, f in ((gears, final),) + (((best["gears"], best["final"]),) if best else ())]
                job["done"] = (best, now, launches)
            except Exception as err:            # shown to the user, never lost in the thread
                job["done"] = err

        threading.Thread(target=work, daemon=True).start()
        self.poll(job, rules, (gears, final), start, cap, balanced)

    def _fail(self, text) -> None:
        self.found[self._rules()] = text
        self.page.numbers()

    def poll(self, job, rules, before, start, cap, balanced) -> None:
        if not self.go.winfo_exists():
            job["cancel"] = True
            return
        if job["done"] is None:
            self.go.after(150, lambda: self.poll(job, rules, before, start, cap, balanced))
            return
        self.job = None
        done = job["done"]
        if isinstance(done, Exception):
            self.found[rules] = t("The search failed: {error}", error=done)
        elif done[0] is None:
            self.found[rules] = tr("No set of gears fits these rules. Widen the 1st gear speeds or let it leave the recommended range.")
        elif not (job["cancel"] and rules != self._rules()):
            best, now, (l0, l1) = done
            new = best["result"]
            gain, faster = new["speed_metric"] - now["speed_metric"], l0 - l1
            pointless = cap is None and (gain <= .005 if not balanced else gain <= .005 and faster < GAIN if "seconds" not in best
                                         else [round(g, 3) for g in (*best["gears"], best["final"])] == [round(g, 3) for g in (*before[0], before[1])])
            if pointless:
                self.found[rules] = tr("The gears you have are already better than any set inside these rules. Nothing was changed.")
            else:
                note = []
                if best.get("relaxed"):
                    note.append(tr("The recommended range could not give that 1st gear, so the whole range was used."))
                if not best.get("within_limit", True):
                    note.append(tr("Gears alone cannot get under that limit; this is the closest."))
                if job["cancel"]:
                    note.append(tr("Search stopped early."))
                self.found[rules] = {
                    "gears": [round(g, 3) for g in best["gears"]], "final": round(best["final"], 3), "speeds": new["gear_speeds"], "before": before, "note": " ".join(note),
                    "items": [(label, a, b, d, difference(a, b, d, small)[0] or tr("same"), difference(a, b, d, small)[1])
                              for label, a, b, d, small in (
                                  ("Speed Metric", now["speed_metric"], new["speed_metric"], 2, False),
                                  (t("Launch {a} to 150, in s", a=num(start, 0)), l0, l1, 2, True),
                                  (tr("Top speed"), int(now["top_speed"]), int(new["top_speed"]), 0, False),
                                  *(((tr("Battle of 5 km, in s"), best["seconds_before"], best["seconds"], 1, True),) if "seconds" in best else ()))]}
        self.page.numbers()


# ---------- suspension, differential and brakes ----------
class Assistant:
    """Side cards shared by the suspension and differential tabs: starting points and symptoms."""

    GROUPS = (("corner", "Corners", ("understeer_entry", "understeer_mid", "understeer_exit", "oversteer_entry", "oversteer_exit")),
              ("power", "Power and brakes", ("wheelspin", "inside_spin", "brake_unstable", "front_locks")),
              ("body", "Body", ("too_much_roll", "too_stiff", "bouncy", "dive_squat", "high_speed_unstable")))
    ABOUT = "C1 and Wangan come from a simulation on the game's roads, with traffic, for the parts this car has now. grey has the values of a player's guide on Steam."

    def __init__(self, page, master) -> None:
        self.page, self.job, self.gears = page, None, {}      # gears: found for each car and parts
        W = 262
        start = panel(master)
        box = start.inside
        Text(box, tr("Starting point"), 21, family=TITLE, bg="pn", width=W).pack(fill="x", pady=(0, 6))
        self.about = Text(box, tr(self.ABOUT), 15, "mu", bg="pn", width=W)
        self.about.pack(fill="x", pady=(0, 10))
        row = frame(box, "pn")
        row.pack(fill="x")
        row.grid_columnconfigure((0, 1, 2), weight=1, uniform="x")
        self.ready = {}
        for i, name in enumerate((*tune_profiles.PROFILE_NAMES, tune_profiles.GUIDE)):
            b = self.ready[name] = Btn(row, name, lambda n=name: self.use_ready(n), "raised", 46, 80, pad=6, bg="pn", radius=10)
            b.grid(row=0, column=i, sticky="ew", padx=(0 if i == 0 else 4, 0 if i == 2 else 4))
            if name != tune_profiles.GUIDE:
                Tip(b, lambda n=name: self._ready_tip(n))
        Tip(b, lambda: tr("Suspension, differential, brakes and alignment from the guide by grey on Steam. One setup for every road."
                          if tune_profiles.suggested(self.code, tune_profiles.GUIDE) else "The guide by grey on Steam has no setup for this car."))
        Text(box, tr("Your own, for this model"), 15, "mu", bg="pn", width=W).pack(fill="x", pady=(16, 4))
        self.mine = {}
        for name in tune_profiles.PROFILE_NAMES:
            row = frame(box, "pn")
            row.pack(fill="x", pady=2)
            Text(row, name, 16, family=BOLD, bg="pn", width=66).pack(side="left")
            keep = Btn(row, tr("Save"), lambda n=name: self.keep(n), "quiet", 36, size=15, pad=11, bg="pn")
            keep.pack(side="right")
            use = Btn(row, tr("Use"), lambda n=name: self.use(tune_profiles.get(self.code).get(n)), "quiet", 36, size=15, pad=11, bg="pn")
            use.pack(side="right", padx=6)
            self.mine[name] = use
            Tip(keep, tr("Keeps the current suspension, differential and brake values as your profile. Every car of this model can use it."))
        self.with_gears = Check(box, tr("Save the gears too"), False)
        self.with_gears.pack(fill="x", pady=(6, 0))

        what = panel(master)
        self.cards = start, what                  # the page puts them in place
        box = what.inside
        Text(box, tr("What is the car doing?"), 21, family=TITLE, bg="pn", width=W).pack(fill="x", pady=(0, 8))
        self.group = Tabs(box, [(k, tr(n)) for k, n, _ in self.GROUPS], lambda k: self.choose(None), True, "pn", 14, 46)
        self.group.pack(fill="x", pady=(0, 8))
        self.holder = frame(box, "pn")
        self.holder.pack(fill="x")
        self.buttons = {k: Btn(self.holder, tr(symptoms.SYMPTOMS[k]["title"]), lambda k=k: self.choose(k), "quiet", 44, W, 15, 12, "pn", "left", family=BODY)
                        for _, _, keys in self.GROUPS for k in keys}
        self.answer = frame(box, "pn")
        self.strength = Tabs(self.answer, [(str(i), tr(s)) for i, s in enumerate(symptoms.STRENGTHS)], lambda k: self.refresh(), True, "pn", 14, 40)
        self.strength.choose(str(symptoms.DEFAULT_STRENGTH), False)
        self.strength.pack(fill="x", pady=(12, 8))
        self.lines = frame(self.answer, "pn")
        self.lines.pack(fill="x")
        self.apply = Btn(self.answer, tr("Apply to the fields"), self.apply_changes, "primary", 48, W, 17, bg="pn", radius=10)
        self.current, self.proposal, self.drawn = None, [], None
        self.choose(None)

    @property
    def code(self):
        return self.page.car.code

    def _levels(self) -> dict:
        return {k: self.page.car.get(f"part:{k}") or 0 for k in PART_MAX}

    def _ready(self, name) -> dict | None:
        """The ready profile of this car with the parts it has now."""
        levels = self._levels()
        settings = tune_profiles.suggested(self.code, name, levels)
        if not settings:
            return None
        profile = {"settings": settings}
        if name != tune_profiles.GUIDE and self.gears.get(self._gear_key()):
            profile["gears"] = self.gears[self._gear_key()]
        return profile

    def _gear_key(self) -> tuple | None:
        """What the best gears depend on; None when they cannot be searched or changed."""
        car, levels = self.page.car, self._levels()
        if car.swapped or not levels["Transmission"] or not sm.has_car(car.code):
            return None
        # the same torque split for both roads, so that both buttons give the same gears
        setup = car.grip_setup() | {"torque_balance": (tune_profiles.suggested(car.code, "C1", levels) or {}).get("TorqueBalane")}
        return car.code, car.gear_count, tuple(sorted(car.levels().items())), tuple(sorted(setup.items(), key=str))

    def _ready_tip(self, name) -> str:
        ready = self._ready(name)
        if not ready:
            return tr("Fit a level 1 suspension or differential first: without them the game has nothing to adjust.")
        if self._gear_key():
            return tr("Suspension, differential and gears for the parts of this car. Fit better parts and press again.")
        return tr("Suspension and differential for the parts of this car. The gears stay as they are: the game only lets you change them with a level 1 gearbox or better.")

    def use_ready(self, name) -> None:
        """Settings at once from the table; gears from a simulation of the parts in the car, which takes a few seconds."""
        key = None if name == tune_profiles.GUIDE else self._gear_key()
        if self.job or not self._ready(name):
            return
        if key is None or key in self.gears:
            self.use(self._ready(name))
            return
        car = self.page.car
        code, levels, setup, (gears, final) = car.code, car.levels(), dict(key[3]), car.gears()
        job = self.job = {"done": False, "found": None}

        def work():
            try:
                best = sm.optimize(code, levels, gears, final, balanced=True, setup=setup)
                job["found"] = best and {"ratios": [round(g, 3) for g in best["gears"]], "final": round(best["final"], 3)}
            except Exception as err:            # shown to the user, never lost in the thread
                job["found"] = err
            job["done"] = True

        threading.Thread(target=work, daemon=True).start()
        self.about.set(tr("Simulating the gears for the parts of this car…"))
        self.refresh()
        self.wait(job, name, car.id, key)

    def wait(self, job, name, car_id, key) -> None:
        if not self.about.winfo_exists():
            return
        if not job["done"]:
            self.about.after(100, lambda: self.wait(job, name, car_id, key))
            return
        self.job = None
        self.about.set(tr(self.ABOUT))
        if isinstance(job["found"], Exception):
            self.page.app.say(t("The search failed: {error}", error=job["found"]))
        self.gears[key] = None if isinstance(job["found"], Exception) else job["found"]
        if self.page.car is not None and self.page.car.id == car_id and self._gear_key() == key:      # still the same car and parts
            self.use(self._ready(name))
        self.refresh()

    def use(self, profile) -> None:
        if not profile:
            return
        car, settings = self.page.car, profile.get("settings", profile)
        try:                                           # the file of profiles may have been edited by hand
            values = {"set:" + k: int(v) for k, v in settings.items() if car.has("set:" + k)}
        except (TypeError, ValueError, OverflowError):
            self.page.app.error(tr("The profile was not used"), tr("The file of profiles has a value that is not a number."))
            return
        gears = profile.get("gears") if "settings" in profile else None
        if gears and len(gears["ratios"]) == car.gear_count:
            values |= {f"gear:{i}": g for i, g in enumerate(gears["ratios"])} | {"final": gears["final"]}
        elif gears:
            self.page.app.say(tr("The gears of this profile were left out: this car has a different number of gears."))
        odd = [n for n, v in values.items() if v != car.get(n) and not limits.allowed(car, n, v)]
        values = {n: v for n, v in values.items() if n not in odd}
        self.page.garage.change(values)
        if odd:
            self.page.app.say(t("Values the game does not allow were left out: {n}.", n=len(odd)))
        if "LSDTypeFront" in settings and not car.has("set:LSDTypeFront") and sm.has_car(car.code) and sm.drive_label(car.code) == "FWD":
            self.page.app.say(tr("The differential values were left out: this car has no front differential in the save."))

    def _settings(self) -> dict:
        car = self.page.car
        return {n[4:]: car.get(n) for n in car.field_names() if n.startswith("set:")}

    def keep(self, name) -> None:
        gears, final = self.page.car.gears()

        def write():
            try:
                tune_profiles.save_profile(self.code, name, self._settings(), {"ratios": gears, "final": final} if self.with_gears.value else None)
            except (OSError, ValueError) as err:
                self.page.app.error(tr("The profile was not saved"), str(err))
                return
            self.page.app.say(t("Profile {name} saved for every {code}.", name=name, code=self.code))
            self.refresh()

        if name in tune_profiles.get(self.code):
            self.page.app.ask(t("Replace your {name} profile?", name=name), t("The {name} values you saved for the {code} will be lost.", name=name, code=self.code), tr("Replace"), write)
        else:
            write()

    def _same(self, profile) -> bool:
        gears, final = self.page.car.gears()
        profile = profile if "settings" in profile else {"settings": profile}
        return tune_profiles.matches(profile, self._settings(), {"ratios": gears, "final": final})

    def choose(self, key) -> None:
        self.current = key
        keys = next(k for g, _, k in self.GROUPS if g == self.group.value)
        for k, b in self.buttons.items():
            b.pack_forget()
            if k in keys:
                b.pack(fill="x", pady=(0, 6))
        self.refresh()

    def refresh(self) -> None:
        if self.page.car is None:
            return
        saved = tune_profiles.get(self.code)
        for name, b in self.ready.items():
            ready = self._ready(name)
            using = bool(ready) and self._same(ready)
            b.set(kind="on" if using else "raised", enabled=bool(ready) and not self.job)
        for name, b in self.mine.items():
            using = name in saved and self._same(saved[name])
            b.set(tr("In use") if using else tr("Use"), enabled=name in saved and not using)
        for k, b in self.buttons.items():
            b.set(kind="on" if k == self.current else "quiet")
        if self.current is None:
            self.answer.pack_forget()
            return
        car = self.page.car
        drive = sm.drive_label(car.code) if sm.has_car(car.code) else None
        out = symptoms.suggest(self.current, self._settings(), int(self.strength.value), drive,
                               tune_profiles.best_camber(self.code, self._levels()))
        self.proposal = out["changes"]
        shown = (tuple(self.proposal), self.current)
        if shown != self.drawn:
            self.drawn = shown
            for w in self.lines.winfo_children():
                w.destroy()
            for key, old, new, why in self.proposal:
                name = "set:" + key
                row = frame(self.lines, "pn")
                row.pack(fill="x", pady=(0, 1))
                Text(row, F.label(name), 15, bg="pn", family=BOLD, width=150).pack(side="left", fill="x", expand=True)
                Text(row, f"{F.show(name, old)} → {F.show(name, new)}", 15, bg="pn", family=BOLD, width=110).pack(side="right")
                Text(self.lines, tr(why), 13, "mu", bg="pn", width=250).pack(fill="x", pady=(0, 8))
            note = out["note"] if self.proposal else "Nothing to change: the values are already at the limit, or this car has no setting that helps."
            if note:
                Text(self.lines, tr(note), 14, "mu", bg="pn", width=250).pack(fill="x", pady=(0, 8))
        self.apply.pack_forget()
        if self.proposal:
            self.apply.pack(fill="x", pady=(6, 0))
        self.answer.pack(fill="x")

    def apply_changes(self) -> None:
        values = {"set:" + key: new for key, _, new, _ in self.proposal}
        self.current = None
        self.page.garage.change(values)


class WithAssistant(Page):
    def __init__(self, garage, master) -> None:
        super().__init__(garage, master)
        self.frame.grid_columnconfigure(0, weight=1)
        self.left = frame(self.frame)
        self.left.grid(row=0, column=0, sticky="nsew")
        self.side = frame(self.frame)
        self.assistant = Assistant(self, self.side)
        self.beside = None
        self._fit(900)
        on_width(self.frame, self._fit)

    def _fit(self, width) -> None:
        """The cards go beside the settings, or under them, next to each other, when the names of the settings would have no room."""
        beside = width >= (790 if self.beside else 820)
        if beside == self.beside:
            return
        self.beside = beside
        self.side.grid(row=0 if beside else 1, column=1 if beside else 0, sticky="n" if beside else "nw", padx=(24 if beside else 0, 0))
        for i, card in enumerate(self.assistant.cards):
            card.grid(row=i if beside else 0, column=0 if beside else i, sticky="new", padx=(0 if beside or not i else 16, 0), pady=(16 if beside and i else 0, 0))

    def refresh(self) -> None:
        super().refresh()
        self.assistant.refresh()


class Chassis(WithAssistant):
    def __init__(self, garage, master) -> None:
        super().__init__(garage, master)
        self.table(self.left, "Springs and dampers", F.SPRINGS)
        self.table(self.left, "Height and alignment", F.HEIGHT)


class Drivetrain(WithAssistant):
    def __init__(self, garage, master) -> None:
        super().__init__(garage, master)
        self.table(self.left, "Differential", F.DIFF)
        self.table(self.left, "Brakes", F.BRAKES)
        box = frame(self.left)
        box.pack(fill="x", pady=(0, 22))
        self.heading(box, "Traction and aids")
        for title, hint, name, kind in (
                ("Torque to the rear", "The rest goes to the front wheels", "set:TorqueBalane", "step"),
                ("Center pre-load", "Ignored by cars with an electronic center differential", "set:LSDCenterInitialTorque", "step"),
                ("Center lock", "Ignored by cars with an electronic center differential", "set:LSDCenterRatio", "step"),
                ("Traction control (TCS)", "Keeps a spinning wheel at the limit of its grip", "set:TCS", "toggle"),
                ("Anti-lock brakes (ABS)", "Keeps the wheels from locking under braking", "set:ABS", "toggle")):
            self.rows.append(ValueRow(self, box, title, hint, [name], kind))

    def refresh(self) -> None:
        super().refresh()


# ---------- tires, parts, look ----------
def resized(car, saved, side, key, value) -> dict:
    """A new tire width or rim (``key``) on one axle, with the profile and the brake disc that go with it."""
    values = {f"tire:{side}:{key}": value}
    lim = tire_limits.get(car.code, side)
    if lim:
        w = value if key == "Width_0" else car.get(f"tire:{side}:Width_0")
        inch = value if key == "Inchi_0" else car.get(f"tire:{side}:Inchi_0")
        if saved and (w, inch) == (saved.get(f"tire:{side}:Width_0"), saved.get(f"tire:{side}:Inchi_0")):
            aspect = saved.get(f"tire:{side}:AspectRatio_0")
        else:
            aspect = tire_limits.aspect_for(lim, w, inch)
        values[f"tire:{side}:AspectRatio_0"] = aspect
        now, disc = car.get(f"tire:{side}:Inchi_0"), car.get(f"disc:{side}:RotorScale_0")
        if disc is not None and now is not None and key == "Inchi_0":
            low, high = tire_limits.rotor_range(lim, inch)
            before = saved.get(f"disc:{side}:RotorScale_0") if saved else None
            wanted = before if before is not None and before > disc == tire_limits.rotor_range(lim, now)[1] else disc    # a smaller rim had cut it
            if not low <= disc <= high or wanted != disc:
                values[f"disc:{side}:RotorScale_0"] = min(max(wanted, low), high)
    return values


class Tires(Page):
    def __init__(self, garage, master) -> None:
        super().__init__(garage, master)
        box = frame(self.frame)
        box.pack(fill="x", pady=(0, 22))
        self.heading(box, "Tire compound")
        self.rows.append(ValueRow(self, box, "The same for the four wheels", "Soft grips more and wears faster", ["compound:front"], tip=["tire_front_type"]))
        self.life = frame(self.frame)
        self.heading(self.life, "How far the tires go, in km", ("C1", "Wangan"))
        self.km = {}
        for compound in F.COMPOUNDS:
            row = frame(self.life)
            row.pack(fill="x")
            row.grid_columnconfigure(0, weight=1)
            Text(row, tr(compound), 16, family=BOLD).grid(row=0, column=0, sticky="ew", pady=8)
            self.km[compound] = [Text(row, "", 16, family=BOLD, width=152, justify="center") for _ in range(2)]
            for i, w in enumerate(self.km[compound]):
                w.grid(row=0, column=1 + i, padx=(16, 0))
            line(row).grid(row=1, column=0, columnspan=3, sticky="ew")
        Text(self.life, tr("Distance at full pace until the grip starts to fall; at twice that distance the tire is worn out. It is a simulation with the parts of this car, "
                           "and it assumes that the game's option to show oil and water temperature is on. With that option off, tires only wear in battles, but twice as fast."),
             15, "mu").pack(fill="x", pady=(8, 0))
        box = frame(self.frame)
        box.pack(fill="x", pady=(0, 22))
        self.sizes = box
        self.heading(box, "Tires and wheels", (F.FRONT, F.REAR))
        for title, hint, name in (
                ("Width", "The sizes this car takes in the game", "tire:{}:Width_0"),
                ("Rim", "The profile follows, to keep the same outside size. The original rim shows in blue", "tire:{}:Inchi_0"),
                ("Profile", "Worked out by the game from the width and the rim", "tire:{}:AspectRatio_0"),
                ("Tire stretch", "Makes the tire narrower on the wheel, only for the look", "tire:{}:Pulling_0")):
            names = [name.format(s) for s in ("front", "rear")]
            self.rows.append(ValueRow(self, box, title, hint, names, tip=[n.replace(":", "_") for n in names]))
        box = frame(self.frame)
        box.pack(fill="x", pady=(0, 22))
        self.heading(box, "Brake discs", (F.FRONT, F.REAR))
        for title, hint, name in (("Disc size", "The limit follows the rim. It does not change the braking force", "disc:{}:RotorScale_0"),
                                  ("Caliper angle", "Only changes the look", "disc:{}:CaliperAngle_0")):
            names = [name.format(s) for s in ("front", "rear")]
            self.rows.append(ValueRow(self, box, title, hint, names, tip=[n.replace("disc:", "brake_").replace(":", "_") for n in names]))

    def refresh(self) -> None:
        super().refresh()
        car = self.car
        km = tune_profiles.tire_km(car.code, {k: car.get(f"part:{k}") or 0 for k in PART_MAX}, car.gears(), car.get("set:TorqueBalane")) if not car.swapped else None
        if not km:
            self.life.pack_forget()
            return
        for i, compound in enumerate(F.COMPOUNDS):
            for w, name in zip(self.km[compound], tune_profiles.PROFILE_NAMES):
                w.set(num(km[name][i], 0), "ink" if car.get("compound:front") == compound else "mu")
        self.life.pack(fill="x", pady=(0, 22), before=self.sizes)

    def change(self, name, value) -> None:
        values = {name: value}
        parts = name.split(":")
        if parts[0] == "compound":                       # the game has one compound for the four wheels
            values = {"compound:front": value, "compound:rear": value}
        if parts[0] == "tire" and parts[2] in ("Width_0", "Inchi_0"):
            values = resized(self.car, self.saved, parts[1], parts[2], value)
        self.garage.change(values)


class Parts(Page):
    def __init__(self, garage, master) -> None:
        super().__init__(garage, master)
        charts = frame(self.frame)
        charts.pack(fill="x")
        charts.grid_columnconfigure((0, 1), weight=1, uniform="p")
        self.charts = [EngineChart(charts, kind) for kind in ("power", "torque")]
        for i, c in enumerate(self.charts):
            c.grid(row=0, column=i, sticky="ew", padx=(0, 10) if i == 0 else (10, 0))
        self.about = Text(self.frame, "", 15, "mu")
        self.about.pack(fill="x", pady=(8, 14))
        grid = frame(self.frame)
        grid.pack(fill="x")
        grid.grid_columnconfigure((0, 1), weight=1, uniform="p")
        self.levels = {}
        for i, kind in enumerate(TUNE_KINDS):
            cell = frame(grid)
            cell.grid(row=i % 6, column=i // 6, sticky="ew", padx=(0, 16) if i < 6 else (16, 0))
            inner = frame(cell)
            inner.pack(fill="x", pady=8)
            Text(inner, tr(F.PARTS[kind]), 16, family=BOLD, width=110).pack(side="left", fill="x", expand=True)
            w = Levels(inner, PART_MAX[kind], lambda n, k=kind: self.change(f"part:{k}", n), PART_MAX[kind] * 34 + 34)
            w.pack(side="right")
            line(cell).pack(fill="x")
            self.levels[kind] = w
        Text(self.frame, tr("0 is the original part. The biggest number is the highest level the game accepts. The numbers at the top follow the parts."), 15, "mu").pack(fill="x", pady=(12, 0))
        row = frame(self.frame)
        row.pack(fill="x", pady=(24, 0))
        Text(row, tr("Mileage, in km"), 16, family=BOLD, width=150).pack(side="left")
        self.km = entry(row, width=150)
        self.km.pack(side="left")
        self.km.bind("<FocusOut>", lambda e: self.set_km())
        self.km.bind("<Return>", lambda e: self.set_km())

    def set_km(self) -> None:
        try:
            value = float(F.parse_number(self.km.get()))
            if value < 0:
                raise ValueError
        except ValueError:
            self.app.bell()
            self.show_km()
            return
        now = self.car.get("mileage")
        if abs(value - round(now, 1)) > .05:
            self.change("mileage", value)

    def show_km(self) -> None:
        self.km.delete(0, "end")
        self.km.insert(0, num(self.car.get("mileage") or 0, 1, group=True))

    def refresh(self) -> None:
        for kind, w in self.levels.items():
            name = f"part:{kind}"
            level = self.car.get(name)
            if level is not None:
                w.set(level, self.saved.get(name) if self.saved else level)
        self.show_km()
        self.engine()

    def engine(self) -> None:
        """Charts with the car as it is right now; dashed, as it is in the save."""
        car, saved = self.car, self.saved
        pull = lambda c: engine_curve.pull(c.code, c.levels(), *c.gears(), c.grip_setup())
        now = None if car.swapped else pull(car)
        old = pull(saved) if now and saved and not saved.swapped else None
        if old and all(abs(a - b) < 1e-6 for a, b in zip(old["torque"], now["torque"])) and len(old["rpm"]) == len(now["rpm"]):
            old = None
        for c in self.charts:
            c.set(now, old)
        if now is None:
            self.about.set(tr("The curves are not available for this car (engine swap or unknown car)."))
            return
        self.about.set(about_engine(now))


class LetterPicker(Overlay):
    """The letters the game offers for this car and use."""

    def __init__(self, app, options, current, done) -> None:
        super().__init__(app, tr("Letter"), 560)
        grid = frame(self.body, "pn")
        grid.pack(fill="x")
        for i, (index, letter) in enumerate(options):
            grid.grid_columnconfigure(i % 8, weight=1, uniform="l")
            b = Btn(grid, letter, lambda n=index: self.choose(n), "on" if index == current else "raised", 50, 58, 22, bg="pn", family=Plate.JAPANESE)
            b.grid(row=i // 8, column=i % 8, sticky="ew", padx=3, pady=3)
        self.done = done
        self.button(tr("Cancel"), self.close)

    def choose(self, index) -> None:
        self.close()
        self.done(index)


class Look(Page):
    def __init__(self, garage, master) -> None:
        super().__init__(garage, master)
        f = self.frame
        f.grid_columnconfigure((0, 1), weight=1, uniform="v")
        self.car_view = CarPreview(f)
        self.car_view.frame.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 20))
        left, right = frame(f), frame(f)
        self.heading(left, "Paint")
        self.paint = PaintPicker(self.app, left, lambda choice: self.garage.change(car_colors.fields(choice)))
        self.paint.frame.pack(fill="x", pady=(12, 0))
        self.heading(right, "Wheels")
        self.wheels = WheelPicker(right, self.put_wheels, self.resize_wheels)
        self.wheels.frame.pack(fill="x", pady=(12, 0))

        below = frame(f)
        self.heading(below, "Neon")
        self.neon = NeonPicker(below, self.light_up)
        self.neon.frame.pack(fill="x", pady=(16, 0))
        self.heading(below, "Vinyls", pady=(34, 0))
        row = frame(below)
        row.pack(fill="x", pady=(14, 10))
        self.vinyls = Text(row, "", 16, "mu", width=300)
        self.vinyls.pack(side="left", fill="x", expand=True, padx=(0, 24))
        Btn(row, tr("Logos on the sides"), self.pick_logos, "raised", 44, None, 16, 20).pack(side="right")
        self.heading(below, "Brand stickers", pady=(34, 0))
        row = frame(below)
        row.pack(fill="x", pady=(14, 10))
        Text(row, tr("Sponsor stickers in the tuning style of the early 2000s, with the brands that exist in the game."),
             16, "mu", width=220).pack(side="left", fill="x", expand=True, padx=(0, 24))
        Btn(row, tr("Windows"), self.stick_windows, "raised", 44, None, 16, 20).pack(side="right", padx=(10, 0))
        self.wing_btn = Btn(row, tr("Rear wing"), lambda: self.stick_brands("wing"), "raised", 44, None, 16, 20)
        self.wing_btn.pack(side="right", padx=(10, 0))
        Tip(self.wing_btn, self._wing_tip)
        for label, action in (("Hood", lambda: self.stick_brands("hood")), ("Doors", lambda: self.stick_brands("doors"))):
            Btn(row, tr(label), action, "raised", 44, None, 16, 20).pack(side="right", padx=(10, 0))
        self.heading(below, "The same look on other cars", pady=(34, 0))
        row = frame(below)
        row.pack(fill="x", pady=(14, 10))
        Text(row, tr("Takes the body color, the wheels, the neon and the stickers of this car to others in the garage, within the limits of each one."),
             16, "mu", width=300).pack(side="left", fill="x", expand=True, padx=(0, 24))
        Btn(row, tr("Copy to other cars"), self.garage.copy_look, "raised", 44, None, 16, 20).pack(side="right")

        self.heading(left, "License plate", pady=(30, 0))
        # the plate with its type and region on one side, and what is written on it on the other
        box = self.plate_box = frame(left)
        box.pack(fill="x", pady=(14, 0))
        self.sign, self.signs = frame(box), frame(box)
        self.light = self._pair(self.sign, "Type", (("normal", tr("Normal")), ("backlit", tr("Backlit"))), "backlit")
        place = self._field(self.sign, "Region")
        place.pack(fill="x", pady=(12, 14))
        self.region = Btn(place, "", self.pick_region, "quiet", 42, 100, 15, 12, align="left", family=BODY, arrow=True)
        self.region.pack(fill="x")
        self.plate = Plate(self.sign)
        self.plate.pack(anchor="w")
        self.use = self._pair(self.signs, "Vehicle use", (("private", tr("Private")), ("business", tr("Business"))), "business")
        self.characters = frame(self.signs)
        self.characters.pack(fill="x", pady=(12, 0))
        self.places = [self._field(self.characters, *about) for about in (("Class", "The first digit depends on the kind of car"),
                                                                         ("Letter", "Depends on the use of the car"), ("Number", "Click and type, or use the arrows"))]
        self.top = Reels(self.places[0], lambda i, v: self.write(plates.CLASS[i], v))
        self.letter = Btn(self.places[1], "", self.pick_letter, "raised", Reels.H, 56, 24, family=Plate.JAPANESE)
        self.number = Reels(self.places[2], lambda i, v: self.write(plates.NUMBER[i], v))
        for w in (self.top, self.letter, self.number):
            w.pack(anchor="w")
        self.warning = frame(left)
        self.wrong = Text(self.warning, "", 15, "wn", width=180)
        self.wrong.pack(side="left", fill="x", expand=True, padx=(0, 12))
        Btn(self.warning, tr("Fix the plate"), self.repair, "raised", 38, size=15).pack(side="right")
        self.halves, self.below = (left, right), below
        self.beside = self.paired = None
        self._fit_plate(500)
        self._fit(900)
        on_width(f, self._fit)
        on_width(box, self._fit_plate)

    def _fit(self, width) -> None:
        """Paint and plate beside the wheels, or over them in a very narrow window."""
        paired = width >= (600 if self.paired else 630)
        if paired == self.paired:
            return
        self.paired, (left, right) = paired, self.halves
        self.frame.grid_columnconfigure((0, 1), weight=1, uniform="v")
        left.grid(row=1, column=0, columnspan=1 if paired else 2, sticky="nsew", padx=(0, 20 if paired else 0))
        right.grid(row=1 if paired else 2, column=1 if paired else 0, columnspan=1 if paired else 2, sticky="nsew",
                   padx=(20 if paired else 0, 0), pady=(0 if paired else 34, 0))
        self.below.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(34, 0))

    def _fit_plate(self, width) -> None:
        beside = width >= (460 if self.beside else 480)
        self.plate.fit(min(360, width - 24 - 244 if beside else width))
        for reels in (self.top, self.number):                # in a row with the letter: 7 cells, 56 for the letter and two gaps of 14
            reels.cells(38 if beside else max(24, min(38, int((width - 84 + 8) / 7) - 4)))
        if beside == self.beside:
            return
        self.beside = beside
        self.plate_box.grid_columnconfigure(0, weight=0 if beside else 1)
        self.plate_box.grid_columnconfigure(1, weight=1 if beside else 0)
        self.sign.grid(row=0, column=0, sticky="new")
        self.signs.grid(row=0 if beside else 1, column=1 if beside else 0, sticky="new", padx=(24 if beside else 0, 0), pady=(0 if beside else 14, 0))
        for i, place in enumerate(self.places):              # the letter and the number under the class, or the three in a row
            row, column = ((0, 0), (1, 0), (1, 1))[i] if beside else (0, i)
            place.grid(row=row, column=column, columnspan=2 if beside and i == 0 else 1, sticky="w", padx=(0 if column == 0 else 24 if beside else 14, 0),
                       pady=(12 if row else 0, 0))

    def _field(self, master, title, hint=""):
        """A small name with the control under it. The caller puts both in place."""
        box = frame(master)
        name = Text(box, tr(title), 14, "mu")
        name.size(width=name.measure(tr(title), 14) + 4)         # not wider than the control needs
        name.pack(fill="x", pady=(0, 4))
        if hint:
            Tip(name, tr(hint))
        return box

    def _pair(self, master, title, options, second):
        box = self._field(master, title)
        box.pack(fill="x")
        tabs = Tabs(box, options, lambda k: self.set_type(title, k == second), True, size=15, height=40)
        tabs.pack(fill="x")
        return tabs

    # -- neon --
    def light_up(self, places, kind, color) -> None:
        self.app.remember(self.car.id, ("neon", places))
        car_looks.set_neon(self.car, places, kind, color)
        self.garage.edited()

    # -- wheels --
    def put_wheels(self, sides, model, color) -> None:
        self.app.remember(self.car.id, ("wheels", sides))
        car_looks.set_wheels(self.car, sides, model, color, self.saved)
        self.garage.edited()

    def resize_wheels(self, sizes) -> None:
        self.garage.change({k: v for side, inch in sizes.items() for k, v in resized(self.car, self.saved, side, "Inchi_0", inch).items()})

    # -- vinyls --
    def pick_logos(self) -> None:
        def ready(spots, down, replace) -> None:
            self.app.remember(self.car.id, ("vinyls",))
            car_looks.add_logos(self.car, spots, down, replace)
            self.garage.edited()
        def ready_wing(spots, down, replace) -> None:
            self.app.remember(self.car.id, ("vinyls",))
            car_looks.add_wing_logos(self.car, spots, down, replace)
            self.garage.edited()
        choose_logos(self.app, self.car, ready, on_wing=ready_wing)

    # -- brand stickers --
    def _wing_tip(self) -> str:
        st = car_looks.wing_status(self.car.code, car_looks.fitted(self.car)["RearSpoiler"])
        return {"material": tr("The rear wing fitted on this car does not accept vinyls in the game."),
                "small": tr("The rear wing fitted on this car is too small for a sticker."),
                "none": tr("This car has no rear wing that accepts vinyls.")}.get(st, "")

    def stick_brands(self, zone) -> None:
        if zone == "hood" and not car_looks.shape(self.car.code)["hood"]:
            self.app.error(tr("Not on this car"), tr("The game has no hood of its own for this car, so there is no measure to place the stickers by."))
            return
        if zone == "wing" and car_looks.wing_status(self.car.code, car_looks.fitted(self.car)["RearSpoiler"]) != "ok":
            self.app.error(tr("Not on this car"), self._wing_tip())
            return
        def ready(spots, color, replace, clear) -> None:
            self.app.remember(self.car.id, ("vinyls",))
            if color and not spots:
                car_looks.recolor_brands(self.car, zone, color)
            else:
                car_looks.add_brands(self.car, zone, spots, color, replace, clear)
            self.garage.edited()
        BrandDesign(self.app, self.car, zone, ready)

    def stick_windows(self) -> None:
        if not car_looks.window_places(self.car.code):
            self.app.error(tr("Not on this car"), tr("The game has no places for stickers on the windows of this car."))
            return
        def ready(stickers) -> None:
            self.app.remember(self.car.id, ("windows",))
            car_looks.set_window_stickers(self.car, stickers)
            self.garage.edited()
        WindowDesign(self.app, self.car, ready)

    # -- plate --
    @property
    def kind(self) -> int:
        return plates.kind(self.car.code)

    def put(self, plate) -> None:
        self.garage.change(plates.fields(plates.fix(self.kind, plate)))

    def write(self, key, value) -> None:
        self.put(plates.read(self.car) | {key: value})

    def repair(self) -> None:
        self.put(plates.read(self.car))

    def set_type(self, which, on) -> None:
        p = plates.read(self.car)
        business, backlit = (on, plates.backlit(p)) if which == "Vehicle use" else (plates.business(p), on)
        if self.kind == plates.KEI and business and backlit:       # the game does not have this pair
            business, backlit = (True, False) if which == "Vehicle use" else (False, True)
        self.put(p | {"PlateCategory_0": plates.category(business, backlit)})

    def pick_region(self) -> None:
        options = [(key, f"{place}  {jp}", f"{pref}  {jpref}") for key, (_, pref, place, jpref, jp) in plates.areas().items()]
        self.app.pick(tr("Plate region"), options, self.car.get("plate:Area_0"),
                      lambda a: self.put(plates.read(self.car) | {"Area_0": a, "PlaceNameIndex_0": plates.areas()[a][0]}))

    def pick_letter(self) -> None:
        p = plates.read(self.car)
        LetterPicker(self.app, plates.letters(self.kind, plates.business(p)), p["CharactorIndex_0"], lambda i: self.write("CharactorIndex_0", i))

    def refresh(self) -> None:
        super().refresh()
        self.car_view.set(self.car)
        self.paint.set(self.car.code, car_colors.read(self.car))
        self.wheels.set(self.car, self.saved)
        self.neon.set(self.car.id, car_looks.neon(self.car))
        nw = len(self.car.s["RearWingStickers_0"]["Map"])
        vtxt = t("Lines up logos of the teams and opponents you have beaten. This car has {n} of the {m} vinyls the body takes.",
                 n=len(self.car.s["BodyStickers_0"]["Map"]), m=car_looks.BODY_SLOTS)
        if nw:
            vtxt += " " + t("On the rear wing: {n} of {m}.", n=nw, m=car_looks.WING_SLOTS)
        self.vinyls.set(vtxt)
        self.wing_btn.set(enabled=car_looks.wing_status(self.car.code, car_looks.fitted(self.car)["RearSpoiler"]) == "ok")
        p, kind = plates.read(self.car), self.kind
        if None in p.values():
            return
        business, backlit = plates.business(p), plates.backlit(p)
        area = plates.areas().get(p["Area_0"])
        self.plate.set(area[4] if area else "?", plates.letter(p["CharactorIndex_0"]), plates.class_text(p), plates.number_text(p),
                       (int(kind == plates.KEI), int(business), int(backlit)))
        self.region.set(plates.area_label(p["Area_0"]))
        self.use.choose("business" if business else "private", False)
        self.light.choose("backlit" if backlit else "normal", False)
        self.top.set([p[k] for k in plates.CLASS], plates.class_choices(kind), plates.symbol)
        self.number.set([p[k] for k in plates.NUMBER], plates.number_choices(p), plates.digit)
        self.letter.set(plates.letter(p["CharactorIndex_0"]))
        wrong = plates.problems(kind, p)
        if wrong:
            self.wrong.set(t("The game does not allow {what} on this car.", what=", ".join(wrong)))
            self.warning.pack(fill="x", pady=(12, 0), after=self.plate_box)
        else:
            self.warning.pack_forget()


class Designs(designs.DesignTab, Page):
    """Its own tab, apart from the look, to export and import designs."""

    locked = staticmethod(parts_locked)

    def __init__(self, garage, master) -> None:
        Page.__init__(self, garage, master)
        self.build()


# ---------- the garage screen ----------
class Garage:
    TABS = (("gears", "Gears", Gears), ("chassis", "Suspension", Chassis), ("drive", "Differential and brakes", Drivetrain),
            ("tires", "Tires", Tires), ("parts", "Parts", Parts), ("look", "Look", Look), ("designs", "Designs", Designs))

    def __init__(self, app, master) -> None:
        self.app, self.perf = app, app.perf
        self.car = self.saved = self.result = self.saved_result = None
        self.fresh, self.pages, self._later, self._list_job, self._last = False, {}, None, None, None
        self.agreed = set()             # cars locked by the game that the player chose to change anyway
        f = self.frame = frame(master)
        f.grid_columnconfigure(2, weight=1)
        f.grid_rowconfigure(0, weight=1)
        side = frame(f)
        side.grid(row=0, column=0, sticky="nsew", padx=12, pady=(14, 12))
        side.grid_rowconfigure(2, weight=1)
        side.grid_columnconfigure(0, weight=1)
        over = frame(side)
        over.grid(row=0, column=0, sticky="ew", pady=(0, 6))
        self.sorter = Btn(over, tr("Order"), self.order_menu, "ghost", 32, size=15, pad=8)
        self.sorter.pack(side="right")
        Tip(self.sorter, tr("The cars show up in this order in the game too, once you save. You can also drag a car up or down in the list."))
        self.count = Text(over, "", 15, "mu", width=180)
        self.count.pack(side="left", fill="x", expand=True, padx=(8, 4))
        self.query = entry(side, width=262)
        self.query.configure(placeholder_text=tr("Search name or chassis"))
        self.query.grid(row=1, column=0, sticky="ew", pady=(0, 8))
        self.query.bind("<KeyRelease>", lambda e: self.fill(False))
        self.list = CarList(side, self.open, width=262, on_move=self.move)
        self.list.empty = tr("No car matches the search.")
        self.list.grid(row=2, column=0, sticky="nsew")
        Btn(side, tr("Add car"), lambda: app.go("catalog"), "dash", 44, 262, 15).grid(row=3, column=0, sticky="ew", pady=(10, 0))
        line(f).grid(row=0, column=1, sticky="ns")
        main = frame(f)
        main.grid(row=0, column=2, sticky="nsew")
        main.grid_columnconfigure(0, weight=1)
        main.grid_rowconfigure(2, weight=1)

        head = frame(main)
        head.grid(row=0, column=0, sticky="ew", padx=(30, 30), pady=(16, 0))
        head.grid_columnconfigure(1, weight=1)
        self.logo = Logo(head)
        self.logo.grid(row=0, column=0, sticky="s", padx=(0, 16), pady=(0, 12))
        names = frame(head)
        names.grid(row=0, column=1, sticky="sew", pady=(0, 8))
        self.name = Text(names, "", 36, family=TITLE)
        self.name.pack(fill="x")
        self.sub = Text(names, "", 16, "mu")
        self.sub.pack(fill="x", pady=(2, 0))
        self.tiles = Tiles(head)
        self.head, self.beside = head, None
        self._fit_head(900)
        on_width(head, self._fit_head)
        on_width(self.tiles, lambda w: self._fit_head())

        bar = frame(main)
        bar.grid(row=1, column=0, sticky="ew", padx=(30, 30), pady=(8, 0))
        bar.grid_columnconfigure(1, weight=1)
        self.tabs = Tabs(bar, [(k, tr(n)) for k, n, _ in self.TABS], self.show_tab)
        self.tabs.grid(row=1, column=0, sticky="w")
        self.menu = Btn(bar, tr("Car options"), self.options, "ghost", 40, size=15, pad=8)
        self.menu.grid(row=1, column=1, sticky="e")
        self.bar = bar
        on_width(bar, self._fit_bar)
        line(bar).grid(row=2, column=0, columnspan=2, sticky="ew")
        self.lock_row = frame(bar)
        self.lock_row.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(12, 0))
        self.lock = Text(self.lock_row, "", 15, "wn", width=200)
        self.lock.pack(side="left", fill="x", expand=True, padx=(0, 16))
        self.original_btn = Btn(self.lock_row, tr("Restore original settings"), self.restore_original, "raised", 38, size=15)
        self.original_btn.pack(side="right")
        Tip(self.original_btn, self._original_tip)
        self.scroll = Scroll(main)
        self.scroll.grid(row=2, column=0, sticky="nsew", padx=(30, 8))
        self.scroll.grid_columnconfigure(0, weight=1)
        self.tab = "gears"

    def _fit_head(self, width=None) -> None:
        """The numbers go beside the name of the car, or under it when there is no room for the two."""
        width = width or self.head.winfo_width() / self.tiles.k
        beside = width - self.tiles.lw - 104 >= (280 if self.beside else 300)
        if beside != self.beside:
            self.beside = beside
            self.tiles.grid(row=0 if beside else 1, column=2 if beside else 0, columnspan=1 if beside else 3, sticky="se" if beside else "w",
                            padx=(24 if beside else 0, 0))

    # -- list --
    def _row(self, car) -> dict:
        info = car_names.describe(car.code)
        drive = sm.drive_label(car.code) if sm.has_car(car.code) else None
        r = self.perf.of(car) if self._known(car) else None
        detail = ", ".join(x for x in (car.code, drive, f"{int(r['mass'])} kg" if r else None) if x)
        return {"key": car.id, "name": info["name"], "detail": detail, "maker": info["maker"], "right": str(int(r["speed_metric"])) if r else "",
                "dot": self.app.save.car_changed(car.id), "find": f"{info['name']} {info['base'] or ''} {car.code} {info['maker'] or ''}".lower()}

    def _known(self, car) -> bool:
        """Whether the numbers of a car are ready (they are calculated a car at a time, in the background)."""
        gears, final = car.gears()
        return self._ready.get(car.id) == (car.code, tuple(gears), final, tuple(car.levels().items()))

    def fill(self, count=True) -> None:
        """Rebuild the list and calculate what is still missing, without stopping the window."""
        cars = self.app.save.cars()
        rows = [r for r in map(self._row, cars) if car_names.matches(self.query.get(), r["find"])]
        self.list.fill(rows, self.car.id if self.car else None)
        if count:
            self.count.set(t("{n} car(s), {max} slots", n=len(cars), max=self.app.save.slots))
        self._queue = [c.id for c in cars if not self._known(c)]
        if self._queue and self._list_job is None:
            self._list_job = self.frame.after(30, self._next)

    def _next(self) -> None:
        self._list_job = None
        if not self._queue or not self.app.save:
            return
        car = self.app.save.car(self._queue.pop(0))
        if car:
            self._learn(car)
        self._list_job = self.frame.after(8, self._next)

    def _learn(self, car) -> None:
        self.perf.of(car)
        gears, final = car.gears()
        self._ready[car.id] = (car.code, tuple(gears), final, tuple(car.levels().items()))
        row = self._row(car)
        self.list.update_row(car.id, right=row["right"], detail=row["detail"], dot=row["dot"])

    # -- order of the cars --
    def move(self, car_id, before, after) -> None:
        """Put a car right before another one or, at the end of what the list shows, right after the last."""
        ids = [i for i in self.app.save.order() if i != car_id]
        ids.insert(ids.index(before) if before is not None else ids.index(after) + 1, car_id)
        self.reorder(ids)

    def reorder(self, ids) -> None:
        save = self.app.save
        if self.car is None or save.order(ids) == save.order():
            return
        self.commit()
        self.app.remember_order(self.car.id)
        save.set_order(ids)
        self.fill(False)
        self.list.select(self.car.id)
        self.edited()

    def _sorted(self, key) -> None:
        names = {c.id: car_names.describe(c.code) for c in self.app.save.cars()}
        name = lambda c: (names[c.id]["name"] or "").lower()
        rules = {"maker": lambda c: (not names[c.id]["maker"], (names[c.id]["maker"] or "").lower(), name(c)), "name": name,
                 "metric": lambda c: -((self.perf.of(c) or {}).get("speed_metric") or 0), "bought": lambda c: c.id}
        self.reorder([c.id for c in sorted(self.app.save.cars(), key=rules[key])])

    def order_menu(self) -> None:
        if self.car is None:
            return
        others = [i for i in self.app.save.order() if i != self.car.id]
        items = [(tr("Move to the top"), lambda: self.reorder([self.car.id, *others])),
                 (tr("Move up (Alt+↑)"), lambda: self.list.shift(-1)), (tr("Move down (Alt+↓)"), lambda: self.list.shift(1)),
                 (tr("Move to the end"), lambda: self.reorder([*others, self.car.id])), None,
                 (tr("Sort by maker"), lambda: self._sorted("maker")), (tr("Sort by name"), lambda: self._sorted("name")),
                 (tr("Sort by Speed Metric"), lambda: self._sorted("metric"))]
        if self.app.save.order() != sorted(self.app.save.order()):
            items.append((tr("Back to the order in the save"), lambda: self._sorted("bought")))
        popup(self.sorter, items, 290)

    # -- opening --
    def load(self, car_id=None) -> None:
        """A save was opened, written or discarded: show it again."""
        self._ready, self._queue = {}, []
        cars = self.app.save.cars()
        ids = [c.id for c in cars]
        if car_id not in ids:
            current = self.app.save.user.get("SelectedMyCarId_0", {}).get("Int")
            car_id = current if current in ids else (ids[0] if ids else None)
        self.car = None
        self.fill()
        if car_id is not None:
            self.open(car_id)
            self.list.select(car_id)

    def open(self, car_id) -> None:
        self.commit()
        self.car, self.saved = self.app.save.car(car_id), self.app.save.saved_car(car_id)
        info = car_names.describe(self.car.code)
        self.logo.set(info["maker"])
        if info["maker"]:
            self.logo.grid()
        else:
            self.logo.grid_remove()
        self.name.set(info["name"])
        self.result, self.saved_result, self.fresh = None, None, False
        self.list.current = car_id
        self.estimate()
        self.show_tab(self.tab, top=False)

    def commit(self) -> None:
        """Take the text being typed before the car changes."""
        focus = self.app.focus_get()
        if focus is not None and str(focus).startswith(str(self.frame)) and focus.winfo_class() == "Entry" and self.car is not None:
            self.frame.focus_set()
            self.app.update_idletasks()

    def show_tab(self, key, top=True) -> None:
        if self.car is None:
            return
        self.tab = key
        self.tabs.choose(key, False)
        if key not in self.pages:
            self.pages[key] = next(c for k, _, c in self.TABS if k == key)(self, self.scroll)
        for k, p in self.pages.items():
            if k != key:
                p.frame.grid_remove()
        page = self.pages[key]
        text = self._locked_text() if key in (("gears", "chassis", "drive", "tires", "parts") if parts_locked(self.car.code) else ("gears", "chassis", "drive")) else ""
        if key == "look" and parts_locked(self.car.code):
            text = tr("You can bring back the look this car came with.")
        self.lock.set(text, "mu" if key == "look" else "wn")
        self.original_btn.set(tr("Restore original look") if key == "look" else tr("Restore original settings"))
        self.lock_row.grid() if text else self.lock_row.grid_remove()
        self._show_original()
        page.refresh()
        page.numbers()
        self.show_tiles()
        page.frame.grid(row=0, column=0, sticky="new", padx=(0, 14), pady=(18, 30))
        if top:
            self.scroll.top()

    # -- cars the game does not let anyone change --
    def _locked_text(self) -> str:
        if parts_locked(self.car.code):
            return tr("The game does not let anyone change the parts or the settings of this car.")
        return tr("The game does not let anyone change the settings of this car, only the parts.") if settings_locked(self.car.code) else ""

    def _show_original(self) -> None:
        if parts_locked(self.car.code) if self.tab == "look" else settings_locked(self.car.code):
            self.original_btn.set(enabled=self._original(self.tab == "look") is not None)

    def _original(self, look: bool):
        return (self.app.save.with_original_look if look else self.app.save.with_original)(self.car.id)

    def _fit_bar(self, _wide: float) -> None:
        """The options of the car go over the tabs when there is no room beside them."""
        room = self.bar.winfo_width() >= self.tabs.winfo_reqwidth() + self.menu.winfo_reqwidth()
        self.menu.grid(row=1 if room else 0, column=1 if room else 0, columnspan=1 if room else 2, sticky="e")

    def _original_tip(self) -> str:
        if self.tab == "look":
            if not self.original_btn.enabled:
                return tr("This car already has its original look.")
            return tr("Paint, plate, wheels, tire sizes, brakes, ride height, camber, neon, vinyls and stickers go back to how the car came. "
                      "The gears, the engine and the parts stay.")
        if not self.original_btn.enabled:
            return tr("This car already has its original settings.")
        what = tr("Gears, suspension, differential and brakes go back to what the game gives this car.")
        return what + (" " + tr("So do the engine, the parts and the tires. The paint, the wheels and the stickers stay.") if parts_locked(self.car.code) else "")

    def restore_original(self, look: bool | None = None) -> None:
        """Only for the cars the game keeps locked: there is no way to put them back inside the game."""
        look = self.tab == "look" if look is None else look
        if self._original(look) is None:
            return
        self.app.remember(self.car.id, "original look" if look else "original")
        self.app.save.restore_original(self.car.id, look)
        self.open(self.car.id)
        self.app.pending()
        self.app.say(tr("The original look is back. Save to take it to the game.") if look else tr("The original settings are back. Save to take them to the game."))

    def _touches_lock(self, names) -> bool:
        kinds = ("part:", "compound:", "tire:", "disc:") if parts_locked(self.car.code) else ()
        kinds += ("set:", "gear:", "final", "reverse") if settings_locked(self.car.code) else ()
        return any(n.startswith(kinds) for n in names) if kinds else False

    def guard(self, locked: bool, go) -> None:
        """Run ``go``, asking first (once per car) when it changes something the game keeps locked."""
        car = self.car
        key = (self.app.save.path, car.id, car.code)
        if not locked or key in self.agreed:
            go()
            return
        self.pages[self.tab].refresh()                  # the control goes back to the value of the car
        if any(isinstance(o, Message) for o in self.app.overlays):
            return                                      # a button held down asks only once

        def agree() -> None:
            self.agreed.add(key)
            if self.car is None or self.car.id != car.id:
                self.open(car.id)
                self.list.select(car.id)
            go()

        Message(self.app, tr("The game keeps this car locked"),
                tr("The program can write the change to the save, but nobody has tested it: the game may ignore it, or even crash. It is safer to leave this car as it is."),
                [(tr("Leave it as it is"), None, "primary"), (tr("Change anyway"), agree, "quiet")])

    # -- editing --
    def change(self, values: dict) -> None:
        """Every edit of a car comes through here."""
        self.guard(self._touches_lock(values), lambda: self._change(values))

    def _change(self, values: dict) -> None:
        car = self.car
        self.app.remember(car.id, tuple(values))
        for name, value in values.items():
            old = self.saved.get(name) if self.saved else None
            if isinstance(old, float) and isinstance(value, (int, float)) and abs(old - value) < 5e-7:
                value = old                        # exactly what was in the file
            car.set(name, value)
        self.edited()

    def edited(self) -> None:
        self.fresh = False
        self.pages[self.tab].refresh()
        self.app.pending()
        if self._later is not None:
            self.frame.after_cancel(self._later)
        self._later = self.frame.after(70, self.estimate)

    def estimate(self) -> None:
        if self._later is not None:
            self.frame.after_cancel(self._later)
            self._later = None
        car = self.car
        if car is None:
            return
        self._show_original()
        self.result = r = self.perf.of(car)
        self.saved_result = self.perf.of(self.saved) if self.saved else None
        self.fresh = True
        self._learn(car)
        info = car_names.describe(car.code)
        drive = sm.drive_label(car.code) if sm.has_car(car.code) else None
        bits = [str(info["year"]) if info["year"] else t("based on {name}", name=info["base"]) if info["base"] else None,
                drive, f"{int(r['mass'])} kg" if r else None, t("car no. {n}", n=self.app.save.numbers().get(car.id, car.id))]
        self.sub.set(car.code + ", " + ", ".join(b for b in bits if b))
        if r is None:
            why = tr("no estimate with an engine swap") if car.swapped else tr("no data for this car")
            self.tiles.set([("Speed Metric", "–", why, True, "", "mu", "")])
        else:
            self.show_tiles()
        if self.tab in self.pages:
            self.pages[self.tab].numbers()

    def show_tiles(self) -> None:
        """The numbers at the top, with what changed since the save or, while gears are being suggested, what they would change."""
        r, s, new = self.result, self.saved_result, None
        if r is None or not self.fresh:
            return
        if self.tab == "gears" and "gears" in self.pages and (found := self.pages["gears"].search.suggestion()):
            new = self.perf.of(self.car, found["gears"], found["final"])

        def tile(label, get, digits, unit, big=False, small=False):
            was, now, then = (get(x) if x else None for x in (s, r, new))
            diff, color = difference(now, then, digits, small) if new else difference(was, now, digits, small)
            return (label, num(now, digits) if now is not None else "–", unit if now is not None else "", big,
                    diff or (tr("same") if new else ""), color, num(then, digits) if then is not None else "")
        self.tiles.set([
            tile("Speed Metric", lambda x: x["speed_metric"], 2, "", True),
            tile(tr("Top speed"), lambda x: int(x["top_speed"]), 0, "km/h"),
            tile(tr("0 to 150"), lambda x: x["time_0_150"], 1, "s", small=True),
            tile(t("Launch {a} to 150", a=int(START_KMH)), launch_of, 2, "s", small=True)])

    # -- car menu --
    def options(self) -> None:
        items = [(tr("See the spec sheet"), lambda: self.app.go("catalog", self.car.code)),
                 (tr("Copy the look to other cars"), self.copy_look),
                 (tr("Export preset"), self.export), (tr("Import preset"), self.import_), None,
                 (tr("Change chassis, engine or aura"), self.swap)]
        if self.app.save.car_changed(self.car.id) and self.saved:
            items.append((tr("Undo this car's changes"), self.reset))
        items += [(label, lambda look=look: self.restore_original(look)) for look, label in
                  ((False, tr("Restore original settings")), (True, tr("Restore original look"))) if self._original(look)]
        items += [None, (tr("Remove from the garage"), self.remove)]
        popup(self.menu, items, 300)

    def copy_look(self) -> None:
        def done() -> None:
            self.load(self.car.id)
            self.app.pending()
        CopyLook(self.app, self.car, done)

    def export(self) -> None:
        path = filedialog.asksaveasfilename(parent=self.app, defaultextension=".sb25_preset", initialfile=f"{self.car.code}.sb25_preset",
                                            filetypes=[(tr("Car preset"), "*.sb25_preset"), (tr("All files"), "*.*")])
        if path:
            try:
                self.app.save.export_preset(self.car.id, path)
                self.app.say(tr("Preset exported."))
            except OSError as err:
                self.app.error(tr("The preset was not exported"), err.strerror or str(err))

    def import_(self) -> None:
        self.guard(settings_locked(self.car.code), self._import)

    def _import(self) -> None:
        path = filedialog.askopenfilename(parent=self.app, filetypes=[(tr("Car preset"), "*.sb25_preset"), (tr("All files"), "*.*")])
        if not path:
            return
        self.app.remember(self.car.id, "preset")
        try:
            same = self.app.save.import_preset(self.car.id, path)
        except SaveError as err:
            self.app.error(tr("The preset was not used"), str(err))
            return
        self.open(self.car.id)
        self.app.pending()
        self.app.say(tr("Preset applied.") if same else tr("This preset was made for another car, so only the paint and stickers were used."))

    def reset(self) -> None:
        self.app.remember(self.car.id, "reset")
        self.app.save.reset_car(self.car.id)
        self.open(self.car.id)
        self.app.pending()

    def remove(self) -> None:
        car, name = self.car, car_names.name(self.car.code)

        def do():
            try:
                self.app.save.remove_car(car.id)
            except SaveError as err:
                self.app.error(tr("The car was not removed"), str(err))
                return
            self.app.forget_steps(car.id)
            self.load()
            self.app.pending()
        self.app.ask(t("Remove {name}?", name=name), tr("The car leaves your garage when you save. Until then you can discard the change."), tr("Remove"), do)

    def swap(self) -> None:
        from .dialogs import SwapDialog
        SwapDialog(self.app, self)


__all__ = ["Garage", "Perf", "Logo", "C", "NUM"]
