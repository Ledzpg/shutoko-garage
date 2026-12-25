"""Pictures of the cars for the spec sheet (``img/cars/<chassis code>.webp``).

They are the game's own thumbnails and belong to Genki; they were taken from the fan site txr25info, by
ddm999. See ``img/cars/CREDITS.md``. The program works without that folder: the sheet just has no picture.
"""

from __future__ import annotations

import os

from . import paths


def path(code: str) -> str | None:
    file = paths.resource("img", "cars", f"{code}.webp")
    return file if code.isalnum() and os.path.exists(file) else None
