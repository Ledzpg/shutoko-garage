"""The opponents of the game: who asks for something before a battle, and how to make a car fit.

``opponents.json`` was made from the game's own table of rivals. ``check`` repeats the test the game does
when you flash the lights (``CheckRivalBattleCondition``), so a car that passes here is accepted there.
"""

from __future__ import annotations

import functools
import json
import os
import statistics

from . import car_colors, car_looks, car_names, plates
from . import speed_metric as sm
from .car_catalog import CAR_CODES, settings_locked
from .i18n import t, tr
from .save_file import PART_MAX
from .tune_profiles import can_set

_PATH = os.path.join(os.path.dirname(__file__), "opponents.json")
OK, FIX, NO = "ok", "fix", "no"
MARGIN = 1.0                        # the estimate can miss by a few tenths, so it stays a little under the limit
TRIP_M, TRIP_FROM = 3000.0, 60.0    # a battle under a limit: the first 3 km, from 60 km/h
NO_TURBO_LEVEL = 4                  # from engine level 5 on the game counts any car as turbo
TEAM_STICKERS = {"Team025": "INFINITY", "Team006": "DESIRE"}
# As the game writes them. It has no Portuguese, so these names stay in English in every language.
PLACES = {1: "C1 Outer Loop", 2: "C1 Inner Loop", 3: "New Circular Route Left Turn", 4: "New Circular Route Right Turn",
          5: "Bayshore Eastbound", 6: "Bayshore Westbound", 7: "Yokohane Upbound", 8: "Yokohane Downbound"}
PARKING = ("Hakozaki Parking Area", "Shibaura Parking Area", "Daikoku Parking Area", "Heiwajima Parking Area (Up)",
           "Heiwajima Parking Area (Down)", "Tatsumi Parking Area", "Yoyogi Parking Area")
DAYS = ("Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday")
DRIVES = ("FF", "FR", "MR", "RR", "4WD")


@functools.lru_cache(maxsize=1)
def _data() -> dict:
    with open(_PATH, encoding="utf-8") as f:
        return json.load(f)


def everyone() -> dict:
    return _data()["rivals"]


def get(rival: str) -> dict:
    return everyone()[rival]


def kind(rival: str) -> str:
    return {"Wan": "wanderer", "Boss": "boss"}.get(rival.partition("_")[0], "team")


def name(rival: str) -> str:
    r = everyone().get(rival)
    return r["name"] if r else _data()["other_names"].get(rival) or rival


def _facts(code: str) -> tuple:
    """(base car, drive, kind of engine, turbo, made for a rival) of a car."""
    base, drive, engine, turbo, custom = _data()["cars"][code]
    return base, drive, engine, turbo, bool(custom)


# ---------- the requirement in words ----------
def _place(index: int) -> str:
    return next((plates.area_label(k) for k, a in plates.areas().items() if a[0] == index), str(index))


def _place_kanji(index: int) -> str:
    return next((a[4] for a in plates.areas().values() if a[0] == index), "")


def short(rival: str) -> str:
    """The requirement in a few words, for the list."""
    rule = get(rival).get("rule")
    if not rule:
        return ""
    what, value = rule[0], rule[1] if len(rule) > 1 else None
    if what == "Vehicle":
        return car_names.name(value)
    if what == "PlateArea":
        return t("Plate from {place}", place=_place(value))
    if what == "Drive":
        return t("{drive} cars", drive=DRIVES[value])
    if what == "Maker":
        return t("{maker} cars", maker=value)
    if what == "Vinyl":
        return t("{name} sticker", name=TEAM_STICKERS[value]) if value in TEAM_STICKERS else tr("Leopard vinyl")
    if what == "VinylNum":
        return t("{n} vinyls", n=value)
    if what == "DefeatNum":
        return t("{n} rivals beaten", n=value)
    if what == "TuneLevel":
        return tr("Standard brakes") if value[0] == "Brake" else t("Body level {n} or more", n=value[2])
    return tr({"EngineType": "Rotary engine", "Intake": "No turbo", "Neon": "Neon on", "CustomBodyColor": "Custom color", "ChangeAero": "Body parts changed",
               "NoTune": "No tuning", "NoNitro": "No nitro", "LowDown": "Lowered car", "Aura": "Aura on"}[what])


def requirement(rival: str) -> tuple[str, str]:
    """(the requirement as a sentence, a note about it or "")."""
    rule = get(rival).get("rule")
    if not rule:
        return tr("No requirement. Any car can battle."), ""
    what, value = rule[0], rule[1] if len(rule) > 1 else None
    if what == "Vehicle":
        return t("Only battles against the {car} ({code}).", car=car_names.name(value), code=value), tr("Rival versions of the same car also count.")
    if what == "PlateArea":
        return t("Only battles against cars with a plate from {place} ({kanji}).", place=_place(value), kanji=_place_kanji(value)), ""
    if what == "Drive":
        return t("Only battles against {drive} cars.", drive=DRIVES[value]), ""
    if what == "Maker":
        return t("Only battles against {maker} cars.", maker=value), tr("What counts is the original car, even in rival versions.")
    if what == "EngineType":
        return tr("Only battles against cars with a rotary engine."), tr("An engine swap counts: what matters is the engine in the car.")
    if what == "Intake":
        return tr("Only battles against cars without a turbo."), t("From engine level {n} on, the game counts any car as turbo.", n=NO_TURBO_LEVEL + 1)
    wrong = tr("The English text of the game says the opposite. The Japanese one, and the game's code, ask for it to be on the car.")
    if what == "Neon":
        return tr("Only battles against cars with neon lights on."), wrong
    if what == "Vinyl":
        if value in TEAM_STICKERS:
            return t("Only battles against cars with the {name} team sticker.", name=TEAM_STICKERS[value]), wrong
        return tr("Only battles against cars with a leopard print vinyl."), tr("It is the one called ColoredAnimal1, in the Camouflage group.")
    if what == "VinylNum":
        return t("Only battles against cars with {n} vinyls or more.", n=value), tr("Vinyls on the body and on the rear wing count. Window stickers do not.")
    if what == "DefeatNum":
        return t("Only battles against players who have beaten {n} rivals or more.", n=value), ""
    if what == "TuneLevel":
        if value[0] == "Brake":
            return tr("Only battles against cars with the original brakes."), ""
        return t("Only battles against cars with the body at level {n} or more.", n=value[2]), ""
    if what == "CustomBodyColor":
        return tr("Only battles against cars with a custom color."), tr("Factory colors do not count, even if you changed to another one. Rival cars always count.")
    if what == "ChangeAero":
        return tr("Only battles against cars with a changed body part."), tr("One part is enough. Rival cars always count.")
    if what == "NoTune":
        return tr("Only battles against cars with no tuning at all."), tr("Every part at the original level, no Legendary Tuner work and no engine swap.")
    if what == "NoNitro":
        return tr("Only battles against cars without nitro."), ""
    if what == "LowDown":
        return tr("Only battles against lowered cars."), tr("The ride height has to be below zero at the front and at the rear. Rival cars always count.")
    return tr("Only battles against cars with an aura."), ""


# ---------- does a car fit? ----------
def fits_model(rule, code: str) -> bool:
    """Whether this model can meet the requirement at all (before looking at parts and plates)."""
    if rule is None:
        return True
    what, value = rule[0], rule[1] if len(rule) > 1 else None
    base, drive, engine, turbo, custom = _facts(code)
    if what == "Vehicle":
        return base == value
    if what == "Maker":
        return (car_names.maker(base) or "").lower() == value.lower()
    if what == "Drive":
        return drive == value
    if what == "EngineType":
        return engine == value
    if what == "Intake":
        return not turbo
    if what == "ChangeAero":
        return custom or base in _data()["aero"]
    if what == "LowDown":
        return custom or not settings_locked(code)
    return True


def can_build(rule, top: dict) -> bool:
    """Whether a new car can meet the requirement with the parts unlocked in the save.
    ``top`` is the highest level of each part."""
    if rule and rule[0] == "TuneLevel" and rule[1][1] == ">=":
        return top[rule[1][0]] >= rule[1][2]
    if rule and rule[0] == "LowDown":                # the ride height only opens with the first suspension
        return can_set("RideHeight", top)
    return True


def check(rule, car, save) -> tuple[str, str]:
    """(OK, FIX or NO, what is missing) for a garage car. FIX is what ``adjust`` can solve."""
    if rule is None:
        return OK, ""
    what, value = rule[0], rule[1] if len(rule) > 1 else None
    if what == "DefeatNum":
        n = save.user.get("NumOfRivalDefeated_0", {}).get("Int", 0)
        return (OK, "") if n >= value else (NO, t("you have beaten {n}", n=n))
    if car.code not in _data()["cars"]:
        return NO, tr("unknown car")
    base, drive, engine, turbo, custom = _facts(car.code)
    if what in ("EngineType", "Intake") and car.swapped:
        if car.engine not in _data()["cars"]:
            return NO, tr("unknown engine")
        engine, turbo = _facts(car.engine)[2:4]
        good = engine == value if what == "EngineType" else not turbo
        return (OK, "") if good else (NO, tr("another kind of engine"))
    if what in ("NoTune", "NoNitro", "TuneLevel", "Intake") and custom:
        return NO, tr("the game does not let its parts change")
    if not fits_model(rule, car.code):
        return NO, {"Vehicle": tr("another model"), "Maker": tr("another maker"), "Drive": DRIVES[drive], "EngineType": tr("another kind of engine"),
                    "Intake": tr("turbo engine"), "ChangeAero": tr("no body parts for this car"),
                    "LowDown": tr("the game does not let its height change")}[what]
    if what == "Intake":
        return (OK, "") if car.get("part:PowerUnit") <= NO_TURBO_LEVEL else (FIX, t("engine down to level {n}", n=NO_TURBO_LEVEL))
    if what == "PlateArea":
        return (OK, "") if car.get("plate:PlaceNameIndex_0") == value else (FIX, t("plate from {place}", place=_place(value)))
    if what == "NoNitro":
        return (OK, "") if not car.get("part:Nitro") else (FIX, tr("take the nitro off"))
    if what == "TuneLevel":
        part, compare, level = value
        now = car.get("part:" + part)
        good = {"==": now == level, ">=": now >= level, "<=": now <= level}[compare]
        if good:
            return OK, ""
        if part == "Brake":
            return FIX, tr("back to the original brakes")
        top = save.open_levels()[part]
        return (FIX, t("body to level {n}", n=top)) if top >= level else (NO, t("body level {n} is not unlocked in your perks yet", n=level))
    if what == "NoTune":
        parts = [k for k in PART_MAX if car.get("part:" + k)] or car.swapped or _tuner_work(car)
        return (OK, "") if not parts else (NO, tr("it has tuned parts"))
    if what == "Neon":
        return (OK, "") if car_looks.has_neon(car) else (FIX, tr("turn the neon on"))
    if what == "Vinyl":
        good = value in car_looks.sticker_ids(car)
        return (OK, "") if good else (FIX, t("put the {name} sticker on the window", name=TEAM_STICKERS[value]) if value in TEAM_STICKERS else tr("put the leopard vinyl on"))
    if what == "VinylNum":
        n = car_looks.vinyl_count(car)
        return (OK, "") if n >= value else (FIX, t("put {n} more vinyls on", n=value - n))
    if what == "Aura":
        return (OK, "") if car.get("aura") not in (None, "None") else (FIX, tr("turn an aura on"))
    if what == "CustomBodyColor":
        return (OK, "") if custom or not car.get("paint:IsGenuine_0") else (FIX, tr("same color, set as a custom color"))
    if what == "ChangeAero":
        return (OK, "") if custom or car_looks.has_aero(car) else (FIX, tr("put other side skirts on"))
    if what == "LowDown":
        good = custom or (car.get("set:RideHeightFront") < 0 and car.get("set:RideHeightRear") < 0)
        return (OK, "") if good else (FIX, tr("lower it a step"))
    return OK, ""


def tunable(car) -> bool:
    """Rival cars come with parts fixed by the game, and there is no estimate for an engine swap."""
    return car.code in _data()["cars"] and not _facts(car.code)[4] and not car.swapped


def _tuner_work(car) -> bool:
    return any(e["value"]["Struct"]["Struct"].get("TunerEffect_0", {}).get("Bool") for e in car.s["TuneInfos_0"]["Map"])


def window_logos(save) -> list[str]:
    """The logos of who was beaten that the game also handed over as window stickers."""
    have = set(save.user.get("UnlockStickers_0", {}).get("Array", {}).get("Base", {}).get("Name", [])) if save else set()
    return [n for n in beaten_logos(save) if n in have]


def beaten_logos(save) -> list[str]:
    """Logos of who was beaten in this save: teams with every member beaten, then bosses and wanderers.
    The game has to have handed the logo over too, or it could take it off the car."""
    if not save:
        return []
    wins, sheet = {k: v[0] for k, v in record(save).items()}, car_looks.logo_sheet()
    have = set(save.user.get("UnlockVinyls_0", {}).get("Array", {}).get("Base", {}).get("Name", []))
    members: dict = {}
    for rival, r in everyone().items():
        members.setdefault(r.get("team"), []).append(rival)

    def beaten(logo: str) -> bool:
        if logo in sheet["teams"]:
            return all(wins.get(m, 0) > 0 for m in members[sheet["teams"][logo]])
        return wins.get(logo_owner(logo), 0) > 0
    return sorted((n for n in sheet["names"] if n in have and beaten(n)), key=logo_order)


# Who has to be beaten for each part of the story to open, as the conditions of the opponents say.
_CHAPTERS = {"Wan_0012": 1, "Boss_0012": 1, "Boss_0030": 1, "Boss_0002": 2, "Boss_0013": 2, "Boss_0021": 2, "Boss_0022": 2, "Wan_0001": 3,
             "Boss_0007": 4, "Boss_0014_2": 4, "Boss_0027": 4, "Boss_0010": 5, "Boss_0019": 5, "Boss_0029": 5, "Boss_0031": 6}
_AFTER_REMATCHES = {"Boss_0028": 4, "Boss_0031": 5}      # they wait for rematches, which are not opponents of their own here


@functools.lru_cache(maxsize=1)
def _chapters() -> dict:
    """The part of the story where each opponent can show up: the latest one among who has to be beaten before."""
    found, before = dict.fromkeys(everyone(), 0) | _AFTER_REMATCHES, {}
    for rival, r in everyone().items():
        lines = [line for line in r.get("when", []) if isinstance(line, list) and all(c[0] in ("beat", "beat_n") for c in line)]
        # any one of a line will do. The data has an id with a wrong letter, which is left out
        before[rival] = [known for known in ([c[1] for c in line if c[1] in found or c[1] in _CHAPTERS] for line in lines) if known]
    while True:
        new = {rival: max((min(_CHAPTERS.get(r) or found[r] for r in line) for line in lines), default=_AFTER_REMATCHES.get(rival, 0)) for rival, lines in before.items()}
        if new == found:
            break
        found = new
    # who waits for something else, such as money or distance, goes with the opponents as strong as they are
    usual = [statistics.median(r["metric"][0] for k, r in everyone().items() if found[k] == n) for n in range(max(found.values()) + 1)]
    for rival, r in everyone().items():
        if not found[rival] and r.get("when") and not before[rival]:
            found[rival] = max((n for n, m in enumerate(usual) if m <= r["metric"][0]), default=0)
    return found


@functools.lru_cache(maxsize=1)
def _logo_places() -> dict:
    """logo -> its place among all of them, as their owners show up in the game: by part of the story and, in each one, teams and
    bosses in the order of the game's own table. Wanderers have no place in it (the table has them by number), so each one goes
    before the first team or boss stronger than it. A team counts as its last and as its strongest member. Nobody comes before
    someone who has to be beaten first."""
    lines, sheet, parts, owners = {rival: i for i, rival in enumerate(everyone())}, car_looks.logo_sheet(), {}, {}
    for logo in sheet["names"]:
        team = sheet["teams"].get(logo)
        who = [k for k, r in everyone().items() if r.get("team") == team] if team else [logo_owner(logo)]
        owners |= dict.fromkeys(who, logo)
        part = parts.setdefault(max(_chapters()[r] for r in who), ([], []))
        part[logo.startswith("Wand")].append((max(lines[r] for r in who), max(get(r)["metric"][0] for r in who), logo))
    order = []
    for _, (told, free) in sorted(parts.items()):
        free = sorted(free, key=lambda f: f[1])
        for _, power, logo in sorted(told):
            while free and free[0][1] < power:
                order.append(free.pop(0)[2])
            order.append(logo)
        order += [logo for *_, logo in free]
    needs: dict = {logo: [] for logo in order}               # any one of each line
    for rival, logo in owners.items():
        for line in get(rival).get("when", []):
            if isinstance(line, list) and all(c[0] in ("beat", "beat_n") and c[1] in owners for c in line):
                needs[logo].append({owners[c[1]] for c in line})
    places: dict = {}
    while order:
        ready = (logo for logo in order if all(logo in line or line & places.keys() for line in needs[logo]))
        logo = next(ready, order[0])
        order.remove(logo)
        places[logo] = len(places)
    return places


def logo_order(logo: str) -> int:
    return _logo_places()[logo]


def logo_owner(logo: str) -> str:
    """Boss022 -> Boss_0022, Wand0059 -> Wan_0059."""
    return ("Boss_" if logo.startswith("Boss") else "Wan_") + logo[4:].zfill(4)


def logo_name(logo: str) -> str:
    return car_looks.logo_sheet()["teams"].get(logo) or name(logo_owner(logo))


def adjust(rule, car, top: dict) -> bool:
    """Make a car fit, changing as little as possible. False when there was no room for it.
    ``top`` is the highest level of each part unlocked in the save."""
    what, value = rule[0], rule[1] if len(rule) > 1 else None
    values = {}
    if what == "Intake":
        values = {"part:PowerUnit": NO_TURBO_LEVEL}
    elif what == "PlateArea":
        area = next(k for k, a in plates.areas().items() if a[0] == value)
        plate = plates.read(car) | {"Area_0": area, "PlaceNameIndex_0": value}
        values = plates.fields(plates.fix(plates.kind(car.code), plate))
    elif what == "NoNitro":
        values = {"part:Nitro": 0}
    elif what == "TuneLevel":
        values = {"part:" + value[0]: 0 if value[0] == "Brake" else top[value[0]]}
    elif what == "Aura":
        values = {"aura": "Normal_Cyan"}
    elif what == "CustomBodyColor":
        now = car_colors.read(car)["factory"]
        main, sub = car_colors.look(car.code, {"factory": now})
        values = car_colors.fields(car_colors.own(car.code, main or ("#ffffff", 0.0, 0.0), sub, now))
    elif what == "LowDown":
        values = {k: -10 for k in ("set:RideHeightFront", "set:RideHeightRear") if car.get(k) >= 0}
    elif what == "Neon":
        car_looks.add_neon(car)
    elif what == "Vinyl":
        return car_looks.add_window_sticker(car, value) or car_looks.add_vinyl(car, value) if value in TEAM_STICKERS else car_looks.add_vinyl(car, value)
    elif what == "VinylNum":
        return False                 # the player chooses the logos and the design: ui/logos.py
    elif what == "ChangeAero":
        return car_looks.add_aero(car)
    for field, v in values.items():
        car.set(field, v)
    return True


# ---------- the right car, in the best setup that is accepted ----------
def models(rule) -> list[str]:
    """Production cars that meet the requirement."""
    return [c for c in CAR_CODES if car_names.base_of(c) == c and c in _data()["cars"] and fits_model(rule, c) and sm.has_car(c)]


def allowed(rule, top: dict) -> dict:
    """Highest level of each part that the requirement lets through, among the ones unlocked in the save."""
    top = dict(top)
    if rule and rule[0] == "NoTune":
        return dict.fromkeys(top, 0)
    if rule and rule[0] == "NoNitro":
        top["Nitro"] = 0
    if rule and rule[0] == "Intake":
        top["PowerUnit"] = min(top["PowerUnit"], NO_TURBO_LEVEL)
    if rule and rule[0] == "TuneLevel" and rule[1][0] == "Brake":
        top["Brake"] = 0
    return top


def _named(levels: dict) -> dict:
    return {k: f"Level{n}" if n else "Normal" for k, n in levels.items()}


def estimate(rule, code: str, top: dict) -> float | None:
    """Speed Metric with the best parts allowed and the original gears. Quick, to sort a list of cars."""
    gears, final = sm.default_gears(code)
    r = sm.compute(code, _named(allowed(rule, top)), gears, final)
    return r["speed_metric"] if r else None


def _trip(p: dict, gears: list, final: float, shift_up: list) -> float:
    """Seconds to cover the first stretch of a battle."""
    speeds = [TRIP_FROM] + [float(v) for v in range(80, 420, 10)]
    _, _, times = sm._run_gears(p, gears, final, shift_up, speeds)
    points = sorted((v, s) for v, s in times.items() if v >= TRIP_FROM)
    done, start = 0.0, points[0][1]
    for (a, ta), (b, tb) in zip(points, points[1:]):
        step = (a + b) / 7.2 * (tb - ta)
        if step > 0 and done + step >= TRIP_M:
            return ta - start + (TRIP_M - done) / step * (tb - ta)
        done += step
    return points[-1][1] - start + (TRIP_M - done) / (points[-1][0] / 3.6)


def under_limit(code: str, levels: dict, gears: list, final: float, limit: float, cancel=None) -> dict | None:
    """The engine level and final gear that get through a battle fastest while the Speed Metric stays under a limit.

    Every other part stays as it is, because grip, brakes and suspension do not count for the Speed Metric.
    With the original gearbox, or in a car with locked settings, the final gear stays too: the game does not let anyone change it.
    """
    best = None
    low, high = max(sm.FINAL_LIMITS[0], final - sm.IDEAL_MARGIN), min(sm.FINAL_LIMITS[1], final + sm.IDEAL_MARGIN)
    finals = [round(low + (high - low) * i / 10, 3) for i in range(11)] + [round(final, 3)] if levels["Transmission"] and not settings_locked(code) else [final]
    for engine in range(levels["PowerUnit"], -1, -1):
        p = sm._parameters(code, _named(levels | {"PowerUnit": engine}))
        if p is None:
            continue
        for f in finals:
            if cancel and cancel():
                return None
            metric, _, _, shift_up = sm._metric_full(p, gears, f)
            if metric <= limit - MARGIN:
                seconds = _trip(p, gears, f, shift_up)
                if best is None or seconds < best["seconds"]:
                    best = {"seconds": seconds, "PowerUnit": engine, "gears": list(gears), "final": f, "speed_metric": metric}
    return best


def best_setup(rule, code: str, top: dict, limit: float | None = None, area: int = 0, cancel=None) -> dict | None:
    """Values for a new car: the best unlocked parts the requirement allows, with gears to match.

    None when there is no way to stay under the limit, or when it was cancelled.
    """
    from . import tune_profiles
    levels = allowed(rule, top)
    gears, final = sm.default_gears(code)
    if rule and rule[0] == "NoTune":                 # nothing to choose: parts and gears stay original
        r = sm.compute(code, _named(levels), gears, final)
        if limit is not None and r["speed_metric"] > limit - MARGIN:
            return None
        return {f"part:{k}": n for k, n in levels.items()}
    if limit is not None:
        found = under_limit(code, levels, gears, final, limit, cancel)
        if found is None:
            return None
        levels["PowerUnit"], final = found["PowerUnit"], found["final"]
    elif levels["Transmission"] and not settings_locked(code):
        found = sm.optimize(code, _named(levels), gears, final, balanced=True, cancel=cancel)
        if found is None or cancel and cancel():
            return None
        gears, final = found["gears"], found["final"]
    values = {f"part:{k}": n for k, n in levels.items()}
    values |= {f"gear:{i}": g for i, g in enumerate(gears)} | {"final": final}
    ready = {} if settings_locked(code) else tune_profiles.suggested(code, "C1" if area in (1, 2, 3, 4) else "Wangan", levels) or {}
    values |= {"set:" + k: int(v) for k, v in ready.items()}
    return values


# ---------- where and when ----------
def where(rival: str) -> str:
    r = get(rival)
    road = PLACES[r["area"]] if r["area"] in PLACES else ""
    if "pa" in r:
        return t("Parked at {place}", place=PARKING[r["pa"]]) + (f" ({road})" if road else "")
    return road or tr("Not in the game's table")


def limit_counts(save) -> bool:
    """The Speed Metric limit is only enforced in the MASTER-TUNE【HARD】 regulation, chosen when a NEW GAME+ starts."""
    return bool(save) and save.user.get("StoryKind_0", {}).get("Enum", "").endswith("::PlusPlus")


def metric(rival: str, save) -> tuple[float, float | None]:
    """(Speed Metric of the opponent's car in this save, the one it has in MASTER-TUNE【HARD】 when the save is not in it).

    The game keeps no such number: it was worked out from the parts, engine, final gear and torque handicap in its table of
    opponents, with the same formula as your cars. In HARD the opponents have other parts, and there are two sets of them.
    """
    normal, hard, stoic = get(rival)["metric"]
    if not limit_counts(save):
        return normal, hard
    return stoic if save.user.get("UseStoicBattleRule_0", {}).get("Bool") else hard, None


def record(save) -> dict:
    """Rival -> (wins, losses, draws)."""
    out = {}
    for e in save.user.get("RivalSituations_0", {}).get("Map", []) if save else []:
        info = e["value"]["Struct"]["Struct"]
        out[e["key"]["Name"]] = tuple(info.get(k, {}).get("Int", 0) for k in ("WinNum_0", "LoseNum_0", "DrawNum_0"))
    return out


def _visits(user: dict, place: int) -> int:
    pas = ("Hakozaki", "Shibaura", "Daikoku", "Heiwajima_Inbound", "Heiwajima_Outbound", "Tatsumi", "Yoyogi")
    seen = user.get("NumOfVisitsParkingArea_0", {}).get("Map", [])
    return next((e["value"].get("Int", 0) for e in seen if e["key"].get("Enum", "").endswith(pas[place])), 0)


def _segment_best(user: dict, key: str) -> float | None:
    """Best time in s on a timed segment, or None when it was never done."""
    records = user.get("SegmentSpeedTrapRecords_0", {}).get("Struct", {}).get("Struct", {}).get("SegmentRecords_0", {}).get("Map", [])
    for e in records:
        if e["key"].get("Name") == key:
            best = e["value"]["Struct"]["Struct"].get("BestRecords_0", {}).get("Array", {}).get("Struct", {}).get("value", [])
            return best[0]["Struct"].get("Time_0", {}).get("Double") if best else None
    return None


def _condition(c: list, save, wins: dict) -> tuple[str, bool | None]:
    """The condition as text, with how far the save is while it is not met, and whether it is met.
    The game leaves out of the save what is still zero or off, so a missing number is a 0."""
    what, *v = c
    beat = lambda r: wins.get(r, (0,))[0]
    from .i18n import language

    def big(n, digits=0):
        out = format(n, f",.{digits}f")
        return out.translate({44: ".", 46: ","}) if language() == "pt_BR" else out

    if what == "beat":
        return t("Beat {name}", name=name(v[0])), beat(v[0]) > 0
    if what == "weekday":
        return tr(DAYS[v[0]]), None
    player = save.player if save else lambda key: 0
    user = save.user if save else {}
    count = lambda key: user.get(key, {}).get("Int", 0)

    def counted(text, value, goal, shown="so far: {n}", digits=0):
        if not save or value >= goal:
            return text, bool(save) or None
        return f"{text} ({t(shown, n=big(value, digits))})", False

    if what == "beat_n":
        return counted(t("Beat {name} {n} times", name=name(v[0]), n=v[1]), beat(v[0]), v[1])
    if what == "visits":
        return counted(t("Visit {place} {n} times or more", place=PARKING[v[1]], n=v[0]), _visits(user, v[1]), v[0])
    if what == "segment":
        text, best = t("Do the {name} segment in {n} s or less", name=v[1], n=v[0]), _segment_best(user, v[2])
        if not save or best is None or best <= v[0]:
            return text, None if not save else best is not None
        return f"{text} ({t('your best: {n} s', n=big(best, 2))})", False
    flags = {"limit": ("Have a part tuned beyond the maximum level by a Legendary Tuner", "EquipBreakingLimitsTune_0"),
             "pier": ("Have hit a Ginza bridge pier", "HitBridgePier_0")}
    if what in flags:
        text, key = flags[what]
        return tr(text), user.get(key, {}).get("Bool", False) if save else None
    table = {
        "days": ("Play for {n} days or more", lambda: player("Day_0")), "every": ("Only on days that are multiples of {n}", None),
        "rivals": ("Beat {n} rivals or more", lambda: count("NumOfRivalDefeated_0")), "teams": ("Beat {n} teams or more", lambda: count("NumOfTeamDefeated_0")),
        "wins": ("Win {n} battles or more", lambda: player("WinNum_0")), "cp_total": ("Earn {n} CP in the whole career", lambda: player("CumulativeAcquisitionCP_0")),
        "speed": ("Reach {n} km/h", None), "km_type": ("Drive {n} km with one kind of car", None), "km": ("Drive {n} km in total", lambda: player("TotalMileages_0")),
        "owned": ("Have {n} cars or more", lambda: len(save.cars()) if save else 0),
        # the game compares the best streak ever, which is in the save, and not the current one
        "streak": ("Win {n} battles in a row", lambda: player("MaxWiningStreak_0")), "level": ("Driver level {n}", None),
        "battles": ("Do {n} battles or more", lambda: sum(player(k) for k in ("WinNum_0", "LoseNum_0", "DrawNum_0"))),
        # the game's own count: Cinderella Past Midnight and Rolling Master are bosses, even with a Wan_ id
        "cp": ("Have {n} CP in the wallet", lambda: player("Cp_0")), "wanderers": ("Beat {n} wanderers or more", lambda: count("NumOfWandererDefeated_0")),
        "clean": ("Do {n} clean corners in a row", lambda: count("MaxCleanCornaring_0")),
        # in m, counted every 100 m on the same car; it starts over after 1 s without touching it
        "push": ("Push the same car from behind for {n} m", lambda: user.get("MaxDistanceCarPushed_0", {}).get("Double", 0)),
        "event": ("Hear the rumor about this opponent at a parking area", None)}
    if what not in table:
        return tr("A condition of the story"), None
    text, value = table[what]
    text = t(text, n=big(v[0])) if v else tr(text)
    if not value:
        return text, None
    shown = {"streak": "your best: {n}", "clean": "your best: {n}", "push": "your best: {n} m", "cp": "now: {n}", "owned": "now: {n}"}.get(what, "so far: {n}")
    return counted(text, value(), v[0], shown, 1 if what == "km" else 0)


def when(rival: str, save=None, wins: dict | None = None) -> list[tuple[str, bool | None]]:
    """What has to be done for the opponent to show up: (text, done, or None when the save does not tell)."""
    wins = record(save) if wins is None else wins
    out, lines = [], get(rival).get("when", [])
    if get(rival).get("some"):
        out, lines = [(t("At least {n} of these:", n=lines[0]), None)], lines[1:]
    for line in lines:
        items = [_condition(c, save, wins) for c in line]
        if all(c[0] == "weekday" for c in line):
            days = [i[0] for i in items]
            out.append((t("Only on {days}", days=_join(days, tr("or"))), None))
        else:
            known = [d for _, d in items]
            done = True if True in known else None if None in known else False
            out.append((_join([i[0] for i in items], tr("or")), done))
    return out


def _join(words: list, last: str) -> str:
    return words[0] if len(words) == 1 else ", ".join(words[:-1]) + f" {last} " + words[-1]
