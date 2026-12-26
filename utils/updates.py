"""Asks GitHub whether there is a newer release. Nothing about the user or the save is sent."""

from __future__ import annotations

import json
import re
import urllib.request

PAGE = "https://github.com/Ledzpg/shutoko-garage/releases/latest"
_API = "https://api.github.com/repos/Ledzpg/shutoko-garage/releases/latest"


def _numbers(version: str) -> tuple:
    return tuple(int(n) for n in version.split("."))


def newer(current: str) -> str | None:
    """The version of the latest release when it is newer than ``current``. None too when there is no answer, as without internet."""
    try:
        ask = urllib.request.Request(_API, headers={"User-Agent": "shutoko-garage", "Accept": "application/vnd.github+json"})
        with urllib.request.urlopen(ask, timeout=8) as answer:
            tag = json.loads(answer.read(2_000_000))["tag_name"]
        found = re.fullmatch(r"v?(\d{1,4}(?:\.\d{1,4}){1,3})", tag)
        return found[1] if found and _numbers(found[1]) > _numbers(current) else None
    except Exception:                          # only a courtesy: it must never get in the way of the program
        return None
