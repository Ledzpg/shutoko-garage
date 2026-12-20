"""Estimated performance of a garage car: the "Speed Metric", top speed per gear,
mass and 0-150 km/h time, calculated the same way the game's tune screen does it.

How it works (reverse engineered from the game's own Blueprints and executable):

* The car's base data (weights, size, tires, gears, drag) and the engine data of
  every power-unit level come from ``car_physics.json``.
* The tuned parts (``tune_parts.json``) change the weight, the engine torque, the
  gearbox/clutch/body efficiency, drag and rolling resistance.
* The game then runs a small fixed-step simulation of the car accelerating
  through the gears. The Speed Metric is::

      SpeedMetric = trunc2(top_speed_kmh + 1000 / max(time_0_to_150_s, 1))

Everything here is pure Python and does not touch the save file.
"""

import json
import math
import os

_DIR = os.path.dirname(__file__)

IDLE_FLOOR = 792.5916165976388      # rpm the engine never drops below in the simulation
RPM_TO_RAD = 0.10471975511965977
RAD_TO_RPM = 9.549296585513721
DRIVER_WEIGHT = 100.0               # kg added by the game when it rates a car
SHIFT_UP_MINUS_RPM = 200.0          # shift-up point = redline - this
MAX_PU_LEVEL = 9

TUNE_KINDS = ("PowerUnit", "IntakeSystem", "ExhaustSystem", "Transmission", "Clutch",
              "Suspension", "Brake", "Body", "FrontTire", "RearTire", "LSD", "Nitro")

_cache: dict = {}


def _data() -> tuple[dict, dict]:
    if not _cache:
        with open(os.path.join(_DIR, "car_physics.json"), encoding="utf-8") as f:
            _cache["cars"] = json.load(f)
        with open(os.path.join(_DIR, "tune_parts.json"), encoding="utf-8") as f:
            _cache["parts"] = json.load(f)
    return _cache["cars"], _cache["parts"]


def has_car(code: str) -> bool:
    return code in _data()[0]


def level_name(value: str | None) -> str:
    """'EVehicleTuneLevel::Level3' -> 'Level3'. Anything that is not a numbered level is 'Normal'."""
    text = (value or "").split("::")[-1]
    return text if text.startswith("Level") else "Normal"


def _level_number(name: str) -> int:
    return int(name[5:]) if name.startswith("Level") else 0


def _part(parts: dict, kind: str, name: str) -> list:
    table = parts[kind]
    if name in table:
        return table[name]
    # Level above what the part table knows: use the best one available
    best = max((n for n in table if n.startswith("Level")), key=_level_number, default="Normal")
    return table[best] if _level_number(name) > _level_number(best) else table["Normal"]


# ---------------------------------------------------------------- simulation
def _interp(arr: list, x: float) -> float:
    n = len(arr)
    if n == 0:
        return 0.0
    if n < 4:
        return arr[n - 1]
    for i in range(0, n, 2):
        if arr[i] > x:
            xp = arr[i - 2]
            t = (x - xp) / (arr[i] - xp)
            return t * (arr[i + 1] - arr[i - 1]) + arr[i - 1]
    return arr[n - 1]


def _torque_map(level: dict) -> list:
    max_rpm = level["Maxrpm"]
    top = level["MaxTorque_kg_m"]
    out = [0.0, 0.0]
    for i, value in enumerate(level["RpmData"]):
        rpm = (i + 1) * 400
        out.append(rpm / max_rpm)
        if rpm >= max_rpm:
            out.append(0.0)
            break
        out.append(value / top)
    return out


def _sim_gear(max_rpm, redline, torque_kgm, tmap, gear, final, weight, radius, cd, area,
              min_acc, dt, rpm0, v0, t0, check_speeds, shift_up_rpm, rrc, results):
    """Accelerate in one gear. Returns (speed m/s, end rpm, time)."""
    ratio = gear * final
    inv_r = 1.0 / radius
    roll_cap = weight * 0.0098 * rrc
    inv_w = 1.0 / weight
    inv_max = 1.0 / max_rpm
    v, t, rpm = v0, t0, rpm0
    while True:
        torque = _interp(tmap, rpm * inv_max) * torque_kgm * 9.8
        drive = inv_r * ratio * torque
        if v >= 1.0:
            vm = v - 1.0
            drag = 0.645 * cd * area * vm * vm
            roll = min(vm * weight * 9.8, roll_cap if vm > 0.0 else 0.0)
        else:
            drag = roll = 0.0
        t += dt
        acc = max(drive - drag - roll, 0.0) * inv_w
        v_old = v
        v = acc * dt + v
        for s in check_speeds:
            if s not in results and s > v_old * 3.6 and not s > v * 3.6:
                results[s] = t
        rpm = max(v * inv_r * (ratio * RAD_TO_RPM), IDLE_FLOOR)
        done = (shift_up_rpm != 0.0 and rpm >= shift_up_rpm) or min_acc > acc
        if rpm >= redline:
            return radius / ratio * (redline * RPM_TO_RAD), min(rpm, redline), t
        if done:
            return v, min(rpm, redline), t


def _run_gears(p: dict, gears: list, final: float, shift_up: list, check_speeds: list):
    """Drive through all gears from a standstill. Returns (end rpms, top speeds m/s, {speed: time})."""
    results: dict = {}
    n = len(gears)
    out_rpms, tops = [], []
    rpm, v, t = IDLE_FLOOR, 0.0, 0.0
    for i, gear in enumerate(gears):
        su = shift_up[i] if (i != n - 1 and len(shift_up) >= i + 1) else 0.0
        v, out_rpm, t = _sim_gear(p["max_rpm"], p["redline"], p["torque_kgm"], p["tmap"], gear, final,
                                  p["weight"], p["radius"], p["cd"], p["area"], 0.01, 0.016667,
                                  rpm, v, t, check_speeds, su, p["rrc"], results)
        if i != n - 1:
            t += p["gear_change_time"]
            rpm = max(gears[i + 1] / gear * out_rpm, IDLE_FLOOR)
        out_rpms.append(out_rpm)
        tops.append(v)
    results.setdefault(v * 3.6, t)
    return out_rpms, tops, results


# ---------------------------------------------------------------- car model
def _max_boost(level: dict) -> float:
    return level["MaxBoostNum"] if level["IsTurbo"] else 0.0


_ENGINE_COEF = {0: 0.048, 1: 0.064, 2: 0.08, 3: 0.096, 4: 0.08, 5: 0.096, 6: 0.096,
                7: 0.112, 8: 0.08, 9: 0.112, 10: 0.12}
_PIPE_LENGTH = {0: 0.6, 1: 0.6, 2: 0.4, 3: 0.25, 4: 0.6, 6: 0.6}


def _engine_weight(kind: int, displacement: float, inspiration: int) -> float:
    extra = displacement * (0.02 if inspiration == 1 else 0.0075 if inspiration == 2 else 0.0)
    if kind == 8:
        extra *= 2
    return displacement * _ENGINE_COEF.get(kind, 0.08) + extra


def _exhaust_weight(eff: list, displacement: float, boost: float, length: float, drive: int) -> float:
    d = math.sqrt(displacement * 0.001 * (boost + 1.0))
    radius = d * eff[2] * 0.5
    inner = radius - eff[1]
    pipe = math.pi * (radius * radius - inner * inner) * eff[0] * (length * _PIPE_LENGTH.get(drive, 0.6)) * 1e-6
    return pipe + d * eff[3]


def _intake_weight(eff: list, displacement: float, boost: float) -> float:
    return displacement * 0.001 * (boost + 1.0) * eff[0]


def _brake_part(sg: float, inch: float, thickness: float, rate: float) -> float:
    r = inch * 2.54 * 0.5
    return r * r * math.pi * thickness * rate * sg * 0.001


def _brake_delta(car: dict, eq: list, normal: list) -> float:
    offset = 100
    rear = (car["RWeight"] + offset) // 2
    front = rear * car.get("BrakeForceFrontCoef", 0.0) + (car["FWeight"] + offset) // 2
    if front > rear:
        f_ratio, r_ratio = 1.0, rear / front
    else:
        f_ratio, r_ratio = front / rear, 1.0

    def total(e, tire_inch, ratio):
        inch = ratio * (tire_inch - e[3])
        return _brake_part(e[1], inch, e[2], e[4]) + _brake_part(e[5], inch, 1.0, e[6])

    f = total(eq, car["FTireInch"], f_ratio) - total(normal, car["FTireInch"], f_ratio)
    r = total(eq, car["RTireInch"], r_ratio) - total(normal, car["RTireInch"], r_ratio)
    return (f + r) * 2.0


def _mass(car: dict, pu0: dict, level: dict, parts: dict, lv: dict, boost: float) -> float:
    """Weight of the tuned car in kg (what the tune screen calls 'weight')."""
    P = lambda kind: _part(parts, kind, lv[kind])
    N = lambda kind: parts[kind]["Normal"]
    drive = car["DriveType"]
    total = car["FWeight"] + car["RWeight"]

    body = P("Body")
    total += body[1] + body[2] * car["Weight"] * 0.01
    total += (P("Transmission")[2] - N("Transmission")[2]) * math.sqrt(car["MaxTorque"])
    total += (P("Clutch")[2] - N("Clutch")[2]) * math.sqrt(pu0["MaxTorque_kg_m"])
    if lv["ExhaustSystem"] != "Normal":
        total += (_exhaust_weight(P("ExhaustSystem"), level["Displacement"], boost, car["Length"], drive)
                  - _exhaust_weight(N("ExhaustSystem"), level["Displacement"], boost, car["Length"], drive))
    if lv["IntakeSystem"] != "Normal":
        total += (_intake_weight(P("IntakeSystem"), level["Displacement"], boost)
                  - _intake_weight(N("IntakeSystem"), level["Displacement"], boost))
    total += (_engine_weight(car["EngineKind"], level["Displacement"], 1 if level["IsTurbo"] else 0)
              - _engine_weight(car["EngineKind"], car["Displacement"], car["EngineInspiration"]))
    total += _brake_delta(car, P("Brake"), N("Brake"))
    total += (P("Suspension")[3] - N("Suspension")[3]) * 0.01 * (car["FWeight"] + car["RWeight"])
    lsd_torque = car["MaxTorque"] * 9.8 * car["Gear1"] * car["GearFinal"]
    total += math.sqrt(lsd_torque) * (P("LSD")[0] - N("LSD")[0]) * {4: 3.0, 6: 0.0}.get(drive, 1.0)
    total += P("Nitro")[0]
    return total


def _parameters(code: str, levels: dict) -> dict | None:
    cars, parts = _data()
    entry = cars.get(code)
    if entry is None:
        return None
    car = entry["car"]
    lv = {kind: level_name(levels.get(kind)) for kind in TUNE_KINDS}

    pu_no = min(_level_number(lv["PowerUnit"]), MAX_PU_LEVEL)
    level = entry["pu"][pu_no]
    pu0 = entry["pu"][0]
    boost = _max_boost(level)

    P = lambda kind: _part(parts, kind, lv[kind])
    ex, it, pup = P("ExhaustSystem"), P("IntakeSystem"), P("PowerUnit")
    ex_coef = 1.0
    if lv["ExhaustSystem"] != "Normal":
        ex_coef = ex[4] if int(ex[5]) <= pu_no <= int(ex[6]) else ex[7]
    it_coef = 1.0
    if lv["IntakeSystem"] != "Normal":
        it_coef = it[1] if it[2] <= pu_no <= it[3] else it[4]
    pu_coef = 1.0 if lv["PowerUnit"] == "Normal" else pup[2]

    body, trans, clutch = P("Body"), P("Transmission"), P("Clutch")
    front_tire, rear_tire = P("FrontTire"), P("RearTire")

    torque_nm = level["MaxTorque_kg_m"] * 9.8 * ex_coef * it_coef * pu_coef
    torque_kgm = torque_nm * trans[1] * body[0] * level["MaxTorqueCoef"] / 9.8
    clutch_force = clutch[1] * pu0["MaxTorque_kg_m"] * 9.8 * 4.0
    gear_change = (trans[0] + clutch[0]) * ((pu0["MaxTorque_kg_m"] * 9.8) / (clutch_force / 4.0)) * 4.0

    mass = _mass(car, pu0, level, parts, lv, boost)
    return {
        "car": car,
        "mass": mass,
        "weight": mass + DRIVER_WEIGHT,
        "max_rpm": level["Maxrpm"],
        "redline": level["RedZoon"],
        "torque_kgm": torque_kgm,
        "tmap": _torque_map(level),
        "radius": (car["RTireWidth"] * car["RTireOblateness"] * 0.001 + car["RTireInch"] * 2.54 * 0.5) * 0.01,
        "cd": car["Cd"] * body[3],
        "area": (car["Height"] - car["GroundCearance"]) / 1000.0 * (car["Width"] / 1000.0),
        "rrc": (front_tire[9] + rear_tire[9]) * 0.5,
        "gear_change_time": gear_change,
    }


def default_gears(code: str) -> tuple[list[float], float] | None:
    entry = _data()[0].get(code)
    if entry is None:
        return None
    car = entry["car"]
    return [car.get(f"Gear{i}", 0.0) for i in range(1, car["GearNum"] + 1)], car["GearFinal"]


def compute(code: str, levels: dict, gears: list[float], final: float) -> dict | None:
    """Estimate the car's performance.

    ``levels`` maps a tune kind ('PowerUnit', 'Body', ...) to its level, either as stored in
    the save ('EVehicleTuneLevel::Level3') or as 'Level3' / 'Normal'.
    Returns None when the car is unknown or the gears are not usable.
    """
    if not gears or final <= 0 or any(g <= 0 for g in gears):
        return None
    p = _parameters(code, levels)
    if p is None:
        return None

    # Run 1: how fast each gear goes up to the redline (gives the shift points)
    redlines, tops, _ = _run_gears(p, gears, final, [0.0], [150.0])
    shift_up = [max(r - SHIFT_UP_MINUS_RPM, 1000.0) for r in redlines]
    # Run 2: with those shift points, time to reach 150 km/h
    _, _, times = _run_gears(p, gears, final, shift_up, [150.0])
    time_150 = times.get(150.0, 999.0)
    top_speed = tops[-1] * 3.6
    metric = int((top_speed + 1000.0 / max(time_150, 1.0)) * 100 + 1e-6) / 100.0

    # The tune screen's per-gear speeds use a coarser simulation per gear
    per_gear = []
    base_weight = p["mass"]
    for gear in gears:
        v, _, _ = _sim_gear(p["max_rpm"], p["redline"], p["torque_kgm"], p["tmap"], gear, final,
                            base_weight, p["radius"], p["cd"], p["area"], 0.01, 0.1, 1000.0, 0.0, 0.0,
                            [], 0.0, p["rrc"], {})
        per_gear.append(v * 3.6)

    return {
        "speed_metric": metric,
        "top_speed": top_speed,
        "time_0_150": time_150 if time_150 < 999.0 else None,
        "mass": p["mass"],
        "gear_speeds": per_gear,
        "redline": p["redline"],
    }
