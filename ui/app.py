"""Main window: top bar, screens, the bar with the pending changes, opening and saving."""

from __future__ import annotations

import copy
import os
import threading
import time
import webbrowser
from tkinter import filedialog

import customtkinter as ctk

from utils import i18n, orbit, paths, updates
from utils.i18n import t, tr
from utils.save_file import GameUnknownError, SaveChangedError, SaveError, SaveFile, find_saves, game_running

from . import kit
from .catalog import Catalog
from .dialogs import Busy, Credits, Message, Pick, Restore, Review, describe
from .garage import Garage, Perf
from .kit import BODY, BOLD, C, TITLE, Btn, Paint, Text, frame, line, popup
from .opponents import Opponents
from .player import Player, Unlocks

NAME, VERSION = "Shutoko Garage", "1.1.4"
AREAS = (("garage", "Garage", Garage), ("catalog", "Cars of the game", Catalog), ("opponents", "Opponents", Opponents),
         ("player", "Player", Player), ("unlocks", "Unlocks", Unlocks))


class Status(Paint):
    """Bold text followed by a softer one, cut to the available width."""

    def __init__(self, master) -> None:
        super().__init__(master, 200, 24, "pn")
        self.strong, self.soft = "", ""

    def set(self, strong, soft="") -> None:
        if (strong, soft) != (self.strong, self.soft):
            self.strong, self.soft = strong, soft
            self.redraw()

    def draw(self) -> None:
        a = self.text(0, 12, self.strong, 16, "ink", BOLD)
        x = self.bbox(a)[2] / self.k + 7 if self.strong else 0
        soft = self.soft
        while soft and self.measure(soft, 16) > self.w - x:
            soft = soft[:-6].rstrip(" ,") + "…" if len(soft) > 8 else ""
        self.text(x, 12, soft, 16, "mu", BODY)


class Welcome:
    """Shown while no save is open."""

    def __init__(self, app, master) -> None:
        self.frame = frame(master)
        box = frame(self.frame)
        box.place(relx=.5, rely=.44, anchor="center")
        Text(box, NAME, 52, family=TITLE, width=620).pack(fill="x")
        saves = app.saves
        about = (tr("Choose the save you want to open. They are in order, the last one played first.") if saves else
                 tr("No Tokyo Xtreme Racer save was found on this computer. If yours is somewhere else, open it by hand."))
        Text(box, about, 17, "mu", width=620).pack(fill="x", pady=(8, 20))
        for i, path in enumerate(saves[:6]):
            Btn(box, t("{file}, played on {when}", file=os.path.basename(path), when=when(os.path.getmtime(path))),
                lambda p=path: app.open(p), "primary" if i == 0 else "quiet", 48, 620, align="left").pack(pady=(0, 8))
        Btn(box, tr("Open another file"), app.ask_open, "quiet" if saves else "primary", 48, 620, align="left").pack(pady=(0, 8))
        Btn(box, tr("See the cars of the game"), lambda: app.go("catalog"), "quiet", 48, 620, align="left").pack()

    def refresh(self) -> None:
        pass


def when(stamp) -> str:
    return time.strftime("%d/%m/%Y, %H:%M" if i18n.language() == "pt_BR" else "%Y-%m-%d, %H:%M", time.localtime(stamp))


class App(ctk.CTk):
    VERSION = VERSION

    def __init__(self, path: str | None = None, auto: bool = True) -> None:
        i18n.set_language(i18n.load_preference())
        ctk.set_appearance_mode(i18n.get_pref("theme", "dark"))
        super().__init__(fg_color=C["bg"])
        self.save: SaveFile | None = None
        self.perf, self.overlays, self.history, self.future = Perf(), [], [], []      # steps to undo and to redo
        self.held = self._presses = 0                # the press of the mouse that is down now
        self.saves = find_saves() if auto else []
        self.newer: str | None = None                # version of a newer release, when there is one
        self.area, self.areas, self._count, self._note, self._closing = "garage", {}, None, None, False
        self.title(NAME)
        try:
            self.iconbitmap(paths.resource("app.ico"))
        except Exception:                      # only Windows takes .ico files
            pass
        k = kit.ScalingTracker.get_window_scaling(self)
        w = min(1400, int(self.winfo_screenwidth() / k) - 40)
        h = min(940, int(self.winfo_screenheight() / k) - 100)
        self.minsize(min(1120, w), min(640, h))
        self.geometry(f"{w}x{h}+{max(0, int((self.winfo_screenwidth() - w * k) / 2))}+{max(0, int((self.winfo_screenheight() - h * k) / 2) - 30)}")
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        self.build()
        self.protocol("WM_DELETE_WINDOW", self.leave)
        self.bind("<Escape>", lambda e: self.overlays[-1].close() if self.overlays else None)
        for keys, action in (("<Control-o>", self.ask_open), ("<Control-s>", self.review), ("<Control-Shift-S>", self.save_as), ("<Control-z>", self.undo),
                             ("<Control-y>", self.redo), ("<Control-Shift-Z>", self.redo)):
            self.bind(keys, lambda e, a=action: self._shortcut(a))
        self.bind("<ButtonPress-1>", self._pressed, add="+")
        self.bind("<ButtonRelease-1>", self._released, add="+")
        accounts = {os.path.dirname(p) for p in self.saves}
        first = path or (self.saves[0] if len(accounts) == 1 else None)
        if first:
            self.after(30, lambda: self.open(first))

    def _shortcut(self, action) -> str:
        if not self.overlays:
            action()
        return "break"

    # ---------- layout ----------
    def build(self) -> None:
        """Everything on screen. Called again when the language changes."""
        for w in self.winfo_children():
            w.destroy()
        self.overlays, self.areas = [], {}
        top = frame(self)
        top.grid(row=0, column=0, sticky="ew", padx=(20, 20), pady=10)
        top.grid_columnconfigure(6, weight=1)
        name = frame(top)
        name.grid(row=0, column=0, padx=(0, 16))
        Text(name, NAME, 21, family=TITLE, width=138).pack()
        self.version = Text(name, "", 13, "mu", width=138)
        self.version.pack()
        self.version.bind("<Button-1>", lambda e: self.newer and webbrowser.open(updates.PAGE))
        self._version_text()
        self.nav = {}
        for i, (key, title, _) in enumerate(AREAS):
            b = self.nav[key] = Btn(top, tr(title), lambda k=key: self.go(k), "ghost", 44)
            b.grid(row=0, column=1 + i, padx=(0, 4))
        self.file = Text(top, "", 15, "mu", width=10)
        self.file.grid(row=0, column=7, padx=(8, 10))
        self.another = Btn(top, tr("Open another save"), self.ask_open, "quiet", 44, size=15)
        self.another.grid(row=0, column=8, padx=(0, 8))
        self.theme = Btn(top, "", self.switch_theme, "quiet", 44, size=15)
        self.theme.grid(row=0, column=9, padx=(0, 8))
        self.more = Btn(top, tr("More"), self.menu, "quiet", 44, size=15)
        self.more.grid(row=0, column=10)
        self.top = top
        top.bind("<Configure>", lambda e: self._fit_top())
        line(self).grid(row=1, column=0, sticky="ew")
        self.holder = frame(self)
        self.holder.grid(row=2, column=0, sticky="nsew")
        self.holder.grid_columnconfigure(0, weight=1)
        self.holder.grid_rowconfigure(0, weight=1)
        line(self).grid(row=3, column=0, sticky="ew")
        bar = frame(self, "pn")
        bar.grid(row=4, column=0, sticky="ew")
        bar.grid_columnconfigure(0, weight=1)
        self.status = Status(bar)
        self.status.grid(row=0, column=0, sticky="ew", padx=20, pady=12)
        self.drop = Btn(bar, tr("Discard"), self.discard, "quiet", 46, pad=18, bg="pn", radius=10)
        self.write = Btn(bar, tr("Review and save"), self.review, "accent", 46, size=17, pad=22, bg="pn", radius=10)
        self._theme_text()
        self.go(self.area)
        self.count()

    def _fit_top(self) -> None:
        """In a narrow window the file name goes away first, then the theme button, which moves to the More menu."""
        if self.top.winfo_width() <= 1:
            return
        spare = self.top.winfo_width() / self.more.k - 154 - sum(b.lw + 4 for b in self.nav.values()) - self.another.lw - 8 - self.more.lw
        theme = spare >= self.theme.lw + 8
        file = spare >= self.theme.lw + 8 + self.file.lw + 18
        for w, shown in ((self.theme, theme), (self.file, file)):
            if shown != bool(w.winfo_manager()):
                w.grid() if shown else w.grid_remove()

    # ---------- new versions ----------
    def _version_text(self) -> None:
        """Under the name: the version, or the newer one, which opens the download page."""
        self.version.color = "ac" if self.newer else "mu"
        Paint.configure(self.version, cursor="hand2" if self.newer else "")
        self.version.set(t("{version} is available", version=self.newer) if self.newer else t("Version {version}", version=VERSION))
        self.version.redraw()

    def look_for_update(self) -> None:
        """Ask once, in the background, and tell when the window is free."""
        out = []
        threading.Thread(target=lambda: out.append(updates.newer(VERSION)), daemon=True).start()

        def wait() -> None:
            if not out:
                self.after(300, wait)
            elif out[0]:
                self.newer = out[0]
                self._version_text()
                if i18n.get_pref("skip_version", "") != self.newer:
                    tell()

        def tell() -> None:
            if self.overlays:                  # a save being opened, or something the user is in the middle of
                self.after(400, tell)
                return
            Message(self, tr("There is a new version"),
                    t("Version {new} of Shutoko Garage is out, and you have {now}. Download the new file on GitHub and use it in place of this one.", new=self.newer, now=VERSION),
                    [(tr("Open GitHub"), lambda: webbrowser.open(updates.PAGE), "primary"), (tr("Not now"), None, "quiet"),
                     (tr("Skip this version"), lambda: i18n.set_pref("skip_version", self.newer), "quiet")])
        self.after(300, wait)

    def _theme_name(self) -> str:
        return tr("Light theme") if kit.dark() else tr("Dark theme")

    def _theme_text(self) -> None:
        self.theme.set(self._theme_name())
        self._fit_top()

    def switch_theme(self) -> None:
        mode = "light" if kit.dark() else "dark"
        ctk.set_appearance_mode(mode)
        i18n.set_pref("theme", mode)
        self._theme_text()

    def switch_downloads(self) -> None:
        """Whether the pictures that turn the cars are downloaded. The ones already in the folder go on working."""
        orbit.allow(not orbit.allowed())
        look = self.areas["garage"].pages.get("look") if "garage" in self.areas else None
        if look is not None:
            look.car_view.table.renew()
        self.say(tr("360° downloads are on.") if orbit.allowed() else tr("360° downloads are off. The cars already downloaded still turn."))

    def switch_language(self) -> None:
        car = self.areas["garage"].car if "garage" in self.areas else None
        i18n.set_language(i18n.next_language(), remember=True)
        self.build()
        if self.save and car is not None and self.save.car(car.id):
            self.areas["garage"].load(car.id) if "garage" in self.areas else None

    def go(self, key, code=None) -> None:
        """Show a screen; ``code`` opens the spec sheet of a car."""
        if "garage" in self.areas and self.area == "garage":
            self.areas["garage"].commit()
        shown = key if self.save or key == "catalog" else "welcome"
        self.area = key
        if shown not in self.areas:
            made = Welcome if shown == "welcome" else next(c for k, _, c in AREAS if k == shown)
            self.areas[shown] = made(self, self.holder)
            if shown == "garage":
                self.areas[shown].load()
        for k, a in self.areas.items():
            if k != shown:
                a.frame.grid_remove()
        area = self.areas[shown]
        area.frame.grid(row=0, column=0, sticky="nsew")
        if shown == "catalog":
            area.show(code)
        elif shown != "garage":
            area.refresh()
        for k, b in self.nav.items():
            b.set(kind="raised" if k == shown else "ghost", enabled=bool(self.save) or k == "catalog")

    def menu(self) -> None:
        items = []
        if self.save:
            items += [(tr("Save a copy as…"), self.save_as), (tr("Restore a copy"), self.restore)]
            if self.next_step(self.history):
                items.append((tr("Undo (Ctrl+Z)"), self.undo))
            if self.next_step(self.future):
                items.append((tr("Redo (Ctrl+Y)"), self.redo))
            items.append(None)
        other = i18n.LANGUAGES[i18n.next_language()]
        if not self.theme.winfo_manager():
            items.append((self._theme_name(), self.switch_theme))
        items.append((tr("Turn off 360° downloads") if orbit.allowed() else tr("Turn on 360° downloads"), self.switch_downloads))
        items += [(t("Language: {name}", name=other), self.switch_language), (tr("Credits"), lambda: Credits(self, VERSION))]
        popup(self.more, items, 280)

    # ---------- small dialogs ----------
    def error(self, title, text) -> None:
        Message(self, title, text, [(tr("OK"), None, "primary")])

    def ask(self, title, text, button, action) -> None:
        Message(self, title, text, [(button, action, "primary"), (tr("Cancel"), None, "quiet")])

    def pick(self, title, options, current, done) -> None:
        Pick(self, title, options, current, done)

    def say(self, text) -> None:
        """Short note in the bottom bar."""
        if self._note is not None:
            self.after_cancel(self._note)
        self.status.set(text)
        self._note = self.after(6000, self._forget)

    def _forget(self) -> None:
        self._note = None
        self.count()

    # ---------- pending changes ----------
    def pending(self) -> None:
        """Something changed: update the bottom bar shortly (a held button changes many times)."""
        if self._note is not None:
            self.after_cancel(self._note)
            self._note = None
        if self._count is None:
            self._count = self.after(120, self.count)

    def count(self) -> None:
        self._count = None
        items = describe(self.save) if self.save else []
        if items:
            names = ", ".join(dict.fromkeys(i[0] for i in items))
            self.status.set(tr("1 unsaved change") if len(items) == 1 else t("{n} unsaved changes", n=len(items)), names)
            self.drop.grid(row=0, column=1, padx=(0, 16), pady=12)
            self.write.grid(row=0, column=2, padx=(0, 20), pady=12)
        else:
            self.drop.grid_remove()
            self.write.grid_remove()
            if self._note is None:
                self.status.set(tr("Everything saved.") if self.save else tr("No save open."),
                                tr("What you change shows up here before it goes to the game.") if self.save else "")
        self.title(("• " if items else "") + NAME)

    def remember(self, car_id, what, others=()) -> None:
        """Keep a car (and others changed with it) as it was before an edit, for Ctrl+Z. Dragging or holding a button makes a single step."""
        now, last = time.monotonic(), self.history[-1] if self.history else None
        if not others and not self.future and last and last["car"] == car_id and last["what"] == what and (
                self.held and last["held"] == self.held or now - last["time"] < .9):
            last["time"], last["held"] = now, self.held or last["held"]
            return
        tab = self.areas["garage"].tab if self.area == "garage" and "garage" in self.areas else None
        self.history.append({"car": car_id, "what": what, "time": now, "held": self.held, "tab": tab,
                             "entries": {i: copy.deepcopy(self.save.car(i).entry) for i in (car_id, *others)}})
        self.future.clear()
        del self.history[:-60]

    def remember_order(self, car_id) -> None:
        """The same for the order of the cars. Moving with the keys, one place at a time, makes a single step."""
        now, last = time.monotonic(), self.history[-1] if self.history else None
        if not self.future and last and "order" in last and last["car"] == car_id and now - last["time"] < .9:
            last["time"] = now
            return
        self.history.append({"car": car_id, "what": "order", "time": now, "held": 0, "tab": None, "entries": {}, "order": self.save.order()})
        self.future.clear()
        del self.history[:-60]

    def _pressed(self, _e) -> None:
        """The mouse went down. What was under it has already heard of it, so a step from this instant belongs to this press."""
        self._presses += 1
        self.held = self._presses
        if self.history and time.monotonic() - self.history[-1]["time"] < .2:
            self.history[-1]["held"] = self.held

    def _released(self, _e) -> None:
        self.held = 0

    def forget_steps(self, car_id=None) -> None:
        """All of them, or the ones of a car that left the garage: a new car may get its number."""
        for stack in (self.history, self.future):
            stack[:] = [s for s in stack if car_id is not None and car_id not in s["entries"]]

    def _renumbered(self, moved) -> None:
        """The cars were saved in another order and got other numbers: the steps follow them and the screens, which remember
        cars by number, are made again."""
        number = lambda i: moved.get(i, i)
        for step in self.history + self.future:
            step["car"], step["entries"] = number(step["car"]), {number(i): e for i, e in step["entries"].items()}
            for i, entry in step["entries"].items():
                entry["key"]["Int"] = i
            if "order" in step:
                step["order"] = [number(i) for i in step["order"]]
        garage = self.areas.get("garage")
        self._rebuild(number(garage.car.id) if garage and garage.car else None)

    def _rebuild(self, car_id=None) -> None:
        tab = self.areas["garage"].tab if "garage" in self.areas else None
        for key in list(self.areas):
            self.areas.pop(key).frame.destroy()
        if tab and self.area != "garage":
            area, self.area = self.area, "garage"
            self.go("garage")                          # keeps the car that was open there
            self.areas["garage"].load(car_id)
            self.areas["garage"].show_tab(tab)
            self.go(area)
            return
        self.go(self.area)
        if tab:
            self.areas["garage"].load(car_id)
            self.areas["garage"].show_tab(tab)

    def _differs(self, step) -> bool:
        if "order" in step:
            return self.save.order(step["order"]) != self.save.order()
        cars = {i: self.save.car(i) for i in step["entries"]}
        return any(car and car.entry != step["entries"][i] for i, car in cars.items())

    def next_step(self, stack):
        """The step that undo (``history``) or redo (``future``) would take now, or None."""
        return next((s for s in reversed(stack) if self._differs(s)), None) if self.save else None

    def undo(self) -> None:
        self._walk(self.history, self.future)

    def redo(self) -> None:
        self._walk(self.future, self.history)

    def _walk(self, stack, other) -> None:
        step = self.next_step(stack)
        if step is None:
            self.bell()
            return
        while stack.pop() is not step:             # steps that changed nothing
            pass
        if "order" in step:
            other.append({**step, "time": 0, "held": -1, "order": self.save.order()})
            self.save.set_order(step["order"])
            if self.area != "garage":
                self.go("garage")
            garage = self.areas["garage"]
            garage.load(garage.car.id if garage.car else step["car"])
            self.pending()
            return
        cars, now = self.save.user["MyCars_0"]["Map"], {}
        for i, e in enumerate(cars):
            key = e["key"]["Int"]
            if key in step["entries"]:
                now[key], cars[i] = e, step["entries"][key]
        other.append({**step, "time": 0, "held": -1, "entries": now})
        back = step["car"] if step["car"] in now else next(iter(now))
        if self.area not in ("garage", "opponents"):
            self.go("garage")
        if "garage" in self.areas:
            garage = self.areas["garage"]
            garage.load(back)
            garage.list.select(back)
            if step["tab"] and self.area == "garage" and garage.tab != step["tab"]:
                garage.show_tab(step["tab"])           # where the change can be seen
        if self.area == "opponents":
            self.areas["opponents"].refresh()
        self.pending()

    def added(self, car_id) -> None:
        """A car came in from the spec sheets."""
        if "garage" in self.areas:
            self.areas["garage"].load(car_id)
        self.count()
        self.say(tr("The car is in the garage. It goes to the game when you save."))

    def discard(self) -> None:
        def do():
            self.save.discard()
            self.forget_steps()
            self.reload()
            self.count()
        self.ask(tr("Discard the changes?"), tr("Everything goes back to the way it is in the save."), tr("Discard"), do)

    def reload(self) -> None:
        """Show the data again after it was replaced as a whole."""
        if "garage" in self.areas:
            car = self.areas["garage"].car
            self.areas["garage"].load(car.id if car else None)
        if self.area in self.areas and self.area != "garage":
            self.areas[self.area].refresh()

    # ---------- files ----------
    def _work(self, text, job, done) -> None:
        """Run a slow step in a thread; ``done(result or exception)`` runs in the window."""
        busy, out = Busy(self, text), []

        def run():
            try:
                out.append(job())
            except Exception as err:            # handed to the window, which explains it
                out.append(err)

        def wait():
            if not out:
                self.after(40, wait)
                return
            busy.finish()
            done(out[0])

        threading.Thread(target=run, daemon=True).start()
        self.after(40, wait)

    def _then(self, action) -> None:
        """Do something that replaces the open save, asking first when there are unsaved changes."""
        if self.save and self.save.changed:
            self.ask(tr("Leave the changes behind?"), tr("What you changed in this save was not saved yet and will be lost."), tr("Continue without saving"), action)
        else:
            action()

    def ask_open(self) -> None:
        def go():
            start = os.path.dirname(self.save.path) if self.save else os.path.join(paths.game_folder(), "Saved", "SaveGames")
            path = filedialog.askopenfilename(parent=self, title=tr("Open save"), initialdir=start if os.path.isdir(start) else None,
                                              filetypes=[(tr("Save of the game"), "*.sav"), (tr("All files"), "*.*")])
            if path:
                self.open(path)
        self._then(go)

    def open(self, path) -> None:
        def done(result):
            if isinstance(result, Exception):
                self.error(tr("The save was not opened"), str(result))
                return
            self.save = result
            self.forget_steps()
            for key in ("welcome", "garage", "opponents", "player", "unlocks"):
                if key in self.areas:
                    self.areas.pop(key).frame.destroy()
            self.file.set(os.path.basename(path))
            self.file.size(width=self.file.measure(os.path.basename(path), 15) + 6)
            self._fit_top()
            self.go(self.area)
            self.count()
        self._work(tr("Opening the save…"), lambda: SaveFile(path), done)

    def review(self) -> None:
        self.focus_set()                       # takes the text still being typed
        self.update_idletasks()
        items = describe(self.save) if self.save else []
        if items:
            Review(self, items, self.save_now)

    @staticmethod
    def _closed_game(sure=False) -> None:
        """``sure``: the user said it is closed, after Windows did not."""
        running = False if sure else game_running()
        if running is None:
            raise GameUnknownError(tr("Windows did not say whether the game is open. Close it before going on."))
        if running:
            raise SaveError(tr("The game is open. Close it first: it writes the save again when it closes and your changes would be lost."))

    def _ask_closed(self, err, action) -> None:
        self.ask(tr("Is the game closed?"), str(err), tr("It is closed, go on"), action)

    def save_now(self, overwrite=False, then=None, sure=False) -> None:
        def job():
            self._closed_game(sure)
            return self.save.write(overwrite_newer=overwrite)

        def done(result):
            if isinstance(result, GameUnknownError):
                self._ask_closed(result, lambda: self.save_now(overwrite, then, True))
            elif isinstance(result, SaveChangedError):
                Message(self, tr("The save changed outside the program"),
                        str(result) + " " + tr("If you save now, what the game wrote is replaced (a copy is kept). If you open it again, your changes here are lost."),
                        [(tr("Open it again"), lambda: self.open(self.save.path), "primary"), (tr("Save anyway"), lambda: self.save_now(True, then, sure), "quiet"),
                         (tr("Cancel"), None, "quiet")])
            elif isinstance(result, Exception):
                self.error(tr("The save was not written"), str(result))
            else:
                if self.save.moved:
                    self._renumbered(self.save.moved)
                else:
                    self.reload()
                self.count()
                self.say(tr("Saved to the game. A backup was made and the file was checked."))
                if then:
                    then()
        self._work(tr("Saving…"), job, done)

    def save_as(self) -> None:
        if not self.save:
            return
        path = filedialog.asksaveasfilename(parent=self, title=tr("Save a copy as…"), defaultextension=".sav", initialfile=os.path.basename(self.save.path),
                                            filetypes=[(tr("Save of the game"), "*.sav")])
        if not path:
            return
        if os.path.exists(path) and os.path.samefile(path, self.save.path):
            self.review()
            return

        def done(result):
            if isinstance(result, Exception):
                self.error(tr("The copy was not written"), str(result))
            else:
                self.say(tr("Copy written. The game's own save was not touched."))
        self._work(tr("Saving…"), lambda: self.save.write(path), done)

    def restore(self) -> None:
        def run(path, sure):
            def job():
                self._closed_game(sure)
                return self.save.restore(path)

            def done(result):
                if isinstance(result, GameUnknownError):
                    self._ask_closed(result, lambda: run(path, True))
                    return
                if isinstance(result, Exception):
                    self.error(tr("The copy was not restored"), str(result))
                    return
                self.forget_steps()
                self._rebuild()                        # the same number may be another car in the copy
                self.count()
                self.say(tr("Copy restored."))
            self._work(tr("Restoring…"), job, done)

        def go(path):
            self._then(lambda: run(path, False))
        Restore(self, [(path, when(stamp.timestamp())) for path, stamp in self.save.backups()], go)

    def leave(self) -> None:
        if self._closing or any(isinstance(o, Busy) for o in self.overlays):
            return                             # never close in the middle of writing
        self.focus_set()
        self.update_idletasks()
        if not (self.save and self.save.changed):
            self.quit_now()
            return
        Message(self, tr("Save before leaving?"), tr("There are changes that did not go to the game yet."),
                [(tr("Save and leave"), lambda: self.save_now(then=self.quit_now), "accent"), (tr("Leave without saving"), self.quit_now, "quiet"),
                 (tr("Cancel"), None, "quiet")])

    def quit_now(self) -> None:
        self._closing = True
        self.destroy()


def main() -> None:
    import sys
    path = next((a for a in sys.argv[1:] if a.lower().endswith(".sav") and os.path.exists(a)), None)
    app = App(path)
    app.look_for_update()
    app.mainloop()
