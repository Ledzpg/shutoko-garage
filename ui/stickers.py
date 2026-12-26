"""Pictures of the logos and of the brand stickers."""

from __future__ import annotations

import functools

from PIL import Image, ImageTk

from utils import car_looks, look_fit, paths


def rgb(color: str) -> tuple:
    return tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))


@functools.lru_cache(maxsize=3)
def _sheet(name: str):
    with Image.open(paths.resource("img", name)) as im:
        return im.convert("RGBA")


def is_logo(name: str) -> bool:
    return name in car_looks.logo_sheet()["names"]


def known(name: str) -> bool:
    return is_logo(name) or name in car_looks.body_brands() or name in car_looks.glass_brands()


@functools.lru_cache(maxsize=300)
def image(name: str, color: str = ""):
    """The sticker as it comes in the file, with its margins. ``color`` only counts for the ones that take a color."""
    if is_logo(name):
        about = car_looks.logo_sheet()
        c, i = about["cell"], about["names"].index(name)
        x, y = i % about["columns"] * c, i // about["columns"] * c
        return _sheet("logos.webp").crop((x, y, x + c, y + c))
    about, body = car_looks.brands(), list(car_looks.body_brands())
    cell, across = about["cell"], about["columns"]
    if name in car_looks.body_brands():
        i, tall, top = body.index(name), cell // 2, 0
    else:
        i, tall, top = list(car_looks.glass_brands()).index(name), cell // 4, -(-len(body) // across) * (cell // 2)
    x, y = i % across * cell, top + i // across * tall
    im = _sheet("brands.webp").crop((x, y, x + cell, y + tall))
    if color and name in car_looks.body_brands() and car_looks.body_brands()[name][2]:
        painted = Image.new("RGBA", im.size, rgb(color) + (255,))
        painted.putalpha(im.getchannel("A"))
        im = painted
    return im


@functools.lru_cache(maxsize=1500)
def picture(name: str, width: int, color: str = ""):
    im = image(name, color)
    return ImageTk.PhotoImage(im.resize((max(4, width), max(2, round(width * im.height / im.width))), Image.LANCZOS))


@functools.lru_cache(maxsize=200)
def any_image(name: str, color: str = ""):
    """The picture of any vinyl of the body. ``color`` only counts for the ones that take a color."""
    about = look_fit.vinyls()[name]
    if len(about) > 4:
        x, y, w, h = about[4:]
        im = _sheet("vinyls.webp").crop((x, y, x + w, y + h))
    else:
        im = image(name)
    if color and about[2] and color != "#ffffff":
        r, g, b, a = im.split()
        im = Image.merge("RGBA", [band.point([round(v * tone / 255) for v in range(256)]) for band, tone in zip((r, g, b), rgb(color))] + [a])
    return im
