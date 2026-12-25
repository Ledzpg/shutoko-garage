"""Best gears for the whole map, for the parts a car has right now.

A set of gears is judged by one battle anywhere on the map: the rolling start plus BATTLE_KM at full pace, half on
the C1 and half on the Wangan. ``roads.json`` has both roads in stretches of 25 m: the speed a reference car takes
each corner at, and the slope. The tires and the weight of the car scale the corners; its engine, gearbox, tires
and brakes do the rest. Everything comes from the parts, so any combination of them works.
"""
import json
import math
import os

from . import speed_metric as sm

BATTLE_KM = 5.0
TOP_KMH = 420                # no car gets here
MIN_GEAR_GAIN = 1.03         # every gear has to top out at least 3% faster than the one before
TIE = .03                    # seconds: smaller gains are not worth changing the gears for
STEP_MAX = 1.5               # biggest comfortable ratio jump between two gears
FIRST_GEAR_MIN = 1.1         # 1st gear has to go at least this far past the speed the battle starts at
FIRST_GEAR_STARTS = (68., 78., 88., 98., 108., 118., 130., 145., 165., 190.)    # km/h the search starts from
CLIMBS = 6                   # how many of them it follows
POLISHED = 3                 # and how many get each gear adjusted on its own
REFERENCE_SIDE_GRIP = 1.5    # best front tires, the ones the corner speeds were measured with

_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "roads.json")
_cache: dict = {}


def _data() -> dict:
    if not _cache:
        try:
            with open(_PATH, encoding="utf-8") as f:
                _cache.update(json.load(f))
        except (OSError, ValueError):
            _cache.update(roads={}, grip={})
    return _cache


def available(code: str) -> bool:
    return bool(_data()["roads"]) and code in _data()["grip"]


class Roads:
    """Both roads as one car with some parts sees them: corner speeds after braking for them, forces and weight."""

    def __init__(self, code: str, levels: dict, p: dict) -> None:
        self.p = p
        parts = sm._data()[1]
        named = {k: sm.level_name(levels.get(k)) for k in sm.TUNE_KINDS}
        tire = sm._part(parts, "FrontTire", named["FrontTire"])[1]
        best = sm._parameters(code, dict.fromkeys(sm.TUNE_KINDS, "Level9"))
        # measured in the full simulator: corner speed against front tire grip and weight (typical error 1.5%)
        corner = _data()["grip"][code] * (tire / REFERENCE_SIDE_GRIP) ** .53 * (p["weight"] / best["weight"]) ** -.28
        g, m = p["grip"], p["weight"]
        front, rear = g["mu_front"] * g["f_frac"], g["mu_rear"] * g["r_frac"]
        share = 1. if g["dt_type"] not in (0, 4) else g["init_rear_rate"]
        self.axles = [(1 - share, 9.8 * front), (share, 9.8 * rear)]               # share of the engine and grip of each axle
        if g["dt_type"] == 4 and g["cd_type"] == 4:                                # ATTESA sends torque to where there is grip
            self.axles = [(1., 9.8 * (front + rear))]
        self.axles = [(part, grip) for part, grip in self.axles if part > 0]
        self.grip = 9.8 * (front + rear)
        self.drag = .645 * p["cd"] * p["area"] / m
        self.roll = p["rrc"] / 1000 * 9.8
        car, body = p["car"], sm._part(parts, "Body", named["Body"])
        lift = car.get("Cl", .008) + body[4]
        self.press = .645 * .3 * max(0., -lift) * car["Width"] * car["Length"] / 1e6 / m / 9.8    # downforce: extra weight, x speed squared
        brake = min(27.78 ** 2 / 2 / sm._part(parts, "Brake", named["Brake"])[0], .8 * self.grip)
        self.tracks = []
        for road in _data()["roads"].values():
            limit = [corner * v / 3.6 if v else 999. for v in road["limit"]]
            slope, step = [9.8 * s / 1000 for s in road["slope"]], road["step"]
            n = len(limit)
            for i in range(2 * n - 1 if road["closed"] else n - 1, 0, -1):
                after = limit[i % n]
                if after < 999.:
                    before = (i - 1) % n
                    stop = max(brake + self.drag * after * after + slope[before], .5)
                    limit[before] = min(limit[before], math.sqrt(after * after + 2 * stop * step))
            self.tracks.append((limit, slope, step, road["closed"]))

    def push(self, gears: list, final: float) -> list:
        """Best acceleration of the engine at every km/h, without drag."""
        p, out = self.p, [0.] * (TOP_KMH + 2)
        torque, per_rpm = p["torque_kgm"] * 9.8 / p["weight"], 1 / p["max_rpm"]
        for gear in gears:
            ratio = gear * final / p["radius"]
            for v in range(TOP_KMH + 2):
                rpm = v / 3.6 * ratio * sm.RAD_TO_RPM
                if rpm >= p["redline"]:
                    break
                force = sm._interp(p["tmap"], rpm * per_rpm) * torque * ratio
                if force > out[v]:
                    out[v] = force
        return [sum(min(a * part, grip) for part, grip in self.axles) for a in out]

    def pace(self, gears: list, final: float, effort: bool = False) -> list:
        """Seconds per km on each road. With ``effort``, the mean of load x (1 + share of the traction in use)
        instead, which is what the wear of the tires follows."""
        push, out = self.push(gears, final), []
        for limit, slope, step, closed in self.tracks:
            v, n, total, work = min(limit[0], 27.8), len(limit), 0., 0.
            for lap in range(2 if closed else 1):      # a closed road counts the lap that starts at full speed
                total = work = 0.
                for i in range(n):
                    k = v * 3.6
                    j = int(k)
                    held = self.drag * v * v + self.roll + slope[i]
                    a = push[j] + (push[j + 1] - push[j]) * (k - j) - held
                    square = v * v + 2 * a * step
                    new = min(math.sqrt(square) if square > 9. else 3., limit[(i + 1) % n], TOP_KMH / 3.6)
                    total += 2 * step / (v + new)
                    if effort:
                        force = (new * new - v * v) / 2 / step + held
                        load = 1 + self.press * v * v
                        used = max(*(force * part / grip for part, grip in self.axles), -force / self.grip) / load
                        work += load * (1 + min(used, 1.))
                    v = new
            out.append(work / n if effort else total / (n * step / 1000))
        return out


def _spread(first: float, last: float, shape: float, n: int, bounds: list, final_bounds: tuple) -> tuple | None:
    """n gears from the total ratio ``first`` to ``last``, with steps that shrink toward the top gears as ``shape``
    grows, and the final gear that keeps all of them inside the bounds."""
    half = max((n - 2) / 2, .5)
    weights = [1 + shape * ((n - 2) / 2 - i) / half for i in range(n - 1)]
    total, totals, at = sum(weights), [first], math.log(first)
    for w in weights:
        at -= w / total * math.log(first / last)
        totals.append(math.exp(at))
    low = max([final_bounds[0]] + [r / b[1] for r, b in zip(totals, bounds)])
    high = min([final_bounds[1]] + [r / b[0] for r, b in zip(totals, bounds)])
    final = round(min(max((low + high) / 2, final_bounds[0]), final_bounds[1]), 3)
    gears = [round(min(max(r / final, b[0]), b[1]), 3) for r, b in zip(totals, bounds)]
    return (gears, final) if all(a > b + .02 for a, b in zip(gears, gears[1:])) else None


def search(code: str, levels: dict, p: dict, seeds: list, bounds: list, final_bounds: tuple, start_kmh: float,
           first_gear_kmh=None, max_metric: float | None = None, progress=None, cancel=None) -> dict | None:
    """{'gears', 'final', 'evaluations'} of the fastest battle. ``seeds`` are (gears, final) to start from."""
    roads, nitro, memory = Roads(code, levels, p), sm.nitro_seconds(levels), {}
    n, tops, launches = len(bounds), {}, {}

    def top_speeds(gears, final) -> list:
        for g in gears:
            if (g, final) not in tops:
                tops[g, final] = sm._gear_speeds(p, [g], final)[0]
        return [tops[g, final] for g in gears]

    def launch_time(gears, final, speeds) -> float:
        """Only the gears the launch uses count: the last one is the first that goes well past its final speed."""
        last = next((i for i, v in enumerate(speeds) if v > sm.ROLLING_TARGET_KMH * 1.15), n - 1)
        key = (*gears[:last + 1], final)
        if key not in launches:
            shifts = sm._shift_points(p, gears[:last], final) if last else []
            launches[key] = sm.rolling_start_time(p, list(gears[:last + 1]), final, shifts + [0.], start_kmh, nitro_s=nitro,
                                                  gear_speeds=speeds[:last + 1])
        return launches[key]

    def seconds(gears, final) -> float:
        key = (*gears, final)
        if key in memory:
            return memory[key]
        speeds = top_speeds(gears, final)
        value = min(launch_time(gears, final, speeds), 60.) + BATTLE_KM / 2 * sum(roads.pace(gears, final))
        value += sum(20 * max(0., MIN_GEAR_GAIN - b / a) for a, b in zip(speeds, speeds[1:]))
        value += sum(3 * max(0., a / b - STEP_MAX) for a, b in zip(gears, gears[1:]))
        if speeds[0] < start_kmh * FIRST_GEAR_MIN:     # the battle would start in 2nd gear, with 1st left unused
            value += 3 + .2 * (start_kmh * FIRST_GEAR_MIN - speeds[0])
        if first_gear_kmh:
            off = max(first_gear_kmh[0] - speeds[0], speeds[0] - first_gear_kmh[1], 0.)
            value += 50 + 5 * off if off > .05 else 0.
        if max_metric is not None:
            over = sm._metric(p, gears, final)[0] - max_metric
            value += 500 + 5 * over if over > 0 else 0.
        memory[key] = value
        return value

    def try_out(x):
        made = _spread(*x, n, bounds, final_bounds)
        return seconds(*made) if made else 1e9

    whole = p["radius"] * p["redline"] / sm.RAD_TO_RPM * 3.6          # total ratio x km/h at the redline
    speeds = [first_gear_kmh[0], sum(first_gear_kmh) / 2, first_gear_kmh[1]] if first_gear_kmh else FIRST_GEAR_STARTS
    starts = []                                        # (seconds, x): each 1st gear with its best top gear and shape
    for first in [g[0] * f for g, f in seeds] + [whole / v for v in speeds]:
        tries = {(first, min(g[-1] * f, first / 1.6), k) for g, f in seeds for k in (.2, .6)}
        starts.append(min((try_out(x), x) for x in sorted(tries)))
    chosen = []                                        # the launch has several good 1st gears: climb from the best ones
    for value, x in sorted(starts):
        if value < 1e9 and len(chosen) < CLIMBS and all(abs(x[0] / c[1][0] - 1) > .08 for c in chosen):
            chosen.append((value, x))
    if not chosen:
        return None

    def climb(best, best_x, steps, rounds):
        for step in steps:
            for _ in range(rounds):
                moved = False
                for j in (1, 0, 2):
                    for sign in (1, -1):
                        while not (cancel and cancel()):
                            y = list(best_x)
                            y[j] = y[j] * (1 + sign * step) if j < 2 else min(.9, max(0., y[j] + 2 * sign * step))
                            value = try_out(tuple(y)) if y[0] > y[1] * 1.3 and tuple(y) != best_x else 1e9
                            if value >= best - .002:
                                break
                            best, best_x, moved = value, tuple(y), True
                if not moved:
                    break
        return best, best_x

    def polish(best, gears, final):                    # each gear on its own
        for step in (.04, .012):
            for _ in range(3):
                moved = False
                for j in range(n):
                    for sign in (1, -1):
                        while not (cancel and cancel()):
                            y = list(gears)
                            y[j] = round(min(max(y[j] * (1 + sign * step), bounds[j][0]), bounds[j][1]), 3)
                            if y == gears or not all(a > b + .02 for a, b in zip(y, y[1:])) or seconds(y, final) >= best - .002:
                                break
                            gears, best, moved = y, seconds(y, final), True
                if not moved:
                    break
        return best, gears, final

    ends = []
    for k, start in enumerate(chosen):
        ends.append(climb(*start, (.10, .03), 8))
        if progress:
            progress((k + 1) / len(chosen) * .5)
    usable = [(list(g), f) for g, f in seeds if all(b[0] - 1e-9 <= r <= b[1] + 1e-9 for r, b in zip(g, bounds))
              and final_bounds[0] - 1e-9 <= f <= final_bounds[1] + 1e-9]
    done = []
    for k, end in enumerate(sorted(ends)[:POLISHED]):
        best, best_x = climb(*end, (.01,), 8)
        done.append(polish(best, *_spread(*best_x, n, bounds, final_bounds)))
        if progress:
            progress(.5 + (k + 1) / POLISHED * .4)
    done += [polish(seconds(g, f), g, f) for g, f in usable]
    best, gears, final = min(done)
    if progress:
        progress(1.)
    for g, f in usable:                                # the gears of the car win a tie
        if seconds(g, f) <= seconds(gears, final) + TIE:
            gears, final = g, f
            break
    first = sm._gear_speeds(p, gears[:1], final)[0]
    low, high = first_gear_kmh or (start_kmh * FIRST_GEAR_MIN, 999.)
    return {"gears": gears, "final": final, "evaluations": len(memory), "seconds": seconds(gears, final),
            "seconds_before": seconds(list(seeds[0][0]), seeds[0][1]), "fits": low - .1 <= first <= high + .1}
