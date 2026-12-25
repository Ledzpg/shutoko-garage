"""The car as it is in the game, seen from the side, from the front, from behind and over the hood, with its paint, wheels and stickers.

The pictures come from the game's models, with the body parts that are fitted, and have no color of their own: one layer says where the paint
goes and another one brings the reflections, so any color can be put on them."""

from __future__ import annotations

import functools
import io
import zipfile

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageStat, ImageTk

from utils import car_colors, car_looks, car_views, paths
from utils.i18n import tr

from . import stickers, wheels
from .kit import BODY, Paint, Tabs, Text, frame

NO_PAINT = ("#8a9199", 0.0, 0.0)             # a car whose color is not known
VIEWS = (("left", "Left side"), ("front", "From the front"), ("rear", "From behind"), ("right", "Right side"))
Resampling = Image.Resampling


def paint_of(car) -> tuple:
    """(main, second) as (color, metallic, matte)."""
    main, sub = car_colors.look(car.code, car_colors.read(car))
    return main or NO_PAINT, sub


@functools.lru_cache(maxsize=3)
def _layers(name: str) -> tuple:
    with zipfile.ZipFile(paths.resource("img", "views", f"{name}.zip")) as z:
        out = []
        for part, mode in (("color", "RGBA"), ("mask", "RGB"), ("shine", "L")):
            with Image.open(io.BytesIO(z.read(f"{part}.webp"))) as im:
                out.append(im.convert(mode))
    return tuple(out)


@functools.lru_cache(maxsize=12)
def _pieces(code: str, view: str, k: float, parts=()) -> tuple:
    """(color, alpha, main paint, second paint, glass, shine) of a view at ``k`` pixels for each cm. ``parts``: the body parts, from the back to the front."""
    about = car_views.about()["cars"][code]
    seen = car_views.FILE.get(view, view)
    top, wide, tall, *_ = about["views"][seen]
    size = max(1, round(wide / car_views.SCALE * k)), max(1, round(tall / car_views.SCALE * k))
    color, mask, shine = _layers(about["file"])
    box = (0, top, wide, top + tall)
    half = lambda box: tuple(v // 2 for v in box)
    whole = color.crop(box), mask.crop(box), shine.crop(half(box))
    cuts = {name: rest for where, name, *rest in about.get("cuts", ()) if where == seen}
    for name in parts:
        if name in cuts:
            x, y, w, h, *at = cuts[name]
            area = (x, y, x + w, y + h)
            over = color.crop(area)
            clear = over.getchannel("A")
            whole[0].alpha_composite(over, tuple(at))
            whole[1].paste(mask.crop(area), tuple(at), clear)
            whole[2].paste(shine.crop(half(area)), half(at), clear.resize((w // 2, h // 2), Resampling.BOX))
    color, mask, shine = whole
    color = color.convert("RGBa").resize(size, Resampling.LANCZOS, reducing_gap=2).convert("RGBA")
    mask = mask.resize(size, Resampling.BILINEAR, reducing_gap=2)
    shine = shine.resize(size, Resampling.BILINEAR)
    parts = [color.convert("RGB"), color.getchannel("A"), *mask.split(), shine]
    return tuple(p.transpose(Image.Transpose.FLIP_LEFT_RIGHT) for p in parts) if view == "right" else tuple(parts)


def parts_of(car) -> tuple:
    """The body parts on the car, as the pictures call them, from the back to the front."""
    kinds = car_looks.fitted(car)
    have = {name for _, name, *_ in car_views.about()["cars"].get(car.code, {}).get("cuts", ())}
    pick = lambda name: name if name in have else name[:-1] + "N"
    rear = pick("RB_" + kinds["RearBumper"])
    return (pick("SS_" + kinds["SideSkirt"]), rear, pick(f"{rear}_MF_{kinds['Muffler']}"), pick("FB_" + kinds["FrontBumper"]),
            pick("BN_" + kinds["Bonnet"]), pick("RS_" + kinds["RearSpoiler"])) if have else ()


def spot_on(code: str, spot, hood: str = "N") -> tuple | None:
    """(view, across, up, width, height) in cm of a sticker of the body: (name, place, along, up, width, color, turned)."""
    name, place, along, up, width, *_ = spot
    im = stickers.image(name)
    tall = width * im.height / im.width
    if place != "hood":
        return place, along, up, width, tall
    if "hood" not in car_views.about()["cars"].get(code, ()):
        return None
    y, keeps = car_views.on_hood(code, up, hood)
    return "hood", along, y, width, tall * keeps


def wheel_picture(code: str, model: str, color: int, size: int):
    im = wheels.factory(code) if model in car_looks.FACTORY else wheels.image(model, color, size)
    return im and im.convert("RGBa").resize((size, size), Resampling.LANCZOS, reducing_gap=2).convert("RGBA")


def _decal(layer, im, cx, cy, w, h, turned) -> None:
    w, h = max(2, round(w)), max(2, round(h))
    im = im.convert("RGBa").resize((w, h), Resampling.LANCZOS, reducing_gap=2).convert("RGBA")
    x, y = round(cx - w / 2), round(cy - h / 2)
    if x > -w and y > -h and x < layer.width and y < layer.height:
        layer.alpha_composite(im.rotate(180) if turned else im, (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))


def hood_of(parts) -> str:
    return next((name[-1] for name in parts if name.startswith("BN_")), "N")


def render(code: str, view: str, k: float, paint, rims=None, body=(), windows=None, parts=()):
    """The car as a picture, ``k`` pixels for each cm.

    ``rims``: axle -> (model, color, inches). ``body``: [(name, place, along, up, width, color, turned)]. ``windows``: place -> name."""
    color, alpha, first, second, clear, shine = _pieces(code, view, k, parts)
    main, sub = paint
    left, top = car_views.corner(code, view)
    spot = lambda x, y: ((x - left) * k, (top - y) * k)
    painted = ImageChops.add(first, second)

    coat = Image.composite(Image.new("RGB", color.size, stickers.rgb(main[0])), Image.new("RGB", color.size, "#ffffff"), first)
    coat.paste(stickers.rgb((sub or main)[0]), (0, 0), second)
    decals = [(s, spot_on(code, s, hood_of(parts))) for s in body]
    decals = [(s, p) for s, p in decals if p and p[0] == view]
    over = None
    if decals:                                                     # under the light of the paint, and only where there is paint
        layer = Image.new("RGBA", color.size)
        for (name, _, _, _, _, ink, turned), (_, x, y, w, h) in decals:
            _decal(layer, stickers.image(name, ink), *spot(x, y), w * k, h * k, turned)
        shape = layer.getchannel("A")
        if sum(ImageStat.Stat(ImageChops.multiply(shape, painted)).sum) < .3 * sum(ImageStat.Stat(shape).sum):
            over = layer, ImageChops.multiply(shape, ImageChops.subtract(alpha, clear))        # a hood of bare carbon
        else:
            coat.paste(layer.convert("RGB"), (0, 0), ImageChops.multiply(shape, painted))
    out = ImageChops.multiply(color, coat)
    if over:
        out.paste(over[0].convert("RGB"), (0, 0), over[1])

    places = car_views.glass(code)
    on_glass = [(name, places[i]) for i, name in (windows or {}).items() if i in places and places[i][0] == view and stickers.known(name)]
    if on_glass:
        layer = Image.new("RGBA", color.size)
        for name, (_, x, y, w, h) in sorted(on_glass, key=lambda g: -g[1][3]):
            _decal(layer, stickers.image(name), *spot(x, y), h * k if stickers.is_logo(name) else w * k, h * k, False)
        out.paste(layer.convert("RGB"), (0, 0), ImageChops.multiply(layer.getchannel("A"), clear))

    matte = main[2]
    light = shine.point(lambda v: round(v * (1 - .75 * matte)))
    out = ImageChops.add(out, Image.merge("RGB", (light,) * 3))

    if view in ("left", "right"):
        free = ImageChops.multiply(ImageChops.invert(painted), alpha)
        for (axle, (model, ink, inches)), (ahead, tire, up, *_) in zip((rims or {}).items(), car_views.about()["cars"][code]["wheels"]):
            size = round(2 * min(inches * 1.27 + 1.3, tire - 2.5) * k)
            im = wheel_picture(code, model, ink, size)
            if im is None:
                continue
            layer = Image.new("RGBA", color.size)
            _decal(layer, im, *spot(-ahead if view == "left" else ahead, up), size, size, False)
            out.paste(layer.convert("RGB"), (0, 0), ImageChops.multiply(layer.getchannel("A"), free))
    out.putalpha(alpha)
    return out


@functools.lru_cache(maxsize=24)
def _shown(code, view, k, paint, rims, body, windows, parts, shadow, part):
    im = render(code, view, k, paint, dict(rims), body, dict(windows), parts)
    if part:
        left, top = car_views.corner(code, view)
        im = im.crop(tuple(round(v * k) for v in (part[0] - left, top - part[1], part[2] - left, top - part[3])))
    elif shadow and view != "hood":                                  # on the ground, under the car
        low, pad = round(9 * k), round(6 * k)
        ground = Image.new("L", (im.width + 2 * pad, im.height + low), 0)
        ImageDraw.Draw(ground).ellipse((pad + im.width * .02, im.height - low, pad + im.width * .98, im.height + low * .45), fill=125)
        ground = ground.filter(ImageFilter.GaussianBlur(max(1, 2.6 * k)))
        whole = Image.new("RGBA", ground.size, (0, 0, 0, 255))
        whole.putalpha(ground)
        whole.alpha_composite(im, (pad, 0))
        im = whole
    return ImageTk.PhotoImage(im)


@functools.lru_cache(maxsize=6)
def _bare(code, view, k, paint, parts):
    return render(code, view, k, paint, parts=parts)


def contrast(color: str, ground) -> float:
    """How well a color shows on these grounds, from 1 (not at all) to 21. It goes by the bad ones, leaving out the worst eighth."""
    mine, out = luminance(stickers.rgb(color)), []
    for other in map(luminance, ground):
        out.append((max(mine, other) + .05) / (min(mine, other) + .05))
    return sorted(out)[len(out) // 8] if out else 21.0


def luminance(color) -> float:
    return sum(share * ((v / 255 / 12.92) if v <= 10 else ((v / 255 + .055) / 1.055) ** 2.4) for share, v in zip((.2126, .7152, .0722), color))


def rims_of(car) -> dict:
    """axle -> (model, color, inches) of the wheels on the car."""
    return {side: (*about, car.get(f"tire:{side}:Inchi_0") or 17) for side, about in car_looks.wheels(car).items()}


class Dressed:
    """Paint, wheels, body parts and stickers of a car, ready to draw."""

    def __init__(self, car) -> None:
        self.code, self.paint, self.rims = car.code, paint_of(car), rims_of(car)
        self.body, self.unknown = car_looks.body_stickers(car, stickers.known)
        self.windows, self.parts = car_looks.window_stickers(car), parts_of(car)

    @property
    def hood(self) -> str:
        return hood_of(self.parts)

    def ground(self, spots) -> list[tuple]:
        """The colors of the car under the stickers, as (r, g, b), with each sticker in 3 x 2 parts."""
        areas = [(view, x - w / 2, y + h / 2, x + w / 2, y - h / 2) for view, x, y, w, h in filter(None, (spot_on(self.code, s, self.hood) for s in spots))]
        if not areas or not car_views.has(self.code, areas[0][0]):
            return []
        view, k = areas[0][0], .8
        car, (left, top) = _bare(self.code, view, k, self.paint, self.parts), car_views.corner(self.code, view)
        out = []
        for where, x0, y0, x1, y1 in areas:
            if where == view:
                patch = car.crop(tuple(round(v * k) for v in (x0 - left, top - y0, x1 - left, top - y1)))
                for i in range(6):
                    part = patch.crop((i % 3 * patch.width // 3, i // 3 * patch.height // 2, (i % 3 + 1) * patch.width // 3, (i // 3 + 1) * patch.height // 2))
                    stat = ImageStat.Stat(part.convert("RGB"), part.getchannel("A")) if part.width and part.height else None
                    if stat and stat.count[0]:
                        out.append(tuple(stat.mean))
        return out

    def picture(self, view: str, k: float, body=None, windows=None, shadow=True, part=None):
        """``part``: only (left, top, right, bottom) of the view, in cm."""
        return _shown(self.code, view, round(k, 3), self.paint, tuple(self.rims.items()), tuple(self.body if body is None else body),
                      tuple(sorted((self.windows if windows is None else windows).items())), self.parts, shadow, part)

    def put(self, canvas: Paint, view: str, x: float, y: float, k: float, **more) -> None:
        """On a canvas, with (x, y) at the left top corner of the car. Sizes are unscaled."""
        shadow = more.get("shadow", True) and view != "hood" and not more.get("part")
        real = k * canvas.k
        canvas.create_image(canvas.px(x) - (round(6 * real) if shadow else 0), canvas.px(y), image=self.picture(view, real, **more), anchor="nw")


class CarStage(Paint):
    """The selected car, large."""

    TALL = 330

    def __init__(self, master) -> None:
        super().__init__(master, 900, self.TALL, "bg")
        self.dressed, self.view = None, "left"

    def set(self, dressed, view) -> None:
        self.dressed, self.view = dressed, view
        self.redraw()

    def draw(self) -> None:
        self.box(0, 0, self.w, self.TALL, 14, "pn", "ln")
        if not self.dressed:
            return
        if not car_views.has(self.dressed.code, self.view):
            self.text(self.w / 2, self.TALL / 2, tr("There is no picture of this car."), 16, "mu", BODY, "center")
            return
        wide, tall = car_views.measure(self.dressed.code, self.view)
        k = min((self.w - 60) / wide, (self.TALL - 44) / tall, 2.6)
        self.dressed.put(self, self.view, (self.w - wide * k) / 2, (self.TALL - 12 - tall * k) / 2 if tall * k < self.TALL * .7 else self.TALL - 26 - tall * k, k)


class CarPreview:
    """The car of the garage, with a choice of where to look from. ``unknown``: vinyls it cannot draw."""

    def __init__(self, master) -> None:
        self.frame = frame(master)
        self.stage = CarStage(self.frame)
        self.stage.pack(fill="x")
        row = frame(self.frame)
        row.pack(fill="x", pady=(10, 0))
        self.tabs = Tabs(row, [(k, tr(name)) for k, name in VIEWS], lambda k: self.show(), True, size=15, height=40)
        self.tabs.size(width=520)
        self.tabs.pack(side="left")
        self.note = Text(row, "", 14, "mu", width=200)
        self.note.pack(side="left", fill="x", expand=True, padx=(18, 0))
        self.dressed = None

    def set(self, car) -> None:
        self.dressed = Dressed(car)
        self.show()

    def show(self) -> None:
        self.stage.set(self.dressed, self.tabs.value)
        self.note.set(tr("Vinyls made in the game are not drawn.") if self.dressed.unknown else "")
