"""A sample of car paint that follows the color, the metallic and the matte values.

The light on a piece of bodywork was worked out once and saved in ``img/paint``: how much light each point
receives and what it reflects with four degrees of polish. Mixing those pictures with the color is quick
enough to follow a slider. The balance was set by eye and by measuring screenshots of one color with
five settings; it shows how the paint behaves and is not the game's own picture.
"""

from __future__ import annotations

import functools
import os

from PIL import Image, ImageDraw, ImageMath

from utils import car_setup, paths

DIFFUSE, REFLECT = 2.0, 8.0          # what white stands for in each picture


@functools.lru_cache(maxsize=4)
def _maps(size):
    def load(name, scale):
        with Image.open(os.path.join(paths.resource("img"), "paint", name + ".png")) as im:
            im = im.convert("L").resize(size, Image.LANCZOS).convert("F")
        # saved as square roots, to keep detail in the shadows
        return ImageMath.lambda_eval(lambda a: a["x"] * a["x"] * a["k"], x=im, k=scale / 65025)
    return load("diffuse", DIFFUSE), load("fresnel", 1.0), [load(f"reflect{i}", REFLECT) for i in range(4)]


@functools.lru_cache(maxsize=6)
def _corners(size, radius):
    big = Image.new("L", (size[0] * 4, size[1] * 4), 0)
    ImageDraw.Draw(big).rounded_rectangle((0, 0, size[0] * 4 - 1, size[1] * 4 - 1), radius * 4, fill=255)
    return big.resize(size, Image.LANCZOS)


def _paint(maps, color, metal, matte) -> Image.Image:
    diffuse, fresnel, reflect = maps
    metal, matte = (max(0.0, min(1.0, v)) for v in (metal, matte))
    i = min(2, int(matte * 3))
    f = matte * 3 - i
    shine = ImageMath.lambda_eval(lambda a: a["p"] * (1 - a["f"]) + a["q"] * a["f"], p=reflect[i], q=reflect[i + 1], f=f)
    gloss = (1 - matte) ** 2
    # what the color multiplies, and what is added in white by the clear coat
    tint = ImageMath.lambda_eval(lambda a: a["d"] * a["m"] + a["s"] * a["r"], d=diffuse, s=shine, m=(1 - .74 * metal) * (1 - .06 * gloss), r=.60 * metal)
    coat = ImageMath.lambda_eval(lambda a: a["max"](a["s"] - .45, 0) * a["c"] + a["s"] * (a["g"] + a["f"] * a["e"]) + a["h"], s=shine, f=fresnel,
                                 c=.11 * gloss, g=.008 + .014 * gloss, e=.02 + .05 * gloss, h=.012 * matte * (1 - metal))
    linear = car_setup.hex_to_linear(color)
    bands = []
    for c in "rgb":
        level = ImageMath.lambda_eval(lambda a: ((a["t"] * a["b"] + a["w"]) ** (1 / 2.2)) * 255, t=tint, w=coat, b=max(linear[c], .002))
        bands.append(level.convert("L"))
    return Image.merge("RGB", bands)


def render(size, back: str, main, second=None, radius: int = 0) -> Image.Image:
    """main and second: (color as #rrggbb, metallic 0-1, matte 0-1). The second color covers the lower part."""
    maps = _maps(size)
    out = _paint(maps, *main)
    if second is not None:
        cut = round(size[1] * .72)
        out.paste(_paint(maps, *second).crop((0, cut, *size)), (0, cut))
        ImageDraw.Draw(out).line((0, cut, size[0], cut), fill="#000000", width=max(1, size[1] // 110))
    if not radius:
        return out
    base = Image.new("RGB", size, back)
    base.paste(out, (0, 0), _corners(size, radius))
    return base
