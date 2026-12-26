"""Cars of the game: picture and spec sheet of each one, and the way to get it."""

from __future__ import annotations

from PIL import Image, ImageTk

from utils import car_colors, car_names, car_photos, car_specs, engine_curve
from utils.car_catalog import CAR_CODES
from utils.i18n import t, tr
from utils.save_file import SaveError

from .garage import Logo
from .kit import BODY, BOLD, TITLE, Btn, Paint, Scroll, Tabs, Text, Tip, col, entry, frame, line, maker_logo, num, on_width
from .paint_picker import PaintPicker
from .widgets import CarList, EngineChart, about_engine

CROP = (15, 14, 371, 245)           # the part of the thumbnails that has cars in it


class Photo(Paint):
    def __init__(self, master, width=440) -> None:
        super().__init__(master, width, round((width - 24) * (CROP[3] - CROP[1]) / (CROP[2] - CROP[0])) + 24, "bg")
        self.code, self.kept = None, {}

    def set(self, code) -> None:
        self.code = code
        self.redraw()

    def draw(self) -> None:
        self.box(0, 0, self.lw, self.lh, 12, "pn")
        size = self.px(self.lw - 24), self.px(self.lh - 24)
        key = self.code, size
        if key not in self.kept:
            if len(self.kept) > 40:
                self.kept.clear()
            path, img = car_photos.path(self.code) if self.code else None, None
            if path:
                try:
                    with Image.open(path) as im:
                        img = ImageTk.PhotoImage(im.convert("RGBA").crop(CROP).resize(size, Image.LANCZOS))
                except OSError:
                    img = None
            self.kept[key] = img
        if self.kept[key]:
            self.create_image(self.px(12), self.px(12), image=self.kept[key], anchor="nw")
        else:
            self.text(self.lw / 2, self.lh / 2, tr("No picture for this car"), 16, "mu", BODY, "center")


class Specs(Paint):
    """Title and rows of label and value."""

    def __init__(self, master, title) -> None:
        super().__init__(master, 300, 100, "bg")
        self.title, self.rows = title, []

    def set(self, rows) -> None:
        self.rows = rows
        self.redraw()

    def draw(self) -> None:
        w = self.w
        self.text(0, 14, self.title, 21, "ink", TITLE)
        self.rule(0, 34, w, "bd")
        y = 35.0
        for label, value in self.rows:
            left = self.measure(label, 16) + 16
            wide = self.measure(value, 16, BOLD) > w - left
            a = self.text(w, y + (30 if wide else 9), value, 16, "ink", BOLD, "ne", width=w if wide else 0, justify="right")
            self.text(0, y + 9, label, 16, "mu", BODY, "nw")
            y = self.bbox(a)[3] / self.k + 9
            self.rule(0, y, w)
            y += 1
        self.size(height=y + 2)


class MakerButton(Paint):
    def __init__(self, master, maker, command) -> None:
        super().__init__(master, 52, 42, "bg", focusable=True)
        self.maker, self.on, self.over = maker, False, False
        self.bind("<Button-1>", lambda e: (self.take_focus(), command(maker)))
        for key in ("<Return>", "<space>"):
            self.bind(key, lambda e: command(maker))
        self.bind("<Enter>", lambda e: self._hover(True))
        self.bind("<Leave>", lambda e: self._hover(False))
        Paint.configure(self, cursor="hand2")
        Tip(self, maker)

    def _hover(self, over) -> None:
        self.over = over
        self.redraw()

    def show(self, on) -> None:
        if on != self.on:
            self.on = on
            self.redraw()

    def draw(self) -> None:
        self.box(0, 0, self.w, 42, 8, "rs" if self.on or self.over else None, "up" if self.ring else "ink" if self.on else "ln")
        img = maker_logo(self.maker, self.px(27), self.px(24), col("ink"))
        if img:
            self.create_image(self.px(self.w / 2), self.px(21), image=img)
        else:
            self.text(self.w / 2, 21, self.maker[:3], 13, "ink", BOLD, "center")


def rows_of(code: str) -> tuple:
    """The four groups of the sheet, already written for the screen."""
    s, S = car_specs.get(code), car_specs
    whole = lambda v: num(v, 0, True)
    pick = lambda table, i: tr(table[i]) if i in (table if isinstance(table, dict) else range(len(table))) else "–"
    center = S.CENTER.get(s.get("center"))
    front = round(s["front"] / s["weight"] * 100)
    return (
        [(tr("Code"), s["engine"].removeprefix("E_").replace("_", "-")), (tr("Layout"), pick(S.ENGINE, s["kind"])), (tr("Intake"), tr("Turbo") if s["turbo"] else tr("Naturally aspirated")),
         (tr("Displacement"), whole(s["cc"]) + " cm³"),
         (tr("Power"), t("{v} PS at {rpm} rpm", v=whole(s["ps"]), rpm=whole(s["ps_rpm"]))),
         (tr("Torque"), t("{v} kgfm at {rpm} rpm", v=num(s["kgm"], 1), rpm=whole(s["kgm_rpm"]))),
         (tr("Weight per PS"), num(s["weight"] / s["ps"], 1) + " kg")],
        [(tr("Drive"), pick(S.DRIVE, s["drive"]) + (f", {center}" if center else "")), (tr("Number of gears"), str(len(s["gears"]))),
         (tr("Ratios"), "   ".join(num(g, 3) for g in s["gears"])), (tr("Final"), num(s["final"], 3)), (tr("Reverse"), num(s["reverse"], 3))],
        [(tr("Weight"), whole(s["weight"]) + " kg"), (tr("Front and rear"), t("{a}% and {b}%", a=front, b=100 - front)),
         (tr("Length, width, height"), f"{whole(s['length'])} × {whole(s['width'])} × {whole(s['height'])} mm"),
         (tr("Wheelbase"), whole(s["wheelbase"]) + " mm"), (tr("Ground clearance"), whole(s["clearance"]) + " mm")],
        [(tr("Front suspension"), pick(S.FRONT_SUSPENSION, s["fs"])), (tr("Rear suspension"), pick(S.REAR_SUSPENSION, s["rs"])),
         (tr("Front tires"), s["front_tire"]), (tr("Rear tires"), s["rear_tire"]), (tr("Drag (Cd)"), num(s["cd"], 2))])


class Catalog:
    def __init__(self, app, master) -> None:
        self.app, self.code, self.maker = app, None, None
        self.cars = []
        for code in CAR_CODES:
            d = car_names.describe(code)
            kind = "stock" if car_names.base_of(code) == code else "rival"
            origin = str(d["year"]) if d["year"] else t("based on {name}", name=d["base"]) if d["base"] else ""
            self.cars.append({"key": code, "name": d["name"], "detail": code + (", " + origin if origin else ""), "maker": d["maker"], "kind": kind,
                              "find": f"{d['name']} {code} {d['base'] or ''} {d['maker'] or ''} {d['year'] or ''}".lower()})
        self.cars.sort(key=lambda r: (r["maker"] or "~", r["kind"] == "rival", r["name"].lower()))
        f = self.frame = frame(master)
        f.grid_columnconfigure(2, weight=1)
        f.grid_rowconfigure(0, weight=1)
        side = frame(f)
        side.grid(row=0, column=0, sticky="nsew", padx=12, pady=(14, 12))
        side.grid_rowconfigure(4, weight=1)
        side.grid_columnconfigure(0, weight=1)
        self.count = Text(side, "", 15, "mu", width=280)
        self.count.grid(row=0, column=0, sticky="ew", padx=8, pady=(0, 8))
        self.query = entry(side, width=280)
        self.query.configure(placeholder_text=tr("Search name or chassis"))
        self.query.grid(row=1, column=0, sticky="ew")
        self.query.bind("<KeyRelease>", lambda e: self.fill())
        self.kind = Tabs(side, (("all", tr("All")), ("stock", tr("Production")), ("rival", tr("Rivals"))), lambda k: self.fill(), True, size=15, height=44)
        self.kind.grid(row=2, column=0, sticky="ew", pady=8)
        grid = frame(side)
        grid.grid(row=3, column=0, sticky="ew", pady=(0, 8))
        self.makers = {}
        for i, maker in enumerate(car_names.MAKERS):
            grid.grid_columnconfigure(i % 5, weight=1, uniform="m")
            b = self.makers[maker] = MakerButton(grid, maker, self.filter)
            b.grid(row=i // 5, column=i % 5, sticky="ew", padx=2, pady=2)
        self.list = CarList(side, self.open, width=280)
        self.list.empty = tr("No car matches the search.")
        self.list.grid(row=4, column=0, sticky="nsew")
        line(f).grid(row=0, column=1, sticky="ns")

        self.scroll = Scroll(f)
        self.scroll.grid(row=0, column=2, sticky="nsew", padx=(30, 8))
        self.scroll.grid_columnconfigure(0, weight=1)
        page = frame(self.scroll)
        page.grid(row=0, column=0, sticky="new", padx=(0, 14), pady=(20, 30))
        page.grid_columnconfigure((0, 1), weight=1, uniform="c")
        top = frame(page)
        top.grid(row=0, column=0, columnspan=2, sticky="ew")
        top.grid_columnconfigure(1, weight=1)
        self.photo = Photo(top)
        self.photo.grid(row=0, column=0, sticky="w")
        info = frame(top)
        info.grid(row=0, column=1, sticky="ew", padx=(32, 0))
        brand = frame(info)
        brand.pack(fill="x")
        self.logo = Logo(brand, 60, 46)
        self.logo.pack(side="left")
        self.brand = Text(brand, "", 18, "mu")
        self.brand.pack(side="left", padx=(14, 0), fill="x", expand=True)
        self.name = Text(info, "", 36, family=TITLE)
        self.name.pack(fill="x", pady=(8, 0))
        self.sub = Text(info, "", 16, "mu")
        self.sub.pack(fill="x", pady=(2, 0))
        self.price = Text(info, "", 24, family=TITLE)
        self.price.pack(fill="x", pady=(12, 0))
        bar = frame(info)
        bar.pack(fill="x", pady=(14, 0))
        self.add = Btn(bar, tr("Add to the garage"), self.to_garage, "primary", 46, radius=10)
        self.shop = Btn(bar, "", self.to_shop, "quiet", 46, radius=10)
        self.bar, self.beside = bar, None
        on_width(bar, self._fit_buttons)
        self._fit_buttons(900)
        self.own = Text(info, "", 15, "mu")
        self.own.pack(fill="x", pady=(10, 0))
        paint = frame(page)
        paint.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(26, 0))
        Text(paint, tr("Color"), 21, family=TITLE).pack(fill="x", pady=(0, 6))
        line(paint, "bd").pack(fill="x", pady=(0, 14))
        self.paints: dict = {}                       # what was chosen for each car, while the program is open
        self.paint = PaintPicker(app, paint, lambda choice: self.paints.update({self.code: choice}), wide=True)
        self.paint.frame.pack(fill="x")
        self.charts = [EngineChart(page, kind) for kind in ("power", "torque")]
        for i, c in enumerate(self.charts):
            c.grid(row=2, column=i, sticky="ew", padx=(0, 20) if i == 0 else (20, 0), pady=(26, 0))
        self.groups = []
        for i, title in enumerate(("Engine", "Gearbox and drive", "Chassis", "Suspension, tires and air")):
            g = Specs(page, tr(title))
            g.grid(row=4 + i // 2, column=i % 2, sticky="new", padx=(0, 20) if i % 2 == 0 else (20, 0), pady=(26, 0))
            self.groups.append(g)
        self.about = Text(page, "", 15, "mu")
        self.about.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(8, 0))
        Text(page, tr("Original car, without parts. Data from the game's files. Pictures © Genki, obtained from txr25info, by ddm999."), 14, "mu").grid(
            row=6, column=0, columnspan=2, sticky="ew", pady=(18, 0))
        self.fill()

    def _fit_buttons(self, width) -> None:
        """Side by side, or one over the other when the longest text does not fit."""
        beside = width >= self.add.lw + 10 + self.shop.measure(tr("Unlock in the dealership"), self.shop.fs, BOLD) + 32
        if beside != self.beside:
            self.beside = beside
            self.add.pack_forget()
            self.shop.pack_forget()
            self.add.pack(side="left" if beside else "top", anchor="w")
            self.shop.pack(side="left" if beside else "top", anchor="w", padx=(10 if beside else 0, 0), pady=(0 if beside else 8, 0))

    def filter(self, maker) -> None:
        self.maker = None if maker == self.maker else maker
        for name, b in self.makers.items():
            b.show(name == self.maker)
        self.fill()

    def fill(self) -> None:
        rows = [r for r in self.cars if (self.maker is None or r["maker"] == self.maker)
                and self.kind.value in ("all", r["kind"]) and car_names.matches(self.query.get(), r["find"])]
        self.list.fill(rows, self.code, keep=False)
        self.count.set(t("{n} car(s)", n=len(rows)))

    def show(self, code=None) -> None:
        """Called when the screen is opened."""
        if code and code in CAR_CODES:
            if self.query.get():                     # emptying an empty box would lose its hint
                self.query.delete(0, "end")
            self.kind.choose("all", False)
            self.maker = None
            for b in self.makers.values():
                b.show(False)
            self.fill()
        self.open(code if code in CAR_CODES else self.code or self.cars[0]["key"])
        self.list.select(self.code)

    def open(self, code) -> None:
        moved = code != self.code
        self.code = self.list.current = code
        d, s = car_names.describe(code), car_specs.get(code)
        self.photo.set(code)
        self.logo.set(d["maker"])
        self.brand.set(d["maker"] or "")
        self.name.set(d["name"])
        body = tr(car_specs.BODY[s["body"]]) if s and "body" in s else None
        origin = str(d["year"]) if d["year"] else t("rival's car, based on {name}", name=d["base"]) if d["base"] else None
        self.sub.set(", ".join(x for x in (code, origin, body) if x))
        self.price.set(t("{v} CP in the dealership", v=num(s["price"], 0, True)) if s else "")
        for g, rows in zip(self.groups, rows_of(code) if s else ((), (), (), ())):
            g.set(rows)
        self.paint.set(code, self.paints.get(code) or car_colors.first_choice(code))
        engine = engine_curve.pull(code)
        for c in self.charts:
            c.set(engine)
        self.about.set(about_engine(engine) if engine else "")
        self.refresh()
        if moved:
            self.scroll.top()

    def refresh(self) -> None:
        save = self.app.save
        for b in (self.add, self.shop):
            b.set(enabled=save is not None)
        if save is None or self.code is None:
            self.shop.set(tr("Unlock in the dealership"))
            self.own.set(tr("Open a save to add cars."))
            return
        locked = bool(save._missing("CanBoughtCarNameIds_0", [self.code]))
        self.shop.set(tr("Unlock in the dealership") if locked else tr("In the dealership"), enabled=locked)
        have = [c for c in save.cars() if c.code == self.code]
        new = sum(save.saved_car(c.id) is None for c in have)
        self.own.set("" if not have else t("You have {n} in the garage, {new} of them not saved yet.", n=len(have), new=new) if new
                     else t("You have {n} in the garage.", n=len(have)))

    def to_garage(self) -> None:
        try:
            ids = self.app.save.add_cars([self.code], self.paint.choice)
        except SaveError as err:
            self.app.error(tr("The car was not added"), str(err))
            return
        self.refresh()
        self.app.added(ids[0])

    def to_shop(self) -> None:
        self.app.save.unlock_dealer([self.code])
        self.refresh()
        self.app.pending()
