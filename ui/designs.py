"""The tab to take the look of a car to a file and to bring in the ones other people made."""

from __future__ import annotations

import copy
from tkinter import filedialog

from utils import car_colors, car_looks, car_names, look_file, look_fit, plates
from utils.i18n import t, tr

from .design_view import SIDES, Design, DesignStage
from .kit import C, Btn, Check, Tabs, Text, entry, frame, on_width
from .look_copy import note_text

KIND = "*" + look_file.SUFFIX
PARTS = (("stickers", "Vinyls and stickers"), ("paint", "Body color"), ("wheels", "Wheels: model and color"),
         ("sizes", "Rim and tire sizes: they also change the grip"),
         ("parts", "Body parts"), ("neon", "Neon"), ("aura", "Aura"), ("plate", "License plate"))


def rows(look, car) -> list[tuple]:
    """(part, text, whether it can be used, whether to start with it on)."""
    source, same = look.car, look.code == car.code
    out = []
    for key, label in PARTS:
        text, usable, on = tr(label), True, True
        if key == "stickers":
            n = sum(len(source.s[k]["Map"]) for k in car_looks.STICKERS[:2]) + len(car_looks.window_stickers(source))
            usable = n > 0
            text = t("Vinyls and stickers: {n}", n=n) if n else ""
        elif key == "paint" and not same and car_looks.paint_for(source, car.code) is None:
            text, usable = t("Body color: the {name} only takes its factory colors", name=car_names.name(car.code)), False
        elif key == "wheels" and not same and car_looks.own_wheels(source):
            text, usable = tr("Wheels: the design uses the original ones of its car, so yours stay"), False
        elif key == "sizes":                 # not only looks: the player has to ask for it
            on, usable = False, same or not car_looks.own_wheels(source)
            text = text if usable else ""
        elif key == "parts":
            some = any(kind != "N" for kind in car_looks.fitted(source).values())
            if same:
                usable = some or any(kind != "N" for kind in car_looks.fitted(car).values())
                text = text if some else tr("Body parts: the design uses the original ones") if usable else ""
            else:
                text, usable = tr("Body parts: each model has its own, so yours stay") if some else "", False
        elif key == "neon" and not car_looks.has_neon(source):
            usable = car_looks.has_neon(car)
            text, on = tr("Neon: the design has none, so yours goes off") if usable else "", False
        elif key == "aura" and source.get("aura") in (None, "None"):
            text, usable = "", False
        elif key == "plate":
            usable, on = bool(look.plate) and not plates.problems(plates.kind(car.code), look.plate), False
            text = text if usable else ""
        if text:
            out.append((key, text, usable, on))
    return out


def _wheels(source, trial, models: bool, sizes: bool) -> None:
    """Models and sizes go apart. Without the sizes, a rim only changes when the new wheel is not made in that one."""
    mine = car_looks.wheels(trial)
    if sizes:
        car_looks.copy_look(source, trial, ("wheels",))
        if not models:
            for side, (model, color) in mine.items():
                car_looks.set_wheels(trial, [side], model, color)
    elif models:
        for side, (model, color) in car_looks.wheels(source).items():
            if model != "Normal" or source.code == trial.code:
                car_looks.set_wheels(trial, [side], model, color)


def dress(look, car, parts, ready: dict):
    """(a copy of the car with those parts of the design, what stayed out). ``ready`` keeps the stickers already fitted to this car:
    finding their places takes a while and does not depend on the other parts."""
    trial = type(car)(copy.deepcopy(car.entry))
    notes = car_looks.copy_look(look.car, trial, [p for p in parts if p not in ("stickers", "wheels", "sizes")])
    _wheels(look.car, trial, "wheels" in parts, "sizes" in parts)
    if "stickers" in parts:
        if not ready:
            ready["notes"] = car_looks.copy_look(look.car, trial, ("stickers",))
            ready["maps"] = {k: copy.deepcopy(trial.s[k]) for k in car_looks.STICKERS}
        trial.s.update(copy.deepcopy(ready["maps"]))
        notes += ready["notes"]
    if "plate" in parts and look.plate:
        for name, value in plates.fields(look.plate).items():
            trial.set(name, value)
    return trial, notes


class DesignTab:
    def build(self) -> None:
        f = self.frame
        f.grid_columnconfigure((0, 1), weight=1, uniform="d")
        self.look = self.trial = self.boxes = None
        self.notes, self.key, self.tried, self.ready = [], None, {}, {}

        card = frame(f, "pn", 14, border_width=1, border_color=C["ln"])
        card.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 10))
        self.side = Tabs(card, [(k, tr(name)) for k, name in SIDES], lambda k: self.show(), True, "pn", 15, 38, column=True)
        self.side.size(width=132)
        self.side.pack(side="right", padx=(0, 16))
        middle = frame(card, "pn")
        middle.pack(side="left", fill="x", expand=True, padx=(12, 8), pady=8)
        self.which = Tabs(middle, (("with", tr("With the design")), ("now", tr("The car now"))), lambda k: self.show(), True, "pn", 14, 36)
        self.which.size(width=300)
        self.stage = DesignStage(middle, raised=True)
        self.stage.pack(fill="x")
        self.told = Text(f, "", 14, "mu")
        self.told.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 20))

        self.halves = give, take = frame(f), frame(f)
        self.heading(give, "Export design")
        Text(give, tr("Saves the look of this car to a small file for you to share: color, wheels, body parts, neon, aura and stickers. Settings, parts and anything about you stay out."),
             16, "mu", width=220).pack(fill="x", pady=(14, 12))
        self.names = {}
        for key, label in (("name", "Name of the design"), ("author", "Author, if you want")):
            Text(give, tr(label), 14, "mu").pack(fill="x", pady=(0, 4))
            box = self.names[key] = entry(give, width=200)
            box.pack(fill="x", pady=(0, 12))
        self.plate = Check(give, tr("Include the license plate"), False, bg="bg")
        self.plate.pack(fill="x", pady=(0, 12))
        Btn(give, tr("Export to a file"), self.save, "primary", 44, None, 16, 20).pack(anchor="w")

        self.heading(take, "Import design")
        self.area = frame(take)
        self.area.pack(fill="x", pady=(14, 0))
        self.paired = None
        self._arrange(900)
        on_width(f, self._arrange)
        self.ask()

    def _arrange(self, width) -> None:
        paired = width >= 640
        if paired == self.paired:
            return
        self.paired, (give, take) = paired, self.halves
        give.grid(row=2, column=0, columnspan=1 if paired else 2, sticky="new", padx=(0, 20 if paired else 0))
        take.grid(row=2 if paired else 3, column=1 if paired else 0, columnspan=1 if paired else 2, sticky="new",
                  padx=(20 if paired else 0, 0), pady=(0 if paired else 34, 0))

    # -- the car --
    def refresh(self) -> None:
        self.now = Design(self.car)
        if self.look:
            key = self.car.id, self.car.code
            if key != self.key:
                self.offer({k: b.value for k, b in (self.boxes or {}).items()})
            else:
                self.tried.clear()
                self.ready.clear()
                self.fit()
        else:
            self.show()

    def show(self) -> None:
        design = self.after if self.look and self.trial and self.which.value == "with" else self.now
        self.stage.set(design, self.side.value)
        if not look_fit.measured(design.code):
            self.told.set(tr("The vinyls on the body of this car cannot be drawn."))
        elif design.unknown:
            self.told.set(t("Vinyls in a position that cannot be drawn: {n}.", n=design.unknown))
        else:
            self.told.set("")

    # -- to a file --
    def save(self) -> None:
        name, author = (look_file.clean(self.names[k].get(), n) for k, n in (("name", look_file.NAME), ("author", look_file.AUTHOR)))
        path = filedialog.asksaveasfilename(parent=self.app, defaultextension=look_file.SUFFIX, initialfile=look_file.file_name(name, self.car.code),
                                            filetypes=[(tr("Shutoko Garage design"), KIND)])
        if not path:
            return
        try:
            look_file.write(self.car, path, name, author, self.plate.value)
        except OSError as err:
            self.app.error(tr("The design was not exported"), err.strerror or str(err))
            return
        self.app.say(tr("Design exported. The file is ready to share."))

    # -- from a file --
    def clear(self) -> None:
        for w in self.area.winfo_children():
            w.destroy()

    def ask(self) -> None:
        self.clear()
        self.look = self.trial = self.boxes = self.key = None
        self.tried, self.ready = {}, {}
        self.which.pack_forget()
        Text(self.area, tr("Opens a design made by someone else and shows it on this car before anything changes. If it was made for another model, "
                           "the stickers are moved and resized to follow the shape of yours, clear of windows, wheels and lamps."),
             16, "mu", width=220).pack(fill="x", pady=(0, 16))
        Btn(self.area, tr("Choose a file"), self.choose, "raised", 44, None, 16, 20).pack(anchor="w")

    def choose(self) -> None:
        path = filedialog.askopenfilename(parent=self.app, filetypes=[(tr("Shutoko Garage design"), KIND), (tr("All files"), "*.*")])
        if path:
            self.load(path)

    def load(self, path) -> None:
        try:
            self.look = look_file.read(path, self.car)
        except look_file.LookError as err:
            self.app.error(tr("The design was not opened"), str(err))
            return
        self.which.choose("with", False)
        self.which.pack(anchor="w", before=self.stage, pady=(4, 4))
        self.offer()

    def offer(self, before=None) -> None:
        """What the design has for this car, with a box for each part."""
        self.clear()
        look, area, self.key, self.tried = self.look, self.area, (self.car.id, self.car.code), {}
        self.ready = {}
        Text(area, look.name or tr("Design without a name"), 19).pack(fill="x")
        made = t("Made for the {name}", name=car_names.name(look.code)) + (t(", by {author}", author=look.author) if look.author else "")
        Text(area, made, 15, "mu", width=220).pack(fill="x", pady=(2, 10))
        self.boxes = {}
        for key, text, usable, on in rows(look, self.car):
            if usable:
                self.boxes[key] = Check(area, text, (before or {}).get(key, on), self.fit, bg="bg", size=16)
                self.boxes[key].pack(fill="x", pady=2)
            else:
                Text(area, text, 15, "mu", width=220).pack(fill="x", pady=5)
        self.left = Text(area, "", 15, "wn", width=220)
        self.left.pack(fill="x", pady=(8, 0))
        line = frame(area)
        line.pack(fill="x", pady=(14, 0))
        self.go = Btn(line, tr("Use on this car"), self.use, "primary", 44, None, 16, 20)
        self.go.pack(side="left")
        Btn(line, tr("Another file"), self.choose, "quiet", 44, None, 16, 16).pack(side="left", padx=10)
        Btn(line, tr("Close"), self.close, "ghost", 44, None, 16, 12).pack(side="left")
        self.fit()

    @property
    def chosen(self) -> tuple:
        return tuple(k for k, b in self.boxes.items() if b.value)

    def fit(self) -> None:
        parts = self.chosen
        if parts not in self.tried:
            trial, notes = dress(self.look, self.car, parts, self.ready)
            self.tried[parts] = trial, notes, Design(trial)
        self.trial, self.notes, self.after = self.tried[parts]
        words = [note_text(n) for n in self.notes if n not in ("parts", "paint", "wheels")]
        if self.look.skipped:
            words.append(t("things in the file the game does not have: {n}", n=self.look.skipped))
        self.left.set("; ".join(words)[:1].upper() + "; ".join(words)[1:] + "." if words else "")
        self.go.set(enabled=bool(parts))
        self.show()

    def use(self) -> None:
        self.garage.guard(self.locked(self.car.code), self._use)

    def _use(self) -> None:
        car, trial = self.car, self.trial
        self.app.remember(car.id, "design")
        for key, value in trial.s.items():
            if car.s.get(key) != value:
                car.s[key] = copy.deepcopy(value)
        self.ask()
        self.garage.edited()
        self.app.say(tr("Design applied. Save to take it to the game."))

    def close(self) -> None:
        self.ask()
        self.show()
