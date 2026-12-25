"""Torque and power of an engine along its rpm range, with the parts the car has.

Every engine level of every car has its own torque curve in the game's data (one value every 400 rpm).
The intake and exhaust multiply it, a little less when they do not suit the engine level. That is the torque
with the turbo at full pressure, the one behind the game's own Speed Metric.

``filling`` is the torque of a turbo car held at each rpm: at low rpm the turbine never reaches full
pressure, however long you wait (see "Turbo lag" in ``speed_metric.py``).

``pull`` is what the screen shows: the car accelerating from a standstill with the throttle floored, with the
pressure the turbo really has at each moment. The first gear goes through the whole rpm range while the turbo
fills up; 2nd starts higher and with the turbo already spinning. The gears after it look like 2nd.

``sheet`` is what the game's garage shows as MAX POWER and MAX TORQUE.
"""

from __future__ import annotations

from . import speed_metric as sm

PS_PER_KGM_RPM = 9.8 * sm.RPM_TO_RAD / sm.WATTS_PER_PS      # the constants the game uses
STEP = 100


def curve(code: str, levels: dict | None = None) -> dict | None:
    """rpm, torque (kgf·m) and power (PS) lists, their peaks as (value, rpm), and the same for the turbo filling."""
    p = sm._parameters(code, levels or {})
    if p is None:
        return None
    redline = p["redline"]
    rpms = list(range(2 * 400, int(redline), STEP)) + [redline]
    torque = [sm._interp(p["tmap"], r / p["max_rpm"]) * p["engine_kgm"] for r in rpms]
    out = {"rpm": rpms, "torque": torque, "power": [q * r * PS_PER_KGM_RPM for q, r in zip(torque, rpms)], "redline": redline, "filling": None}
    if p["boost"] > 0:
        rise = sm._turbo_rise(p["rise"])
        full = 1 + p["boost"]
        low = []
        for r, q in zip(rpms, torque):
            scaled = max(min(r / p["max_rpm"], 1.0) * sm.TURBO_RPM_SCALE, sm.TURBO_RPM_MIN)
            omega = scaled * sm.TURBO_WG_MAX * rise * sm.TURBO_RISE_GAIN / p["turbo_drag"]
            low.append(q * (1 + min(omega * omega * sm.TURBO_K, p["boost"])) / full)
        out["filling"] = {"torque": low, "power": [q * r * PS_PER_KGM_RPM for q, r in zip(low, rpms)]}
    for key in ("torque", "power"):
        i = max(range(len(rpms)), key=lambda n: out[key][n])
        out["peak_" + key] = (out[key][i], rpms[i])
    return out


def sheet(code: str, levels: dict | None = None) -> dict | None:
    """MAX POWER and MAX TORQUE of the game's garage, as (value, rpm). No gear enters them and the turbo counts as
    full. The power is the highest point of the curve; both rpm are fixed numbers of the engine level."""
    p = sm._parameters(code, levels or {})
    if p is None:
        return None
    points = zip(p["tmap"][::2], p["tmap"][1::2])
    watts = max(x * q for x, q in points) * p["max_rpm"] * sm.RPM_TO_RAD * p["engine_kgm"] * 9.8
    return {"power": (int(watts / sm.WATTS_PER_PS + .5), p["power_rpm"]), "torque": (int(p["engine_kgm"] + .5), p["torque_rpm"])}


def pull(code: str, levels: dict | None = None, gears: list | None = None, final: float | None = None, setup: dict | None = None) -> dict | None:
    """The hardest acceleration of the car: rpm, torque (kgf·m), power (PS) and boost (bar) in 1st gear, the same
    in 2nd as ``second``, the peaks of the two as (value, rpm, gear) and the figures of the game's garage as ``sheet``.
    An engine without turbo gives the same in every gear, so its ``boost`` and ``second`` are None."""
    p, still = sm._parameters(code, levels or {}, setup=setup), curve(code, levels)
    if p is None:
        return None
    own = sm.default_gears(code)
    if not gears or not final or final <= 0 or any(g <= 0 for g in gears):
        gears, final = own
    out = {"redline": still["redline"], "boost": None, "second": None, "sheet": sheet(code, levels)}
    if p["boost"] <= 0:
        out |= {k: still[k] for k in ("rpm", "torque", "power")}
        return out | {"peak_" + k: (*still["peak_" + k], None) for k in ("torque", "power")}
    trace: list = []
    sm._run_gears(p, gears, final, sm._shift_points(p, gears, final), [], turbo=sm._turbo_state(p) + [trace], grip=sm._grip_state(p))
    runs: list = [[]]
    last = 0.0
    for rpm, boost, shifting in trace:
        if shifting or rpm < last * .97:
            last = 0.0
            if runs[-1]:
                runs.append([])
        if not shifting:
            last = rpm
            runs[-1].append((rpm, boost))
    lines = []
    for run in runs[:2]:
        path = dict(run)                             # the last pressure seen at each rpm
        seen = sorted(path)
        if len(seen) < 2:
            continue
        rpms = [seen[0], *(r for r in range(0, int(seen[-1]) + 1, STEP) if seen[0] < r < seen[-1]), seen[-1]]
        boosts, i = [], 0
        for r in rpms:
            while i < len(seen) - 2 and seen[i + 1] < r:
                i += 1
            a, b = seen[i], seen[i + 1]
            boosts.append(path[a] + (path[b] - path[a]) * (r - a) / (b - a))
        torque = [sm._interp(p["tmap"], r / p["max_rpm"]) * p["engine_kgm"] * (1 + b) / (1 + p["boost"]) for r, b in zip(rpms, boosts)]
        lines.append({"rpm": rpms, "torque": torque, "power": [q * r * PS_PER_KGM_RPM for q, r in zip(torque, rpms)], "boost": boosts})
    out |= lines[0] | {"second": lines[1] if len(lines) > 1 else None}
    for key in ("torque", "power"):
        value, rpm, gear = max((round(v, 4), r, -n) for n, one in enumerate(lines, 1) for v, r in zip(one[key], one["rpm"]))
        out["peak_" + key] = (value, rpm, -gear)     # the lowest gear, when several reach the same
    return out
