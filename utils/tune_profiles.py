"""Per-car tune profiles (C1 / Wangan) kept in a small JSON file next to the program.

A profile is the set of setting values of a car (alignment, suspension, brakes, LSD and torque
balance; optionally the gear ratios). It is stored by car code (for example ``BNR34``), so it
follows the model, not one garage slot. Nothing here touches the save file: the editor fills the
form from a profile and the usual Apply / Save writes it.

``suggested()`` returns starting values: C1 and Wangan come from a simulation of the game's physics on its own roads, for
the parts that are open at each point of the game, and are not tested in the game; ``grey`` has the values of a player's guide on Steam (the link is in ``grey_presets.json``), for the cars it covers.
"""

from __future__ import annotations

import json
import os
import tempfile

from . import paths, road_gears
from . import speed_metric as sm

PROFILE_NAMES = ("C1", "Wangan")
GUIDE = "grey"                               # one setup per car, for every road
# Wheel offset is mostly a matter of look, so it is not part of a tune profile.
EXCLUDED_KEYS = ("OffsetFront", "OffsetRear")
FILE_NAME = "perfis_setup.json"
_PRESETS_PATH = os.path.join(os.path.dirname(__file__), "suspension_presets.json")
_GUIDE_PATH = os.path.join(os.path.dirname(__file__), "grey_presets.json")


def store_path() -> str:
    """Where the profiles live: TXR_USE_PROFILES if set, else next to the program (or the .exe)."""
    override = os.environ.get("TXR_USE_PROFILES")
    if override:
        return override
    return paths.user_file(FILE_NAME)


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


_presets_cache: dict = {}
_effort_cache: dict = {}

# Part and level that open each group of settings in the game's menu
OPENS = {"Spring": ("Suspension", 1), "RideHeight": ("Suspension", 1), "Dumper": ("Suspension", 1), "Camber": ("Suspension", 2),
         "Toe": ("Suspension", 2), "Offset": ("Suspension", 2), "Stabilizer": ("Suspension", 3), "LSD": ("LSD", 1)}


def can_set(setting: str, levels: dict) -> bool:
    """The game's menu lets the player change this setting with these parts ({part: level number})."""
    part, level = next((v for k, v in OPENS.items() if setting.startswith(k)), (None, 0))
    return part is None or (levels.get(part) or 0) >= level


def _data(path: str) -> dict:
    if path not in _presets_cache:
        try:
            with open(path, encoding="utf-8") as f:
                _presets_cache[path] = json.load(f)
        except (OSError, ValueError):
            _presets_cache[path] = {}
    return _presets_cache[path]


# How much each part changes the best settings. The rest changes them very little.
CHASSIS = {"Suspension": 3, "FrontTire": 1.5, "RearTire": 1.5, "Body": 1, "Brake": .5, "PowerUnit": .2}


def _moment(code: str, levels: dict | None, weights: dict = CHASSIS) -> tuple[dict, str, dict]:
    """(car data, moment of the game, its parts). A moment is a set of parts that opens at the same point of the
    game; the one closest to the parts of the car is used."""
    data = _data(_PRESETS_PATH)
    car = data.get("cars", {}).get(code)
    if not car:
        return {}, "", {}
    parts = data["moments"]
    if levels is None:
        name = car["moments"][-1]
    else:
        name = min(car["moments"], key=lambda m: sum(weights.get(k, .1) * abs(n - (levels.get(k) or 0)) for k, n in parts[m].items()))
    return car, name, parts[name]


def suggested(code: str, name: str, levels: dict | None = None) -> dict | None:
    """Settings for a car on 'C1' or 'Wangan', or the 'grey' ones; None when the car has none.
    C1 and Wangan depend on the parts ({part: level number}, the best ones when omitted) and leave out what those
    parts do not open. The guide may have half steps (-25 = -2.5): the game's menu cannot set them, but the car uses them."""
    if name == GUIDE:
        preset = _data(_GUIDE_PATH).get("cars", {}).get(code)
        return dict(preset) if preset else None
    car, moment, parts = _moment(code, levels)
    if not car:
        return None
    values = car["base"].get(name, {}) | car[name][moment]
    return {k: v for k, v in values.items() if can_set(k, parts if levels is None else levels)} or None


def best_camber(code: str, levels: dict | None = None) -> dict:
    """{'CamberFront': value} that corners best on the C1, for the driving advice."""
    car, moment, _ = _moment(code, levels)
    return {"CamberFront": car["C1"][moment]["CamberFront"]} if car and "CamberFront" in car["C1"][moment] else {}


def _effort(code: str, levels: dict, gears: tuple, setup: dict) -> list:
    """How hard the tires work on the C1 and on the Wangan (see road_gears), kept for the next time."""
    key = (code, tuple(sorted(levels.items())), tuple(gears[0]), gears[1], tuple(sorted(setup.items(), key=str)))
    if key not in _effort_cache:
        named = {k: f"Level{n}" if n else "Normal" for k, n in levels.items()}
        roads = road_gears.Roads(code, named, sm._parameters(code, named, setup))
        _effort_cache[key] = dict(zip(PROFILE_NAMES, roads.pace(list(gears[0]), gears[1], effort=True)))
    return _effort_cache[key]


def tire_km(code: str, levels: dict, gears: tuple, torque_balance=None) -> dict | None:
    """{'C1': (soft, medium, hard), 'Wangan': (...)}: km at full pace until the grip starts to fall, when tires always
    wear. The full simulation of the closest moment, corrected for these parts, (ratios, final) and torque split."""
    car, moment, parts = _moment(code, levels)
    if not car or not road_gears.available(code) or not gears[0]:
        return None
    now, out = _effort(code, levels, gears, {"torque_balance": torque_balance}), {}
    for name in PROFILE_NAMES:
        then = _effort(code, parts, car["gears"][moment], {"torque_balance": car[name][moment].get("TorqueBalane")})
        out[name] = tuple(max(1, round(km * then[name] / now[name])) for km in car["km"][name][moment])
    return out
