"""Dialogs: questions, lists to pick from, the review before saving and the chassis/engine/aura swap."""

from __future__ import annotations

from utils import auras, car_looks, car_names
from utils.car_catalog import CAR_CODES, settings_locked
from utils.i18n import t, tr

from . import fields as F
from .auras import AuraPicker
from .kit import BODY, BOLD, TITLE, Btn, Overlay, Paint, Scroll, Text, entry, frame, line
from .widgets import CarList


class Message(Overlay):
    """Title, text and buttons. buttons: (text, command or None, kind), the main one first."""

    def __init__(self, app, title, text, buttons) -> None:
        super().__init__(app, title, 540)
        self.paragraph(text)
        for label, command, kind in buttons:
            self.button(label, lambda c=command: self._run(c), kind)

    def _run(self, command) -> None:
        self.close()
        if command:
            command()


class Busy(Overlay):
    """Shown while a slow step runs; it cannot be closed by hand."""

    def __init__(self, app, text, about=None) -> None:
        super().__init__(app, text, 420)
        self.paragraph(about or tr("It takes about a second."))
        self.locked = True

    def close(self) -> None:
        if not self.locked:
            super().close()

    def finish(self) -> None:
        self.locked = False
        self.close()


class Pick(Overlay):
    """List with a search box. options: (key, text) or (key, text, detail, maker)."""

    def __init__(self, app, title, options, current, done) -> None:
        super().__init__(app, title, 560, 660)
        self.done = done
        self.options = [{"key": o[0], "name": o[1], "detail": o[2] if len(o) > 2 else "", "maker": o[3] if len(o) > 3 else None}
                        for o in options]
        self.query = entry(self.body, "bg", 512)
        self.query.configure(placeholder_text=tr("Search"))
        self.query.pack(fill="x", pady=(0, 10))
        self.query.bind("<KeyRelease>", lambda e: self.fill())
        self.list = CarList(self.body, self.choose, bg="pn", width=512)
        self.list.empty = tr("Nothing matches the search.")
        self.list.pack(fill="both", expand=True)
        self.button(tr("Cancel"), self.close)
        self.list.current = current
        self.fill(current)
        self.after(60, lambda: self.winfo_exists() and self.list.reveal())
        self.after(80, lambda: self.winfo_exists() and self.query.focus_set())

    def fill(self, current=None) -> None:
        self.list.fill([o for o in self.options if car_names.matches(self.query.get(), f"{o['name']} {o['detail']} {o['key']}")],
                       current if current is not None else self.list.current)

    def choose(self, key) -> None:
        self.close()
        self.done(key)


# ---------- review ----------
def describe(save) -> list[tuple[str, str, str, str]]:
    """The pending changes as (what, detail, before, after); the gears of a car count as one change."""
    out, gears, seen = [], {}, set()
    for kind, *rest in save.changes():
        if kind in ("added", "removed"):
            out.append((car_names.name(rest[0]), tr("New car") if kind == "added" else tr("Removed from the garage"), "", ""))
        elif kind == "field":
            car, name, old, new = rest
            if name.startswith("gear:") or name == "final":
                gears.setdefault(car.id, (len(out), car, []))[2].append((name, old, new))
                if len(gears[car.id][2]) == 1:
                    out.append(None)
                continue
            group = name.partition(":")[0]
            if group in F.SUMMARY:                   # paint and plate: one line with the whole of it
                if (car.id, group) not in seen:
                    seen.add((car.id, group))
                    title, write = F.SUMMARY[group]
                    out.append((car_names.name(car.code), tr(title), write(save.saved_car(car.id)), write(car)))
                continue
            if name == "compound:rear" and new == car.get("compound:front"):
                front = next((r[2] for k, *r in save.changes() if k == "field" and r[0].id == car.id and r[1] == "compound:front"), None)
                if front is not None:                    # one compound for the four wheels: one line
                    continue
            what = F.label(name)
            if name in ("code", "engine"):
                old, new = car_names.name(old), car_names.name(new)
                out.append((car_names.name(car.code), what, old, new))
            else:
                out.append((car_names.name(car.code), what, F.show(name, old), F.show(name, new)))
        elif kind == "look":
            car = rest[0]
            words = car_looks.changed(car, save.saved_car(car.id)) or ["Stickers, wheels and body parts"]
            out.append((car_names.name(car.code), ", ".join(tr(w) for w in words), "", tr("changed")))
        elif kind == "order":
            out.append((tr("Garage"), tr("Order of the cars"), "", tr("changed")))
        elif kind == "player":
            key, old, new = rest
            write = (lambda v: F.num(v, 1, True) + " km") if key == "TotalMileages_0" else (lambda v: F.num(v, 0, True))
            out.append((tr("Player"), tr(F.PLAYER[key][0]), write(old), write(new)))
        elif kind == "unlock":
            out.append((tr("Unlock"), tr(F.UNLOCK[rest[0]]), "", tr("unlocked")))
    for where, car, items in gears.values():
        name, old, new = items[0]
        if len(items) == 1:
            out[where] = (car_names.name(car.code), F.label(name), F.show(name, old), F.show(name, new))
        else:
            out[where] = (car_names.name(car.code), t("Gears ({n} changed)", n=len(items)),
                          f"{F.show(name, old)} ({F.label(name)})", F.show(name, new))
    return out


def describe_step(old, new) -> str:
    """What one edit changed in a car, in one line."""
    names = [n for n in dict.fromkeys(old.field_names() + new.field_names()) if old.get(n) != new.get(n)]
    if old.code != new.code:
        return tr("Chassis")
    if len(names) == 1 and names[0].partition(":")[0] not in F.SUMMARY and names[0] != "engine":
        return t("{what}, from {old} to {new}", what=F.label(names[0]), old=F.show(names[0], old.get(names[0])), new=F.show(names[0], new.get(names[0])))
    if names and all(n.startswith("gear:") or n == "final" for n in names):
        return t("Gears ({n} changed)", n=len(names))
    if names:
        labels = list(dict.fromkeys(tr(F.SUMMARY[g][0]) if (g := n.partition(":")[0]) in F.SUMMARY else F.label(n) for n in names))
        return ", ".join(labels[:2]) + (t(" and {n} more", n=len(labels) - 2) if len(labels) > 2 else "")
    return ", ".join(tr(w) for w in car_looks.changed(new, old) or ["Stickers, wheels and body parts"])


class ChangeRow(Paint):
    def __init__(self, master, item) -> None:
        super().__init__(master, 540, 42, "pn")
        self.item = item

    def draw(self) -> None:
        what, detail, old, new = self.item
        w, before = self.w, old + " →" if old else ""
        values = (self.measure(new, 16, BOLD) if new else 0) + (self.measure(before, 16) + 6 if old else 0)
        name = self.text(0, 12, what, 16, "ink", BOLD, "nw", width=w)
        end = self.bbox(name)[2] / self.k + 8
        beside = end + values + 10 <= w                 # long values go on a line of their own
        if end + self.measure(detail, 16) <= (w - values - 10 if beside else w):
            self.text(end, 12, detail, 16, "ink", BODY, "nw")
            bottom = 42
        else:                                           # long names: the detail goes below
            low = self.text(0, 33, detail, 15, "mu", BODY, "nw", width=w)
            bottom = self.bbox(low)[3] / self.k + 9
        if beside:
            x = w
            if new:
                x = self.bbox(self.text(x, 12, new, 16, "ink", BOLD, "ne"))[0] / self.k - 6
            if old:
                self.text(x, 12, before, 16, "mu", BODY, "ne")
        else:
            y = bottom - 7
            for text, color, family in ((before, "mu", BODY), (new, "ink", BOLD)):
                if text:
                    y = self.bbox(self.text(0, y, text, 16, color, family, "nw", width=w))[3] / self.k + 2
            bottom = y + 8
        self.size(height=bottom)
        self.rule(0, bottom - 1, w)


class Review(Overlay):
    def __init__(self, app, items, save) -> None:
        many = len(items) > 8
        super().__init__(app, tr("Save to the game?"), 600, 640 if many else None)
        if many:
            holder = Scroll(self.body, "pn")
            holder.pack(fill="both", expand=True)
        else:
            holder = self.body
        for item in items:
            ChangeRow(holder, item).pack(fill="x", padx=(0, 12) if many else 0)
        self.paragraph(tr("The program checks that the game is closed, keeps a copy of the save with date and time, "
                          "writes the file and reads it back to confirm."), size=15, pady=(14, 0))
        self.button(tr("Save to the game"), lambda: (self.close(), save()), "accent")
        self.button(tr("Back"), self.close)


# ---------- backups ----------
class Restore(Overlay):
    def __init__(self, app, items, done) -> None:
        super().__init__(app, tr("Restore a copy"), 560, 600)
        self.paragraph(tr("The current save is also copied before it is replaced, so you can come back to it."), size=15)
        rows = [{"key": path, "name": when, "detail": "", "maker": None} for path, when in items]
        self.list = CarList(self.body, lambda key: self.pick.set(enabled=True), bg="pn", width=512)
        self.list.empty = tr("There are no copies yet. One is made every time you save.")
        self.list.fill(rows)
        self.list.pack(fill="both", expand=True)
        self.pick = self.button(tr("Restore this copy"), lambda: self._go(done), "primary")
        self.pick.set(enabled=False)
        self.button(tr("Cancel"), self.close)

    def _go(self, done) -> None:
        path = self.list.current
        if path:
            self.close()
            done(path)


# ---------- chassis, engine and aura ----------
class SwapDialog(Overlay):
    def __init__(self, app, garage) -> None:
        super().__init__(app, tr("Change chassis, engine or aura"), 600)
        self.garage, self.values = garage, {k: garage.car.get(k) for k in ("code", "engine", "aura")}
        self.start = dict(self.values)
        self.paragraph(tr("The parts, setup and paint stay as they are. A chassis from another model may look odd, and the "
                          "performance numbers are not available with a swapped engine."), size=15)
        self.buttons = {}
        for key, title in (("code", "Chassis"), ("engine", "Engine"), ("aura", "Aura")):
            row = frame(self.body, "pn")
            row.pack(fill="x", pady=7)
            Text(row, tr(title), 16, family=BOLD, bg="pn", width=110).pack(side="left")
            b = Btn(row, "", lambda k=key: self.choose(k), "quiet", 44, 420, 15, 12, "pn", "left", family=BODY)
            b.pack(side="right")
            self.buttons[key] = b
            line(self.body).pack(fill="x")
        self.apply = self.button(tr("Use on this car"), self.use, "primary")
        self.button(tr("Cancel"), self.close)
        self.refresh()

    def _text(self, key) -> str:
        value = self.values[key]
        if key == "aura":
            return auras.name(value)
        return f"{car_names.name(value)}  ({value})" if value else "–"

    def refresh(self) -> None:
        for key, b in self.buttons.items():
            b.set(self._text(key))
        self.apply.set(enabled=self.values != self.start)

    def choose(self, key) -> None:
        def done(value):
            self.values[key] = value
            if key == "code" and self.start["engine"] == self.start["code"] and self.values["engine"] == self.start["engine"]:
                self.values["engine"] = value              # a car with its own engine keeps "its own engine"
            self.refresh()

        if key == "aura":
            AuraPicker(self.app, self.garage.car, self.values[key], done)
        else:
            cars = sorted(((c, car_names.describe(c)) for c in CAR_CODES), key=lambda x: (x[1]["maker"] or "", x[1]["name"]))
            Pick(self.app, tr("Chassis") if key == "code" else tr("Engine"),
                 [(c, d["name"], c + (f", {d['base']}" if d["base"] else ""), d["maker"]) for c, d in cars], self.values[key], done)

    def use(self) -> None:
        g, values = self.garage, self.values
        self.close()

        def go() -> None:
            g.app.remember(g.car.id, "swap")
            for key in ("code", "engine", "aura"):
                if g.car.has(key) and g.car.get(key) != values[key]:
                    g.car.set(key, values[key])
            g.open(g.car.id)
            g.app.pending()

        # the parts and settings of a tuned car would go along to a chassis that cannot have them
        rebuilt = any(values[k] != self.start[k] for k in ("code", "engine"))
        g.guard(rebuilt and (settings_locked(self.start["code"]) or settings_locked(values["code"])), go)


class Credits(Overlay):
    def __init__(self, app, version) -> None:
        super().__init__(app, "Shutoko Garage", 600)
        self.paragraph(t("Version {version}", version=version), "ink", 17)
        for text in (
                "Unofficial garage and tuning tool for Tokyo Xtreme Racer (2025), known in Japan as Shutokou Battle. It is not affiliated with Genki.",
                "It started as a fork of TXR USE, by rafliard23, and grew into its own program.",
                "Saves are converted by uesave, by trumank. The interface uses CustomTkinter, by Tom Schimansky.",
                "Car pictures © Genki, obtained from txr25info, by ddm999. Most maker logos come from Simple Icons and belong to their owners."):
            self.paragraph(tr(text), size=16)
        self.button(tr("Close"), self.close, "primary")


__all__ = ["Message", "Busy", "Pick", "Review", "Restore", "SwapDialog", "Credits", "describe", "TITLE"]
