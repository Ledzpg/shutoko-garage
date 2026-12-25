"""Where the program finds its own files and keeps the user's.

Running from source, everything sits next to ``gui.py``. In the packaged .exe the bundled files are
unpacked by PyInstaller to a temporary folder (``sys._MEIPASS``) and the user's files go to
``%LOCALAPPDATA%\\ShutokoGarage`` (or stay next to the .exe when a file is already there, so the
program can also be carried around as a portable one).
"""

from __future__ import annotations

import os
import sys

FROZEN = bool(getattr(sys, "frozen", False))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP_FOLDER = "ShutokoGarage"


def resource(*parts: str) -> str:
    """A file that ships with the program."""
    return os.path.join(getattr(sys, "_MEIPASS", ROOT) if FROZEN else ROOT, *parts)


def user_file(name: str) -> str:
    """A file the program writes for the user (preferences, tune profiles)."""
    if not FROZEN:
        return os.path.join(ROOT, name)
    beside = os.path.join(os.path.dirname(sys.executable), name)
    if os.path.exists(beside):
        return beside
    folder = os.path.join(os.environ.get("LOCALAPPDATA") or os.path.expanduser("~"), APP_FOLDER)
    os.makedirs(folder, exist_ok=True)
    return os.path.join(folder, name)


def uesave() -> str:
    """The save converter (uesave by trumank)."""
    return resource("bin", "uesave.exe" if os.name == "nt" else "uesave")


def game_folder() -> str:
    return os.path.join(os.environ.get("LOCALAPPDATA") or os.path.expanduser("~"), "TokyoXtremeRacer")
