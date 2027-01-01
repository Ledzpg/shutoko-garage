"""Open, edit and write a Tokyo Xtreme Racer save, without any interface code.

``SaveFile`` keeps two copies of the save in memory: what is on disk (``original``) and what the user
is editing (``data``). Everything the interface changes goes straight into ``data``; the list of changes
is the difference between the two, and "discard" is a new copy of the original. The file itself is only
touched by ``write()``, which:

1. converts the edited data with uesave and stops if uesave reports an error;
2. converts the result back and compares it with what was meant to be written;
3. copies the current file to the backup folder, with date and time in the name;
4. writes to a temporary file next to the save and swaps it in, then reads it back.

Any problem raises ``SaveError`` before the save is replaced.
"""

from __future__ import annotations

import copy
import datetime
import json
import math
import os
import re
import shutil
import subprocess
import tempfile
import zlib

from . import car_colors, car_looks, car_setup, car_specs, constants, limits, patch_constants, paths, plates
from .car_catalog import parts_locked, settings_locked
from .i18n import t, tr
from .limits import PART_MAX, TUNE_KINDS

GAME_PROCESS = "tokyoxtremeracer-win64"
BACKUPS_KEPT = 50
_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


class SaveError(Exception):
    """Something the user has to know; the text is already translated."""


class SaveChangedError(SaveError):
    """The file on disk is not the one that was opened (the game saved in the meantime)."""


class GameUnknownError(SaveError):
    """Windows did not say whether the game is open."""


# ---------- finding saves ----------
def find_saves() -> list[str]:
    """Saves of the game on this computer, most recent first."""
    base = os.path.join(paths.game_folder(), "Saved", "SaveGames")
    found = []
    try:
        for folder, dirs, files in os.walk(base):
            dirs[:] = [d for d in dirs if "backup" not in d.lower()]
            found += [os.path.join(folder, f) for f in files if re.fullmatch(r"UserData_\d+\.sav", f)]
    except OSError:
        pass
    return sorted(found, key=lambda p: -os.path.getmtime(p))


def game_running() -> bool | None:
    """None when there is no way to tell."""
    if os.name != "nt":
        return False
    try:
        out = subprocess.run(["tasklist", "/FO", "CSV", "/NH"], capture_output=True, text=True,
                             errors="replace", creationflags=_NO_WINDOW, timeout=20).stdout
    except (OSError, subprocess.SubprocessError):
        return None
    return GAME_PROCESS in out.lower() if out.strip() else None


# ---------- conversion ----------
def _uesave(command: str, source: str, target: str) -> None:
    exe = paths.uesave()
    if not os.path.exists(exe):
        raise SaveError(tr("The save converter (bin/uesave.exe) is missing. See the installation steps."))
    try:
        run = subprocess.run([exe, command, "-i", source, "-o", target], capture_output=True, text=True,
                             errors="replace", creationflags=_NO_WINDOW, timeout=120)
    except (OSError, subprocess.SubprocessError) as err:
        raise SaveError(t("The save converter could not run: {error}", error=err)) from err
    if run.returncode != 0 or not os.path.exists(target):
        lines = [x for x in (run.stderr or run.stdout or "").strip().splitlines() if x.strip()]
        raise SaveError(t("The save converter reported an error: {error}", error=lines[0] if lines else run.returncode))


def _payload_to_data(payload: bytes) -> dict:
    with tempfile.TemporaryDirectory(prefix="shutoko") as tmp:
        src, dst = os.path.join(tmp, "in.sav"), os.path.join(tmp, "out.json")
        with open(src, "wb") as f:
            f.write(payload)
        _uesave("to-json", src, dst)
        with open(dst, encoding="utf-8") as f:
            return json.load(f)


def _data_to_payload(data: dict) -> bytes:
    with tempfile.TemporaryDirectory(prefix="shutoko") as tmp:
        src, dst = os.path.join(tmp, "in.json"), os.path.join(tmp, "out.sav")
        with open(src, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
        _uesave("from-json", src, dst)
        with open(dst, "rb") as f:
            return f.read()


def _unwrap(raw: bytes) -> tuple[bytes, bool]:
    """Bare GVAS payload and whether the file used the newer 'CMTA' container."""
    magic = constants.SAVE_MAGIC
    if raw[:len(magic)] == magic:
        return raw[len(magic):], True
    return raw, False


def _wrap(payload: bytes, container: bool) -> bytes:
    if not container:
        return payload
    # The last 4 bytes are a CRC32 (little endian) of everything before them
    crc = zlib.crc32(payload[:-4]) & 0xFFFFFFFF
    return constants.SAVE_MAGIC + payload[:-4] + crc.to_bytes(4, "little")


def _same(a, b) -> bool:
    """Equal, allowing the rounding of values stored with single precision."""
    if isinstance(a, dict):
        return isinstance(b, dict) and a.keys() == b.keys() and all(_same(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return isinstance(b, list) and len(a) == len(b) and all(map(_same, a, b))
    if isinstance(a, bool) or isinstance(b, bool) or isinstance(a, str) or a is None:
        return a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return a == b or math.isclose(a, b, rel_tol=1e-6, abs_tol=1e-9)
    return a == b


# ---------- fields of a car ----------
# Name of a field -> where it lives in the car. The interface only knows the names.
_LEVELS = [x.split("::")[-1] for x in constants.LEVEL_RAW_STRINGS]
_AXLE = {"front": "Front", "rear": "Rear"}


def _inner(prop: dict) -> dict:
    return prop["Struct"]["Struct"]


class Car:
    """One garage car. ``get``/``set`` work with plain Python values, by field name."""

    def __init__(self, entry: dict) -> None:
        self.entry = entry

    @property
    def id(self) -> int:
        return self.entry["key"]["Int"]

    @property
    def s(self) -> dict:
        return _inner(self.entry["value"])

    @property
    def code(self) -> str:
        return self.s["CarNameId_0"]["Name"]

    @property
    def engine(self) -> str:
        return self.s["EngineNameId_0"]["Name"]

    @property
    def swapped(self) -> bool:
        return bool(self.s.get("IsReplacedEngine_0", {}).get("Bool", False))

    # -- locating values --
    def _slot(self, name: str):
        """(container, key) holding the raw value of a field, or None when this car does not have it."""
        kind, _, rest = name.partition(":")
        s = self.s
        try:
            if kind == "set":
                for e in car_setup._settings_map(s):
                    if e["key"]["Enum"].split("::")[-1] == rest:
                        return e["value"], "Int"
                return None
            if kind == "part":
                for e in s["TuneInfos_0"]["Map"]:
                    if e["key"]["Enum"].split("::")[-1] == rest:
                        return _inner(e["value"])["EquipLevel_0"], "Enum"
                return None
            if kind == "gear":
                values = car_setup._transmission(s)["GearRatios_0"]["Array"]["Base"]["Float"]
                return (values, int(rest)) if int(rest) < len(values) else None
            if kind == "final":
                return car_setup._transmission(s)["FinalGearRatio_0"], "Float"
            if kind == "reverse":
                return car_setup._transmission(s)["ReverseGearRatio_0"], "Float"
            if kind == "compound":
                return s[f"{_AXLE[rest]}TireType_0"], "Enum"
            if kind in ("tire", "disc"):
                side, _, key = rest.partition(":")
                prop = _inner(s[f"{_AXLE[side]}{'Tire' if kind == 'tire' else 'Brake'}_0"])[key]
                return prop, "Int"
            if kind == "plate":
                prop = _inner(s["LicensePlate_0"])[rest]
                return prop, "Enum" if rest == "Area_0" else "Int"
            if kind == "paint":
                paint = _inner(s["Paint_0"])
                slot, _, key = rest.partition(":")
                if not key:
                    prop = paint[slot]
                    return prop, "Bool" if "Bool" in prop else "Int"
                inner = _inner(paint[slot])
                if key == "Color_0":
                    return inner["Color_0"]["Struct"], "LinearColor"
                prop = inner[key]
                return prop, "Bool" if "Bool" in prop else "Float"
            if kind == "mileage":
                return s["Mileages_0"], "Double"
            if kind == "aura":
                return _inner(s["Effect_0"])["AuraNameId_0"], "Name"
            if kind == "code":
                return s["CarNameId_0"], "Name"
            if kind == "engine":
                return s["EngineNameId_0"], "Name"
        except (KeyError, TypeError, ValueError):
            return None
        return None

    def has(self, name: str) -> bool:
        return self._slot(name) is not None

    def get(self, name: str):
        slot = self._slot(name)
        if slot is None:
            return None
        raw = slot[0][slot[1]]
        kind = name.partition(":")[0]
        if kind == "part":
            return _LEVELS.index(raw.split("::")[-1])
        if kind in ("compound", "plate") and isinstance(raw, str):
            return raw.split("::")[-1]
        if kind == "paint" and slot[1] == "LinearColor":
            return car_setup.linear_to_hex(raw)
        return raw

    def set(self, name: str, value) -> None:
        slot = self._slot(name)
        if slot is None:
            raise KeyError(name)
        box, key = slot
        kind = name.partition(":")[0]
        if isinstance(value, float) and not math.isfinite(value):
            raise ValueError(tr("Type a number."))
        if kind == "part":
            value = "EVehicleTuneLevel::" + _LEVELS[value]
        elif kind == "compound":
            value = car_setup.TIRE_PREFIX + value
        elif kind == "plate" and key == "Enum":
            value = car_setup.PLATE_PREFIX + value
        elif kind == "paint" and key == "LinearColor":
            if value.lower() == self.get(name):
                return
            value = car_setup.hex_to_linear(value, box[key].get("a", 1.0))
        elif kind == "engine":
            # Back to its own engine: the game must not treat the car as swapped any more
            self.s["IsReplacedEngine_0"]["Bool"] = value != self.code
        elif kind == "code":
            if not self.swapped:
                self.s["EngineNameId_0"]["Name"] = value
            else:
                self.s["IsReplacedEngine_0"]["Bool"] = self.engine != value
        box[key] = value

    # -- convenience for the performance estimate --
    @property
    def gear_count(self) -> int:
        return len(car_setup._transmission(self.s)["GearRatios_0"]["Array"]["Base"]["Float"])

    def gears(self) -> tuple[list[float], float]:
        return [self.get(f"gear:{i}") for i in range(self.gear_count)], self.get("final")

    def levels(self) -> dict:
        return {k: _LEVELS[self.get(f"part:{k}")] for k in TUNE_KINDS if self.has(f"part:{k}")}

    def grip_setup(self) -> dict:
        return {"front_tire_type": self.get("compound:front") or "Medium",
                "rear_tire_type": self.get("compound:rear") or "Medium",
                "tcs": self.get("set:TCS") != 0, "torque_balance": self.get("set:TorqueBalane")}

    def field_names(self) -> list[str]:
        """Every field this car has, in the order they are reported."""
        names = ["code", "engine", "aura", "mileage"]
        names += [f"part:{k}" for k in TUNE_KINDS]
        names += [f"gear:{i}" for i in range(self.gear_count)] + ["final", "reverse"]
        names += [f"set:{key}" for _, key, _ in car_setup.SETTING_FIELDS]
        for side in _AXLE:
            names.append(f"compound:{side}")
            names += [f"tire:{side}:{k}" for k, _ in car_setup.TIRE_FIELDS]
            names += [f"disc:{side}:{k}" for k, _ in car_setup.BRAKE_FIELDS]
        names += ["paint:IsGenuine_0", "paint:MainBodyColor_0", "paint:SubBodyColor_0"]
        names += [f"paint:{slot}:{k}" for slot in ("MainColor_0", "SubColor_0")
                  for k in ("IsEnable_0", "Color_0", "Color_Metal_0", "Color_Mat_0")]
        names += ["plate:Area_0"] + [f"plate:{k}" for k, _ in car_setup.PLATE_NUMBERS]
        return [n for n in names if self.has(n)]


# ---------- the player ----------
INT32, INT64 = 2 ** 31 - 1, 2 ** 63 - 1
# key in the save, type, template for saves that do not have it yet, biggest value
PLAYER_FIELDS = {
    "Cp_0": ("Int64", constants.PLJ_CP, INT64),
    "UpperLimitCP_0": ("Int64", None, INT64),
    "CumulativeAcquisitionCP_0": ("Int64", constants.PLJ_SUM_CP, INT64),
    "PP_0": ("Int", constants.PLJ_PP, INT32),
    "MaxGarageMyCarNum_0": ("Int", None, INT32),
    "TotalMileages_0": ("Double", constants.PLJ_SUM_MILE, 1e12),
    "Day_0": ("Int", constants.PLJ_DAY, INT32),
    "WinNum_0": ("Int", constants.PLJ_WIN, INT32),
    "LoseNum_0": ("Int", constants.PLJ_LOSS, INT32),
    "DrawNum_0": ("Int", constants.PLJ_DRAW, INT32),
    "MaxWiningStreak_0": ("Int", constants.PLJ_WIN_STRK, INT32),
}

UNLOCKS = ("dealer", "livery", "engine", "rivals")
_NAME_ARRAY = {"tag": {"data": {"Array": {"Other": "NameProperty"}}}, "Array": {"Base": {"Name": []}}}
# rival -> wins that let the story go on when a rematch is stuck
_STUCK_RIVALS = {"Rival_0027": 5, "Boss_0012_2": 2, "Boss_0013_2": 2, "Boss_0014_2": 2}
# parts of a car that a preset carries
_LOOKS = ("Paint_0", "BodyStickers_0", "RearWingStickers_0", "WindowStickers_0")
_PRESET = _LOOKS + ("FrontBrake_0", "RearBrake_0", "FrontTire_0", "RearTire_0", "FrontWheelInfo_0",
                    "RearWheelInfo_0", "DressUpInfo_0", "TuneInfos_0", "EngineNameId_0",
                    "IsReplacedEngine_0", "SettingInfo_0")


class SaveFile:
    def __init__(self, path: str) -> None:
        """Read a save. Raises SaveError, and nothing else changes, when the file is not a valid one."""
        try:
            with open(path, "rb") as f:
                raw = f.read()
        except OSError as err:
            raise SaveError(t("Could not read the file: {error}", error=err.strerror or err)) from err
        payload, container = _unwrap(raw)
        if payload[:4] != b"GVAS":
            raise SaveError(tr("This file is not a Tokyo Xtreme Racer save."))
        data = _payload_to_data(payload)
        self._setup(path, raw, container, data)

    def _setup(self, path: str, raw: bytes, container: bool, data: dict) -> None:
        try:
            user = data["root"]["properties"]["user_info_0"]["Struct"]["Struct"]
            user["MyCars_0"]["Map"]
        except (KeyError, TypeError):
            raise SaveError(tr("This save has no garage data, so it cannot be edited here.")) from None
        user["MyCars_0"]["Map"].sort(key=lambda e: e["key"]["Int"])      # the order the game shows
        self.path, self.container, self._raw = path, container, raw
        self._text = json.dumps(data)          # quick way to get fresh copies
        self.original, self.data = data, json.loads(self._text)
        self.__dict__.pop("_old_plates", None)
        self.__dict__.pop("_old_copies", None)

    # -- reading --
    @staticmethod
    def _user(data: dict) -> dict:
        return data["root"]["properties"]["user_info_0"]["Struct"]["Struct"]

    @property
    def user(self) -> dict:
        return self._user(self.data)

    def cars(self) -> list[Car]:
        return [Car(e) for e in self.user["MyCars_0"]["Map"]]

    def car(self, car_id: int) -> Car | None:
        return next((c for c in self.cars() if c.id == car_id), None)

    # The game shows the cars by number. Here the order is the one of the list, and every car keeps the number it has in the
    # file until the save is written: that is how the program knows which car is which.
    def order(self, wanted: list[int] | None = None) -> list[int]:
        """Numbers of the cars in the order they are, or as they would be in the ``wanted`` one (cars it leaves out go last)."""
        ids = [e["key"]["Int"] for e in self.user["MyCars_0"]["Map"]]
        if wanted is None:
            return ids
        place = {car_id: i for i, car_id in enumerate(wanted)}
        return sorted(ids, key=lambda i: place.get(i, len(place)))

    def set_order(self, ids: list[int]) -> None:
        place = {car_id: i for i, car_id in enumerate(self.order(ids))}
        self.user["MyCars_0"]["Map"].sort(key=lambda e: place[e["key"]["Int"]])

    def numbers(self) -> dict[int, int]:
        """Number each car will have in the game: the same numbers, handed out in the order of the list."""
        ids = self.order()
        return dict(zip(ids, sorted(ids)))

    def saved_car(self, car_id: int) -> Car | None:
        """The same car as it is in the file."""
        return next((Car(e) for e in self._user(self.original)["MyCars_0"]["Map"] if e["key"]["Int"] == car_id), None)

    @property
    def slots(self) -> int:
        return self.player("MaxGarageMyCarNum_0")

    def player(self, key: str, saved: bool = False):
        kind = PLAYER_FIELDS[key][0]
        value = self._user(self.original if saved else self.data).get(key, {}).get(kind, 0)
        return round(value / 1000, 1) if key == "TotalMileages_0" else value

    def set_player(self, key: str, value) -> None:
        kind, template, top = PLAYER_FIELDS[key]
        if not 0 <= value <= top:
            raise ValueError(t("The biggest value the save can hold is {max}.", max=f"{top:,.0f}"))
        if value == self.player(key, saved=True):
            before = self._user(self.original).get(key)
            if before is None:
                self.user.pop(key, None)
            else:
                self.user[key] = copy.deepcopy(before)
            return
        if key not in self.user:
            if template is None:
                raise ValueError(tr("This save does not have this value."))
            self.user.update(copy.deepcopy(template))
        self.user[key][kind] = float(value) * 1000.0 if key == "TotalMileages_0" else int(value)

    # -- garage --
    def _home_area(self) -> str:
        """Region of most cars in the garage, for the plates of new ones."""
        seen = [a for a in (c.get("plate:Area_0") for c in self.cars()) if a in plates.areas()]
        return max(seen, key=seen.count) if seen else "Tokyo_Shinagawa"

    def add_cars(self, codes: list[str], paint: dict | None = None) -> list[int]:
        """New cars, in the given paint (see car_colors) or in the color of their pictures."""
        free = self.slots - len(self.cars())
        if len(codes) > free:
            raise SaveError(t("There is room for {n} more car(s). Increase the garage slots in Player first.", n=free) if free > 0 else
                            tr("The garage is full. Increase the garage slots in Player first."))
        ids, area = [], self._home_area()
        counter = self.user["MyCarIdSrc_0"]
        for code in codes:
            new_id = max([counter["Int"]] + [c.id for c in self.cars()]) + 1
            entry = copy.deepcopy(constants.PLC_TEMPLATE)
            entry["key"]["Int"] = new_id
            car = entry["value"]["Struct"]["Struct"]
            car["CarNameId_0"]["Name"] = car["EngineNameId_0"]["Name"] = code
            new = Car(entry)
            self._make_stock(new)
            first = car_colors.first_choice(code)
            for name, value in (car_colors.fields(paint or first) | plates.fields(plates.draw(plates.kind(code), area))).items():
                new.set(name, value)
            # the color the car left the shop with stays on record even under an own color
            car["OrgGenuineColor_0"]["Int"] = first["factory"] if paint is None or paint["factory"] is None else paint["factory"]
            self.user["MyCars_0"]["Map"].append(entry)
            counter["Int"] = new_id
            ids.append(new_id)
        return ids

    @staticmethod
    def _make_stock(car: Car) -> None:
        """The template is an AE86: give the new car its own gears and tires."""
        spec = car_specs.get(car.code)
        if not spec:
            return
        car_setup._transmission(car.s)["GearRatios_0"]["Array"]["Base"]["Float"] = [float(g) for g in spec["gears"]]
        car.set("final", float(spec["final"]))
        car.set("reverse", float(spec["reverse"]))
        for side in _AXLE:
            size = car_specs.tire(car.code, side)
            for key, value in zip(("Width_0", "AspectRatio_0", "Inchi_0"), size or ()):
                car.set(f"tire:{side}:{key}", value)
        if settings_locked(car.code):            # these come lowered, with their own camber and offset
            SaveFile._as_the_game_gives(car)

    @staticmethod
    def _as_the_game_gives(car: Car) -> None:
        """Gears and settings of a locked car as they come from the game and, when the parts are locked too, the engine, parts, tires and brakes."""
        spec, own = car_specs.get(car.code), car_specs.original_settings(car.code)
        if not spec or not own:
            raise SaveError(tr("There is no data about the original settings of this car."))
        own = dict(own)
        stretch, new = own.pop("stretch"), copy.deepcopy(constants.PLC_TEMPLATE["value"]["Struct"]["Struct"])
        settings = car_setup._settings_map(new)
        sample = copy.deepcopy(settings[0])
        enum = sample["key"]["Enum"].rpartition("::")[0]
        settings[:] = [copy.deepcopy(sample) | {"key": {"Enum": f"{enum}::{key}"}, "value": {"Int": value}} for key, value in own.items()]
        gears = car_setup._transmission(new)
        gears["GearRatios_0"]["Array"]["Base"]["Float"] = [float(g) for g in spec["gears"]]
        gears["NumberOfGears_0"]["Int"] = len(spec["gears"])
        gears["FinalGearRatio_0"]["Float"], gears["ReverseGearRatio_0"]["Float"] = float(spec["final"]), float(spec["reverse"])
        car.s["SettingInfo_0"] = new["SettingInfo_0"]
        if not parts_locked(car.code):
            return
        car.set("engine", car.code)
        for i, (side, axle) in enumerate(_AXLE.items()):
            color = _inner(car.s[f"{axle}Brake_0"])["CaliperColor_0"]
            for key in (f"{axle}Tire_0", f"{axle}TireType_0", f"{axle}Brake_0"):
                car.s[key] = new[key]
            _inner(car.s[f"{axle}Brake_0"])["CaliperColor_0"] = color          # only the look
            for key, value in zip(("Width_0", "AspectRatio_0", "Inchi_0", "Pulling_0"), (*(car_specs.tire(car.code, side) or ()), stretch[i])):
                car.set(f"tire:{side}:{key}", value)
        car.s["TuneInfos_0"] = new["TuneInfos_0"]

    def with_original(self, car_id: int) -> Car | None:
        """The car with its original settings, when the game keeps it locked and it is not like that already."""
        car = self.car(car_id)
        if car is None or not settings_locked(car.code):
            return None
        new = Car(copy.deepcopy(car.entry))
        try:
            self._as_the_game_gives(new)
        except SaveError:
            return None
        names = dict.fromkeys(new.field_names() + car.field_names())
        return new if any(not _same(new.get(n), car.get(n)) for n in names) else None

    def _first_plate(self, car: Car) -> dict | None:
        """The plate the car had in the oldest copy of the save that has it. The game makes up the plate when it hands
        the car over, so no table has it. Cars come and never go back, so the copies can be searched by halves."""
        log = self._own_log(self._number_log())
        if not hasattr(self, "_old_plates"):
            self._old_plates, self._old_copies = {}, [path for path, _ in reversed(self.backups())]

        def load(i: int) -> dict | None:
            if i not in self._old_plates:
                try:
                    self._old_plates[i] = {(c.id, c.code): plates.read(c) for c in SaveFile(self._old_copies[i]).cars()}
                except (SaveError, OSError, KeyError, TypeError, ValueError):
                    self._old_plates[i] = None                      # unreadable copy: skip it
            return self._old_plates[i]

        def plate(i: int) -> dict | None:
            data = load(i)
            if data is None:
                return None
            return data.get((self._number_then(car.id, self._old_copies[i], log), car.code))

        low, high, best = 0, len(self._old_copies), None
        if high and load(0) is not None:
            best = plate(0)
            if best is not None:
                return best
            low = 1
        while low < high:
            middle = (low + high) // 2
            probe = middle
            while probe < high and load(probe) is None:
                probe += 1
            if probe == high:
                high = middle
                continue
            found = plate(probe)
            if found is not None:
                best, high = found, middle
            else:
                low = probe + 1
        if best is not None:
            return best
        saved = self.saved_car(car.id)
        return plates.read(saved) if saved and saved.code == car.code else None

    def with_original_look(self, car_id: int) -> Car | None:
        """The car looking the way the game hands it over, when it is one of the locked ones and does not look like that already."""
        car = self.car(car_id)
        if car is None or not parts_locked(car.code):
            return None
        new, stock = Car(copy.deepcopy(car.entry)), Car(copy.deepcopy(car.entry))
        try:
            self._as_the_game_gives(stock)
        except SaveError:
            return None
        plain = copy.deepcopy(constants.PLC_TEMPLATE["value"]["Struct"]["Struct"])
        for name, value in car_colors.fields(car_colors.first_choice(car.code)).items():
            new.set(name, value)
        car_looks.set_wheels(new, _AXLE, "Normal", saved=self.saved_car(car_id))
        saved = self.saved_car(car_id)
        if saved and not car_looks.has_neon(saved):    # lights that were only tried on leave nothing behind
            for key in ("Neons_0", "HaveNeons_0"):
                new.s[key] = copy.deepcopy(saved.s[key])
        elif car_looks.has_neon(new):
            car_looks.set_neon(new, car_looks.NEON_PLACES, 0, 0)
        for key in ("DressUpInfo_0", "Effect_0", *car_looks.STICKERS):
            new.s[key] = plain[key]
        for axle in _AXLE.values():                    # what shows of the tires, the brakes and the suspension
            new.s[f"{axle}Tire_0"], new.s[f"{axle}Brake_0"] = stock.s[f"{axle}Tire_0"], plain[f"{axle}Brake_0"]
            for key in ("RideHeight", "Camber", "Toe", "Offset"):
                if new.has(f"set:{key}{axle}"):
                    new.set(f"set:{key}{axle}", stock.get(f"set:{key}{axle}"))

        def differs() -> bool:
            return (any(not _same(new.get(n), car.get(n)) for n in car.field_names()) or bool(car_looks.changed(new, car))
                    or not _same(new.s["Effect_0"], car.s["Effect_0"]))

        look = differs()                               # the copies are only read when they can matter
        plate = self._first_plate(car)
        for name, value in plates.fields(plate or {}).items():
            new.set(name, value)
        return new if look or differs() else None

    def restore_original(self, car_id: int, look: bool = False) -> None:
        new = self.with_original_look(car_id) if look else self.with_original(car_id)
        for e in self.user["MyCars_0"]["Map"]:
            if new and e["key"]["Int"] == car_id:
                e["value"] = new.entry["value"]

    def remove_car(self, car_id: int) -> None:
        cars = self.user["MyCars_0"]["Map"]
        if len(cars) <= 1:
            raise SaveError(tr("The garage needs at least one car."))
        cars[:] = [e for e in cars if e["key"]["Int"] != car_id]
        current = self.user.get("SelectedMyCarId_0")
        if current and current.get("Int") == car_id:
            current["Int"] = cars[0]["key"]["Int"]       # the game must not look for a car that is gone

    def reset_car(self, car_id: int) -> None:
        cars, saved = self.user["MyCars_0"]["Map"], self.saved_car(car_id)
        for i, e in enumerate(cars):
            if e["key"]["Int"] == car_id and saved:
                cars[i] = copy.deepcopy(saved.entry)

    def export_preset(self, car_id: int, path: str) -> None:
        car = self.car(car_id)
        preset = {k: car.s[k] for k in _PRESET if k in car.s}
        preset["CarCode"] = car.code
        with open(path, "w", encoding="utf-8") as f:
            json.dump(preset, f, separators=(",", ":"), ensure_ascii=False)

    def import_preset(self, car_id: int, path: str) -> bool:
        """Apply a preset. Returns False when it was made for another car and only the look was used."""
        try:
            with open(path, encoding="utf-8") as f:
                preset = json.load(f)
            if not isinstance(preset, dict) or not all(isinstance(preset[k], dict) and "tag" in preset[k] for k in _LOOKS):
                raise ValueError
        except (OSError, ValueError, KeyError, AttributeError, RecursionError) as err:
            raise SaveError(tr("This file is not a car preset.")) from err
        car = self.car(car_id)
        made_for = preset.get("CarCode")
        try:
            if made_for is None and not preset.get("IsReplacedEngine_0", {}).get("Bool"):
                made_for = preset.get("EngineNameId_0", {}).get("Name")
        except AttributeError:
            raise SaveError(tr("This file is not a car preset.")) from None
        same = made_for is None or made_for == car.code
        new = Car(copy.deepcopy(car.entry))
        for key in (_PRESET if same else _LOOKS):
            if key in preset and key in car.s:
                new.s[key] = copy.deepcopy(preset[key])
        self._check_preset(car, new, car.code if same else made_for)
        car.entry["value"] = new.entry["value"]
        return same

    @staticmethod
    def _lost_or_unknown(old: Car, new: Car) -> bool:
        """A field that went away, or a setting or part the game does not know."""
        own = car_specs.original_settings(old.code)           # a locked car may have only the settings the game gives it
        optional = {f"set:{k}" for _, k, _ in car_setup.SETTING_FIELDS if own is not None and k not in own}
        if set(old.field_names()) - set(new.field_names()) - optional:
            return True
        names = lambda rows: {e["key"]["Enum"].split("::")[-1] for e in rows}
        known = {k for _, k, _ in car_setup.SETTING_FIELDS}
        return bool(names(car_setup._settings_map(new.s)) - names(car_setup._settings_map(old.s)) - known
                    or names(new.s["TuneInfos_0"]["Map"]) - set(TUNE_KINDS))

    def _check_preset(self, old: Car, new: Car, made_for: str) -> None:
        """A preset may come from anyone: what it changes has to be something the game has and the converter takes."""
        from . import look_file                        # here: only presets need it
        def odd(car: Car) -> int:                      # judged as the car the values came from
            seen = Car(copy.deepcopy(car.entry))
            if made_for in patch_constants.Cars:
                seen.s["CarNameId_0"]["Name"] = made_for
            return look_file.skipped(seen)
        if not os.path.exists(paths.uesave()):         # or the preset would take the blame
            raise SaveError(tr("The save converter (bin/uesave.exe) is missing. See the installation steps."))
        try:
            if not isinstance(new.s["IsReplacedEngine_0"]["Bool"], bool) or new.gear_count != old.gear_count:
                raise ValueError
            if self._lost_or_unknown(old, new) or limits.refused(new, old) or odd(new) > odd(old):
                raise ValueError
            data = copy.deepcopy(self.data)
            next(e for e in self._user(data)["MyCars_0"]["Map"] if e["key"]["Int"] == new.id)["value"] = new.entry["value"]
            if not _same(data, _payload_to_data(_data_to_payload(data))):
                raise ValueError
        except (SaveError, KeyError, TypeError, ValueError, IndexError, AttributeError) as err:
            raise SaveError(tr("This preset has values the game does not have, so nothing was changed.")) from err

    # -- parts the player may buy --
    def open_levels(self) -> dict:
        """Highest level of each part unlocked in the perk tree (0 = only the original part)."""
        top = dict.fromkeys(TUNE_KINDS, 0)
        try:
            for kind, level in zip(TUNE_KINDS, self.user["MyOpenTuneLevel_0"]["Array"]["Base"]["Enum"]):
                name = level.split("::")[-1]
                top[kind] = _LEVELS.index(name) if name in _LEVELS else 0
        except (KeyError, TypeError):
            for kind in TUNE_KINDS:
                top[kind] = self._perk_level(kind)
        # one perk opens the tires of both axles, and the game only writes it down for the front ones
        top["FrontTire"] = top["RearTire"] = max(top["FrontTire"], top["RearTire"])
        return {k: min(n, PART_MAX[k]) for k, n in top.items()}

    def _perk_level(self, kind: str) -> int:
        row = {"FrontTire": "tire", "RearTire": "tire", "Nitro": "nitrosystem"}.get(kind, kind.lower())
        best = 0
        try:
            for tree in _inner(self.user["Perk_0"])["CategoryStatuses_0"]["Map"]:
                if tree["key"]["Name"] != "TuneTree":
                    continue
                for perk in _inner(tree["value"])["Statuses_0"]["Map"]:
                    name, _, level = perk["key"]["Name"].rpartition("_")
                    if name.lower() == row and level.isdigit() and perk["value"]["Enum"].endswith("::STS_ACQUIRED"):
                        best = max(best, int(level))
        except (KeyError, TypeError):
            pass
        return best

    # -- unlocks: they only add, never take anything away --
    def _names(self, key: str) -> list:
        prop = self.user.setdefault(key, copy.deepcopy(_NAME_ARRAY))
        return prop["Array"]["Base"].setdefault("Name", [])

    def _missing(self, key: str, wanted) -> list:
        have = set(self.user.get(key, {}).get("Array", {}).get("Base", {}).get("Name", []))
        return [x for x in dict.fromkeys(wanted) if x not in have]

    def _perks(self) -> list:
        return _inner(self.user["Perk_0"])["AcquiredPerks_0"]["Map"]

    def _missing_perks(self) -> list:
        try:
            have = {p["key"]["Enum"] for p in self._perks()}
        except (KeyError, TypeError):
            return []
        return [p for p in (patch_constants.PLPJ_EG_SWAP, patch_constants.PLPJ_AURA) if p["key"]["Enum"] not in have]

    def _stuck(self) -> list:
        out = []
        for e in self.user.get("RivalSituations_0", {}).get("Map", []):
            need = _STUCK_RIVALS.get(e["key"].get("Name"))
            if need:
                info = e["value"]["Struct"]["Struct"]
                if 1 <= info["WinNum_0"]["Int"] < need:
                    out.append((info, need))
        return out

    _LIVERY = (("UnlockVinyls_0", "Vinyls"), ("UnlockStickers_0", "Stickers"), ("UnlockAuras_0", "Aura"))

    def pending_unlock(self, which: str) -> list[int]:
        """How many things an unlock would add: one number, or one per kind for the livery."""
        if which == "dealer":
            return [len(self._missing("CanBoughtCarNameIds_0", patch_constants.Cars))]
        if which == "livery":
            return [len(self._missing(key, getattr(patch_constants, src))) for key, src in self._LIVERY]
        if which == "engine":
            return [len(self._missing_perks())]
        return [len(self._stuck())]

    def unlock(self, which: str) -> None:
        if which == "dealer":
            self.unlock_dealer(patch_constants.Cars)
        elif which == "livery":
            for key, src in self._LIVERY:
                self._names(key).extend(self._missing(key, getattr(patch_constants, src)))
        elif which == "engine":
            self._perks().extend(copy.deepcopy(self._missing_perks()))
        elif which == "rivals":
            for info, need in self._stuck():
                info["WinNum_0"]["Int"] = need
                if "NumOfWinsWithoutNitro_0" in info:
                    info["NumOfWinsWithoutNitro_0"]["Int"] = need

    _UNLOCK_KEYS = {"dealer": ("CanBoughtCarNameIds_0",), "livery": tuple(k for k, _ in _LIVERY),
                    "engine": ("Perk_0",), "rivals": ("RivalSituations_0",)}

    def unlock_dealer(self, codes) -> int:
        new = self._missing("CanBoughtCarNameIds_0", codes)
        self._names("CanBoughtCarNameIds_0").extend(new)
        return len(new)

    def undo_unlock(self, which: str) -> None:
        saved = self._user(self.original)
        for key in self._UNLOCK_KEYS[which]:
            if key in saved:
                self.user[key] = copy.deepcopy(saved[key])
            else:
                self.user.pop(key, None)

    def unlock_changed(self, which: str) -> bool:
        saved = self._user(self.original)
        return any(self.user.get(k) != saved.get(k) for k in self._UNLOCK_KEYS[which])

    # -- what changed --
    def car_changed(self, car_id: int) -> bool:
        car, saved = self.car(car_id), self.saved_car(car_id)
        return saved is None or (car is not None and car.entry != saved.entry)

    def changes(self) -> list[tuple]:
        """Differences between the file and the edited data, as tuples for the interface to describe:

        ("added"|"removed", code) · ("field", car, name, old, new) · ("look", car) ·
        ("order",) · ("player", key, old, new) · ("unlock", which)
        """
        out = []
        now, then = {c.id: c for c in self.cars()}, {Car(e).id: Car(e) for e in self._user(self.original)["MyCars_0"]["Map"]}
        out += [("removed", then[i].code) for i in then if i not in now]
        for i, car in now.items():
            if i not in then:
                out.append(("added", car.code))
                continue
            if car.entry == then[i].entry:
                continue
            rest = copy.deepcopy(car)
            for name in dict.fromkeys(car.field_names() + then[i].field_names()):
                old, new = then[i].get(name), car.get(name)
                if old != new:
                    out.append(("field", car, name, old, new))
                    if old is not None and new is not None:
                        a, b = rest._slot(name), then[i]._slot(name)
                        a[0][a[1]] = b[0][b[1]]
            rest.s["IsReplacedEngine_0"] = then[i].s["IsReplacedEngine_0"]
            if {n for n in car.field_names()} ^ {n for n in then[i].field_names()}:
                rest.s["SettingInfo_0"] = then[i].s["SettingInfo_0"]         # a setting that came or went is already listed
            if rest.entry != then[i].entry:
                out.append(("look", car))
        if any(a != b for a, b in self.numbers().items()):
            out.append(("order",))
        out += [("player", k, self.player(k, saved=True), self.player(k)) for k in PLAYER_FIELDS
                if self.player(k) != self.player(k, saved=True)]
        out += [("unlock", w) for w in UNLOCKS if self.unlock_changed(w)]
        return out

    @property
    def changed(self) -> bool:
        return self.data != self.original

    def discard(self) -> None:
        self.data = json.loads(self._text)

    # -- writing --
    @staticmethod
    def _backup_folder_for(path: str) -> str:
        # One folder per account, because every account has a file with the same name
        owner = os.path.basename(os.path.dirname(os.path.abspath(path))) or "saves"
        return os.path.join(paths.game_folder(), "Saved", "SaveGamesBackup", owner)

    @staticmethod
    def _backup_pattern(path: str) -> re.Pattern[str]:
        stem = os.path.splitext(os.path.basename(path))[0]
        return re.compile(re.escape(stem) + r" (\d{4}-\d\d-\d\d \d\d-\d\d-\d\d)(?: (\d+))?\.sav")

    def backup_folder(self) -> str:
        return self._backup_folder_for(self.path)

    def _backups_in(self, folder: str, path: str) -> list[tuple[str, datetime.datetime]]:
        pattern = self._backup_pattern(path)
        out = []
        try:
            for name in os.listdir(folder):
                m = pattern.fullmatch(name)
                if m:
                    out.append((os.path.join(folder, name),
                                datetime.datetime.strptime(m.group(1), "%Y-%m-%d %H-%M-%S"),
                                int(m.group(2) or 1)))
        except OSError:
            pass
        return [(p, dt) for p, dt, _ in sorted(out, reverse=True, key=lambda x: (x[1], x[2]))]

    def backups(self) -> list[tuple[str, datetime.datetime]]:
        """Backups of this save made by the program, newest first."""
        return self._backups_in(self.backup_folder(), self.path)

    def _backup(self, path: str) -> str:
        same = (os.path.abspath(path) == os.path.abspath(self.path)
                or (os.path.exists(path) and os.path.exists(self.path) and os.path.samefile(path, self.path)))
        folder = self.backup_folder() if same else self._backup_folder_for(path)
        os.makedirs(folder, exist_ok=True)
        stem = os.path.splitext(os.path.basename(path))[0]
        stamp = datetime.datetime.now().strftime("%Y-%m-%d %H-%M-%S")
        target, n = os.path.join(folder, f"{stem} {stamp}.sav"), 2
        while os.path.exists(target):
            target, n = os.path.join(folder, f"{stem} {stamp} {n}.sav"), n + 1
        shutil.copy2(path, target)
        with open(path, "rb") as a, open(target, "rb") as b:
            if a.read() != b.read():
                raise SaveError(tr("The backup copy could not be confirmed, so nothing was written."))
        for old, _ in self._backups_in(folder, path)[BACKUPS_KEPT:-1]:  # the first one stays: it has the cars before any change
            try:
                os.remove(old)
            except OSError:
                pass
        if same:
            self.__dict__.pop("_old_plates", None)
            self.__dict__.pop("_old_copies", None)
        return target

    # Which numbers changed after each backup, so that a car can still be found in the older ones
    def _read_number_log(self) -> list[tuple[str, dict[int, int]]] | None:
        """Read car-numbers.json; [] when missing, None when an existing file cannot be read or parsed."""
        try:
            with open(os.path.join(self.backup_folder(), "car-numbers.json"), encoding="utf-8") as f:
                raw = json.load(f)
        except FileNotFoundError:
            return []
        except (OSError, ValueError):
            return None
        try:
            if not isinstance(raw, list):
                return None
            return [(str(name), {int(a): int(b) for a, b in moved.items()}) for name, moved in raw]
        except (ValueError, TypeError, AttributeError):
            return None

    def _number_log(self) -> list[tuple[str, dict[int, int]]]:
        return self._read_number_log() or []

    def _own_log(self, log: list) -> list:
        pattern = self._backup_pattern(self.path)
        return [(name, moved) for name, moved in log if isinstance(name, str) and pattern.fullmatch(name)]

    def _log_numbers(self, backup: str | None, moved: dict[int, int]) -> None:
        if not backup or not moved:
            return
        path = os.path.join(self.backup_folder(), "car-numbers.json")
        log = self._read_number_log()
        if log is None:                                        # set the unreadable one aside and start another
            try:
                os.replace(path, f"{path[:-5]} {datetime.datetime.now():%Y-%m-%d %H-%M-%S}.bad.json")
            except OSError:
                return
            log = []
        log.append((os.path.basename(backup), moved))
        try:
            self._replace(path, json.dumps(log).encode("utf-8"))
        except (OSError, SaveError):
            pass                                               # only the original plates of rival cars depend on it

    @staticmethod
    def _copy_age(path: str) -> tuple[str, int]:
        """To compare the date in the names of two backups ("UserData_00 2026-01-31 10-20-30 2.sav")."""
        m = re.search(r"(\d{4}-\d\d-\d\d \d\d-\d\d-\d\d)(?: (\d+))?\.sav$", path)
        return (m.group(1), int(m.group(2) or 1)) if m else ("", 0)

    def _number_then(self, car_id: int, backup: str, log: list) -> int:
        """The number that a car of the file had when a backup was made."""
        pattern = self._backup_pattern(self.path)
        for name, moved in reversed(log):
            if not isinstance(name, str) or not pattern.fullmatch(name):
                continue
            if self._copy_age(name) < self._copy_age(backup):
                break
            car_id = next((a for a, b in moved.items() if b == car_id), car_id)
        return car_id

    @staticmethod
    def _replace(path: str, raw: bytes) -> None:
        folder = os.path.dirname(os.path.abspath(path))
        fd, tmp = tempfile.mkstemp(prefix=".shutoko", suffix=".tmp", dir=folder)
        try:
            with os.fdopen(fd, "wb") as f:
                f.write(raw)
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmp, path)
        except BaseException:
            try:
                os.remove(tmp)
            except OSError:
                pass
            raise
        with open(path, "rb") as f:
            if f.read() != raw:
                raise SaveError(tr("The file was written, but reading it back gave something else. Restore the backup copy."))

    def write(self, path: str | None = None, overwrite_newer: bool = False) -> str | None:
        """Write the edited data to the opened file, or to ``path`` ("save a copy as").

        Returns the backup made, if any. ``moved`` tells the cars of the open save that got another number.
        """
        self.moved: dict[int, int] = {}
        target = path or self.path
        same_file = os.path.exists(target) and os.path.exists(self.path) and os.path.samefile(target, self.path)
        if same_file and not overwrite_newer:
            with open(target, "rb") as f:
                if f.read() != self._raw:
                    raise SaveChangedError(tr("The game (or another program) changed this save after you opened it."))
        moved, data = {a: b for a, b in self.numbers().items() if a != b}, self.data
        if moved:
            data = copy.deepcopy(data)
            user = self._user(data)
            for key in [e["key"] for e in user["MyCars_0"]["Map"]] + [user.get("SelectedMyCarId_0") or {}]:
                if "Int" in key:
                    key["Int"] = moved.get(key["Int"], key["Int"])
        payload = _data_to_payload(data)
        check = _payload_to_data(payload)
        if not _same(data, check):
            raise SaveError(tr("The converted save does not match your changes, so nothing was written."))
        raw = _wrap(payload, self.container)
        try:
            backup = self._backup(target) if os.path.exists(target) else None
            self._replace(target, raw)
        except OSError as err:
            raise SaveError(t("Could not write the file: {error}", error=err.strerror or err)) from err
        if path is None or same_file:
            self._log_numbers(backup, moved)
            self.moved = moved
            self._setup(self.path, raw, self.container, check)
        return backup

    def restore(self, backup: str) -> str | None:
        """Put a backup back in place of the current save (which is backed up first)."""
        checked = SaveFile(backup)                 # refuses a damaged copy
        try:
            made = self._backup(self.path) if os.path.exists(self.path) else None
            self._replace(self.path, checked._raw)
        except OSError as err:
            raise SaveError(t("Could not write the file: {error}", error=err.strerror or err)) from err
        log, then = self._own_log(self._number_log()), {}
        for car_id in {n for _, moved in log for n in moved}:
            then[car_id] = self._number_then(car_id, backup, log)
        self._log_numbers(made, {a: b for a, b in then.items() if a != b})
        self._setup(self.path, checked._raw, checked.container, checked.original)
        return made
