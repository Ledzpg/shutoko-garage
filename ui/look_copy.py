"""Copy the look of a car to others of the garage."""

from __future__ import annotations

from utils import car_colors, car_looks, car_names
from utils.i18n import t, tr

from .dialogs import Message
from .kit import Btn, Check, Overlay, Text, frame
from .widgets import CarList

PARTS = (("paint", "Body color"), ("wheels", "Wheels: model, color and size"), ("neon", "Neon"), ("stickers", "Vinyls and stickers"))


def note_text(note: str) -> str:
    what, _, n = note.partition(":")
    if what == "stickers":
        return t("stickers left out: {n}, the game does not accept them on this maker", n=n)
    return tr({"paint": "body color not copied, the game does not let this car have a custom color", "wheels": "wheels not copied",
               "wing": "rear wing vinyls left out, each car has its own wing"}[what])


class CopyLook(Overlay):
    def __init__(self, app, car, changed) -> None:
        super().__init__(app, t("The look of {name} on other cars", name=car_names.name(car.code)), 700, 760)
        self.car, self.changed = car, changed
        lights = any(kind for kind, _ in car_looks.neon(car).values())
        stickers = any(car.s[k]["Map"] for k in ("BodyStickers_0", "WindowStickers_0"))
        self.parts = {}
        for key, label in PARTS:
            text, usable = tr(label), True
            if key == "wheels" and car_looks.own_wheels(car):
                text, usable = tr("Wheels: this car is on its original ones, which only exist for it"), False
            elif key == "paint" and car_colors.look(car.code, car_colors.read(car))[0] is None:
                text, usable = tr("Body color: this car has a look of its own, which cannot go to another one"), False
            elif key == "neon" and not lights:
                text = tr("Neon: this car has none, so it goes off on the others")
            elif key == "stickers" and not stickers:
                text = tr("Vinyls and stickers: this car has none, so they come off the others")
            box = Check(self.body, text, usable and not (key == "neon" and not lights or key == "stickers" and not stickers), self.write, size=16)
            if usable:
                box.pack(fill="x", pady=2)
                self.parts[key] = box
            else:
                Text(self.body, text, 15, "mu", bg="pn").pack(fill="x", pady=5)
        self.paragraph(tr("Rim and tire sizes get as close to this car's as each one allows, so they may differ a little. Vinyls keep the same position in centimeters: "
                          "on a car of another size, check them in the game."), size=14, pady=(8, 10))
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
