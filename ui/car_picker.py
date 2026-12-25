"""Choose a car in two steps: the maker, then a card with the picture of each car. The search box skips the first one."""

from __future__ import annotations

import functools
import tkinter as tk

from PIL import Image, ImageTk

from utils import car_names, car_photos
from utils.i18n import t, tr

from .catalog import CROP
from .kit import BODY, BOLD, Btn, Overlay, Paint, Scroll, Text, col, entry, frame, maker_logo


@functools.lru_cache(maxsize=320)
def photo(code: str, w: int, h: int):
    path = car_photos.path(code)
    if not path:
        return None
    try:
        with Image.open(path) as im:
            return ImageTk.PhotoImage(im.convert("RGBA").crop(CROP).resize((w, h), Image.LANCZOS))
    except OSError:
        return None


class Cards(Paint):
    """Cards side by side, for the mouse and the keyboard. A subclass writes each one in ``card``."""

    ACROSS, TALL, GAP = 4, 200, 10

    def __init__(self, master, command) -> None:
        super().__init__(master, 832, 400, "pn", focusable=True)
        self.command, self.items, self.over, self.current = command, [], None, None
        self.bind("<Button-1>", self._click)
        self.bind("<Motion>", lambda e: self.point(self._at(e)))
        self.bind("<Leave>", lambda e: self.point(None))
        for key in ("<Return>", "<space>"):
            self.bind(key, lambda e: self._pick(self.over))
        for key, step in (("<Left>", -1), ("<Right>", 1), ("<Up>", -self.ACROSS), ("<Down>", self.ACROSS)):
            self.bind(key, lambda e, s=step: self._move(s))
        tk.Canvas.configure(self, cursor="hand2")

    def set(self, items, current=None) -> None:
        self.items, self.current, self.over = list(items), current, None
        rows = -(-len(self.items) // self.ACROSS)
        self.size(height=max(1, rows * (self.TALL + self.GAP)))
        self.redraw()

    def place_of(self, i) -> tuple:
        wide = (self.w + self.GAP) / self.ACROSS
        return i % self.ACROSS * wide, i // self.ACROSS * (self.TALL + self.GAP), wide - self.GAP

    def _at(self, e):
        for i in range(len(self.items)):
            x, y, w = self.place_of(i)
            if x <= e.x / self.k < x + w and y <= e.y / self.k < y + self.TALL:
                return i
        return None

    def _click(self, e) -> None:
        self.take_focus()
        self._pick(self._at(e))

    def _pick(self, i) -> str:
        if i is not None and i < len(self.items):
            self.command(self.items[i]["key"])
        return "break"

    def _move(self, step) -> str:
        if self.items:
            i = 0 if self.over is None else self.over + step
            if 0 <= i < len(self.items):
                self.point(i)
                self.event_generate("<<Reveal>>")
        return "break"

    def point(self, i) -> None:
        if i != self.over:
            self.over = i
            self.outline()

    def outline(self) -> None:
        """Only the frame of the card under the pointer changes: the pictures stay as they are."""
        self.delete("over")
        if self.over is not None and self.over < len(self.items):
            x, y, w = self.place_of(self.over)
            self.box(x, y, w, self.TALL, 12, None, "ink", 2, tags="over")

    def draw(self) -> None:
        for i, item in enumerate(self.items):
            x, y, w = self.place_of(i)
            on = item["key"] == self.current
            self.box(x, y, w, self.TALL, 12, "bg", "ac" if on else "ln", 2 if on else 1)
            self.card(item, x, y, w)
        self.outline()

    def card(self, item, x, y, w) -> None:
        raise NotImplementedError


class Makers(Cards):
    ACROSS, TALL, GAP = 3, 152, 12

    def card(self, item, x, y, w) -> None:
        img = maker_logo(item["key"], self.px(96), self.px(60), col("ink"))
        if img:
            self.create_image(self.px(x + w / 2), self.px(y + 54), image=img)
        self.text(x + w / 2, y + 104, item["key"], 18, "ink", BOLD, "center")
        self.text(x + w / 2, y + 127, how_many(item["cars"]), 14, "mu", BODY, "center")


class Cars(Cards):
    ACROSS, TALL, GAP = 4, 222, 10

    def __init__(self, master, command) -> None:
        self.waiting, self.job = [], None
        super().__init__(master, command)

    def draw(self) -> None:
        self.waiting = []
        super().draw()
        if self.waiting and self.job is None:
            self.job = self.after(1, self._load)

    def _load(self) -> None:
        """The pictures come a few at a time, so that the window opens at once."""
        self.job = None
        for code, x, y, w, h in self.waiting[:6]:
            self._photo(photo(code, w, h), x, y)
        self.waiting = self.waiting[6:]
        self.tag_raise("over")
        if self.waiting:
            self.job = self.after(5, self._load)

    def _photo(self, image, x, y) -> None:
        if image:
            self.create_image(x, y, image=image, anchor="nw")

    def card(self, item, x, y, w) -> None:
        wide = w - 16
        self.waiting.append((item["key"], self.px(x + 8), self.px(y + 8), self.px(wide), self.px(wide * (CROP[3] - CROP[1]) / (CROP[2] - CROP[0]))))
        name = self.text(x + 12, y + 134, item["name"], 15, "ink", BOLD, "nw", width=w - 24)
        lines = item["lines"]
        for i, text in enumerate(lines):
            red = item["over"] and i == len(lines) - 1
            self.text(x + 12, y + self.TALL - 18 - 18 * (len(lines) - 1 - i), text, 13, "no" if red else "mu", BOLD if red else BODY)
        box = self.bbox(name)
        if box and box[3] > self.px(y + 134 + 40):              # three lines do not fit above the details
            self.itemconfigure(name, font=self.font(BOLD, 13))

    def destroy(self) -> None:
        if self.job is not None:
            self.after_cancel(self.job)
            self.job = None
        super().destroy()


def how_many(n: int) -> str:
    return tr("1 car") if n == 1 else t("{n} cars", n=n)


class CarPicker(Overlay):
    """``done(code)``. cars: (code, lines written under the name, over), in the order to show them.

    A car marked ``over`` has its last line in red and goes to ``warn(code, go)``, which calls ``go`` to choose it anyway.
    """

    def __init__(self, app, title, cars, current, done, warn=None) -> None:
        super().__init__(app, title, 900, min(760, max(520, round(app.winfo_height() / app._get_window_scaling()) - 40)))
        self.done, self.warn, self.current = done, warn, current
        self.cars = []
        for code, lines, over in cars:
            d = car_names.describe(code)
            self.cars.append({"key": code, "name": d["name"], "lines": lines, "over": over, "maker": d["maker"],
                              "find": f"{d['name']} {code} {d['base'] or ''} {d['maker'] or ''} {d['year'] or ''}"})
        count = {m: sum(c["maker"] == m for c in self.cars) for m in car_names.MAKERS}
        self.makers = [{"key": m, "cars": n} for m, n in count.items() if n]
        self.first = self.makers[0]["key"] if len(self.makers) == 1 else None      # a single maker: nothing to choose there
        self.maker = car_names.maker(current) if current else self.first

        top = frame(self.body, "pn")
        top.pack(fill="x", pady=(0, 10))
        top.grid_columnconfigure(1, weight=1)
        self.back = Btn(top, tr("Back"), self.go_back, "quiet", 44, size=16, pad=18, bg="pn")
        self.back.grid(row=0, column=0, padx=(0, 10))
        self.query = entry(top, "bg", 400)
        self.query.configure(placeholder_text=tr("Search name or chassis"))
        self.query.grid(row=0, column=1, sticky="ew")
        self.query.bind("<KeyRelease>", lambda e: self.search())
        self.query.bind("<Return>", self._enter)
        self.query.bind("<Down>", lambda e: (self.view.focus_set(), self.view._move(1)))
        self.status = Text(self.body, "", 16, "mu", bg="pn", width=852)
        self.status.pack(fill="x", pady=(0, 10))
        self.area = Scroll(self.body, "pn")
        self.area.pack(fill="both", expand=True)
        self.grids = Makers(self.area, self.open), Cars(self.area, self.choose)
        self.bind("<Key>", self._type)
        for g in self.grids:
            g.bind("<Key>", self._type)
            g.bind("<<Reveal>>", lambda e: self.reveal(self.view.over))
        self.view, self.asked = None, ""
        self.button(tr("Cancel"), self.close)
        self.show()
        if current:
            self.after(80, lambda: self.winfo_exists() and self.reveal(next((i for i, c in enumerate(self.view.items) if c["key"] == current), None)))

    def show(self) -> None:
        """The makers, the cars of one of them, or the cars of any maker that match the search."""
        text = self.asked
        if text:
            items = [c for c in self.cars if car_names.matches(text, c["find"])]
            self.status.set(how_many(len(items)) if items else tr("No car matches the search."))
        elif self.maker:
            items = [c for c in self.cars if c["maker"] == self.maker]
            self.status.set(f"{self.maker}  ·  {how_many(len(items))}")
        else:
            items = self.makers
            self.status.set(tr("Choose the maker, or search for the car."))
        view = self.grids[1 if text or self.maker else 0]
        if view is not self.view:
            if self.view:
                self.view.pack_forget()
            view.pack(fill="x")
            self.view = view
        view.set(items, self.current)
        self.back.grid() if text or self.maker != self.first else self.back.grid_remove()
        self.area.top()

    def search(self) -> None:
        text = self.query.get().strip()
        if text != self.asked:
            self.asked = text
            self.show()

    def _type(self, e) -> None:
        """Typing starts the search without a click on its box, which keeps its hint until then."""
        if e.char and e.char.isprintable() and not e.char.isspace() and not e.state & 0x20004:       # not with Ctrl or Alt
            self.query.focus_set()
            self.query.insert("end", e.char)
            self.search()

    def _enter(self, _e) -> str:
        self.search()
        if self.asked and len(self.view.items) == 1:
            self.choose(self.view.items[0]["key"])
        return "break"

    def open(self, maker) -> None:
        self.maker = maker
        self.show()

    def go_back(self) -> None:
        """From a search, to where it started; from the cars, to the makers."""
        if self.asked:
            self.query.delete(0, "end")
            self.asked = ""
        else:
            self.maker = self.first
        self.focus_set()
        self.show()

    def reveal(self, i) -> None:
        if i is None:
            return
        self.update_idletasks()
        canvas, y, tall = self.area._parent_canvas, self.view.place_of(i)[1], self.view.TALL
        total, seen = max(1, self.view.lh), canvas.winfo_height() / self.view.k
        first = canvas.yview()[0] * total
        if y < first or y + tall > first + seen:
            canvas.yview_moveto(max(0, y - (seen - tall) / 2) / total)

    def choose(self, code) -> None:
        def go() -> None:
            self.close()
            self.done(code)
        if self.warn and next(c["over"] for c in self.cars if c["key"] == code):
            self.warn(code, go)
        else:
            go()
