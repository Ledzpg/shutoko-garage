"""The bigger drawn widgets: car list, performance numbers, gear chart and gear rows."""

from __future__ import annotations

import math
import tkinter as tk

from utils.i18n import t, tr

from .fields import ordinal
from .kit import BODY, BOLD, NUM, TITLE, Hold, Paint, _Typing, col, maker_logo, num


class CarList(Paint):
    """Scrolling list of cars. Rows are dicts: key, name, detail, maker, right (text), dot, checked, done (check after the name).

    ``on_move(key, before, after)``: lets the rows be dragged, or moved with Alt and the arrows. ``before`` is the row that
    ends up under the moved one, or None at the end of the list, and ``after`` the one over it."""

    def __init__(self, master, on_pick, checks=False, bg="bg", width=250, on_move=None) -> None:
        super().__init__(master, width, 200, bg, focusable=True)
        self.on_pick, self.checks, self.on_move = on_pick, checks, on_move
        self.grab, self.slot, self._drag_y, self._drag_job = None, None, 0, None      # (row, where the button went down), where it would drop
        self.rows, self.current, self.over, self.spans, self.empty = [], None, None, [], ""
        self.bind("<Button-1>", self._click)
        self.bind("<Motion>", lambda e: self._hover(self._at(e.y)))
        self.bind("<Leave>", lambda e: self._hover(None))
        self.bind("<MouseWheel>", self._wheel)
        for key, d in (("<Up>", -1), ("<Down>", 1), ("<Prior>", -8), ("<Next>", 8)):
            self.bind(key, lambda e, d=d: self._move(d))
        self.bind("<Return>", lambda e: self._choose(self.current))
        self.bind("<space>", lambda e: self._choose(self.current))
        tk.Canvas.configure(self, cursor="hand2", yscrollincrement=1)
        if on_move:
            self.bind("<B1-Motion>", self._drag)
            self.bind("<ButtonRelease-1>", self._drop)
            self.bind("<Alt-Up>", lambda e: self.shift(-1))
            self.bind("<Alt-Down>", lambda e: self.shift(1))
            self.bind("<Escape>", self._let_go)

    # -- moving rows --
    def _drag(self, e) -> None:
        if self.grab is None or (self.slot is None and abs(e.y - self.grab[1]) < 6 * self.k):
            return
        self._drag_y = e.y
        self._aim()
        if self._drag_job is None:
            self._edge()

    def _aim(self) -> None:
        y = self.canvasy(self._drag_y) / self.k
        slot = sum((a + b) / 2 < y for _, a, b in self.spans)
        if slot != self.slot:
            if self.slot is None:
                tk.Canvas.configure(self, cursor="fleur")
            self.slot, self.over = slot, None
            self.redraw()

    def _edge(self) -> None:
        """The list scrolls by itself while the row is held near its top or its end."""
        high, zone = self.winfo_height(), 36 * self.k
        step = -1 if self._drag_y < zone else 1 if self._drag_y > high - zone else 0
        if step and self.yview() != (0.0, 1.0):
            self.yview_scroll(int(step * 9 * self.k), "units")
            self._aim()
        self._drag_job = self.after(20, self._edge)

    def _let_go(self, _e=None):
        """Stop dragging and leave the row where it was."""
        dragging, self.grab, self.slot = self.slot is not None, None, None
        if self._drag_job is not None:
            self.after_cancel(self._drag_job)
            self._drag_job = None
        if dragging:
            tk.Canvas.configure(self, cursor="hand2")
            self.redraw()
            return "break"

    def _drop(self, _e) -> None:
        grab, slot = self.grab, self.slot
        self._let_go()
        if slot is not None:
            self._place(grab[0], slot)

    def shift(self, step) -> str:
        """Move the chosen row up or down."""
        at = next((i for i, r in enumerate(self.rows) if r["key"] == self.current), None)
        if at is not None and 0 <= at + step < len(self.rows):
            self._place(self.current, at + (step if step < 0 else step + 1))
        return "break"

    def _place(self, key, slot) -> None:
        keys = [r["key"] for r in self.rows]
        if key in keys and slot not in (keys.index(key), keys.index(key) + 1):
            self.on_move(key, keys[slot] if slot < len(keys) else None, keys[slot - 1] if slot else None)

    def fill(self, rows, current=None, keep=True) -> None:
        self.rows, self.current = rows, current
        if not keep:
            self.yview_moveto(0)
        self.redraw()

    def update_row(self, key, **values) -> None:
        for row in self.rows:
            if row["key"] == key and any(row.get(k) != v for k, v in values.items()):
                row.update(values)
                self.redraw()

    def select(self, key) -> None:
        self.current = key
        self.redraw()
        self.after_idle(self.reveal)

    def reveal(self) -> None:
        span = next(((a, b) for k, a, b in self.spans if k == self.current), None)
        total = self.spans[-1][2] if self.spans else 0
        if span and total > self.h:
            top = self.canvasy(0) / self.k
            if span[0] < top:
                self.yview_moveto(span[0] / total)
            elif span[1] > top + self.h:
                self.yview_moveto((span[1] - self.h) / total)

    def _at(self, y):
        y = self.canvasy(y) / self.k
        return next((k for k, a, b in self.spans if a <= y < b), None)

    def _hover(self, key):
        if key != self.over:
            self.over = key
            self.redraw()

    def _wheel(self, e):
        if self.yview() != (0.0, 1.0):
            self.yview_scroll(int(-e.delta * .8), "units")
        return "break"

    def _click(self, e):
        self.take_focus()
        key = self._at(e.y)
        self.grab = (key, e.y) if self.on_move and key is not None else None
        self._choose(key)

    def _choose(self, key):
        if key is not None:
            self.current = key
            self.redraw()
            self.on_pick(key)

    def _move(self, d):
        keys = [r["key"] for r in self.rows]
        if keys:
            i = keys.index(self.current) + d if self.current in keys else 0
            self.current = keys[max(0, min(len(keys) - 1, i))]
            self.redraw()
            self.after_idle(self.reveal)
            if not self.checks:
                self.on_pick(self.current)
        return "break"

    def draw(self) -> None:
        y, w = 0.0, self.w
        self.spans = []
        marks = any(maker_logo(r.get("maker"), 10, 10, "#000000") for r in self.rows)
        left = 10 + (30 if self.checks else 0) + (34 if marks else 0)
        for row in self.rows:
            key, on = row["key"], row["key"] == self.current
            right_w = 46 if row.get("right") is not None else 0
            room = w - left - right_w - 18
            name = self.text(left, y + 6, row["name"], 17, "ink", TITLE, "nw", width=room - (24 if row.get("done") else 0))
            y1 = self.bbox(name)[3] / self.k
            if row.get("done"):
                a, b = self.bbox(name)[2] / self.k + 8, y + 17
                self.create_line(*[self.px(v) for v in (a, b, a + 4, b + 4, a + 12, b - 5)], fill=col("up"), width=self.px(2.4))
            detail = self.text(left, y1 + 1, row["detail"], 13, "mu", BODY, "nw", width=room)
            y2 = max(self.bbox(detail)[3] / self.k + 7, y + 46)
            mid = (y + y2) / 2
            if on or key == self.over:
                back = self.box(0, y, w, y2 - y, 8, "rs" if on else "pn" if self.back == "bg" else "bg")
                self.tag_lower(back)
            if on and self.ring:
                self.box(0, y, w, y2 - y, 8, None, "up", line=2)
            if self.checks:
                sel = row.get("checked")
                self.box(10, mid - 10, 20, 20, 5, "ac" if sel else None, "ac" if sel else "bd", line=1.5)
                if sel:
                    self.create_line(*[self.px(v) for v in (15, mid, 19, mid + 4, 25, mid - 4)], fill=col("on"), width=self.px(2.2))
            if marks:
                logo = maker_logo(row.get("maker"), self.px(26), self.px(22), col("ink"))
                if logo:
                    self.create_image(self.px(left - 21), self.px(mid), image=logo)
            if right_w:
                self.text(w - 10, mid, row["right"], 18, "ink", TITLE, "e")
            if row.get("dot"):
                self.create_oval(*[self.px(v) for v in (w - 58, mid - 4, w - 50, mid + 4)], fill=col("ac"), width=0)
            if self.slot is not None and key == self.grab[0]:
                self.box(1, y + 1, w - 2, y2 - y - 2, 8, None, "ac", line=2)
            self.spans.append((key, y, y2 + 2))
            y = y2 + 2
        if self.slot is not None and self.spans:
            at = max(2, self.spans[self.slot][1] - 1 if self.slot < len(self.spans) else y - 2)
            self.create_line(self.px(4), self.px(at), self.px(w - 4), self.px(at), fill=col("ac"), width=max(2, self.px(3)), capstyle="round")
        if not self.rows and self.empty:
            self.text(10, 12, self.empty, 15, "mu", BODY, "nw", width=w - 20)
        tk.Canvas.configure(self, scrollregion=(0, 0, self.px(w), max(self.px(y), self.winfo_height())))


class Tiles(Paint):
    """Speed Metric and the other numbers at the top of a car, with the difference to the saved car or to the suggested gears."""

    def __init__(self, master, bg="bg") -> None:
        super().__init__(master, 520, 92, bg)
        self.items: list = []

    def set(self, items) -> None:
        """items: (label, value, unit, big, difference text, difference colour, value with the suggested gears)"""
        if items != self.items:
            self.items = items
            self.redraw()

    def draw(self) -> None:
        x = 0.0
        for label, value, unit, big, diff, color, new in self.items:
            size = 44 if big else 28
            item = self.text(x, 66, value, size, "ink", TITLE, "sw")
            end = self.bbox(item)[2] / self.k
            self.text(x, 26 - (17 if big else 0), label, 15, "mu", BODY, "w")
            if unit:
                u = self.text(end + 6, 61, unit, 15, "mu", BODY, "sw")
                end = self.bbox(u)[2] / self.k
            at = x
            if new:
                item = self.text(x, 78, "→ " + new, 15, "ink", BODY, "w")
                at = self.bbox(item)[2] / self.k + 8
            if diff:
                self.text(at, 78, diff, 15, color, BOLD, "w")
                end = max(end, at + self.measure(diff, 15, BOLD)) if new else end
            x = max(end, x + self.measure(label, 15)) + 32
        self.size(width=max(40, x - 32))


class GearChart(Paint):
    """Engine speed against road speed, gear by gear. The dashed line is what the save has."""

    def __init__(self, master) -> None:
        super().__init__(master, 300, 232, "bg")
        self.now, self.saved, self.new = [], None, None

    def set(self, now, saved=None, new=None) -> None:
        """new: speeds of the suggested gears, drawn instead of the saved ones"""
        self.now, self.saved, self.new = now, None if new else saved, new
        self.size(height=258 if new else 232)
        self.redraw()

    def _dashed(self, pts, color, on=9, off=6) -> None:
        """Dashes drawn one by one: Windows turns the dashes of thick lines into dots."""
        left, drawing = on, True
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            size, at = math.hypot(x1 - x0, y1 - y0), 0.0
            while at < size:
                step = min(left, size - at)
                if drawing:
                    a, b = at / size, (at + step) / size
                    self.create_line(*[self.px(v) for v in (x0 + (x1 - x0) * a, y0 + (y1 - y0) * a, x0 + (x1 - x0) * b, y0 + (y1 - y0) * b)],
                                     fill=col(color), width=max(1, self.px(2.5)))
                at, left = at + step, left - step
                if left < 1e-6:
                    drawing = not drawing
                    left = on if drawing else off

    @staticmethod
    def _climb(speeds):
        out = []
        for v in speeds:
            if not out or v > out[-1]:
                out.append(v)
        return out

    def draw(self) -> None:
        w, h = self.w, self.h
        self.box(0, 0, w, h, 12, "pn")
        room = w - 32
        if self.saved:
            self.text(w - 16, 24, tr("Dashed: saved gears"), 15, "mu", BODY, "e")
            room -= self.measure(tr("Dashed: saved gears"), 15) + 20
        if self.new:
            x = w - 16
            for label, color, dash in ((tr("Suggested"), "up", True), (tr("Current"), "ink", False)):
                self.text(x, 24, label, 15, color, BOLD, "e")
                x -= self.measure(label, 15, BOLD) + 8
                if dash:
                    self._dashed([(x - 26, 24), (x, 24)], color)
                else:
                    self.create_line(self.px(x - 26), self.px(24), self.px(x), self.px(24), fill=col(color), width=max(1, self.px(2.5)))
                x -= 26 + 22
            room = x - 16
        titles = tr("Engine speed in each gear, up to that gear's top speed"), tr("Engine speed in each gear")
        self.text(16, 24, next((v for v in titles if self.measure(v, 15) <= room), ""), 15, "mu")        # what the lines mean comes first
        x0, x1, top, base = 16, w - 16, 98 if self.new else 72, h - 32
        speeds = self._climb(self.now)
        if not speeds:
            self.text(w / 2, (top + base) / 2, tr("No performance data for this car"), 16, "mu", BODY, "center")
            return
        span = max([420.0] + self.now + (self.saved or []) + (self.new or [])) + 4
        X = lambda v: x0 + (x1 - x0) * v / span
        full = base - top

        def saw(values):
            pts, last = [(X(0), base)], 0
            for v in values:
                if last:
                    pts.append((X(last), base - full * last / v))
                pts.append((X(v), top))
                last = v
            return pts

        flat = lambda pts: [self.px(c) for p in pts for c in p]
        pts = saw(speeds)
        self.create_polygon(*flat(pts + [(X(speeds[-1]), base)]), fill=col("rs"), width=0)
        self.rule(x0, (top + base) / 2, x1)
        self.rule(x0, base, x1)
        self.create_line(*flat([(x0, top), (x1, top)]), fill=col("ac"), width=max(1, self.px(2)))
        if self.saved:
            self.create_line(*flat(saw(self._climb(self.saved))), fill=col("mu"), width=max(1, self.px(1.5)), dash=(5, 4))
        self.create_line(*flat(pts), fill=col("ink"), width=max(1, self.px(2.5)), joinstyle="round")
        if self.new:
            self._dashed(saw(self._climb(self.new)), "up")
        for values, y, color in ((speeds, top - (38 if self.new else 14), "ink"), (self._climb(self.new or []), top - 14, "up")):
            last_x = 1e9
            for v in reversed(values):
                if last_x - X(v) >= 34:
                    self.text(X(v), y, str(int(v)), 16, color, TITLE, "e")
                    last_x = X(v)
        for v in range(0, int(span) + 1, 100):
            if X(v) < x1 - 10:
                self.text(X(v), h - 16, str(v) if v else "0 km/h", 13, "mu")


def about_engine(now) -> str:
    """What the two figures and the lines of the charts mean, one paragraph for each."""
    turbo = now["boost"] is not None
    out = [tr("Game's garage: the number the game shows for this car. It counts the turbo as always full, even at low rpm.") if turbo
           else tr("Game's garage: the number the game shows for this car.")]
    text = [tr("From a standstill: what the engine gives with the throttle floored. It is what the lines draw.")]
    if turbo:
        text.append(tr("The turbo takes time to fill, so the torque peak is usually lower and comes later. In 1st gear it starts empty; in 2nd it is already spinning."))
    if round(now["peak_power"][0]) > now["sheet"]["power"][0]:
        text.append(tr("Here the power passes the garage number because the game's table ends a little before the rev limit."))
    return "\n".join([*out, " ".join(text)])


class EngineChart(Paint):
    """Power or torque of the engine: the figure of the game's garage beside the one of the hardest acceleration, which
    the lines draw (see ``engine_curve.pull``): 1st gear, and in gray 2nd, when a turbo makes it different.
    Point at it to read a value."""

    def __init__(self, master, kind, height=296) -> None:
        super().__init__(master, 300, height, "bg")
        self.kind, self.now, self.saved, self.at = kind, None, None, None
        self.bind("<Motion>", lambda e: self._point(e.x / self.k))
        self.bind("<Leave>", lambda e: self._point(None))

    def _point(self, x) -> None:
        self.at = x
        self.redraw()

    def set(self, now, saved=None) -> None:
        self.now, self.saved = now, saved
        self.redraw()

    def _figure(self, x, name, value, digits, unit, rpm, more, change) -> None:
        self.text(x, 52, name, 14, "ink", BOLD)
        item = self.text(x, 78, num(value, digits), 26, "ink", TITLE)
        item = self.text(self.bbox(item)[2] / self.k + 5, 81, unit, 15, "mu")
        if change and abs(change) >= .5 * 10 ** -digits:
            self.text(self.bbox(item)[2] / self.k + 10, 81, ("+" if change > 0 else "−") + num(abs(change), digits), 15, "up" if change > 0 else "wn", BOLD)
        self.text(x, 103, t("at {rpm} rpm", rpm=num(round(rpm, -2) if more or digits else rpm, 0, True)) + more, 14, "mu")

    def draw(self) -> None:
        w, h, key = self.w, self.h, self.kind
        self.box(0, 0, w, h, 12, "pn")
        self.text(16, 22, tr("Power") if key == "power" else tr("Torque"), 15, "mu")
        if not self.now:
            self.text(w / 2, h / 2, tr("No engine data for this car"), 16, "mu", BODY, "center")
            return
        unit, digits = (tr("PS"), 0) if key == "power" else ("kgfm", 1)
        data, rpms = self.now[key], self.now["rpm"]
        x0, x1, top, base = 50, w - 18, 130, h - 34
        end = max(self.now["redline"], self.saved["redline"] if self.saved else 0)
        peak, peak_rpm, peak_gear = self.now["peak_" + key]
        second, boost = self.now["second"], self.now["boost"]
        high = max(peak, self.saved["peak_" + key][0] if self.saved else 0) * 1.04
        step = next(s for s in (1, 2, 5, 10, 20, 25, 50, 100, 200, 250, 500, 1000) if high / s <= 4)
        X = lambda r: x0 + (x1 - x0) * r / end
        Y = lambda v: base - (base - top) * v / high

        shown, shown_rpm, more = peak, peak_rpm, t(", in {gear}", gear=ordinal(peak_gear)) if second else ""     # the peak, or the value under the pointer
        if self.at is not None and X(rpms[0]) <= self.at <= X(rpms[-1]):
            i = min(range(len(rpms)), key=lambda n: abs(X(rpms[n]) - self.at))
            shown, shown_rpm = data[i], rpms[i]
            more = t(", turbo at {v} bar", v=num(boost[i], 2)) if boost else ""
        sheet, sheet_rpm = self.now["sheet"][key]
        before = self.saved and (self.saved["sheet"][key][0], self.saved["peak_" + key][0])
        self._figure(16, tr("Game's garage"), sheet, 0, unit, sheet_rpm, "", before and sheet - before[0])
        self._figure(max(160, w * .42), tr("From a standstill"), shown, digits, unit, shown_rpm, more, before and shown_rpm == peak_rpm and peak - before[1])

        v = 0
        while v <= high:
            self.rule(x0, Y(v), x1)
            self.text(x0 - 8, Y(v), num(v, 0), 13, "mu", BODY, "e")
            v += step
        for r in range(0, int(end) + 1, 2000):
            self.text(min(X(r), w - 32), h - 17, num(r, 0, True) if r else "0 rpm", 13, "mu", BODY, "w" if not r else "center")
        flat = lambda src, values: [self.px(c) for r, q in zip(src["rpm"], values) for c in (X(r), Y(q))]
        self.create_polygon(self.px(X(rpms[0])), self.px(base), *flat(self.now, data), self.px(X(rpms[-1])), self.px(base), fill=col("rs"), width=0)
        if second:
            self.create_line(*flat(second, second[key]), fill=col("mu"), width=max(1, self.px(2)), joinstyle="round")
            x = w - 16
            for name, color, size in ((tr("2nd gear"), "mu", 2), (tr("1st gear"), "ink", 2.5)):
                item = self.text(x, 22, name, 14, color, BODY, "e")
                x = self.bbox(item)[0] / self.k - 8
                self.create_line(self.px(x - 20), self.px(22), self.px(x), self.px(22), fill=col(color), width=max(1, self.px(size)))
                x -= 36
        if self.saved:
            self.create_line(*flat(self.saved, self.saved[key]), fill=col("mu"), width=max(1, self.px(1.5)), dash=(5, 4))
        self.create_line(self.px(X(self.now["redline"])), self.px(top), self.px(X(self.now["redline"])), self.px(base), fill=col("ac"), width=max(1, self.px(2)))
        self.create_line(*flat(self.now, data), fill=col("ink"), width=max(1, self.px(2.5)), joinstyle="round")
        if shown_rpm != peak_rpm:
            self.create_line(self.px(X(shown_rpm)), self.px(top), self.px(X(shown_rpm)), self.px(base), fill=col("bd"))
        x, y, r = X(shown_rpm), Y(shown), 5
        self.create_oval(*[self.px(c) for c in (x - r, y - r, x + r, y + r)], fill=col("ink"), outline=col("pn"), width=max(1, self.px(2)))


class GearRow(Paint, _Typing):
    """Name, [-], bar with the recommended band, [+], ratio and top speed of one gear."""

    def __init__(self, master, name, lo, hi, on_change) -> None:
        super().__init__(master, 300, 47, "bg", focusable=True)
        self.name, self.lo, self.hi, self.on_change = name, lo, hi, on_change
        self.value, self.band, self.speed, self.changed, self.over, self.drag = lo, None, "", False, None, False
        self.compare, self.new, self.new_speed = False, None, ""
        self.hold = Hold(self)
        self.bind("<Button-1>", self._press)
        self.bind("<B1-Motion>", lambda e: self.drag and self._to(e.x))
        self.bind("<ButtonRelease-1>", self._release)
        self.bind("<Motion>", lambda e: self._hover(self._zone(e.x)))
        self.bind("<Leave>", lambda e: (self.hold.stop(), self._hover(None)))
        for key, d in (("<Left>", -.01), ("<Down>", -.01), ("<Right>", .01), ("<Up>", .01), ("<minus>", -.01), ("<plus>", .01)):
            self.bind(key, lambda e, d=d: (self._step(d), "break")[1])
        self.bind("<Return>", lambda e: self._type())

    EXTRA = 176                     # room for the suggested ratio and speed

    def set(self, value, band, speed, changed, compare=False, new=None, new_speed="") -> None:
        """compare: leave room for the suggestion; new: the suggested ratio, or None when there is none for this row"""
        state = (value, band, speed, changed, compare, new, new_speed)
        if state != (self.value, self.band, self.speed, self.changed, self.compare, self.new, self.new_speed):
            self.value, self.band, self.speed, self.changed, self.compare, self.new, self.new_speed = state
            self.redraw()

    @property
    def right(self):
        """Where the columns of the current gears end."""
        return self.w - (self.EXTRA if self.compare else 0)

    @property
    def _bar(self):
        return 122, self.right - 204

    def _zone(self, x):
        x, w = x / self.k, self.right
        if 56 <= x < 100:
            return "-"
        if w - 194 <= x < w - 150:
            return "+"
        if self._bar[0] - 8 <= x <= self._bar[1] + 8:
            return "bar"
        return "value" if w - 146 <= x < w - 82 else None

    def _hover(self, zone):
        tk.Canvas.configure(self, cursor={"value": "xterm", None: ""}.get(zone, "hand2"))
        if zone != self.over:
            self.over = zone
            self.redraw()

    def _press(self, e):
        self.take_focus()
        zone = self._zone(e.x)
        if zone in ("-", "+"):
            self.hold.start(lambda: self._step(-.01 if zone == "-" else .01))
        elif zone == "bar":
            self.drag = True
            self._to(e.x)
        elif zone == "value":
            self._type()

    def _release(self, _e):
        self.hold.stop()
        self.drag = False

    def _step(self, d):
        self.change(self.value + d)

    def _to(self, x):
        a, b = self._bar
        self.change(self.lo + (self.hi - self.lo) * max(0, min(1, (x / self.k - a) / (b - a))), 2)

    def change(self, value, digits=3):
        value = round(min(max(value, self.lo), self.hi), digits)
        if value != self.value:
            self.on_change(value)

    def _type(self):
        from .fields import parse_number

        def done(text):
            try:
                self.change(parse_number(text))
            except ValueError:
                self.bell()
        self.open_box(self.right - 150, 5, 70, 36, num(self.value, 3), done)

    @property
    def outside(self):
        return bool(self.band) and not self.band[0] - .005 <= self.value <= self.band[1] + .005

    def draw(self) -> None:
        w = self.right
        self.text(0, 22, self.name, 16 if self.measure(self.name, 16, BOLD) <= 52 else 14, "ink", BOLD)
        for x, sign in ((56, "−"), (w - 194, "+")):
            key = "-" if sign == "−" else "+"
            self.box(x, 3, 44, 40, 8, "hv" if self.over == key else "rs", "up" if self.ring else None)
            self.text(x + 22, 23, sign, 20, "ink", BOLD, "center")
        a, b = self._bar
        X = lambda v: a + (b - a) * max(0, min(1, (v - self.lo) / (self.hi - self.lo)))
        self.box(a, 21, b - a, 4, 2, "ln")
        if self.band:
            self.box(X(self.band[0]), 19, max(4, X(self.band[1]) - X(self.band[0])), 8, 4, "bd")
        color = "wn" if self.outside else "ac" if self.changed else "ink"
        moved = self.new is not None and round(self.new, 3) != round(self.value, 3)
        if moved:
            self.box(X(self.new) - 4, 12, 8, 22, 3, "bg", "up", 2)
        self.box(X(self.value) - 4, 12, 8, 22, 3, color)
        self.text(w - 84, 23, num(self.value, 3), 18, color, TITLE, "e")
        if self.speed:
            self.text(w, 23, self.speed, 16, "mu", BODY, "e")
        if self.compare:
            self.box(w + 18, 0, self.EXTRA - 18, 47, 0, "pn")
            if self.new is not None:
                self.text(self.w - 94, 23, num(self.new, 3), 18, "up" if moved else "mu", TITLE, "e")
                self.text(self.w - 12, 23, self.new_speed, 16, "up" if self.new_speed != self.speed else "mu", BODY, "e")
            else:
                self.text(self.w - 94, 23, "–", 18, "mu", TITLE, "e")
        self.rule(0, 46, self.w)


class GearHead(Paint):
    """Titles of the current and suggested columns."""

    def __init__(self, master) -> None:
        super().__init__(master, 300, 56, "bg")

    def draw(self) -> None:
        w = self.w - GearRow.EXTRA
        self.box(w + 18, 0, GearRow.EXTRA - 18, 64, 12, "pn")
        for right, title, color in ((w, tr("Current"), "ink"), (self.w - 12, tr("Suggested"), "up")):
            left = right - 82 - max(self.measure(tr("Ratio"), 14), self.measure("0.000", 18, TITLE))
            self.text((left + right) / 2, 16, title, 17, color, TITLE, "center")
            self.text(right - 82, 40, tr("Ratio"), 14, "mu", BODY, "e")
            self.text(right, 40, tr("Speed"), 14, "mu", BODY, "e")
        self.rule(0, 55, self.w)


class Compare(Paint):
    """Before/after bars for the gear search."""

    def __init__(self, master) -> None:
        super().__init__(master, 200, 10, "pn")
        self.items: list = []

    def set(self, items) -> None:
        """items: (label, before, after, digits, difference text, colour)"""
        self.items = items
        self.size(height=max(1, 82 * len(items)))
        self.redraw()

    def draw(self) -> None:
        w = self.w
        for i, (label, before, after, digits, diff, color) in enumerate(self.items):
            y = i * 82 + 10
            self.text(0, y, label, 15)
            self.text(w, y, diff, 15, color, BOLD, "e")
            top = max(before, after, 1e-9)
            for j, (v, fill, ink, fam) in enumerate(((before, "bd", "mu", BODY), (after, "ink", "ink", BOLD))):
                yy = y + 25 + j * 21
                self.box(0, yy - 4, max(4, (w - 66) * v / top), 8, 3, fill)
                self.text(w, yy, num(v, digits), 15, ink, fam, "e")


class Plate(Paint):
    """The licence plate, in the colors of its kind of car and use."""

    # (kei car, business, backlit): background, characters
    LOOKS = {(0, 0, 0): ("#f4f5f1", "#0b5a3a"), (0, 1, 0): ("#0a4a2a", "#f4f5f1"), (0, 0, 1): ("#5a5a5c", "#1ff0e6"),
             (0, 1, 1): ("#0a3a24", "#9ffaf0"), (1, 0, 0): ("#f2c614", "#17170f"), (1, 1, 0): ("#1c1c1a", "#f2c614"),
             (1, 0, 1): ("#5a5a5c", "#1ff0e6")}
    JAPANESE = "Yu Gothic UI"

    def __init__(self, master) -> None:
        super().__init__(master, 340, 172, "bg")
        self.now = None

    def fit(self, width) -> None:
        self.size(width=width, height=width * 172 / 340)
        self.redraw()

    def set(self, place, letter, top, number, look) -> None:
        self.now = place, letter, top, number, look
        self.redraw()

    def _japanese(self, x, y, text, size, color, anchor) -> None:
        s = self.lw / 340
        self.create_text(self.px(x * s), self.px(y * s), text=text, fill=color, font=(self.JAPANESE, -self.px(size * s), "bold"), anchor=anchor)

    def draw(self) -> None:
        if self.now is None:
            return
        place, letter, top, number, look = self.now
        back, ink = self.LOOKS.get(look, self.LOOKS[0, 0, 0])
        s = self.lw / 340                        # drawn for a width of 340
        self.box(0, 0, self.lw, self.lh - 1, 13 * s, back, "bd", line=1)
        self.box(5 * s, 5 * s, 330 * s, 161 * s, 9 * s, None, ink, line=1)
        self._japanese(164, 36, place, 36, ink, "e")
        self.text(178 * s, 37 * s, top, 42 * s, ink, TITLE, "w")
        self._japanese(38, 112, letter, 40, ink, "center")
        for i, c in enumerate(number):               # every character in its own place, like on the plate
            self.text((92, 150, 197, 244, 302)[i] * s, 112 * s, c, (40 if c == "・" else 92) * s, ink, TITLE, "center")


class Reels(Paint):
    """Characters changed one by one: arrows, wheel or typing. Only what the game accepts comes up."""

    CELL, H = 38, 84

    def __init__(self, master, command) -> None:
        super().__init__(master, 10, self.H, "bg", focusable=True)
        self.command, self.values, self.choices, self.at, self.over = command, (), (), 0, None
        self.write = str
        self.bind("<Button-1>", self._click)
        self.bind("<Motion>", lambda e: self._hover(self._zone(e)))
        self.bind("<Leave>", lambda e: self._hover(None))
        self.bind("<MouseWheel>", self._wheel)
        self.bind("<Key>", self._key)
        for key, move in (("<Left>", -1), ("<Right>", 1)):
            self.bind(key, lambda e, d=move: self._go(self.at + d))
        self.bind("<Up>", lambda e: self._turn(self.at, 1))
        self.bind("<Down>", lambda e: self._turn(self.at, -1))
        tk.Canvas.configure(self, cursor="hand2")

    def set(self, values, choices, write) -> None:
        self.values, self.choices, self.write = tuple(values), choices, write
        self.size(width=len(values) * (self.CELL + 4) - 4)
        self.redraw()

    def cells(self, width) -> None:
        """Another width for each character."""
        self.CELL = width
        self.size(width=max(10, len(self.values) * (width + 4) - 4))
        self.redraw()

    def _zone(self, e):
        i = int(e.x / self.k / (self.CELL + 4))
        y = e.y / self.k
        return (i, 1 if y < 22 else -1 if y > self.H - 22 else 0) if 0 <= i < len(self.values) else None

    def _hover(self, zone) -> None:
        if zone != self.over:
            self.over = zone
            self.redraw()

    def _go(self, i):
        self.at = max(0, min(len(self.values) - 1, i))
        self.redraw()
        return "break"

    def _click(self, e) -> None:
        self.focus_set()
        zone = self._zone(e)
        if zone:
            self._go(zone[0])
            if zone[1]:
                self._turn(*zone)

    def _wheel(self, e):
        zone = self._zone(e)
        if zone is None or self.focus_get() is not self:
            return None                              # the page scrolls instead
        self._go(zone[0])
        return self._turn(zone[0], 1 if e.delta > 0 else -1)

    def _turn(self, i, d):
        allowed = self.choices[i]
        if len(allowed) > 1 or self.values[i] not in allowed:
            k = (allowed.index(self.values[i]) + d) % len(allowed) if self.values[i] in allowed else 0
            self.command(i, allowed[k])
        return "break"

    def _key(self, e):
        c = {".": "・", "-": "・"}.get(e.char, e.char.upper())
        if not c.strip():
            return None
        found = next((v for v in self.choices[self.at] if self.write(v) == c), None)
        if found is None:
            self.bell()
            return "break"
        if found != self.values[self.at]:
            self.command(self.at, found)
        self._go(self.at + 1)
        return "break"

    def draw(self) -> None:
        for i, v in enumerate(self.values):
            x, y = i * (self.CELL + 4), 22
            free = len(self.choices[i]) > 1 or v not in self.choices[i]
            on = self.ring and i == self.at
            self.box(x, 0, self.CELL, self.H, 8, "rs", "up" if on else None, line=2)
            for d, cy in ((1, 12), (-1, self.H - 12)):
                if free:
                    lit = "ink" if self.over == (i, d) else "mu"
                    cx, s = x + self.CELL / 2, 5
                    self.create_polygon(*(self.px(p) for p in (cx - s, cy + s * .5 * d, cx + s, cy + s * .5 * d, cx, cy - s * .6 * d)), fill=col(lit))
            self.text(x + self.CELL / 2, self.H / 2, self.write(v), 28, "ink" if v in self.choices[i] else "wn", TITLE, "center")

    def _focus_in(self, _e) -> None:
        self.ring = True
        self.redraw()


__all__ = ["CarList", "Tiles", "GearChart", "EngineChart", "GearRow", "Compare", "Plate", "Reels", "NUM", "ordinal", "t"]
