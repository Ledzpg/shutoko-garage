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


# --- Turbo lag (decoded from the game's engine code) ---------------------------------------
# The turbine speed follows  d(omega)/dt = (drive - omega * DRAG) / INERTIA  with
# drive = rpm_scaled * (4 - wastegate_timer) * rise_coef / 8, and the boost pressure is
# omega^2 * K, capped at the car's max boost. Engine torque scales with (1 + boost).
TURBO_DRAG = 0.02
TURBO_INERTIA = 0.02
TURBO_K = 1.5e-10
TURBO_RPM_SCALE = 7000.0
TURBO_RPM_MIN = 1000.0
TURBO_RISE_GAIN = 0.125
TURBO_WG_MAX = 4.0


def _turbo_state(p: dict):
    """Fresh turbo state for a car (None when the car has no turbo)."""
    if p.get("boost", 0.0) <= 0.0:
        return None
    return [0.0, 0.0, 0.0, p["boost"], p["rise"], p["max_rpm"]]


def _turbo_step(s: list, rpm: float, dt: float, shifting: bool = False) -> float:
    """Advance the turbo by dt at full throttle; returns the torque factor (1+boost)/(1+max boost)."""
    max_boost = s[3]
    target = 0.0 if shifting else max_boost
    scaled = min(rpm / s[5], 1.0) * TURBO_RPM_SCALE
    if scaled < TURBO_RPM_MIN:
        scaled = TURBO_RPM_MIN
    if target >= s[2]:
        s[1] = max(s[1] - 2.0 * dt, 0.0)
    else:
        s[1] = min(s[1] + dt, TURBO_WG_MAX)
    drive = scaled * (TURBO_WG_MAX - s[1]) * s[4] * TURBO_RISE_GAIN
    omega = s[0] + (drive - s[0] * TURBO_DRAG) / TURBO_INERTIA * dt
    if omega < 0.0:
        omega = 0.0
    s[0] = omega
    raw = omega * omega * TURBO_K
    s[2] = raw
    pressure = raw if raw < target else target
    return (1.0 + pressure) / (1.0 + max_boost)


def _cruise_throttle(p: dict, ratio: float, v: float) -> float:
    """Throttle (0-1) needed to hold speed ``v`` (m/s) in a gear with total ratio ``ratio``."""
    vm = max(v - 1.0, 0.0)
    drag = 0.645 * p["cd"] * p["area"] * vm * vm
    roll = min(vm * p["weight"] * 9.8, p["weight"] * 0.0098 * p["rrc"]) if vm > 0.0 else 0.0
    rpm = max(v / p["radius"] * ratio * RAD_TO_RPM, IDLE_FLOOR)
    torque = _interp(p["tmap"], rpm / p["max_rpm"]) * p["torque_kgm"] * 9.8
    available = torque / p["radius"] * ratio
    return min(max((drag + roll) / available, 0.05), 1.0) if available > 0.0 else 1.0


def _turbo_cruise_state(p: dict, ratio: float, v: float):
    """Turbo state of a car that has been cruising at speed ``v`` (m/s) in a gear: the turbine has
    settled at the speed that the cruise throttle and rpm give. Returns (state, info) or (None, info)."""
    rpm = max(v / p["radius"] * ratio * RAD_TO_RPM, IDLE_FLOOR)
    state = _turbo_state(p)
    info = {"rpm": rpm, "throttle": None, "boost_percent": 0.0}
    if state is None:
        return None, info
    thr = _cruise_throttle(p, ratio, v)
    scaled = max(min(rpm / state[5], 1.0) * TURBO_RPM_SCALE, TURBO_RPM_MIN)
    drive = scaled * thr * TURBO_WG_MAX * state[4] * TURBO_RISE_GAIN
    omega = drive / TURBO_DRAG                       # where d(omega)/dt = 0
    raw = omega * omega * TURBO_K
    state[0], state[2] = omega, raw
    pressure = min(raw * thr - (1.0 - thr) * 0.8, state[3])
    info["throttle"] = thr
    info["boost_percent"] = max(pressure, 0.0) / state[3] * 100.0
    return state, info


def _sim_gear(max_rpm, redline, torque_kgm, tmap, gear, final, weight, radius, cd, area,
              min_acc, dt, rpm0, v0, t0, check_speeds, shift_up_rpm, rrc, results,
              boost_mult=1.0, boost_until=0.0, turbo=None):
    """Accelerate in one gear. Returns (speed m/s, end rpm, time)."""
    ratio = gear * final
    inv_r = 1.0 / radius
    roll_cap = weight * 0.0098 * rrc
    inv_w = 1.0 / weight
    inv_max = 1.0 / max_rpm
    v, t, rpm = v0, t0, rpm0
    while True:
        torque = _interp(tmap, rpm * inv_max) * torque_kgm * 9.8
        if turbo is not None:
            torque *= _turbo_step(turbo, rpm, dt)
        if t < boost_until:
            torque *= boost_mult            # nitro on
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


def _run_gears(p: dict, gears: list, final: float, shift_up: list, check_speeds: list,
               start: int = 0, v_start: float = 0.0, boost_mult: float = 1.0, boost_until: float = 0.0,
               turbo=None):
    """Drive through the gears (from a standstill, or from ``v_start`` m/s in gear ``start``).
    Returns (end rpms, top speeds m/s, {speed: time})."""
    results: dict = {}
    n = len(gears)
    out_rpms, tops = [], []
    v, t = v_start, 0.0
    rpm = IDLE_FLOOR
    if v_start > 0.0:
        rpm = max(v_start / p["radius"] * gears[start] * final * RAD_TO_RPM, IDLE_FLOOR)
    for i in range(start, n):
        gear = gears[i]
        su = shift_up[i] if (i != n - 1 and len(shift_up) >= i + 1) else 0.0
        v, out_rpm, t = _sim_gear(p["max_rpm"], p["redline"], p["torque_kgm"], p["tmap"], gear, final,
                                  p["weight"], p["radius"], p["cd"], p["area"], 0.01, 0.016667,
                                  rpm, v, t, check_speeds, su, p["rrc"], results,
                                  boost_mult, boost_until, turbo)
        if i != n - 1:
            t += p["gear_change_time"]
            rpm = max(gears[i + 1] / gear * out_rpm, IDLE_FLOOR)
            if turbo is not None:            # boost target drops to zero while the gear changes
                for _ in range(int(p["gear_change_time"] / 0.016667 + 0.5)):
                    _turbo_step(turbo, rpm, 0.016667, True)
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

    ex_rise = 1.0
    if lv["ExhaustSystem"] != "Normal":
        ex_rise = ex[8] * (ex[4] if int(ex[5]) <= pu_no <= int(ex[6]) else ex[7]) / ex[4]
    it_rise = 1.0
    if lv["IntakeSystem"] != "Normal":
        it_rise = it[5] * (it[1] if it[2] <= pu_no <= it[3] else it[4]) / it[1]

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
        "boost": boost,
        "rise": ex_rise * it_rise,
    }


def default_gears(code: str) -> tuple[list[float], float] | None:
    entry = _data()[0].get(code)
    if entry is None:
        return None
    car = entry["car"]
    return [car.get(f"Gear{i}", 0.0) for i in range(1, car["GearNum"] + 1)], car["GearFinal"]


# --- Nitro (read from the game's vehicle blueprint) ---------------------------------------
NITRO_TORQUE_COEF = 1.5          # engine torque is multiplied by this while the nitro burns
NITRO_CONSUMPTION = 1000.0       # capacity units used per second (tune capacity: 15000/30000/45000)
ROLLING_START_KMH = 59.0         # speed of the game's rolling start (confirmed by the player)
ROLLING_TARGET_KMH = 150.0


def nitro_seconds(levels: dict) -> float:
    """How long the installed nitro lasts (0 when none is installed)."""
    row = _part(_data()[1], "Nitro", level_name(levels.get("Nitro")))
    return row[1] / NITRO_CONSUMPTION if row[1] > 0 else 0.0


def rolling_start(p: dict, gears: list, final: float, shift_up: list,
                  start_kmh: float = ROLLING_START_KMH, target_kmh: float = ROLLING_TARGET_KMH,
                  nitro_s: float = 0.0, lag: bool = True) -> tuple[float, dict]:
    """Seconds to go from ``start_kmh`` to ``target_kmh`` (nitro on from the start, if any), plus
    details of the start: gear, rpm, cruise throttle and the boost the turbo holds at that moment.
    With ``lag`` the turbo starts from the state it has while cruising at ``start_kmh`` and has to
    spool up from there when the throttle is floored (cars without turbo are not affected)."""
    v0 = start_kmh / 3.6
    speeds = _gear_speeds(p, gears, final)
    # the car starts in the lowest gear that is not already near the redline at that speed
    first = next((i for i, sp in enumerate(speeds) if sp >= start_kmh * 1.08), len(gears) - 1)
    turbo, info = _turbo_cruise_state(p, gears[first] * final, v0)
    info["gear"] = first + 1
    _, _, times = _run_gears(p, gears, final, shift_up, [target_kmh], first, v0,
                             NITRO_TORQUE_COEF, nitro_s, turbo if lag else None)
    return times.get(target_kmh, 999.0), info


def rolling_start_time(p: dict, gears: list, final: float, shift_up: list,
                       start_kmh: float = ROLLING_START_KMH, target_kmh: float = ROLLING_TARGET_KMH,
                       nitro_s: float = 0.0, lag: bool = True) -> float:
    return rolling_start(p, gears, final, shift_up, start_kmh, target_kmh, nitro_s, lag)[0]


GEAR_LIMITS = (0.5, 9.999)      # slider range of the gears on the game's tune screen
FINAL_LIMITS = (2.0, 6.0)       # slider range of the final gear
IDEAL_MARGIN = 1.0              # the game marks "stock ratio +/- 1.0" as the recommended band


def _shift_points(p: dict, gears: list, final: float) -> list:
    redlines, _, _ = _run_gears(p, gears, final, [0.0], [150.0])
    return [max(r - SHIFT_UP_MINUS_RPM, 1000.0) for r in redlines]


def _metric(p: dict, gears: list, final: float) -> tuple[float, float, float]:
    """(Speed Metric, top speed km/h, time 0-150 km/h) for already prepared parameters."""
    # Run 1: how fast each gear goes up to the redline (gives the shift points)
    redlines, tops, _ = _run_gears(p, gears, final, [0.0], [150.0])
    shift_up = [max(r - SHIFT_UP_MINUS_RPM, 1000.0) for r in redlines]
    # Run 2: with those shift points, time to reach 150 km/h
    _, _, times = _run_gears(p, gears, final, shift_up, [150.0])
    time_150 = times.get(150.0, 999.0)
    top_speed = tops[-1] * 3.6
    metric = int((top_speed + 1000.0 / max(time_150, 1.0)) * 100 + 1e-6) / 100.0
    return metric, top_speed, time_150


def ideal_ranges(code: str) -> tuple[list[tuple[float, float]], tuple[float, float]] | None:
    """Recommended band of every gear and of the final gear (stock ratio +/- 1.0, like the game)."""
    stock = default_gears(code)
    if stock is None:
        return None

    def band(value, limits):
        lo, hi = value - IDEAL_MARGIN, value + IDEAL_MARGIN
        return (lo if lo >= limits[0] else limits[0], hi if hi <= limits[1] else limits[1])

    gears, final = stock
    return [band(g, GEAR_LIMITS) for g in gears], band(final, FINAL_LIMITS)


def _gear_speeds(p: dict, gears: list, final: float) -> list[float]:
    """Top speed of every gear in km/h, the way the tune screen shows it."""
    out = []
    for gear in gears:
        v, _, _ = _sim_gear(p["max_rpm"], p["redline"], p["torque_kgm"], p["tmap"], gear, final,
                            p["mass"], p["radius"], p["cd"], p["area"], 0.01, 0.1, 1000.0, 0.0, 0.0,
                            [], 0.0, p["rrc"], {})
        out.append(v * 3.6)
    return out


BALANCED_FIRST_GEAR_KMH = (85.0, 90.0)   # speed of 1st gear at the redline, as shown next to it
BALANCED_POWER_FLOOR = 0.90              # after an upshift the engine should land where power >= 90% of its peak
BALANCED_TORQUE_FLOOR = 0.65             # ... and torque >= 65% of its peak
BALANCED_WEIGHT = 150.0                  # Speed Metric points lost per 100% of power/torque missing
BALANCED_STEP_MAX = 1.50                 # biggest comfortable ratio jump between two gears
BALANCED_STEP_WEIGHT = 100.0             # Speed Metric points lost per 1.00 of jump above that
BALANCED_PROGRESSIVE_WEIGHT = 100.0      # steps should shrink towards the top gears (as in good gearboxes)
MIN_GEAR_SPEED_GAIN = 1.03               # every gear must top out at least 3% faster than the one before


def _first_gear_speed(p: dict, gear: float, final: float) -> float:
    """1st gear speed in km/h the way the tune screen shows it."""
    return _gear_speeds(p, [gear], final)[0]


def optimize(code: str, levels: dict, gears: list[float], final: float,
             within_ideal: bool = True, progress=None, cancel=None,
             balanced: bool = False, first_gear_kmh=BALANCED_FIRST_GEAR_KMH,
             start_kmh: float = ROLLING_START_KMH, max_metric: float | None = None) -> dict | None:
    """Look for the gear ratios with the highest Speed Metric for the installed parts.

    Gears always stay in descending order. With ``within_ideal`` they also stay inside the
    game's recommended band; otherwise they only have to fit the slider ranges.
    ``progress(fraction)`` is called now and then; ``cancel()`` returning True stops early.

    ``balanced`` adds two rules: 1st gear must top out between ``first_gear_kmh`` (to launch
    hard without wheelspin), and every upshift that drops the engine into a weak part of its
    torque curve costs Speed Metric points, so the gear steps stay even.
    """
    p = _parameters(code, levels)
    stock = default_gears(code)
    if p is None or stock is None:
        return None
    n = len(gears)
    ideal_gears, ideal_final = ideal_ranges(code)
    g_bounds = (list(ideal_gears) + [GEAR_LIMITS] * n)[:n] if within_ideal else [GEAR_LIMITS] * n
    f_bounds = ideal_final if within_ideal else FINAL_LIMITS
    bounds = list(g_bounds) + [f_bounds]
    cache: dict = {}
    speed_cache: dict = {}
    evaluations = [0]
    lo_v, hi_v = first_gear_kmh
    rpm_scan = range(1000, int(p["max_rpm"]), 50)
    peak_power = max(_interp(p["tmap"], r / p["max_rpm"]) * r for r in rpm_scan)

    def first_speed(g1, f):
        key = (round(g1, 3), round(f, 3))
        if key not in speed_cache:
            speed_cache[key] = _first_gear_speed(p, key[0], key[1])
        return speed_cache[key]

    gear_speed_cache: dict = {}

    def speeds(x):
        key = tuple(round(v, 3) for v in x)
        if key not in gear_speed_cache:
            gear_speed_cache[key] = _gear_speeds(p, list(key[:n]), key[n])
        return gear_speed_cache[key]

    def valid(x):
        if any(not (b[0] - 1e-9 <= v <= b[1] + 1e-9) for v, b in zip(x, bounds)):
            return False
        if not all(x[i] >= x[i + 1] for i in range(n - 1)):
            return False
        if balanced and not (lo_v <= first_speed(x[0], x[n]) <= hi_v):
            return False
        # No wasted gears: each one has to be clearly faster than the previous one
        sp = speeds(x)
        return all(sp[i + 1] >= sp[i] * MIN_GEAR_SPEED_GAIN for i in range(n - 1))

    def penalty(x):
        if not balanced:
            return 0.0
        total = 0.0
        shift_rpm = p["redline"] - SHIFT_UP_MINUS_RPM
        for i in range(n - 1):
            landing = max(shift_rpm * x[i + 1] / x[i], IDLE_FLOOR)
            tq = _interp(p["tmap"], landing / p["max_rpm"])
            power = tq * landing / peak_power
            total += max(0.0, BALANCED_POWER_FLOOR - power) + 0.5 * max(0.0, BALANCED_TORQUE_FLOOR - tq)
        steps = [x[i] / x[i + 1] for i in range(n - 1)]
        jumps = sum(max(0.0, st - BALANCED_STEP_MAX) for st in steps)
        regress = sum(max(0.0, steps[i + 1] - steps[i] - 0.03) for i in range(len(steps) - 1))
        return (BALANCED_WEIGHT * total + BALANCED_STEP_WEIGHT * jumps
                + BALANCED_PROGRESSIVE_WEIGHT * regress)

    nitro_s = nitro_seconds(levels)

    def score(x):
        key = tuple(round(v, 3) for v in x)
        if key not in cache:
            evaluations[0] += 1
            gl, fin = list(key[:n]), key[n]
            m, top, t = _metric(p, gl, fin)
            value = m
            if balanced:
                roll = rolling_start_time(p, gl, fin, _shift_points(p, gl, fin), start_kmh, nitro_s=nitro_s)
                value = int((top + 1000.0 / max(roll, 1.0)) * 100) / 100.0
            if max_metric is not None and m > max_metric:
                # Over the limit: a steep slope that pulls the search back under it
                value -= 500.0 + 100.0 * (m - max_metric)
            cache[key] = (value - penalty(key[:n]), top, t)
        return cache[key][0]

    def clip(x):
        return [min(max(v, b[0]), b[1]) for v, b in zip(x, bounds)]

    def descend(x, steps, budget):
        best = score(x)
        for step in steps:
            improved = True
            while improved and evaluations[0] < budget:
                improved = False
                for i in range(n if balanced else n + 1):
                    if cancel and cancel():
                        return x, best
                    for sign in (1, -1):
                        y = list(x)
                        y[i] = round(y[i] + sign * step, 3)
                        if valid(y):
                            v = score(y)
                            if v > best + 1e-9:
                                x, best, improved = y, v, True
                                break
        return x, best

    # Starting points: the stock and current gearing, each moved to several final gears
    # (only gear x final matters for the physics, so the product is kept)
    def fit_first_gear(x):
        """Move 1st gear so that it tops out in the middle of the wanted window (bisection)."""
        target = (lo_v + hi_v) / 2
        lo_g, hi_g = bounds[0]
        if first_speed(lo_g, x[n]) < target or first_speed(hi_g, x[n]) > target:
            return None                         # not reachable with this final gear
        for _ in range(40):
            mid = (lo_g + hi_g) / 2
            if first_speed(mid, x[n]) > target:
                lo_g = mid
            else:
                hi_g = mid
        return round((lo_g + hi_g) / 2, 3)

    starts = []
    bases = [(gears, final)] + ([stock] if len(stock[0]) == n else [])
    for base_g, base_f in bases:
        for f in [f_bounds[0] + (f_bounds[1] - f_bounds[0]) * k / 4 for k in range(5)] + [base_f]:
            x = clip([g * base_f / f for g in base_g] + [f])
            x = [round(v, 3) for v in x]
            if balanced:
                g1 = fit_first_gear(x)
                if g1 is None:
                    continue
                ratio = g1 / x[0]
                x = clip([g * ratio for g in x[:n]] + [x[n]])
                x[0] = g1
                x = [round(v, 3) for v in x]
            # make the order descending without leaving the bounds
            for i in range(n - 2, -1, -1):
                x[i] = max(x[i], x[i + 1])
            x = clip(x)
            if valid(x):
                starts.append(x)
    if not starts:
        if balanced and within_ideal:
            # The recommended band cannot give a 1st gear in the wanted window: allow the full slider range
            out = optimize(code, levels, gears, final, within_ideal=False, progress=progress,
                           cancel=cancel, balanced=True, first_gear_kmh=first_gear_kmh,
                           start_kmh=start_kmh, max_metric=max_metric)
            if out is not None:
                out["relaxed"] = True
            return out
        return None
    ranked = sorted({tuple(x) for x in starts}, key=lambda x: -score(list(x)))[:3]
    best_x, best_v = None, -1.0
    for k, start in enumerate(ranked):
        x, v = descend(list(start), (0.2, 0.05, 0.01, 0.002, 0.001), evaluations[0] + 900)
        if v > best_v:
            best_x, best_v = x, v
        if progress:
            progress((k + 1) / len(ranked))
        if cancel and cancel():
            break
    result = compute(code, levels, best_x[:n], best_x[n])
    within = max_metric is None or result["speed_metric"] <= max_metric
    return {"gears": best_x[:n], "final": best_x[n], "result": result, "evaluations": evaluations[0],
            "penalty": penalty(best_x[:n]), "relaxed": False, "within_limit": within}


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

    metric, top_speed, time_150 = _metric(p, gears, final)
    shift_up = _shift_points(p, gears, final)
    nitro_s = nitro_seconds(levels)
    roll, start_info = rolling_start(p, gears, final, shift_up)
    roll_nitro = rolling_start_time(p, gears, final, shift_up, nitro_s=nitro_s) if nitro_s > 0 else None
    roll_ideal = rolling_start_time(p, gears, final, shift_up, lag=False) if p["boost"] > 0 else roll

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
        "rolling_time": roll if roll < 999.0 else None,
        "rolling_time_nitro": roll_nitro if roll_nitro is not None and roll_nitro < 999.0 else None,
        "rolling_time_no_lag": roll_ideal if roll_ideal < 999.0 else None,
        "has_turbo": p["boost"] > 0,
        "start_info": start_info,
        "nitro_seconds": nitro_s,
        "gear_speeds": per_gear,
        "redline": p["redline"],
    }
