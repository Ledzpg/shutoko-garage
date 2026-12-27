"""Copy the look of a car: to others of the garage, or to one about to be added."""

from __future__ import annotations

from utils import car_colors, car_looks, car_names
from utils.i18n import t, tr

from .dialogs import Message
from .kit import Btn, Check, Overlay, Text, frame
from .widgets import CarList

PARTS = (("paint", "Body color"), ("wheels", "Wheels: model, color and size"), ("neon", "Neon"), ("aura", "Aura"), ("stickers", "Vinyls and stickers"))


def note_text(note: str) -> str:
    what, _, n = note.partition(":")
    if what == "stickers":
        return t("stickers left out: {n}, the game does not accept them on this maker", n=n)
    if what == "roof":
        return t("stickers left out: {n}, they go on the roof, and the roof of this car has no paint. The game only shows vinyls on paint, not on carbon, plastic, fabric or glass", n=n)
    if what == "bare":
        return t("stickers left out: {n}, where they would go this car has a part without paint, and the game only shows vinyls on paint", n=n)
    if what == "place":
        return t("stickers left out: {n}, there is no good place for them on this car", n=n)
    if what == "wing":
        return t("rear wing vinyls left out: {n}, this wing has no place for them", n=n)
    return tr({"paint": "body color not copied, the game does not let this car have a custom color", "wheels": "wheels not copied",
               "parts": "body parts not copied, each model has its own"}[what])


def part_rows(car, code=None) -> list[tuple]:
    """(part, text, whether it can be copied, whether to start with it on). ``code``: the model it goes to, when it is a single one."""
    lights = any(kind for kind, _ in car_looks.neon(car).values())
    stickers = any(car.s[k]["Map"] for k in car_looks.STICKERS)
    aura = car.get("aura") not in (None, "None")
    rows = []
    for key, label in PARTS:
        text, usable, on = tr(label), True, True
        if key == "wheels" and car_looks.own_wheels(car) and car.code != code:
            text, usable = tr("Wheels: this car is on its original ones, which only exist for it"), False
        elif key == "paint" and car.code != code and car_colors.look(car.code, car_colors.read(car))[0] is None:
            text, usable = tr("Body color: this car has a look of its own, which cannot go to another one"), False
        elif key == "paint" and code and car_looks.paint_for(car, code) is None:
            text, usable = t("Body color: the {name} only takes its factory colors", name=car_names.name(code)), False
        elif key == "neon" and not lights:
            text, on = tr("Neon: this car has none, so it goes off on the others"), False
        elif key == "aura" and not aura:
            text, on = tr("Aura: this car has none, so it goes off on the others"), False
        elif key == "stickers" and not stickers:
            text, on = tr("Vinyls and stickers: this car has none, so they come off the others"), False
        if code and not on:                          # a new car has none either: nothing to copy
            text, usable = t("{part}: this car has none", part=tr(label)), False
        rows.append((key, text, usable, on))
    return rows


def part_checks(master, rows, changed) -> dict:
    """A box for each part that can be copied, and a line of text for the others."""
    boxes = {}
    for key, text, usable, on in rows:
        if usable:
            boxes[key] = Check(master, text, on, changed, size=16)
            boxes[key].pack(fill="x", pady=2)
        else:
            Text(master, text, 15, "mu", bg="pn").pack(fill="x", pady=5)
    return boxes


class CopyFrom(Overlay):
    """Which car of the garage a new one takes its look from, and what of it. ``done(id, parts)``."""

    def __init__(self, app, code, now, done) -> None:
        super().__init__(app, t("The look for the {name}", name=car_names.name(code)), 700,
                         min(760, max(520, round(app.winfo_height() / app._get_window_scaling()) - 40)))
        self.code, self.done, self.boxes = code, done, {}
        self.paragraph(tr("Choose a car of the garage and what to copy from it."), size=15)
        self.list = CarList(self.body, self.pick, False, "pn", 650)
        self.list.pack(fill="both", expand=True)
        cars = app.save.cars()
        self.list.fill([{"key": c.id, "name": car_names.name(c.code), "detail": c.code, "maker": car_names.maker(c.code)} for c in cars])
        self.list.empty = tr("There is no other car in the garage.")
        self.area = frame(self.body, "pn")
        self.area.pack(fill="x", pady=(12, 0))
        self.go = self.button(tr("Use this look"), self.use, "primary")
        self.button(tr("Cancel"), self.close)
        source, parts = now or (None, None)
        self.pick(source if any(c.id == source for c in cars) else cars[0].id if cars else None, parts)

    def pick(self, car_id, parts=None) -> None:
        for w in self.area.winfo_children():
            w.destroy()
        self.boxes, car = {}, self.app.save.car(car_id) if car_id is not None else None
        if car:
            self.list.select(car_id)
            self.boxes = part_checks(self.area, [(k, text, usable, on if parts is None else k in parts) for k, text, usable, on in part_rows(car, self.code)], self.write)
        self.write()

    @property
    def parts(self) -> list:
        return [k for k, b in self.boxes.items() if b.value]

    def write(self) -> None:
        self.go.set(enabled=bool(self.parts))

    def use(self) -> None:
        car_id, parts = self.list.current, self.parts
        self.close()
        self.done(car_id, parts)


class CopyLook(Overlay):
    def __init__(self, app, car, changed) -> None:
        super().__init__(app, t("The look of {name} on other cars", name=car_names.name(car.code)), 700, 760)
        self.car, self.changed = car, changed
        self.parts = part_checks(self.body, part_rows(car), self.write)
        self.paragraph(tr("Rim and tire sizes get as close to this car's as each one allows, so they may differ a little. On another model, vinyls are moved and "
                          "resized to follow its shape. Those with no good place there stay out."), size=14, pady=(8, 10))
        row = frame(self.body, "pn")
        row.pack(fill="x", pady=(0, 6))
        self.count = Text(row, "", 16, "ink", bg="pn", width=300)
        self.count.pack(side="left", fill="x", expand=True)
        self.all = Btn(row, tr("Select all"), self.toggle_all, "ghost", 38, None, 15, 12, "pn")
        self.all.pack(side="right")
        self.list = CarList(self.body, self.flip, True, "pn", 650)
        self.list.pack(fill="both", expand=True)
        others = [c for c in app.save.cars() if c.id != car.id]
        self.list.fill([{"key": c.id, "name": car_names.name(c.code), "detail": c.code, "maker": car_names.maker(c.code), "checked": False} for c in others])
        self.list.empty = tr("There is no other car in the garage.")
        self.go = self.button(tr("Copy"), self.use, "primary")
        self.button(tr("Cancel"), self.close)
        self.write()

    @property
    def chosen(self) -> list:
        return [r["key"] for r in self.list.rows if r["checked"]]

    def flip(self, key) -> None:
        row = next(r for r in self.list.rows if r["key"] == key)
        row["checked"] = not row["checked"]
        self.list.redraw()
        self.write()

    def toggle_all(self) -> None:
        on = len(self.chosen) < len(self.list.rows)
        for r in self.list.rows:
            r["checked"] = on
        self.list.redraw()
        self.write()

    def write(self) -> None:
        if not hasattr(self, "go"):
            return
        n = len(self.chosen)
        self.count.set(t("Cars chosen: {n}", n=n))
        self.all.set(tr("Clear") if n and n == len(self.list.rows) else tr("Select all"))
        self.go.set(enabled=bool(n and any(b.value for b in self.parts.values())))

    def use(self) -> None:
        app, ids, parts = self.app, self.chosen, [k for k, b in self.parts.items() if b.value]
        app.remember(ids[0], "copy look", ids[1:])
        notes = []
        for i in ids:
            car = app.save.car(i)
            found = car_looks.copy_look(self.car, car, parts)
            if found:
                notes.append(f"{car_names.name(car.code)}: " + "; ".join(note_text(n) for n in found) + ".")
        self.close()
        self.changed()
        app.say(t("Look copied. Cars changed: {n}.", n=len(ids)))
        if notes:
            Message(app, tr("Copied, with some exceptions"), "\n".join(notes), [(tr("OK"), None, "primary")])
