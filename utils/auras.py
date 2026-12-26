"""The auras of the game: which ones a car can use, their type and their colors, from the game's own table."""

from __future__ import annotations

import functools
import json
import os
import re

from .i18n import tr

# (type, name the game shows), in the order of the menu
TYPES = (("Haze", "Haze"), ("WaveDriveLight", "WaveDrive Light"), ("WaveDrive", "WaveDrive"), ("ShootingStar", "ShootingStar"),
         ("Malice", "Malice"), ("DarkPulse", "DarkPulse"), ("Stardust", "Stardust"), ("Lightning", "Lightning"),
         ("Thunderbolt", "Thunderbolt"), ("DigitalCode", "DigitalCode"), ("DrizzleLight", "DrizzleLight"),
         ("SwayingLight", "SwayingLight"), ("CyberSmoke", "CyberPhase Smoke"), ("CyberFrost", "CyberPhase Frost"),
         ("CyberFlare", "CyberPhase Flare"))
NAMES = dict(TYPES)
COLORS = {"Cyan": "Cyan", "Purple": "Purple", "Silver": "Silver", "Gold": "Gold", "Blue": "Blue", "Crimson": "Crimson", "Green": "Green",
          "Yellow": "Yellow", "Emerald": "Emerald", "Magenta": "Magenta", "LightBlue": "Light blue", "LightYellow": "Light yellow",
          "Rose": "Rose", "Rainbow": "Rainbow", "IceBlue": "Ice blue"}
# names that were in this program's list and that the game does not have
WRONG = {"WaveDrive_Puerple": "WaveDrive_Purple", "WaveDrive_Light_Puerple": "WaveDrive_Light_Purple"}


@functools.lru_cache(maxsize=1)
def _data() -> dict:
    with open(os.path.join(os.path.dirname(__file__), "auras.json"), encoding="utf-8") as f:
        return json.load(f)


def known(aura) -> bool:
    return aura in _data()["auras"]


def kind(aura) -> str | None:
    return _data()["auras"][aura][0] if known(aura) else None


def of(kind_: str) -> list[str]:
    return [a for a, (k, _) in _data()["auras"].items() if k == kind_]


def colors(aura) -> tuple[str, ...]:
    """The one or two colors in the name of an aura; none for the standard color of its type."""
    words = re.findall("|".join(sorted(COLORS, key=len, reverse=True)), re.sub("^[A-Za-z]+_(Light_|Ligtht_)?", "", aura)) if "_" in aura else []
    return tuple(words)


def color_name(aura) -> str:
    return " + ".join(tr(COLORS[c]) for c in colors(aura)) or tr("Standard color")


def name(aura) -> str:
    if aura in (None, "None"):
        return tr("None")
    return f"{NAMES[kind(aura)]}, {color_name(aura).lower()}" if known(aura) else str(aura).replace("_", " ")


@functools.lru_cache(maxsize=None)
def tint(aura: str, age: float) -> tuple[int, int, int]:
    """Color of the light, from where it is born (0) to where it fades (1)."""
    out = []
    for keys in _data()["curves"][_data()["auras"][aura][1]]:
        value = keys[0][1] if age <= keys[0][0] else keys[-1][1]
        for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
            if t0 < age <= t1:
                value = v0 + (v1 - v0) * (age - t0) / (t1 - t0)
        out.append(round(255 * min(1.0, max(0.0, value)) ** (1 / 1.6)))
    return tuple(out)
