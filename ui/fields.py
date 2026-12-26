"""What each value of a car is called, which range it has and how it is written on screen."""

from __future__ import annotations

from utils import auras, car_colors, car_setup, plates, tire_limits
from utils.i18n import T, t, tr

from .kit import num

FRONT, REAR = "Front", "Rear"

# (label, help, field name with {} for the axle, min, max, step in the save)
SPRINGS = [
    ("Springs", "Higher leans less but feels the bumps more", "Spring", -5, 5, 1),
    ("Dampers", "Higher settles the car faster", "Dumper", -15, 15, 1),
    ("Damper balance", "Higher holds the extension more, lower the compression", "DumperBalance", 0, 100, 1),
    ("Anti-roll bar", "Softer keeps the car calmer when you brake in a corner", "Stabilizer", -5, 5, 1),
]
HEIGHT = [
    ("Ride height", "Small effect. Lower leans a little less", "RideHeight", -50, 50, 10),
    ("Camber", "The best value depends on the suspension of the car", "Camber", -100, 100, 10),
    ("Toe", "Points the wheels in (+) or out (−). 0 is the fastest", "Toe", -5, 5, 1),
    ("Wheel offset", "Mostly for the look, almost no effect on handling", "Offset", 0, 100, 10),
]
BRAKES = [("Brake balance", "Lower brakes less on that axle", "BrakeBalane", -10, 0, 1)]
DIFF = [
    ("Pre-load", "How much both wheels always pull together", "LSD{}InitialTorque", 0, 10, 1),
    ("Lock", "Higher puts more power down, but turns less", "LSD{}Ratio", 0, 10, 1),
    ("Type", "2 way also locks off the throttle", "LSDType{}", 0, 2, 1),
]
_RANGE = {}
_LABEL = {}
for _group in (SPRINGS, HEIGHT, BRAKES, DIFF):
    for _l, _h, _f, _lo, _hi, _st in _group:
        for _axle in (FRONT, REAR):
            _key = _f.format(_axle) if "{}" in _f else _f + _axle
            _RANGE["set:" + _key] = (_lo, _hi, _st)
            _LABEL["set:" + _key] = (_l, _axle)
_RANGE |= {"set:TorqueBalane": (0, 100, 1), "set:LSDCenterInitialTorque": (0, 10, 1), "set:LSDCenterRatio": (0, 10, 1),
           "set:TCS": (0, 1, 1), "set:ABS": (0, 1, 1)}
_LABEL |= {"set:TorqueBalane": ("Torque to the rear", None), "set:TCS": ("Traction control (TCS)", None),
           "set:ABS": ("Anti-lock brakes (ABS)", None), "set:LSDCenterInitialTorque": ("Center pre-load", None),
           "set:LSDCenterRatio": ("Center lock", None), "set:Downforce": ("Downforce", None),
           "set:TractionControl": ("Traction control", None), "final": ("Final gear", None),
           "reverse": ("Reverse gear", None), "mileage": ("Mileage", None), "code": ("Chassis", None),
           "engine": ("Engine", None), "aura": ("Aura", None)}
for _axle in (FRONT, REAR):
    _s = _axle.lower()
    _LABEL |= {f"compound:{_s}": ("Tire compound", None), f"tire:{_s}:Width_0": ("Width", _axle),
               f"tire:{_s}:Inchi_0": ("Rim", _axle), f"tire:{_s}:AspectRatio_0": ("Profile", _axle),
               f"tire:{_s}:Pulling_0": ("Tire stretch", _axle), f"disc:{_s}:RotorScale_0": ("Brake disc", _axle),
               f"disc:{_s}:CaliperAngle_0": ("Caliper angle", _axle)}

PARTS = {"PowerUnit": "Engine", "IntakeSystem": "Intake", "ExhaustSystem": "Exhaust", "Transmission": "Gearbox",
         "Clutch": "Clutch", "Suspension": "Suspension", "Brake": "Brakes", "Body": "Body", "FrontTire": "Front tires",
         "RearTire": "Rear tires", "LSD": "Differential", "Nitro": "Nitro"}
PLAYER = {"Cp_0": ("CP", "Money in your wallet"), "UpperLimitCP_0": ("Max CP", "How much the wallet can hold"),
          "CumulativeAcquisitionCP_0": ("Accumulated CP", "Everything earned in the career"),
          "PP_0": ("BP", "Points for the skill tree"), "MaxGarageMyCarNum_0": ("Garage slots", None),
          "TotalMileages_0": ("Total mileage", "In km"), "WinNum_0": ("Wins", ""), "LoseNum_0": ("Losses", ""),
          "DrawNum_0": ("Draws", ""), "MaxWiningStreak_0": ("Best winning streak", ""), "Day_0": ("Day", "")}
UNLOCK = {"dealer": "Cars in the dealership", "livery": "Vinyls, stickers and auras",
          "engine": "Engine swap and auras", "rivals": "Stuck rematches"}
COMPOUNDS = ("Soft", "Medium", "Hard")
GEAR_RANGE, FINAL_RANGE = (0.5, 9.999), (2.0, 6.0)


def ordinal(n: int) -> str:
    """1 -> '1st' / '1ª'."""
    from utils import i18n
    if i18n.language() == "pt_BR":
        return f"{n}ª"
    return f"{n}{ {1: 'st', 2: 'nd', 3: 'rd'}.get(n, 'th') }"


def paint_text(car) -> str:
    """The paint of a car in a few words."""
    choice = car_colors.read(car)
    if choice["factory"] is not None:
        color = car_colors.find(car.code, choice["factory"])
        return color.name if color else tr("Factory color")
    return " / ".join(f"#{c[0][1:].upper()} ({num(c[1], 1)}, {num(c[2], 1)})" for c in (choice["main"], choice["sub"]) if c)


def plate_text(car) -> str:
    p = plates.read(car)
    use = [tr(word) for word, on in (("Business", plates.business(p)), ("Backlit", plates.backlit(p))) if on]
    return ", ".join([f"{plates.area_label(p['Area_0'])} {plates.class_text(p)} {plates.letter(p['CharactorIndex_0'])} {plates.number_text(p)}"] + use)


SUMMARY = {"paint": ("Paint", paint_text), "plate": ("License plate", plate_text)}


def label(name: str) -> str:
    kind, _, rest = name.partition(":")
    if name in _LABEL:
        text, axle = _LABEL[name]
        return tr(text) + (", " + tr(axle).lower() if axle else "")
    if kind == "gear":
        return t("{n} gear", n=ordinal(int(rest) + 1))
    if kind == "part":
        return tr(PARTS[rest])
    if kind in SUMMARY:
        return tr(SUMMARY[kind][0])
    return name


def show(name: str, value) -> str:
    """A value the way the game's menus write it."""
    kind, _, rest = name.partition(":")
    if value is None:
        return "–"
    if isinstance(value, bool) or name in ("set:TCS", "set:ABS"):
        return tr("On") if value else tr("Off")
    if kind == "set":
        if rest in car_setup.LSD_TYPE_KEYS:
            return tr(car_setup.lsd_type_label(value))
        scaled = value / car_setup.DISPLAY_SCALE.get(rest, 1)
        return num(scaled, 0 if float(scaled).is_integer() else 1) + (" %" if rest == "TorqueBalane" else "")
    if kind == "gear" or name in ("final", "reverse"):
        return num(value, 3)
    if kind == "part":
        return t("level {n}", n=value)
    if kind == "compound":
        return tr(value)
    if name == "aura":
        return auras.name(value)
    if name == "mileage":
        return num(value, 1, group=True) + " km"
    if name.endswith("Inchi_0"):
        return t("{n} in", n=value)
    if name.endswith("Width_0"):
        return f"{value} mm"
    if name.endswith(("AspectRatio_0", "RotorScale_0", "CaliperAngle_0")):
        return f"{value}" + (" %" if name.endswith("RotorScale_0") else "")
    return num(value, 0) if isinstance(value, int) else str(value)


def limits(name: str) -> tuple[int, int, int]:
    return _RANGE[name]


def options(car, name: str) -> list | None:
    """Values the game offers for a tire, rim or disc of this car (None: no data for the car)."""
    kind, side, key = name.split(":")
    lim = tire_limits.get(car.code, side)
    if not lim:
        return None
    now = car.get(name)
    if key == "Width_0":
        return tire_limits.width_options(lim, now)
    if key == "Inchi_0":
        return tire_limits.inch_options(lim, now)
    if key == "RotorScale_0":
        return tire_limits.rotor_options(lim, car.get(f"tire:{side}:Inchi_0"), now)
    return None


def parse_number(text: str, whole: bool = False) -> float | int:
    """Read a number typed with either separator ("1.893,1", "1,893.1", "25.400.000")."""
    from utils import i18n
    s = text.strip().replace(" ", "").replace("\u00a0", "").replace("−", "-").replace("%", "")
    thousands = "." if i18n.language() == "pt_BR" else ","
    dots, commas = s.count("."), s.count(",")
    if dots and commas:
        last = max(s.rfind("."), s.rfind(","))
        s = s[:last].replace(".", "").replace(",", "") + "." + s[last + 1:]
        groups_ok = True
    elif dots + commas > 1:
        sep = "." if dots else ","
        parts = s.lstrip("-").split(sep)
        groups_ok = 1 <= len(parts[0]) <= 3 and all(len(p) == 3 for p in parts[1:])
        s = s.replace(sep, "")
    elif dots + commas == 1:
        sep = "." if dots else ","
        groups_ok = True
        head, tail = s.split(sep)
        s = head + tail if len(tail) == 3 and (whole or sep == thousands) and head.lstrip("-") not in ("", "0") else head + "." + tail
    else:
        groups_ok = True
    try:
        if not groups_ok or not s.lstrip("-").replace(".", "", 1).isdigit():
            raise ValueError
        value = float(s)
        if whole:
            if "." in s and not value.is_integer():
                raise ValueError
            return int(s.split(".")[0])
        return value
    except ValueError:
        raise ValueError(tr("Type a whole number.") if whole else tr("Type a number.")) from None


__all__ = ["T"]
