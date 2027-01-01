"""Only values the game has are taken from files."""

import json
import math
import os
import unittest

from helpers import factory_car
from utils import car_specs, limits, patch_constants, paths, tire_limits


class AllowedTest(unittest.TestCase):
    def setUp(self):
        self.car = factory_car("AE86T")

    def check(self, name, good, bad):
        for value in good:
            self.assertTrue(limits.allowed(self.car, name, value), (name, value))
        for value in bad:
            self.assertFalse(limits.allowed(self.car, name, value), (name, value))

    def test_settings_follow_the_menus(self):
        self.check("set:SpringFront", (-5, 5), (-6, 6, 1.5, "1", True, None))
        self.check("set:DumperRear", (-15, 15), (-16, 16))
        self.check("set:DumperBalanceFront", (0, 100), (-1, 101))
        self.check("set:RideHeightFront", (-50, 50), (-51, 900))
        self.check("set:CamberFront", (-100, 100), (101,))
        self.check("set:ToeRear", (-5, 5), (-6,))
        self.check("set:BrakeBalaneFront", (-10, 0), (1, -11))
        self.check("set:LSDTypeRear", (0, 2), (3,))
        self.check("set:ABS", (0, 1), (2,))
        self.check("set:Downforce", (0,), (1, -1))          # has no menu

    def test_gears(self):
        self.check("gear:0", (0.5, 3.123, 9.999), (0.4, 10.0, math.nan, math.inf, "3", True))
        self.check("final", (2.0, 6.0), (1.99, 6.01))
        self.check("reverse", (0.5, 9.999), (0.4,))

    def test_wheels_follow_the_table_of_the_chassis(self):
        lim = tire_limits.get("AE86T", "front")
        widths, rims = tire_limits.width_options(lim), tire_limits.inch_options(lim)
        self.check("tire:front:Width_0", widths, (widths[0] - 5, widths[-1] + 5, widths[0] + 1))
        self.check("tire:front:Inchi_0", rims, (rims[0] - 1, rims[-1] + 1))
        profile = tire_limits.aspect_for(lim, self.car.get("tire:front:Width_0"), self.car.get("tire:front:Inchi_0"))
        self.check("tire:front:AspectRatio_0", (profile,), (profile + 7,))
        low, high = tire_limits.rotor_range(lim, self.car.get("tire:front:Inchi_0"))
        self.check("disc:front:RotorScale_0", (low, high), (low - 1, high + 1, -300))
        self.check("disc:front:CaliperAngle_0", (0, 360), (-1, 361))
        self.check("tire:front:Pulling_0", (0, 60), (-1, 61))

    def test_parts_names_and_the_rest(self):
        self.check("part:PowerUnit", (0, 9), (-1, 10))
        self.check("part:LSD", (3,), (4,))
        self.check("compound:front", ("Soft", "Medium", "Hard"), ("Slick", ""))
        self.check("code", ("AE86T", "BNR34"), ("ROCKET", 3, []))
        self.check("aura", ("None",), ("Rainbow of doom", 1))
        self.check("mileage", (0, 12.5), (-1, math.inf))

    def test_only_what_changes_is_refused(self):
        before = factory_car("AE86T")
        before.set("set:SpringFront", 40)                   # came like this in the save
        now = factory_car("AE86T")
        now.set("set:SpringFront", 40)
        now.set("set:SpringRear", 40)
        self.assertEqual(limits.refused(now, before), ["set:SpringRear"])


class TableTest(unittest.TestCase):
    def test_every_car_passes_as_it_leaves_the_factory(self):
        wrong = {code: limits.refused(factory_car(code)) for code in patch_constants.Cars if car_specs.get(code)}
        self.assertEqual({k: v for k, v in wrong.items() if v}, {})

    def test_presets_that_ship_with_the_program(self):
        for file in ("grey_presets.json", "suspension_presets.json"):
            with open(os.path.join(os.path.dirname(paths.__file__), file), encoding="utf-8") as f:
                cars = json.load(f)["cars"]
            for code, data in cars.items():
                pending = [data]
                while pending:
                    item = pending.pop()
                    if isinstance(item, list):
                        pending += item
                    if not isinstance(item, dict):
                        continue
                    pending += item.values()
                    for key, value in item.items():
                        if "set:" + key in limits.RANGE and isinstance(value, (int, float)):
                            low, high = limits.RANGE["set:" + key][:2]
                            self.assertTrue(low <= value <= high, (file, code, key, value))


if __name__ == "__main__":
    unittest.main()
