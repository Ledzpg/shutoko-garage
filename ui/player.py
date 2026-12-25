"""Player and unlocks."""

from __future__ import annotations

from utils.i18n import t, tr
from utils.save_file import PLAYER_FIELDS, UNLOCKS

from . import fields as F
from .kit import BOLD, C, TITLE, Btn, Scroll, Text, entry, face, frame, line, num


CP, CP_LIMIT = "Cp_0", "UpperLimitCP_0"


class Player:
    def __init__(self, app, master) -> None:
        self.app, self.boxes = app, {}
        self.frame = frame(master)
        self.frame.grid_columnconfigure(0, weight=1)
        self.frame.grid_rowconfigure(0, weight=1)
        area = Scroll(self.frame)
        area.grid(row=0, column=0, sticky="nsew", padx=(32, 8))
        Text(area, tr("Player"), 44, family=TITLE).pack(fill="x", pady=(18, 0))
        Text(area, tr("Type with a dot or a comma: the program understands both and says right away when a value does not fit in the save."),
             16, "mu").pack(fill="x", pady=(4, 20))
        grid = frame(area)
        grid.pack(anchor="w")
        for i, key in enumerate(PLAYER_FIELDS):
            cell = frame(grid)
            cell.grid(row=i // 3, column=i % 3, sticky="new", padx=(0, 24), pady=(0, 18))
            Text(cell, tr(F.PLAYER[key][0]), 16, family=BOLD, width=284).pack(fill="x", pady=(0, 5))
            e = entry(cell, width=284, height=48)
            e.configure(font=(face(BOLD), 19))
            e.pack(fill="x")
            hint = Text(cell, " ", 14, "mu", width=284)
            hint.pack(fill="x", pady=(5, 0))
            e.bind("<KeyRelease>", lambda ev, k=key: self.typed(k))
            e.bind("<FocusOut>", lambda ev, k=key: self.leave(k))
            e.bind("<Return>", lambda ev, k=key: self.leave(k))
            self.boxes[key] = (e, hint)

    @staticmethod
    def _whole(key) -> bool:
        return key != "TotalMileages_0"

    def _hint(self, key) -> str:
        if key == "MaxGarageMyCarNum_0":
            return t("{n} in use", n=len(self.app.save.cars()))
        return tr(F.PLAYER[key][1]) or " "

    def _write(self, key) -> None:
        e, hint = self.boxes[key]
        e.delete(0, "end")
        e.insert(0, num(self.app.save.player(key), 0 if self._whole(key) else 1, group=True))
        wrong = self._wallet(key, self.app.save.player(key))     # a save can already come like this
        e.configure(border_color=C["wn" if wrong else "bd"])
        hint.set(wrong or self._hint(key), "wn" if wrong else "mu")

    def _wallet(self, key, value) -> str | None:
        """What is wrong when the money does not fit in the wallet."""
        save = self.app.save
        if key == CP and value > save.player(CP_LIMIT):
            return t("More than the Max CP, which is {max}. Raise the Max CP first.", max=num(save.player(CP_LIMIT), 0, True))
        if key == CP_LIMIT and value < save.player(CP):
            return t("Less than your CP, which is {n}. Raise the Max CP.", n=num(save.player(CP), 0, True))
        return None

    def refresh(self) -> None:
        for key in self.boxes:
            self._write(key)

    def typed(self, key) -> bool:
        fine = self._check(key)
        if fine and key in (CP, CP_LIMIT):           # what was refused in the other box may fit now
            other = CP_LIMIT if key == CP else CP
            if self._check(other):
                self._write(other)
        return fine

    def _check(self, key) -> bool:
        e, hint = self.boxes[key]
        save = self.app.save
        try:
            value = F.parse_number(e.get(), self._whole(key))
            top = PLAYER_FIELDS[key][2]
            if not 0 <= value <= top:
                raise ValueError(t("It does not fit in the save. The maximum is {max}.", max=num(top, 0, True)) if value > 0 else tr("Type a number from 0 up."))
            if key == "MaxGarageMyCarNum_0" and value < len(save.cars()):
                raise ValueError(t("You have {n} cars. Remove some first.", n=len(save.cars())))
            if wrong := self._wallet(key, value):
                raise ValueError(wrong)
            if value != save.player(key):
                save.set_player(key, value)
                self.app.pending()
        except ValueError as err:
            e.configure(border_color=C["wn"])
            hint.set(str(err), "wn")
            return False
        e.configure(border_color=C["bd"])
        hint.set(self._hint(key), "mu")
        return True

    def leave(self, key) -> None:
        if self.app.save and self.typed(key):
            self._write(key)


class Unlocks:
    ABOUT = {"dealer": "Puts on sale the {0} models that are still missing.",
             "livery": "Adds {0} vinyls, {1} stickers and {2} auras.",
             "engine": "Gives you the two skills without spending points.",
             "rivals": "Fixes the rematches that do not let the story go on (Betelgeuse and the Kurosaki brothers)."}

    def __init__(self, app, master) -> None:
        self.app, self.rows = app, {}
        self.frame = frame(master)
        self.frame.grid_columnconfigure(0, weight=1)
        self.frame.grid_rowconfigure(0, weight=1)
        area = Scroll(self.frame)
        area.grid(row=0, column=0, sticky="nsew", padx=(32, 8))
        Text(area, tr("Unlocks"), 44, family=TITLE).pack(fill="x", pady=(18, 0))
        Text(area, tr("These options only add things. Nothing you already have is taken away."), 16, "mu").pack(fill="x", pady=(4, 12))
        for which in UNLOCKS:
            row = frame(area, width=900)
            row.pack(anchor="w")
            row.grid_columnconfigure(0, weight=1, minsize=680)
            Text(row, tr(F.UNLOCK[which]), 18, family=BOLD).grid(row=0, column=0, sticky="ew", pady=(16, 2))
            about = Text(row, "", 16, "mu")
            about.grid(row=1, column=0, sticky="ew", pady=(0, 16))
            b = Btn(row, "", lambda w=which: self.flip(w), "quiet", 44, 210)
            b.grid(row=0, column=1, rowspan=2, padx=(20, 0))
            line(row).grid(row=2, column=0, columnspan=2, sticky="ew")
            self.rows[which] = (about, b)

    def refresh(self) -> None:
        save = self.app.save
        for which, (about, b) in self.rows.items():
            left = save.pending_unlock(which)
            if save.unlock_changed(which) and not any(left):
                about.set(tr("Goes to the game when you save. Click again to undo."))
                b.set(tr("Will be unlocked"), "on", True)
            elif not any(left):
                about.set(tr("Nothing missing here."))
                b.set(tr("Already unlocked"), "quiet", False)
            else:
                about.set(tr(self.ABOUT[which]).format(*left))
                b.set(tr("Unlock"), "quiet", True)

    def flip(self, which) -> None:
        save = self.app.save
        if save.unlock_changed(which) and not any(save.pending_unlock(which)):
            save.undo_unlock(which)
        else:
            save.unlock(which)
        self.refresh()
        self.app.pending()
