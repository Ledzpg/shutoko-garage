"""Opponents, the gear search and the PDF list."""

import os
import unittest

from helpers import SaveCase, factory_car
from utils import limits, opponents as O, report, road_gears, speed_metric as sm

TOP = {k: 3 for k in ("PowerUnit", "IntakeSystem", "ExhaustSystem", "Transmission", "Clutch", "Suspension", "Brake", "Body",
                      "FrontTire", "RearTire", "LSD", "Nitro")}
NAMED = {k: f"Level{v}" for k, v in TOP.items()}             # how the simulator takes them


class OpponentTest(SaveCase):
    def test_requirements_limit_the_parts(self):
        self.assertEqual(set(O.allowed(["NoTune"], TOP).values()), {0})
        self.assertEqual(O.allowed(["NoNitro"], TOP)["Nitro"], 0)
        self.assertEqual(O.allowed(None, TOP), TOP)

    def test_every_opponent_can_be_shown(self):
        car = self.save.car(1)
        for rival, data in O.everyone().items():
            self.assertTrue(O.name(rival) and O.where(rival), rival)
            O.when(rival, self.save)
            self.assertIn(O.check(data.get("rule"), car, self.save)[0], (O.OK, O.FIX, O.NO), rival)
            O.metric(rival, self.save)

    def test_what_adjust_says_it_fixed_passes_and_stays_inside_the_game(self):
        rules = [r["rule"] for r in O.everyone().values() if "rule" in r]
        fixed = 0
        for rule in rules:
            car = factory_car("AE86T")
            if O.check(rule, car, self.save)[0] == O.FIX and O.adjust(rule, car, TOP):
                fixed += 1
                self.assertEqual(O.check(rule, car, self.save)[0], O.OK, rule)
                self.assertEqual(limits.refused(car, factory_car("AE86T")), [], rule)
        self.assertGreater(fixed, 0)

    def test_pdf(self):
        path = os.path.join(self.tmp, "left.pdf")
        self.assertGreater(report.write(self.save, "all", path, False, "1.0.0"), 0)
        with open(path, "rb") as f:
            self.assertEqual(f.read(5), b"%PDF-")


class GearSearchTest(unittest.TestCase):
    def check(self, found):
        gears = found["gears"]
        self.assertEqual(gears, sorted(gears, reverse=True))
        self.assertTrue(all(sm.GEAR_LIMITS[0] <= g <= sm.GEAR_LIMITS[1] for g in gears), gears)
        self.assertTrue(sm.FINAL_LIMITS[0] <= found["final"] <= sm.FINAL_LIMITS[1], found["final"])

    def test_best_speed_metric_gears_are_ones_the_game_takes(self):
        gears, final = sm.default_gears("AE86T")[:2]
        found = sm.optimize("AE86T", NAMED, gears, final, within_ideal=False)
        self.check(found)
        self.assertGreaterEqual(found["result"]["speed_metric"], sm.compute("AE86T", NAMED, gears, final)["speed_metric"])

    def test_road_search_can_be_cancelled(self):
        gears, final = sm.default_gears("AE86T")[:2]
        sm.optimize("AE86T", NAMED, gears, final, balanced=True, cancel=lambda: True)          # must come back, not hang

    def test_limit(self):
        gears, final = sm.default_gears("AE86T")[:2]
        limit = sm.compute("AE86T", NAMED, gears, final)["speed_metric"] - 10
        found = O.under_limit("AE86T", TOP, gears, final, limit)              # this one takes numbers
        self.assertIsNotNone(found)
        levels = NAMED | {"PowerUnit": f"Level{found['PowerUnit']}"}
        self.assertLessEqual(sm.compute("AE86T", levels, gears, found["final"])["speed_metric"], limit)


if __name__ == "__main__":
    unittest.main()
