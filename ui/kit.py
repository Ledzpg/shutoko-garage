"""Look and basic widgets of the interface.

Colours are (light, dark) pairs. Buttons, steppers, bars and texts are drawn on small canvases: they are
quicker to create than groups of standard widgets, follow the screen scaling and the light/dark theme,
and can all be used with the keyboard (Tab, Enter/Space, arrows).
"""

from __future__ import annotations

import os
import tkinter as tk
import tkinter.font as tkfont

import customtkinter as ctk
from customtkinter.windows.widgets.appearance_mode import AppearanceModeTracker
from customtkinter.windows.widgets.scaling import ScalingTracker
from PIL import Image, ImageDraw, ImageTk

from utils import i18n, paths

C = {
    "bg": ("#edecea", "#141416"), "pn": ("#ffffff", "#1e1f22"), "rs": ("#e2e1de", "#2c2e32"),
    "hv": ("#d3d2ce", "#3a3d42"), "ln": ("#d6d5d1", "#33363a"), "bd": ("#96958f", "#5b6067"),
    "ink": ("#19191a", "#f3f2ee"), "mu": ("#5a5a58", "#abaeb3"), "ac": ("#c93512", "#ff5a36"),
    "on": ("#ffffff", "#1c0a04"), "up": ("#0b5aa8", "#79bdff"), "wn": ("#8f4a00", "#ffb35c"),
    "no": ("#b3201a", "#ff6b66"),
}

BODY, BOLD, TITLE, NUM = "Bahnschrift", "Bahnschrift SemiBold", "Bahnschrift SemiBold SemiConden", "Bahnschrift SemiCondensed"
_FALLBACK = {BODY: ("Segoe UI", "normal"), BOLD: ("Segoe UI Semibold", "normal"),
             TITLE: ("Segoe UI Semibold", "normal"), NUM: ("Segoe UI", "normal")}
_have_font = None


def face(family: str) -> str:
    global _have_font
    if _have_font is None:
        _have_font = BOLD in tkfont.families()
    return family if _have_font else _FALLBACK.get(family, (family,))[0]


def dark() -> bool:
    return ctk.get_appearance_mode() == "Dark"


def col(name: str) -> str:
    return C[name][1 if dark() else 0] if name in C else name


def num(value: float, digits: int = 2, group: bool = False) -> str:
    """A number written the way the interface language does."""
    text = f"{value:,.{digits}f}" if group else f"{value:.{digits}f}"
    if i18n.language() == "pt_BR":
        text = text.translate(str.maketrans(",.", ".,"))
    return text.replace("-", "−")


# ---------- smooth shapes ----------
_shapes: dict = {}


def shape(w: int, h: int, r: int, fill: str | None, outline: str | None = None, line: int = 1, dash: bool = False):
    """Rounded rectangle as an image (canvas shapes have jagged corners on Windows)."""
    w, h = max(w, 1), max(h, 1)             # a widget can be drawn before it has its real size
    key = (w, h, r, fill, outline, line, dash)
    if key not in _shapes:
        if len(_shapes) > 900:
            _shapes.clear()
        z = 4
        img = Image.new("RGBA", (max(w, 1) * z, max(h, 1) * z), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        r = min(r, w // 2, h // 2)
        d.rounded_rectangle((0, 0, w * z - 1, h * z - 1), r * z, fill=fill, outline=outline, width=line * z)
        if dash and outline:
            for x in range(r, w - r, 8):
                d.rectangle(((x + 4) * z, 0, (x + 8) * z - 1, line * z), fill=fill or (0, 0, 0, 0))
                d.rectangle(((x + 4) * z, (h - line) * z - 1, (x + 8) * z - 1, h * z), fill=fill or (0, 0, 0, 0))
        _shapes[key] = ImageTk.PhotoImage(img.resize((max(w, 1), max(h, 1)), Image.LANCZOS))
    return _shapes[key]


_logos: dict = {}


def maker_logo(maker: str | None, w: int, h: int, color: str):
    """Logo of a car maker in one colour, fitted in w x h, or None when there is no image for it."""
    if not maker:
        return None
    key = (maker, w, h, color)
    if key not in _logos:
        try:
            mask = Image.open(paths.resource("img", "makers", maker.lower() + ".png")).convert("RGBA").getchannel("A")
            mask.thumbnail((w, h), Image.LANCZOS)
            img = Image.new("RGBA", mask.size, color)
            img.putalpha(mask)
            _logos[key] = ImageTk.PhotoImage(img)
        except OSError:
            _logos[key] = None
    return _logos[key]


# ---------- base ----------
class Paint(tk.Canvas):
    """Canvas that redraws itself when its size, the scaling or the theme changes. Sizes are unscaled."""

    def __init__(self, master, width: int = 10, height: int = 10, bg: str = "bg", focusable: bool = False) -> None:
        super().__init__(master, highlightthickness=0, bd=0, takefocus=1 if focusable else 0)
        self.back, self.lw, self.lh = bg, width, height
        self.k = ScalingTracker.get_widget_scaling(self)
        self._pending = None
        self.ring = False
        ScalingTracker.add_widget(self._rescaled, self)
        AppearanceModeTracker.add(self._mode, self)
        tk.Canvas.configure(self, width=self.px(width), height=self.px(height), bg=col(bg))
        self.bind("<Configure>", lambda e: self.redraw())
        if focusable:
            self.bind("<FocusIn>", self._focus_in)
            self.bind("<FocusOut>", self._focus_out)
        self._by_mouse = self._left_by_window = False

    # placing: paddings are scaled like customtkinter does for its own widgets
    def _pad(self, kw):
        for name in ("padx", "pady"):
            if name in kw:
                v = kw[name]
                kw[name] = tuple(self.px(x) for x in v) if isinstance(v, (tuple, list)) else self.px(v)
        return kw

    def grid(self, **kw):
        super().grid(**self._pad(kw))

    def pack(self, **kw):
        super().pack(**self._pad(kw))

    def px(self, v: float) -> int:
        return int(round(v * self.k))

    @property
    def w(self) -> float:
        """Current width, unscaled."""
        real = self.winfo_width()
        return (real if real > 1 else self.px(self.lw)) / self.k

    @property
    def h(self) -> float:
        real = self.winfo_height()
        return (real if real > 1 else self.px(self.lh)) / self.k

    def size(self, width=None, height=None) -> None:
        if width is not None and round(width) != self.lw:
            self.lw = round(width)
            tk.Canvas.configure(self, width=self.px(self.lw))
        if height is not None and round(height) != self.lh:
            self.lh = round(height)
            tk.Canvas.configure(self, height=self.px(self.lh))

    def _rescaled(self, widget_scaling, _window_scaling):
        self.k = widget_scaling
        tk.Canvas.configure(self, width=self.px(self.lw), height=self.px(self.lh))
        self.redraw()

    def _mode(self, _mode):
        tk.Canvas.configure(self, bg=col(self.back))
        self.redraw()

    def _focus_in(self, _e):
        self.ring = not (self._by_mouse or self._left_by_window)
        self._by_mouse = self._left_by_window = False
        self.redraw()

    def _focus_out(self, _e):
        try:                                 # when it is the window that loses it, the mouse may bring it back: no ring then
            self._left_by_window = not self.ring and self.focus_get() is None
        except KeyError:                     # a list of the system, that customtkinter does not know
            self._left_by_window = False
        self.ring = False
        self.redraw()

    def take_focus(self) -> None:
        self._by_mouse = True
        self.focus_set()
        self.after(200, self._mouse_over)    # a window that was behind the others tells it a little later

    def _mouse_over(self) -> None:
        self._by_mouse = False

    def redraw(self) -> None:
        if self._pending is None:
            self._pending = self.after_idle(self._run)

    def _run(self) -> None:
        self._pending = None
        if self.winfo_exists():
            self.delete("all")
            self.draw()

    def draw(self) -> None:
        pass

    def destroy(self) -> None:
        if self._pending is not None:
            self.after_cancel(self._pending)
            self._pending = None
        ScalingTracker.remove_widget(self._rescaled, self)
        AppearanceModeTracker.remove(self._mode)
        super().destroy()

    # drawing helpers, in unscaled units
    def font(self, family: str, size: float):
        return face(family), -max(1, self.px(size))

    def text(self, x, y, text, size=16, color="ink", family=BODY, anchor="w", width=0, justify="left", tags=()):
        return self.create_text(self.px(x), self.px(y), text=text, fill=col(color), font=self.font(family, size),
                                anchor=anchor, width=self.px(width) if width else 0, justify=justify, tags=tags)

    def box(self, x, y, w, h, r=8, fill="rs", outline=None, line=1, dash=False, tags=()):
        img = shape(self.px(w), self.px(h), self.px(r), col(fill) if fill else None,
                    col(outline) if outline else None, max(1, self.px(line)), dash)
        return self.create_image(self.px(x), self.px(y), image=img, anchor="nw", tags=tags)

    def rule(self, x0, y, x1, color="ln"):
        self.create_line(self.px(x0), self.px(y), self.px(x1), self.px(y), fill=col(color))

    def measure(self, text: str, size: float, family=BODY) -> float:
        return tkfont.Font(root=self, font=self.font(family, size)).measure(text) / self.k


class Text(Paint):
    """Paragraph that wraps to the width it gets and adjusts its own height."""

    def __init__(self, master, text="", size=16, color="ink", family=BODY, bg="bg", width=100, lead=0, justify="left"):
        super().__init__(master, width, size + 6, bg)
        self.value, self.fs, self.color, self.family, self.lead, self.justify = text, size, color, family, lead, justify

    def set(self, text=None, color=None) -> None:
        if (text is None or text == self.value) and (color is None or color == self.color):
            return
        self.value = self.value if text is None else text
        self.color = color or self.color
        self.redraw()

    def draw(self) -> None:
        if not self.value:
            self.size(height=1)
            return
        x, anchor = (self.w / 2, "n") if self.justify == "center" else (0, "nw")
        item = self.text(x, 0, self.value, self.fs, self.color, self.family, anchor, width=self.w, justify=self.justify)
        box = self.bbox(item)
        self.size(height=(box[3] - box[1]) / self.k + self.lead)


class Btn(Paint):
    KINDS = {   # fill, fill under the pointer, text, outline
        "primary": ("ink", "mu", "bg", None), "accent": ("ac", "wn", "on", None),
        "raised": ("rs", "hv", "ink", None), "quiet": (None, "rs", "ink", "bd"),
        "ghost": (None, "rs", "mu", None), "plain": (None, "rs", "ink", None),
        "on": ("ink", "mu", "bg", None), "dash": (None, "rs", "ink", "bd"),
    }

    def __init__(self, master, text, command=None, kind="raised", height=44, width=None, size=16, pad=16,
                 bg="bg", align="center", radius=8, family=BOLD, arrow=False) -> None:
        self.label, self.command, self.kind = text, command, kind
        self.fs, self.padx, self.align, self.r, self.family, self.arrow = size, pad, align, radius, family, arrow
        self.enabled, self.over, self.fixed = True, False, width is not None
        super().__init__(master, width or 10, height, bg, focusable=True)
        self._fit()
        self.bind("<Enter>", lambda e: self._hover(True))
        self.bind("<Leave>", lambda e: self._hover(False))
        self.bind("<Button-1>", lambda e: self.take_focus())
        self.bind("<ButtonRelease-1>", self._click)
        for key in ("<Return>", "<space>"):
            self.bind(key, lambda e: self._fire())
        tk.Canvas.configure(self, cursor="hand2")

    def _fit(self) -> None:
        if not self.fixed:
            self.size(width=self.measure(self.label, self.fs, self.family) + 2 * self.padx + (16 if self.arrow else 0))

    def _hover(self, over):
        self.over = over
        self.redraw()

    def _click(self, e):
        if 0 <= e.x < self.winfo_width() and 0 <= e.y < self.winfo_height():
            self._fire()

    def _fire(self):
        if self.enabled and self.command:
            self.command()
        return "break"

    def set(self, text=None, kind=None, enabled=None) -> None:
        if text is not None:
            self.label = text
            self._fit()
        self.kind = kind or self.kind
        if enabled is not None:
            self.enabled = enabled
            tk.Canvas.configure(self, cursor="hand2" if enabled else "")
        self.redraw()

    def draw(self) -> None:
        fill, hover, ink, line = self.KINDS[self.kind]
        if self.over and self.enabled:
            fill = hover
        if not self.enabled:
            ink = "bd"
            fill = "rs" if fill else None
        w, h = self.w, self.h
        if fill or line:
            self.box(0, 0, w, h, self.r, fill, line, dash=self.kind == "dash")
        if self.ring:
            self.box(0, 0, w, h, self.r, None, "up", line=2)
        room = w - 2 * min(self.padx, 10)
        if self.align == "left":
            self.text(self.padx, h / 2, self.label, self.fs, ink, self.family, "w", width=w - self.padx - (26 if self.arrow else 8))
            if self.arrow:
                x, y = w - 17, h / 2
                self.create_line(*(self.px(v) for v in (x - 4, y - 2, x, y + 2, x + 4, y - 2)), fill=col("mu"), width=max(1, self.px(1.5)))
        else:
            self.text(w / 2, h / 2, self.label, self.fs, ink, self.family, "center", width=room, justify="center")


class Tabs(Paint):
    """Row of tabs, or a segmented control when ``segment`` is set. ``column``: segments one over the other, each with ``height``."""

    def __init__(self, master, options, command, segment=False, bg="bg", size=16, height=46, column=False) -> None:
        super().__init__(master, 100, height * len(options) + 6 if column else height, bg, focusable=True)
        self.options, self.command, self.segment, self.fs, self.column = list(options), command, segment, size, column
        self.value, self.over, self.spans = self.options[0][0], None, []
        if not segment:
            self.size(width=sum(self.measure(t, size, BOLD) + 28 for _, t in self.options))
        self.bind("<Button-1>", self._click)
        self.bind("<Motion>", lambda e: self._hover(self._at(e)))
        self.bind("<Leave>", lambda e: self._hover(None))
        for key, step in (("<Left>", -1), ("<Right>", 1), *((("<Up>", -1), ("<Down>", 1)) if column else ())):
            self.bind(key, lambda e, d=step: self._step(d))
        tk.Canvas.configure(self, cursor="hand2")

    def _at(self, e):
        at = (e.y if self.column else e.x) / self.k
        return next((k for k, a, b in self.spans if a <= at < b), None)

    def _hover(self, key):
        if key != self.over:
            self.over = key
            self.redraw()

    def _click(self, e):
        self.take_focus()
        key = self._at(e)
        if key is not None:
            self.choose(key)

    def _step(self, d):
        keys = [k for k, _ in self.options]
        self.choose(keys[(keys.index(self.value) + d) % len(keys)] if self.value in keys else keys[0])

    def choose(self, key, notify=True) -> None:
        """``key``: None leaves every one of them off."""
        if key != self.value:
            self.value = key
            self.redraw()
            if notify:
                self.command(key)

    def draw(self) -> None:
        self.spans, x, w, h = [], 0.0, self.w, self.h
        if self.segment:
            self.box(0, 0, w, h, 10, "rs", "up" if self.ring else None, line=2)
            if self.column:
                each = (h - 6) / len(self.options)
                for i, (key, label) in enumerate(self.options):
                    a = 3 + i * each
                    self.spans.append((key, a, a + each))
                    if key == self.value:
                        self.box(3, a, w - 6, each, 8, "bg")
                    self.text(w / 2, a + each / 2, label, self.fs, "ink" if key in (self.value, self.over) else "mu", BOLD,
                              "center", width=w - 14, justify="center")
                return
            each = (w - 6) / len(self.options)
            for i, (key, label) in enumerate(self.options):
                a = 3 + i * each
                self.spans.append((key, a, a + each))
                if key == self.value:
                    self.box(a, 3, each, h - 6, 8, "bg")
                self.text(a + each / 2, h / 2, label, self.fs, "ink" if key in (self.value, self.over) else "mu", BOLD,
                          "center", width=each - 10, justify="center")
            return
        for key, label in self.options:
            tw = self.measure(label, self.fs, BOLD) + 28
            self.spans.append((key, x, x + tw))
            on = key == self.value
            self.text(x + tw / 2, h / 2, label, self.fs, "ink" if on or key == self.over else "mu", BOLD, "center")
            if on:
                self.create_rectangle(self.px(x), self.px(h - 3), self.px(x + tw), self.px(h), fill=col("ac"), width=0)
                if self.ring:
                    self.box(x, 2, tw, h - 6, 8, None, "up", line=2)
            x += tw


# ---------- values ----------
class Hold:
    """Repeats an action while a button is held down, a little faster each time."""

    def __init__(self, widget) -> None:
        self.widget, self.job = widget, None

    def start(self, action) -> None:
        self.stop()
        self.delay = 400
        self._tick(action)

    def _tick(self, action):
        action()
        self.job = self.widget.after(self.delay, lambda: self._tick(action))
        self.delay = max(35, 110 if self.delay == 400 else int(self.delay * .9))

    def stop(self) -> None:
        if self.job is not None:
            self.widget.after_cancel(self.job)
            self.job = None


class _Typing:
    """Mixin: a small text box over a drawn value, to type it instead of stepping."""

    _box = None

    def open_box(self, x, y, w, h, text, done) -> None:
        self.close_box()
        entry = tk.Entry(self, bd=0, relief="flat", justify="center", font=self.font(TITLE, 18), bg=col("rs"),
                         fg=col("ink"), insertbackground=col("ink"), highlightthickness=max(1, self.px(1.5)),
                         highlightcolor=col("up"), highlightbackground=col("up"))
        entry.insert(0, text)
        entry.select_range(0, "end")
        entry.place(x=self.px(x), y=self.px(y), width=self.px(w), height=self.px(h))
        entry.focus_set()
        self._box = entry

        def finish(keep):
            if self._box is not entry:
                return
            typed = entry.get()
            self.close_box()
            if keep and typed.strip() != text:
                done(typed)

        entry.bind("<Return>", lambda e: finish(True))
        entry.bind("<Tab>", lambda e: finish(True))
        entry.bind("<FocusOut>", lambda e: finish(True))
        entry.bind("<Escape>", lambda e: (finish(False), "break")[1])

    def close_box(self) -> None:
        if self._box is not None:
            box, self._box = self._box, None
            box.destroy()


class Stepper(Paint, _Typing):
    """[-] value [+]. ``on_step(+1/-1)``, ``on_type(text)``; click the value to type it. ``ends``: which of the two still have where to go."""

    def __init__(self, master, on_step, on_type=None, width=152, bg="bg") -> None:
        super().__init__(master, width, 40, bg, focusable=True)
        self.on_step, self.on_type = on_step, on_type
        self.value, self.color, self.enabled, self.over, self.ends = "", "ink", True, 0, (True, True)
        self.hold = Hold(self)
        self.bind("<Button-1>", self._press)
        self.bind("<ButtonRelease-1>", lambda e: self.hold.stop())
        self.bind("<Motion>", lambda e: self._hover(self._zone(e.x)))
        self.bind("<Leave>", lambda e: (self.hold.stop(), self._hover(0)))
        for key, d in (("<Left>", -1), ("<Down>", -1), ("<minus>", -1), ("<Right>", 1), ("<Up>", 1), ("<plus>", 1)):
            self.bind(key, lambda e, d=d: self._key(d))
        self.bind("<Return>", lambda e: self._type())

    def _zone(self, x):
        x /= self.k
        return -1 if x < 44 else 1 if x > self.w - 44 else 0

    def _hover(self, zone):
        tk.Canvas.configure(self, cursor="hand2" if self.enabled and zone else "xterm" if self.enabled and self.on_type else "")
        if zone != self.over:
            self.over = zone
            self.redraw()

    def _press(self, e):
        self.take_focus()
        if not self.enabled:
            return
        zone = self._zone(e.x)
        if zone:
            self.hold.start(lambda: self.on_step(zone))
        else:
            self._type()

    def _key(self, d):
        if self.enabled:
            self.on_step(d)
        return "break"

    def _type(self):
        if self.enabled and self.on_type:
            self.open_box(47, 2, self.w - 94, 36, self.value, self.on_type)

    def set(self, value: str, color="ink", enabled=True, ends=(True, True)) -> None:
        if (value, color, enabled, ends) != (self.value, self.color, self.enabled, self.ends):
            self.value, self.color, self.enabled, self.ends = value, color, enabled, ends
            self.redraw()

    def draw(self) -> None:
        w = self.w
        if self.enabled:
            for x, sign, zone in ((0, "−", -1), (w - 44, "+", 1)):
                more = self.ends[zone > 0]
                self.box(x, 0, 44, 40, 8, "hv" if self.over == zone and more else "rs", "up" if self.ring else None)
                self.text(x + 22, 20, sign, 20, "ink" if more else "bd", BOLD, "center")
        size = 18 if self.measure(self.value, 18, TITLE) <= w - 90 or not self.enabled else 14
        self.text(w / 2, 20, self.value, size, self.color, TITLE, "center")


class Toggle(Btn):
    """On/off button."""

    def __init__(self, master, command, on_text, off_text, width=152, bg="bg") -> None:
        self.texts, self.state_on = (off_text, on_text), False
        super().__init__(master, off_text, command, "quiet", 40, width, 16, bg=bg)

    def show(self, on: bool, changed=False) -> None:
        self.state_on = on
        self.set(self.texts[bool(on)], "accent" if changed and on else "on" if on else "quiet")


class Check(Paint):
    """Check box with its label."""

    def __init__(self, master, text, value=True, command=None, bg="pn", size=15) -> None:
        super().__init__(master, 100, 30, bg, focusable=True)
        self.label, self.value, self.command, self.fs = text, value, command, size
        self.bind("<Button-1>", lambda e: (self.take_focus(), self.flip()))
        self.bind("<space>", lambda e: self.flip())
        tk.Canvas.configure(self, cursor="hand2")

    def flip(self) -> None:
        self.value = not self.value
        self.redraw()
        if self.command:
            self.command()

    def draw(self) -> None:
        self.box(0, 5, 20, 20, 5, "ac" if self.value else None, "up" if self.ring else "ac" if self.value else "bd", line=1.5)
        if self.value:
            self.create_line(*[self.px(v) for v in (5, 15, 9, 19, 15, 11)], fill=col("on"), width=self.px(2.2), joinstyle="round")
        item = self.text(29, 6, self.label, self.fs, "ink", BODY, "nw", width=max(60, self.w - 30))
        self.size(height=max(30, (self.bbox(item)[3]) / self.k + 6))


class Levels(Paint):
    """Part level: one little button per level."""

    def __init__(self, master, top: int, command, width=346, bg="bg") -> None:
        super().__init__(master, width, 40, bg, focusable=True)
        self.top, self.command, self.value, self.saved, self.over = top, command, 0, 0, None
        self.bind("<Button-1>", lambda e: (self.take_focus(), self._pick(self._at(e.x))))
        self.bind("<Motion>", lambda e: self._hover(self._at(e.x)))
        self.bind("<Leave>", lambda e: self._hover(None))
        self.bind("<Left>", lambda e: self._pick(max(0, self.value - 1)))
        self.bind("<Right>", lambda e: self._pick(min(self.top, self.value + 1)))
        tk.Canvas.configure(self, cursor="hand2")

    @property
    def CELL(self):
        return min(34, self.w / (self.top + 1))

    def _at(self, x):
        n = int((x / self.k - (self.w - (self.top + 1) * self.CELL)) // self.CELL)
        return n if 0 <= n <= self.top else None

    def _hover(self, n):
        if n != self.over:
            self.over = n
            self.redraw()

    def _pick(self, n):
        if n is not None and n != self.value:
            self.command(n)

    def set(self, value, saved) -> None:
        if (value, saved) != (self.value, self.saved):
            self.value, self.saved = value, saved
            self.redraw()

    def draw(self) -> None:
        x0 = self.w - (self.top + 1) * self.CELL
        for n in range(self.top + 1):
            on = n == self.value
            changed = on and self.value != self.saved
            fill = "ac" if changed else "ink" if on else "hv" if n == self.over else "rs"
            self.box(x0 + n * self.CELL, 0, self.CELL - 3, 40, 5, fill, "up" if self.ring and on else None, line=2)
            self.text(x0 + n * self.CELL + (self.CELL - 3) / 2, 20, str(n), 15, "on" if changed else "bg" if on else "mu", TITLE, "center")


# ---------- containers ----------
def frame(master, bg="bg", radius=0, **kw) -> ctk.CTkFrame:
    return ctk.CTkFrame(master, fg_color=C[bg], corner_radius=radius, **kw)


def on_width(widget, fit) -> None:
    """``fit(width)``, unscaled, every time the width of ``widget`` changes, to arrange what is in it."""
    seen = [0]

    def changed(_e) -> None:
        width = widget.winfo_width()
        if width > 1 and width != seen[0]:
            seen[0] = width
            fit(width / ScalingTracker.get_widget_scaling(widget))
    widget.bind("<Configure>", changed, add="+")


def line(master, color="ln") -> ctk.CTkFrame:
    f = ctk.CTkFrame(master, fg_color=C[color], corner_radius=0, height=1, width=1)
    return f


def panel(master) -> ctk.CTkFrame:
    """Card with inner padding; put things in ``panel.inside`` using pack."""
    outer = ctk.CTkFrame(master, fg_color=C["pn"], corner_radius=12)
    inside = ctk.CTkFrame(outer, fg_color=C["pn"], corner_radius=0)
    inside.pack(fill="both", expand=True, padx=18, pady=18)
    outer.inside = inside
    return outer


def entry(master, bg="pn", width=140, height=44, size=17, **kw) -> ctk.CTkEntry:
    return ctk.CTkEntry(master, width=width, height=height, corner_radius=8, border_width=1, border_color=C["bd"],
                        fg_color=C[bg], text_color=C["ink"], placeholder_text_color=C["mu"],
                        font=(face(BODY), size), **kw)


class Scroll(ctk.CTkScrollableFrame):
    """Scrollable area whose bar only shows when there is something to scroll."""

    def __init__(self, master, bg="bg") -> None:
        super().__init__(master, fg_color=C[bg], corner_radius=0, scrollbar_button_color=C["hv"],
                         scrollbar_button_hover_color=C["bd"])
        self._parent_canvas.configure(yscrollcommand=self._bar)
        self._shown = True

    def _bar(self, first, last) -> None:
        self._scrollbar.set(first, last)
        need = float(first) > 0.0 or float(last) < 1.0
        if need != self._shown:
            self._shown = need
            if need:
                self._scrollbar.grid()
            else:
                self._scrollbar.grid_remove()

    def top(self) -> None:
        self._parent_canvas.yview_moveto(0)


class Tip:
    """Explanation shown when the pointer rests on a widget."""

    def __init__(self, widget, text) -> None:
        self.widget, self.text, self.job, self.win = widget, text, None, None
        widget.bind("<Enter>", self._later, add="+")
        widget.bind("<Leave>", self.hide, add="+")
        widget.bind("<ButtonPress>", self.hide, add="+")
        widget.bind("<Destroy>", self.hide, add="+")

    def _later(self, _e=None):
        self.hide()
        self.job = self.widget.after(550, self._show)

    def _show(self):
        self.job = None
        text = self.text() if callable(self.text) else self.text
        if not text:
            return
        self.win = tk.Toplevel(self.widget)
        self.win.wm_overrideredirect(True)
        self.win.attributes("-topmost", True)
        k = ScalingTracker.get_widget_scaling(self.widget)
        self.win.configure(bg=col("bd"))
        tk.Label(self.win, text=text, bg=col("rs"), fg=col("ink"), justify="left", wraplength=int(440 * k),
                 font=(face(BODY), -int(15 * k)), padx=int(12 * k), pady=int(10 * k)).pack(padx=1, pady=1)
        self.win.update_idletasks()
        x = min(self.widget.winfo_pointerx() + 14, self.win.winfo_screenwidth() - self.win.winfo_reqwidth() - 8)
        y = self.widget.winfo_pointery() + 18
        if y + self.win.winfo_reqheight() > self.win.winfo_screenheight() - 40:
            y = self.widget.winfo_pointery() - self.win.winfo_reqheight() - 12
        self.win.wm_geometry(f"+{max(x, 0)}+{max(y, 0)}")

    def hide(self, _e=None):
        if self.job is not None:
            try:
                self.widget.after_cancel(self.job)
            except tk.TclError:
                pass
            self.job = None
        if self.win is not None:
            self.win.destroy()
            self.win = None


def popup(anchor, items, width=260) -> None:
    """Menu under a widget. items: (text, command) or None for a separator."""
    root = anchor.winfo_toplevel()
    old = getattr(root, "_popup", None)
    if old is not None and old.winfo_exists():
        old.destroy()
        root._popup = None
        return
    k = ScalingTracker.get_widget_scaling(anchor)
    box = ctk.CTkFrame(root, fg_color=C["rs"], corner_radius=12, border_width=1, border_color=C["bd"], bg_color=C["bg"])
    root._popup = box

    def close(_e=None):
        if box.winfo_exists():
            root.unbind("<Button-1>", binding)
            box.destroy()
        root._popup = None

    def run(command):
        close()
        command()

    buttons = []
    for item in items:
        if item is None:
            line(box, "bd").pack(fill="x", padx=12, pady=4)
            continue
        b = Btn(box, item[0], lambda c=item[1]: run(c), "plain", 42, width - 12, 16, 14, "rs", "left", family=BODY)
        b.KINDS = {**Btn.KINDS, "plain": (None, "hv", "ink", None)}
        b.pack(padx=6, pady=(6 if not buttons else 0, 6 if item is items[-1] else 0))
        b.bind("<Escape>", close)
        b.bind("<Down>", lambda e: (e.widget.tk_focusNext().focus_set(), "break")[1])
        b.bind("<Up>", lambda e: (e.widget.tk_focusPrev().focus_set(), "break")[1])
        buttons.append(b)
    box.update_idletasks()
    x = (anchor.winfo_rootx() - root.winfo_rootx() + anchor.winfo_width()) / k - width
    y = (anchor.winfo_rooty() - root.winfo_rooty() + anchor.winfo_height()) / k + 6
    box.place(x=max(8, x), y=y)
    box.lift()
    if buttons:
        buttons[0].take_focus()

    def outside(e):
        w = e.widget
        while w is not None:
            if w is box or w is anchor:
                return
            w = getattr(w, "master", None)
        close()

    binding = root.bind("<Button-1>", outside, add="+")


class Overlay(ctk.CTkFrame):
    """Dialog drawn inside the window. Add content to ``self.body`` and buttons with ``button()``."""

    def __init__(self, app, title: str, width: int = 620, height: int | None = None) -> None:
        super().__init__(app, fg_color=C["bg"], corner_radius=0)
        self.app, self.previous = app, app.focus_get()
        self.place(x=0, y=0, relwidth=1, relheight=1)
        self.card = ctk.CTkFrame(self, fg_color=C["pn"], corner_radius=16, width=width, height=height or 200,
                                 border_width=1, border_color=C["ln"])
        self.card.place(relx=.5, rely=.5, anchor="center")
        self.card.grid_columnconfigure(0, weight=1, minsize=width)
        if height:
            self.card.grid_propagate(False)
            self.card.grid_rowconfigure(1, weight=1)
        Text(self.card, title, 28, family=TITLE, bg="pn", width=width - 48).grid(row=0, column=0, sticky="ew", padx=24, pady=(24, 10))
        self.body = frame(self.card, "pn")
        self.body.grid(row=1, column=0, sticky="nsew", padx=24)
        self.bar = frame(self.card, "pn")
        self.bar.grid(row=2, column=0, sticky="ew", padx=24, pady=(16, 22))
        self.lift()
        app.overlays.append(self)
        self.grab_set()
        self.focus_set()

    def paragraph(self, text, color="mu", size=16, pady=(0, 10)) -> Text:
        p = Text(self.body, text, size, color, bg="pn")
        p.pack(fill="x", pady=pady)
        return p

    def button(self, text, command, kind="quiet", side="right") -> Btn:
        b = Btn(self.bar, text, command, kind, 46, size=17 if kind in ("accent", "primary") else 16, pad=20, bg="pn", radius=10)
        b.pack(side=side, padx=(10, 0) if side == "right" else (0, 10))
        if kind in ("accent", "primary"):
            b.after(30, lambda: b.winfo_exists() and b.take_focus())
        return b

    def close(self) -> None:
        if self in self.app.overlays:
            self.app.overlays.remove(self)
        try:
            self.grab_release()
        except tk.TclError:
            pass
        self.destroy()
        if self.app.overlays:
            self.app.overlays[-1].grab_set()
        elif self.previous is not None:
            try:
                self.previous.focus_set()
            except (tk.TclError, KeyError):
                pass
