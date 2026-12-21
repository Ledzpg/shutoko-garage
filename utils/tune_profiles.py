"""Per-car tune profiles (C1 / Wangan) kept in a small JSON file next to the program.

A profile is the set of setting values of a car (alignment, suspension, brakes, LSD and torque
balance; optionally the gear ratios). It is stored by car code (for example ``BNR34``), so it
follows the model, not one garage slot. Nothing here touches the save file: the editor fills the
form from a profile and the usual Apply / Save writes it.

``suggested()`` returns starting values generated from the car's physics (see
``ferramentas/gerar_presets_suspensao.py``); they are not tested in the game.
"""

from __future__ import annotations

import json
import os
import sys
import tempfile

PROFILE_NAMES = ("C1", "Wangan")
# Wheel offset only changes the look of the car, so it is not part of a tune profile.
EXCLUDED_KEYS = ("OffsetFront", "OffsetRear")
FILE_NAME = "perfis_setup.json"
_PRESETS_PATH = os.path.join(os.path.dirname(__file__), "suspension_presets.json")


def store_path() -> str:
    """Where the profiles live: TXR_USE_PROFILES if set, else next to the program (or the .exe)."""
    override = os.environ.get("TXR_USE_PROFILES")
    if override:
        return override
    if getattr(sys, "frozen", False):
        base = os.path.dirname(sys.executable)
    else:
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, FILE_NAME)


def _number(value):
    """Numbers are stored as int when they are whole, so the JSON stays readable."""
    f = float(str(value).strip().replace(",", "."))
    return int(f) if f.is_integer() else f


def load_all() -> dict:
    try:
        with open(store_path(), encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return {}
    return data.get("cars", {}) if isinstance(data, dict) else {}


def _write_all(cars: dict) -> None:
    path = store_path()
    folder = os.path.dirname(path) or "."
    fd, tmp = tempfile.mkstemp(prefix=".perfis_", suffix=".tmp", dir=folder)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump({"version": 1, "cars": cars}, f, indent=2, ensure_ascii=False, sort_keys=True)
        os.replace(tmp, path)
    except Exception:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise


def get(code: str) -> dict:
    """{'C1': profile, 'Wangan': profile} with only the profiles that are saved."""
    return dict(load_all().get(code, {}))


def snapshot(settings: dict) -> dict:
    """Numeric copy of the setting values that belong in a profile."""
    return {k: _number(v) for k, v in settings.items() if k not in EXCLUDED_KEYS}


def save_profile(code: str, name: str, settings: dict, gears: dict | None = None) -> None:
    if name not in PROFILE_NAMES:
        raise ValueError(f"Unknown profile: {name}")
    cars = load_all()
    profile = {"settings": snapshot(settings)}
    if gears:
        profile["gears"] = {"ratios": [_number(r) for r in gears["ratios"]], "final": _number(gears["final"])}
    cars.setdefault(code, {})[name] = profile
    _write_all(cars)


def delete_profile(code: str, name: str) -> bool:
    cars = load_all()
    if name not in cars.get(code, {}):
        return False
    del cars[code][name]
    if not cars[code]:
        del cars[code]
    _write_all(cars)
    return True


def matches(profile: dict, settings: dict, gears: dict | None = None) -> bool:
    """True when the current values equal the profile (only what the profile stores is compared)."""
    saved = profile.get("settings", {})
    for key, value in saved.items():
        if key not in settings:
            continue
        try:
            if abs(float(settings[key]) - float(value)) > 1e-9:
                return False
        except (TypeError, ValueError):
            return False
    pg = profile.get("gears")
    if pg:
        if gears is None or len(gears["ratios"]) != len(pg["ratios"]):
            return False
        try:
            pairs = list(zip(gears["ratios"], pg["ratios"])) + [(gears["final"], pg["final"])]
            if any(abs(float(a) - float(b)) > 5e-4 for a, b in pairs):
                return False
        except (TypeError, ValueError):
            return False
    return bool(saved)


_presets_cache: dict | None = None


def suggested(code: str, name: str) -> dict | None:
    """Starting values for a car on 'C1' or 'Wangan', or None when the car has none."""
    global _presets_cache
    if _presets_cache is None:
        try:
            with open(_PRESETS_PATH, encoding="utf-8") as f:
                _presets_cache = json.load(f).get("cars", {})
        except (OSError, ValueError):
            _presets_cache = {}
    preset = _presets_cache.get(code, {}).get(name)
    return _on_menu_steps(preset) if preset else preset


def _on_menu_steps(preset: dict) -> dict:
    """The game's menu moves camber, ride height and offset in whole steps (10 in the save) and truncates
    toward zero when it sends them to the car; the tables have half steps (-25 = -2.5), so use what the game would use."""
    return {key: (int(value / 10) * 10 if key.startswith(("Camber", "RideHeight", "Offset")) else value)
            for key, value in preset.items()}
