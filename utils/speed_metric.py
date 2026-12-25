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
WATTS_PER_PS = 735.5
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
    """The engine curve as the game builds it: one value every 400 rpm, plus the exact peaks of torque and power
    when they fall between two of those."""
    max_rpm = level["Maxrpm"]
    top = level["MaxTorque_kg_m"]
    torque_rpm, power_rpm = level["MaxTorquerpm"], level["MaxPowerrpm"]
    out = [0.0, 0.0]
    for i, value in enumerate(level["RpmData"]):
        rpm = (i + 1) * 400
        out.append(rpm / max_rpm)
        if rpm >= max_rpm:
            out.append(0.0)
            break
        out.append(value / top)
        if rpm < torque_rpm < rpm + 400:
            out += [torque_rpm / max_rpm, 1.0]
        if rpm < power_rpm < rpm + 400:
            out += [power_rpm / max_rpm, min(level["MaxPower_ps"] * WATTS_PER_PS / (power_rpm * RPM_TO_RAD) / (top * 9.8), 1.0)]
    return out


# --- Turbo lag (decoded from the game's engine code, turbine update at 0x145b8aa20) ---------------
# The turbine speed follows  d(omega)/dt = (drive - omega * drag) / INERTIA  with
# drive = rpm_scaled * throttle * (4 - wastegate_timer) * rise_coef / 8, and the boost pressure is
# omega^2 * K, capped at the car's max boost. The nitro does not enter: it multiplies the torque later.
# rise_coef is not the parts' boost_rise_coef itself: SetTurboParameter / SetTurbineOmegaRiseCoef
# (0x145b8a630, 0x145b8a5e0) store max(sqrt(boost_rise_coef), 1.0) in UPowerUnitModelIcu+0x1d0.
# TURBO_DRAG is the native default (UPowerUnitModelIcu+0x450); in-game SetTurboParameter
# (0x145b8a600) overrides it with PowerUnit index 7 (0.03 at lv 0-4, 0.025 at 5-6, 0.02 at 7-9).
# Torque (0x145b8b4d0): the game keeps two curves, the full one and the same divided by (1 + max boost),
# and mixes them with the weight (1 + boost) / (1 + max boost). See _turbo_torque.
#
# At the GO of a battle: the cars are placed at 60 km/h and the autopilot drives during the 3 s of the
# countdown with the throttle (almost) closed, so the turbine is empty. The exception is the anti-lag of
# the level 9 engine (PowerUnit index 6): with the throttle below 10% it drives the turbine with
# rpm_scaled * ALS_SCALE. The player's BNR34 confirms it: 0.17 bar at 5000 rpm with the AUTOPILOT on and
# 0.31 bar 0.161 s after the GO; this model gives 0.15 and 0.30 with nothing adjusted.
TURBO_DRAG = 0.02
TURBO_INERTIA = 0.02
TURBO_K = 1.5e-10
TURBO_RPM_SCALE = 7000.0
TURBO_RPM_MIN = 1000.0
TURBO_RISE_GAIN = 0.125
TURBO_WG_MAX = 4.0
TURBO_VACUUM = 0.8               # bar the closed throttle takes from the gauge
ALS_SCALE = 0.2                  # als_boost_scale (UPowerUnitModelIcu+0x440)
ALS_MIN_RPM = 1500.0             # scaled rpm the anti-lag needs


def _turbo_rise(boost_rise_coef: float) -> float:
    """Coefficient the game's turbine actually uses (see the note above)."""
    return max(math.sqrt(boost_rise_coef), 1.0)


def _turbo_state(p: dict):
    """Fresh turbo state for a car (None when the car has no turbo)."""
    if p.get("boost", 0.0) <= 0.0:
        return None
    return [0.0, 0.0, 0.0, p["boost"], _turbo_rise(p["rise"]), p["max_rpm"],
            p.get("turbo_drag", TURBO_DRAG)]


def _turbo_torque(pressure: float, max_boost: float) -> float:
    """Share of the full torque the engine makes at this boost (1.0 at max boost)."""
    empty = 1.0 / (1.0 + max_boost)
    weight = min(max((1.0 + pressure) * empty, 0.0), 1.0)
    return empty + (1.0 - empty) * weight


def _turbo_step(s: list, rpm: float, dt: float, shifting: bool = False, throttle: float = 1.0) -> float:
    """Advance the turbo by dt; returns the torque factor (see _turbo_torque)."""
    max_boost = s[3]
    target = 0.0 if shifting else max_boost
    scaled = min(rpm / s[5], 1.0) * TURBO_RPM_SCALE
    if scaled < TURBO_RPM_MIN:
        scaled = TURBO_RPM_MIN
    if target >= s[2]:
        s[1] = max(s[1] - 2.0 * dt, 0.0)
    else:
        s[1] = min(s[1] + dt, TURBO_WG_MAX)
    drive = scaled * throttle * (TURBO_WG_MAX - s[1]) * s[4] * TURBO_RISE_GAIN
    omega = s[0] + (drive - s[0] * s[6]) / TURBO_INERTIA * dt
    if omega < 0.0:
        omega = 0.0
    s[0] = omega
    raw = omega * omega * TURBO_K
    s[2] = raw
    pressure = min(raw * throttle - (1.0 - throttle) * TURBO_VACUUM, target)
    if len(s) > 7:                                   # someone wants to know how the run went
        s[7].append((rpm, pressure, shifting))
    return _turbo_torque(pressure, max_boost)


def _turbo_start_state(p: dict, ratio: float, v: float):
    """Turbo state at the GO of a battle: the car rolls at speed ``v`` (m/s) in a gear with total ratio
    ``ratio`` with the throttle closed, so only the anti-lag (level 9 engine) keeps the turbine spinning.
    Returns (state, info) or (None, info) for a car without turbo."""
    rpm = max(v / p["radius"] * ratio * RAD_TO_RPM, IDLE_FLOOR)
    state = _turbo_state(p)
    info = {"rpm": rpm, "boost_percent": 0.0, "boost_bar": 0.0}
    if state is None:
        return None, info
    scaled = max(min(rpm / p["max_rpm"], 1.0) * TURBO_RPM_SCALE, TURBO_RPM_MIN)
    if p.get("anti_lag") and scaled > ALS_MIN_RPM:
        state[0] = scaled * ALS_SCALE / state[6]
        state[2] = state[0] * state[0] * TURBO_K
    gauge = min(state[2], state[3])                  # what the boost gauge on the HUD shows
    info["boost_bar"] = gauge
    info["boost_percent"] = gauge / state[3] * 100.0
    return state, info


# --- Tire grip, load transfer, AWD split and TRC (decoded from VehicleBehavior & BPs) ---
TIRE_COMPOUND_GRIP = {"Soft": 1.2, "Medium": 1.1, "Hard": 1.0}  # DT_TireDegradationInfo (fresh)
DEFAULT_TIRE_GRIP = 1.45                                        # DA_BP_* front/rear_tire_grip
CMO_COEF = 0.5                                                  # the game halves the height and the offset of the center of mass
TRC_ADJ_COEF = 0.5                                              # Default__BP_BaseVehicleX_C::trc_adj_coef
TRC_TIME = 0.5                                                  # Default__BP_BaseVehicleX_C::trc_time (s)
NORMALIZED_LOAD_MAX = 3.0                                       # USusModelComponent::Update clamp
ATTESA_MOVE_RATE = 0.3                                          # BP_GameVehicle::ApplyLsdCenter
DCCD_MOVE_RATE = 0.3                                            # BP_GameVehicle::ApplyLsdCenter


def _grip_parameters(car: dict, parts: dict, lv: dict, setup: dict | None = None) -> dict:
    """Tire grip, chassis geometry, drivetrain split and TCS settings used in traction limiting."""
    setup = setup or {}
    if isinstance(setup.get("tires"), dict):
        front_type = setup["tires"].get("front_type") or "Medium"
        rear_type = setup["tires"].get("rear_type") or "Medium"
    else:
        front_type = setup.get("front_tire_type") or "Medium"
        rear_type = setup.get("rear_tire_type") or "Medium"

    if isinstance(setup.get("settings"), dict):
        tcs = bool(setup["settings"].get("TCS", 1))
        tq_bal = setup["settings"].get("TorqueBalane")
    else:
        tcs = bool(setup.get("tcs", True))
        tq_bal = setup.get("torque_balance")

    ft_part = _part(parts, "FrontTire", lv["FrontTire"])[0]
    rt_part = _part(parts, "RearTire", lv["RearTire"])[0]
    mu_front = car.get("FrontTireGrip", DEFAULT_TIRE_GRIP) * ft_part * TIRE_COMPOUND_GRIP.get(front_type, 1.0)
    mu_rear = car.get("RearTireGrip", DEFAULT_TIRE_GRIP) * rt_part * TIRE_COMPOUND_GRIP.get(rear_type, 1.0)

    total_base = car["FWeight"] + car["RWeight"]
    f_frac = 0.5 + CMO_COEF * (car["FWeight"] / total_base - 0.5)
    r_frac = 1.0 - f_frac
    wb = car.get("Wheelbase", 2600.0) / 1000.0
    lower = 1.0 - _part(parts, "Body", lv["Body"])[5] / 100.0
    cg = car.get("CenterOfGravity", 400.0) / 1000.0 * lower * CMO_COEF
    dt_type = car["DriveType"]
    cd_type = car.get("CenterDiffType", 0)
    if dt_type == 0:
        init_rear_rate = 0.0
        drive_label = "FWD"
    elif dt_type == 4:
        if tq_bal is not None:
            init_rear_rate = min(max(float(tq_bal) * 0.01, 0.0), 1.0)
        else:
            init_rear_rate = float(car.get("RearDriveRate", 0.5))
        drive_label = "AWD"
    else:
        init_rear_rate = 1.0
        drive_label = "RWD"

    return {
        "mu_front": mu_front,
        "mu_rear": mu_rear,
        "front_tire_type": front_type,
        "rear_tire_type": rear_type,
        "f_frac": f_frac,
        "r_frac": r_frac,
        "wb": wb,
        "cg": cg,
        "dt_type": dt_type,
        "cd_type": cd_type,
        "init_rear_rate": init_rear_rate,
        "drive_label": drive_label,
        "tcs": tcs,
    }


def _grip_state(p: dict) -> dict:
    """Fresh mutable traction/TRC state for one simulated run."""
    g = p["grip"]
    return {
        "params": g,
        "trc_timer": 0.0,
        "trc_accele": 1.0,
        "detection_trc": False,
        "prev_acc": 0.0,
        "front_rate": 1.0 - g["init_rear_rate"],
        "rear_spun": False,
        "limited_until_kmh": 0.0,
        "spin_time_s": 0.0,
        "trc_triggers": 0,
    }


def _sim_gear(max_rpm, redline, torque_kgm, tmap, gear, final, weight, radius, cd, area,
              min_acc, dt, rpm0, v0, t0, check_speeds, shift_up_rpm, rrc, results,
              boost_mult=1.0, boost_until=0.0, turbo=None, grip=None):
    """Accelerate in one gear. Returns (speed m/s, end rpm, time)."""
    ratio = gear * final
    inv_r = 1.0 / radius
    roll_cap = weight * 0.0098 * rrc
    inv_w = 1.0 / weight
    inv_max = 1.0 / max_rpm
    v, t, rpm = v0, t0, rpm0
    has_grip = grip is not None
    if has_grip:
        g = grip["params"]
        nf0 = weight * g["f_frac"] * 9.8
        nr0 = weight * g["r_frac"] * 9.8
        nf_max = nf0 * NORMALIZED_LOAD_MAX
        nr_max = nr0 * NORMALIZED_LOAD_MAX
        mu_f = g["mu_front"]
        mu_r = g["mu_rear"]
        wt_k = weight * g["cg"] / g["wb"]
        dt_type = g["dt_type"]
        cd_type = g["cd_type"]
        init_f = 1.0 - g["init_rear_rate"]
        tcs = g["tcs"]
        trc_timer = grip["trc_timer"]
        trc_accele = grip["trc_accele"]
        detection_trc = grip["detection_trc"]
        prev_acc = grip["prev_acc"]
        front_rate = grip["front_rate"]
        rear_spun = grip["rear_spun"]
        lim_kmh = grip["limited_until_kmh"]
        spin_s = grip["spin_time_s"]
        trc_hits = grip["trc_triggers"]

    def _flush_grip():
        grip["trc_timer"] = trc_timer
        grip["trc_accele"] = trc_accele
        grip["detection_trc"] = detection_trc
        grip["prev_acc"] = prev_acc
        grip["front_rate"] = front_rate
        grip["rear_spun"] = rear_spun
        grip["limited_until_kmh"] = lim_kmh
        grip["spin_time_s"] = spin_s
        grip["trc_triggers"] = trc_hits

    while True:
        accele = 1.0
        if has_grip and tcs and detection_trc:
            trc_timer -= dt
            if trc_timer <= 0.0:
                trc_timer = 0.0
                detection_trc = False
            else:
                alpha = trc_timer / TRC_TIME
                accele = 1.0 - alpha + trc_accele * alpha

        torque = _interp(tmap, rpm * inv_max) * torque_kgm * 9.8 * accele
        if turbo is not None:
            torque *= _turbo_step(turbo, rpm, dt, throttle=accele)
        if t < boost_until:
            torque *= boost_mult            # nitro on
        drive = inv_r * ratio * torque

        spinning = False
        if has_grip:
            dn = wt_k * prev_acc
            nf = nf0 - dn
            if nf < 0.0:
                nf = 0.0
            elif nf > nf_max:
                nf = nf_max
            nr = nr0 + dn
            if nr < 0.0:
                nr = 0.0
            elif nr > nr_max:
                nr = nr_max
            fmax_f = nf * mu_f
            fmax_r = nr * mu_r

            if dt_type == 0:
                f_rate, r_rate = 1.0, 0.0
            elif dt_type == 4:
                if cd_type == 4:  # ATTESA E-TS (0x14539d280)
                    f_rear_est = drive * (1.0 - front_rate)
                    if rear_spun or f_rear_est > fmax_r:
                        target_f = 0.5
                    elif fmax_r > 0.0 and f_rear_est / fmax_r > 0.5:
                        target_f = (f_rear_est - 0.5 * fmax_r) / f_rear_est
                    else:
                        target_f = init_f
                    front_rate += ATTESA_MOVE_RATE * (target_f - front_rate)
                elif cd_type == 2:  # DCCD, straight line (0x14539d540)
                    target_f = init_f + (0.5 - init_f) * accele
                    front_rate += DCCD_MOVE_RATE * (target_f - front_rate)
                elif cd_type == 3:  # ACD
                    front_rate = 0.5
                else:
                    front_rate = init_f
                f_rate = front_rate
                r_rate = 1.0 - f_rate
            else:
                f_rate, r_rate = 0.0, 1.0

            ff_req = drive * f_rate
            fr_req = drive * r_rate
            spin_f = f_rate > 0.0 and ff_req > fmax_f
            spin_r = r_rate > 0.0 and fr_req > fmax_r
            rear_spun = spin_r
            ff = (fmax_f if tcs else 0.0) if spin_f else ff_req
            fr = (fmax_r if tcs else 0.0) if spin_r else fr_req
            if spin_f or spin_r:
                spinning = True
                v_kmh = v * 3.6
                if v_kmh > lim_kmh:
                    lim_kmh = v_kmh
                spin_s += dt
                if tcs:
                    trc_rate = 1.0
                    if spin_f:
                        r_f = accele * fmax_f / ff_req
                        if r_f < trc_rate:
                            trc_rate = r_f
                    if spin_r:
                        r_r = accele * fmax_r / fr_req
                        if r_r < trc_rate:
                            trc_rate = r_r
                    trc_accele = trc_rate * TRC_ADJ_COEF
                    trc_timer = TRC_TIME
                    detection_trc = True
                    trc_hits += 1
            drive = ff + fr

        if v >= 1.0:
            vm = v - 1.0
            drag = 0.645 * cd * area * vm * vm
            roll = min(vm * weight * 9.8, roll_cap if vm > 0.0 else 0.0)
        else:
            drag = roll = 0.0
        t += dt
        acc = max(drive - drag - roll, 0.0) * inv_w
        if has_grip:
            prev_acc = acc
        v_old = v
        v = acc * dt + v
        for s in check_speeds:
            if s not in results and s > v_old * 3.6 and not s > v * 3.6:
                results[s] = t
        rpm = max(v * inv_r * (ratio * RAD_TO_RPM), IDLE_FLOOR)
        done = (shift_up_rpm != 0.0 and rpm >= shift_up_rpm) or (not spinning and min_acc > acc)
        if has_grip and t - t0 >= 60.0:
            _flush_grip()
            return v, min(rpm, redline), t
        if rpm >= redline:
            if has_grip:
                _flush_grip()
            return radius / ratio * (redline * RPM_TO_RAD), min(rpm, redline), t
        if done:
            if has_grip:
                _flush_grip()
            return v, min(rpm, redline), t


def _run_gears(p: dict, gears: list, final: float, shift_up: list, check_speeds: list,
               start: int = 0, v_start: float = 0.0, boost_mult: float = 1.0, boost_until: float = 0.0,
               turbo=None, grip=None):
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
                                  boost_mult, boost_until, turbo, grip)
        if i != n - 1:
            t += p["gear_change_time"]
            rpm = max(gears[i + 1] / gear * out_rpm, IDLE_FLOOR)
            if turbo is not None:            # boost target drops to zero while the gear changes
                for _ in range(int(p["gear_change_time"] / 0.016667 + 0.5)):
                    _turbo_step(turbo, rpm, 0.016667, True)
            if grip is not None:
                grip["prev_acc"] = 0.0
                grip["rear_spun"] = False
                grip["trc_timer"] = max(grip["trc_timer"] - p["gear_change_time"], 0.0)
                if grip["trc_timer"] <= 0.0:
                    grip["detection_trc"] = False
        out_rpms.append(out_rpm)
        tops.append(v)
    results.setdefault(v * 3.6, t)
    return out_rpms, tops, results


# ---------------------------------------------------------------- car model
def _max_boost(level: dict, kind: int, coef: float) -> float:
    """Max boost in bar. The game works it out from torque and displacement (Compute Engine Tune) and
    ignores the table's own MaxBoostNum, which is wrong at levels 1-4 of some opponent cars."""
    if not level["IsTurbo"]:
        return 0.0
    litres = level["Displacement"] * 0.001 * (1.5 if kind == ROTARY_KIND else 1.0)
    return level["MaxTorque_kg_m"] / (litres * coef) - 1.0


ROTARY_KIND = 8
_ENGINE_COEF = {0: 0.048, 1: 0.064, 2: 0.08, 3: 0.096, 4: 0.08, 5: 0.096, 6: 0.096,
                7: 0.112, 8: 0.08, 9: 0.112, 10: 0.12}
_PIPE_LENGTH = {0: 0.6, 1: 0.6, 2: 0.4, 3: 0.25, 4: 0.6, 6: 0.6}


def _engine_weight(kind: int, displacement: float, inspiration: int) -> float:
    extra = displacement * (0.02 if inspiration == 1 else 0.0075 if inspiration == 2 else 0.0)
    if kind == ROTARY_KIND:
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


# Share of the rear load added to the front one when the game sizes the discs. No car file sets it,
# so every car uses the default built into the game.
BRAKE_FORCE_FRONT_COEF = 0.65


def _brake_part(sg: float, inch: float, thickness: float, rate: float) -> float:
    r = inch * 2.54 * 0.5
    return r * r * math.pi * thickness * rate * sg * 0.001


def _brake_delta(car: dict, eq: list, normal: list) -> float:
    offset = 100
    rear = (car["RWeight"] + offset) // 2
    front = rear * car.get("BrakeForceFrontCoef", BRAKE_FORCE_FRONT_COEF) + (car["FWeight"] + offset) // 2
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
    lsd_torque = car["MaxTorque"] * car["Gear1"] * car["GearFinal"]
    total += math.sqrt(lsd_torque) * (P("LSD")[0] - N("LSD")[0]) * {4: 3.0, 6: 0.0}.get(drive, 1.0)
    total += P("Nitro")[0]
    return total


def _parameters(code: str, levels: dict, setup: dict | None = None) -> dict | None:
    cars, parts = _data()
    entry = cars.get(code)
    if entry is None:
        return None
    car = entry["car"]
    lv = {kind: level_name(levels.get(kind)) for kind in TUNE_KINDS}

    pu_no = min(_level_number(lv["PowerUnit"]), MAX_PU_LEVEL)
    level = entry["pu"][pu_no]
    pu0 = entry["pu"][0]
    P = lambda kind: _part(parts, kind, lv[kind])
    boost = _max_boost(level, car["EngineKind"], P("PowerUnit")[3])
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
        "engine_kgm": torque_nm / 9.8,          # at the engine, before gearbox and body
        "tmap": _torque_map(level),
        "torque_rpm": level["MaxTorquerpm"],
        "power_rpm": level["MaxPowerrpm"],
        "radius": (car["RTireWidth"] * car["RTireOblateness"] * 0.001 + car["RTireInch"] * 2.54 * 0.5) * 0.01,
        "cd": car["Cd"] * body[3],
        "area": (car["Height"] - car["GroundCearance"]) / 1000.0 * (car["Width"] / 1000.0),
        "rrc": (front_tire[9] + rear_tire[9]) * 0.5,
        "gear_change_time": gear_change,
        "boost": boost,
        "rise": ex_rise * it_rise,
        "anti_lag": len(pup) > 6 and pup[6] != 0,
        "turbo_drag": pup[7] if len(pup) > 7 and pup[7] > 0 else TURBO_DRAG,
        "grip": _grip_parameters(car, parts, lv, setup),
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
ROLLING_START_KMH = 59.0         # speed at the GO: the game places the cars at 60 km/h and they roll through the countdown
ROLLING_TARGET_KMH = 150.0


def nitro_seconds(levels: dict) -> float:
    """How long the installed nitro lasts (0 when none is installed)."""
    row = _part(_data()[1], "Nitro", level_name(levels.get("Nitro")))
    return row[1] / NITRO_CONSUMPTION if row[1] > 0 else 0.0


def traction_first_gear_kmh(p: dict, nitro: bool = False) -> float:
    """Lowest 1st-gear top speed (km/h) where peak engine torque stays within tire grip."""
    g = p["grip"]
    peak_tq = max(_interp(p["tmap"], r / p["max_rpm"]) for r in range(1000, int(p["max_rpm"]), 50))
    peak_tq *= p["torque_kgm"] * 9.8 * (NITRO_TORQUE_COEF if nitro else 1.0)
    nf0 = p["weight"] * g["f_frac"] * 9.8
    nr0 = p["weight"] * g["r_frac"] * 9.8
    h_l = g["cg"] / g["wb"]
    dt_type = g["dt_type"]
    if dt_type == 0:  # FWD
        f_static = nf0 * g["mu_front"]
        f_wt = nf0 * g["mu_front"] / (1.0 + g["mu_front"] * h_l)
    elif dt_type == 4:  # AWD
        init_f = 1.0 - g["init_rear_rate"]
        ef_f = max(init_f, 0.5) if g["cd_type"] == 4 else (0.5 if g["cd_type"] in (2, 3) else init_f)
        ef_r = 1.0 - ef_f
        f_static = min(nf0 * g["mu_front"] / max(ef_f, 1e-6), nr0 * g["mu_rear"] / max(ef_r, 1e-6))
        f_wt = min(
            nf0 * g["mu_front"] / (ef_f + g["mu_front"] * h_l),
            nr0 * g["mu_rear"] / max(ef_r - g["mu_rear"] * h_l, 0.05),
        )
    else:  # RWD
        f_static = nr0 * g["mu_rear"]
        f_wt = nr0 * g["mu_rear"] / max(1.0 - g["mu_rear"] * h_l, 0.05)
    f_lim = min(f_static, f_wt)
    return peak_tq * p["redline"] * RPM_TO_RAD * 3.6 / max(f_lim, 1.0)


def rolling_start(p: dict, gears: list, final: float, shift_up: list,
                  start_kmh: float = ROLLING_START_KMH, target_kmh: float = ROLLING_TARGET_KMH,
                  nitro_s: float = 0.0, lag: bool = True, grip: bool = True,
                  gear_speeds: list[float] | None = None) -> tuple[float, dict]:
    """Seconds to go from ``start_kmh`` to ``target_kmh`` (nitro on from the start, if any), plus
    details of the start: gear, rpm, turbo boost and traction limiting.
    With ``lag`` the turbo starts from the state it has at the GO (see _turbo_start_state) and has to
    spool up from there (cars without turbo are not affected)."""
    v0 = start_kmh / 3.6
    speeds = gear_speeds if gear_speeds is not None else _gear_speeds(p, gears, final)
    # the car starts in the lowest gear that is not already near the redline at that speed
    first = next((i for i, sp in enumerate(speeds) if sp >= start_kmh * 1.08), len(gears) - 1)
    turbo, info = _turbo_start_state(p, gears[first] * final, v0)
    info["gear"] = first + 1
    gs = _grip_state(p) if grip else None
    _, _, times = _run_gears(p, gears, final, shift_up, [target_kmh], first, v0,
                             NITRO_TORQUE_COEF, nitro_s, turbo if lag else None, gs)
    if gs is not None:
        info["traction_limited_until"] = gs["limited_until_kmh"] if gs["limited_until_kmh"] > 0.0 else None
        info["spin_time_s"] = gs["spin_time_s"]
        info["trc_triggers"] = gs["trc_triggers"]
    else:
        info["traction_limited_until"] = None
        info["spin_time_s"] = 0.0
        info["trc_triggers"] = 0
    return times.get(target_kmh, 999.0), info


def rolling_start_time(p: dict, gears: list, final: float, shift_up: list,
                       start_kmh: float = ROLLING_START_KMH, target_kmh: float = ROLLING_TARGET_KMH,
                       nitro_s: float = 0.0, lag: bool = True, grip: bool = True,
                       gear_speeds: list[float] | None = None) -> float:
    return rolling_start(p, gears, final, shift_up, start_kmh, target_kmh, nitro_s, lag, grip,
                         gear_speeds=gear_speeds)[0]


GEAR_LIMITS = (0.5, 9.999)      # slider range of the gears on the game's tune screen
FINAL_LIMITS = (2.0, 6.0)       # slider range of the final gear
IDEAL_MARGIN = 1.0              # the game marks "stock ratio +/- 1.0" as the recommended band


def _shift_points(p: dict, gears: list, final: float) -> list:
    redlines, _, _ = _run_gears(p, gears, final, [0.0], [150.0])
    return [max(r - SHIFT_UP_MINUS_RPM, 1000.0) for r in redlines]


def _metric_full(p: dict, gears: list, final: float) -> tuple[float, float, float, list]:
    """(Speed Metric, top speed km/h, time 0-150 km/h, shift_up) for already prepared parameters."""
    # Run 1: how fast each gear goes up to the redline (gives the shift points)
    redlines, tops, _ = _run_gears(p, gears, final, [0.0], [150.0])
    shift_up = [max(r - SHIFT_UP_MINUS_RPM, 1000.0) for r in redlines]
    # Run 2: with those shift points, time to reach 150 km/h
    _, _, times = _run_gears(p, gears, final, shift_up, [150.0])
    time_150 = times.get(150.0, 999.0)
    top_speed = tops[-1] * 3.6
    metric = int((top_speed + 1000.0 / max(time_150, 1.0)) * 100 + 1e-6) / 100.0
    return metric, top_speed, time_150, shift_up


def _metric(p: dict, gears: list, final: float) -> tuple[float, float, float]:
    """(Speed Metric, top speed km/h, time 0-150 km/h) for already prepared parameters."""
    return _metric_full(p, gears, final)[:3]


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
AUTO_FIRST_GEAR_MAX_KMH = 115.0          # the automatic 1st gear never tops out above this (see auto_first_gear_window)
AUTO_FIRST_GEAR_CAPPED_SPAN = 10.0       # width of the search window when that limit applies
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


def auto_first_gear_window(v_grip: float, start_kmh: float = ROLLING_START_KMH) -> tuple[float, float]:
    """(lo, hi) km/h searched for the automatic 1st gear, from the static tire-grip limit ``v_grip``.

    That limit assumes peak torque (and nitro) during the whole 1st gear. On light AWD cars with a lot
    of torque it asks for a 1st gear of 150-200 km/h, which starts far below the turbo's range and
    launches much slower in the time simulation, where 1st gears near 100 km/h show no wheelspin loss.
    So the window is capped at AUTO_FIRST_GEAR_MAX_KMH (chosen from simulations, not a game rule)."""
    floor_v = start_kmh * 1.10
    lo_v = max(v_grip - 3.0, floor_v)
    hi_v = max(v_grip + 3.0, floor_v + 6.0)
    cap = max(AUTO_FIRST_GEAR_MAX_KMH, floor_v + 6.0)
    if hi_v > cap:
        hi_v = cap
        lo_v = max(min(lo_v, cap - AUTO_FIRST_GEAR_CAPPED_SPAN), floor_v)
    return lo_v, hi_v


def launch_time(code: str, levels: dict, gears: list[float], final: float,
                start_kmh: float = ROLLING_START_KMH, setup: dict | None = None) -> float | None:
    """Rolling start time (s) the balanced search works with: nitro on when installed, tire grip limited."""
    if not gears or final <= 0 or any(g <= 0 for g in gears):
        return None
    p = _parameters(code, levels, setup=setup)
    if p is None:
        return None
    roll = rolling_start_time(p, gears, final, _shift_points(p, gears, final), start_kmh,
                              nitro_s=nitro_seconds(levels))
    return roll if roll < 999.0 else None


def optimize(code: str, levels: dict, gears: list[float], final: float,
             within_ideal: bool = True, progress=None, cancel=None,
             balanced: bool = False, first_gear_kmh=None,
             start_kmh: float = ROLLING_START_KMH, max_metric: float | None = None,
             setup: dict | None = None, grip: bool = True) -> dict | None:
    """Look for the gear ratios with the highest Speed Metric for the installed parts.

    Gears always stay in descending order. With ``within_ideal`` they also stay inside the
    game's recommended band; otherwise they only have to fit the slider ranges.
    ``progress(fraction)`` is called now and then; ``cancel()`` returning True stops early.

    ``balanced`` looks for the fastest battle on the whole map (see road_gears). Cars without road data
    fall back to the rolling start alone, while penalizing uneven upshift drops. There, when
    ``first_gear_kmh`` is None, 1st gear is bounded below by the tire-grip limit calculated
    from the car's weight transfer, drivetrain split and tire setup (capped, see
    ``auto_first_gear_window``); otherwise it stays inside the manual ``(lo, hi)`` km/h window.
    """
    p = _parameters(code, levels, setup=setup)
    stock = default_gears(code)
    if p is None or stock is None:
        return None
    n = len(gears)
    ideal_gears, ideal_final = ideal_ranges(code)
    g_bounds = (list(ideal_gears) + [GEAR_LIMITS] * n)[:n] if within_ideal else [GEAR_LIMITS] * n
    f_bounds = ideal_final if within_ideal else FINAL_LIMITS
    bounds = list(g_bounds) + [f_bounds]
    if balanced:
        from . import road_gears                      # it uses this module
        if road_gears.available(code):
            found = road_gears.search(code, levels, p, [(list(gears), final)] + [stock] * (n == len(stock[0])), bounds[:n], f_bounds, start_kmh,
                                      first_gear_kmh, max_metric, progress, cancel)
            if found is not None and (found["fits"] or not within_ideal):
                result = compute(code, levels, found["gears"], found["final"], setup=setup, grip=grip)
                return found | {"result": result, "relaxed": False,
                                "within_limit": max_metric is None or result["speed_metric"] <= max_metric}
            if within_ideal:                          # the recommended band has no usable 1st gear
                found = optimize(code, levels, gears, final, False, progress, cancel, True, first_gear_kmh,
                                 start_kmh, max_metric, setup, grip)
                return found and found | {"relaxed": True}
            return None
    cache: dict = {}
    speed_cache: dict = {}
    evaluations = [0]
    nitro_s = nitro_seconds(levels)
    v_grip = traction_first_gear_kmh(p, nitro=nitro_s > 0)
    if first_gear_kmh is None:
        lo_v, hi_v = auto_first_gear_window(v_grip, start_kmh)
    else:
        lo_v, hi_v = first_gear_kmh
    seed_targets = [(lo_v + hi_v) / 2.0]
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
        if balanced:
            g1_spd = first_speed(x[0], x[n])
            if not (lo_v <= g1_spd <= hi_v):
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

    def score(x):
        key = tuple(round(v, 3) for v in x)
        if key not in cache:
            evaluations[0] += 1
            gl, fin = list(key[:n]), key[n]
            if balanced and max_metric is None:
                redlines, tops, _ = _run_gears(p, gl, fin, [0.0], [150.0])
                shift_up = [max(r - SHIFT_UP_MINUS_RPM, 1000.0) for r in redlines]
                top = tops[-1] * 3.6
                roll = rolling_start_time(p, gl, fin, shift_up, start_kmh,
                                          nitro_s=nitro_s, grip=grip, gear_speeds=speeds(key))
                value = int((top + 1000.0 / max(roll, 1.0)) * 100) / 100.0
                t = None
            else:
                m, top, t, shift_up = _metric_full(p, gl, fin)
                value = m
                if balanced:
                    roll = rolling_start_time(p, gl, fin, shift_up, start_kmh,
                                              nitro_s=nitro_s, grip=grip, gear_speeds=speeds(key))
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
    def fit_first_gear(x, target):
        """Move 1st gear so that it tops out at ``target`` km/h (bisection near kinematic ratio)."""
        g_kin = p["radius"] * (p["redline"] * RPM_TO_RAD) / (target / 3.6) / x[n]
        lo_g = max(bounds[0][0], g_kin * 0.7)
        hi_g = min(bounds[0][1], g_kin * 1.3)
        if lo_g > hi_g:
            return None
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
            x0 = clip([g * base_f / f for g in base_g] + [f])
            x0 = [round(v, 3) for v in x0]
            if not balanced:
                for i in range(n - 2, -1, -1):
                    x0[i] = max(x0[i], x0[i + 1])
                x0 = clip(x0)
                if valid(x0):
                    starts.append(x0)
                continue
            for target in seed_targets:
                g1 = fit_first_gear(x0, target)
                if g1 is None:
                    continue
                g_top = min(max(base_g[-1] * base_f / f, bounds[n - 1][0]), bounds[n - 1][1])
                max_top = g1 / (MIN_GEAR_SPEED_GAIN ** (n - 1)) if n > 1 else g1
                if g_top >= max_top:
                    g_top = max(bounds[n - 1][0], max_top * 0.98)
                candidates = []
                if n > 1 and g_top < g1:
                    geo = [round(g1 * (g_top / g1) ** (i / (n - 1)), 3) for i in range(n)] + [round(f, 3)]
                    candidates.append(geo)
                ratio = g1 / x0[0]
                scaled = [round(g * ratio, 3) for g in x0[:n]] + [round(f, 3)]
                scaled[0] = g1
                candidates.append(scaled)
                for cand in candidates:
                    x = clip(cand)
                    x[0] = g1
                    for i in range(n - 2, -1, -1):
                        x[i] = max(x[i], x[i + 1])
                    x = clip(x)
                    if valid(x):
                        starts.append(x)
    if not starts:
        if balanced and within_ideal:
            # The recommended band cannot give a valid 1st gear: allow the full slider range
            out = optimize(code, levels, gears, final, within_ideal=False, progress=progress,
                           cancel=cancel, balanced=True, first_gear_kmh=first_gear_kmh,
                           start_kmh=start_kmh, max_metric=max_metric, setup=setup, grip=grip)
            if out is not None:
                out["relaxed"] = True
            return out
        return None
    ranked = sorted({tuple(x) for x in starts}, key=lambda x: -score(list(x)))[:3]
    best_x, best_v = None, float("-inf")
    for k, start in enumerate(ranked):
        x, v = descend(list(start), (0.2, 0.05, 0.01, 0.002, 0.001), evaluations[0] + 900)
        if v > best_v:
            best_x, best_v = x, v
        if progress:
            progress((k + 1) / len(ranked))
        if cancel and cancel():
            break
    result = compute(code, levels, best_x[:n], best_x[n], setup=setup, grip=grip)
    within = max_metric is None or result["speed_metric"] <= max_metric
    return {"gears": best_x[:n], "final": best_x[n], "result": result, "evaluations": evaluations[0],
            "penalty": penalty(best_x[:n]), "relaxed": False, "within_limit": within,
            "traction_first_gear_kmh": v_grip}


def drive_label(code: str, levels: dict | None = None) -> str | None:
    """'FWD', 'RWD' or 'AWD' for a known car (the engine swap never changes it), else None."""
    p = _parameters(code, levels or {})
    return p["grip"]["drive_label"] if p else None


def compute(code: str, levels: dict, gears: list[float], final: float,
            setup: dict | None = None, grip: bool = True, reverse: float | None = None) -> dict | None:
    """Estimate the car's performance.

    ``levels`` maps a tune kind ('PowerUnit', 'Body', ...) to its level, either as stored in
    the save ('EVehicleTuneLevel::Level3') or as 'Level3' / 'Normal'.
    ``setup`` optionally supplies tire compounds, TCS and TorqueBalane for traction limiting
    (never applied to Speed Metric or per-gear top speeds).
    Returns None when the car is unknown or the gears are not usable.
    """
    if not gears or final <= 0 or any(g <= 0 for g in gears):
        return None
    p = _parameters(code, levels, setup=setup)
    if p is None:
        return None

    metric, top_speed, time_150 = _metric(p, gears, final)
    shift_up = _shift_points(p, gears, final)
    nitro_s = nitro_seconds(levels)
    roll, start_info = rolling_start(p, gears, final, shift_up, grip=grip)
    if nitro_s > 0:
        roll_nitro, nitro_info = rolling_start(p, gears, final, shift_up, nitro_s=nitro_s, grip=grip)
    else:
        roll_nitro, nitro_info = None, None
    roll_ideal = (rolling_start_time(p, gears, final, shift_up, lag=False, grip=grip)
                  if p["boost"] > 0 else roll)
    if nitro_s > 0:
        _, fb_info = rolling_start(p, gears, final, shift_up, nitro_s=nitro_s, lag=False, grip=grip)
    else:
        _, fb_info = rolling_start(p, gears, final, shift_up, lag=False, grip=grip)
    g = p["grip"]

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
        # Reverse gear at the redline, same model as the forward gears (not shown by the game)
        "reverse_speed": (_gear_speeds(p, [reverse], final)[0] if reverse and reverse > 0 else None),
        "redline": p["redline"],
        "traction_limited_until": (nitro_info or start_info).get("traction_limited_until"),
        "traction_limited_until_full_boost": fb_info.get("traction_limited_until"),
        "traction_first_gear_kmh": traction_first_gear_kmh(p, nitro=nitro_s > 0),
        "grip_info": {
            "drive_label": g["drive_label"],
            "mu_front": g["mu_front"],
            "mu_rear": g["mu_rear"],
            "front_tire_type": g["front_tire_type"],
            "rear_tire_type": g["rear_tire_type"],
            "tcs": g["tcs"],
            "init_rear_rate": g["init_rear_rate"],
        },
    }
