"""Torque and power of an engine along its rpm range, with the parts the car has.

Every engine level of every car has its own torque curve in the game's data (one value every 400 rpm).
The intake and exhaust multiply it, a little less when they do not suit the engine level. That is the torque
with the turbo at full pressure, the one behind the game's own Speed Metric.

``filling`` is the torque of a turbo car held at each rpm: at low rpm the turbine never reaches full
pressure, however long you wait (see "Turbo lag" in ``speed_metric.py``).
"""

from __future__ import annotations

import math

from . import speed_metric as sm

PS_PER_KGM_RPM = 9.80665 * math.pi / 30 / 735.49875
STEP = 100


def curve(code: str, levels: dict | None = None) -> dict | None:
    """rpm, torque (kgf·m) and power (PS) lists, their peaks as (value, rpm), and the same for the turbo filling."""
    p = sm._parameters(code, levels or {})
    if p is None:
        return None
    redline = p["redline"]
    rpms = list(range(2 * 400, int(redline), STEP)) + [redline]
    torque = [sm._interp(p["tmap"], r / p["max_rpm"]) * p["engine_kgm"] for r in rpms]
    out = {"rpm": rpms, "torque": torque, "power": [q * r * PS_PER_KGM_RPM for q, r in zip(torque, rpms)], "redline": redline,
           "wheels": p["torque_kgm"] / p["engine_kgm"], "filling": None}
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
