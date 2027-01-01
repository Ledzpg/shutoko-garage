"""Numbers the game shows. The Speed Metric cases were read in the game: they must not change."""

import unittest

from utils import patch_constants, road_gears, speed_metric as sm, symptoms

LEVELS = {kind: "Level3" for kind in ("IntakeSystem", "ExhaustSystem", "Transmission", "Clutch", "Suspension", "Brake", "Body",
                                      "FrontTire", "RearTire", "LSD", "Nitro")} | {"PowerUnit": "Level9"}
G0, B0 = [3.150, 2.080, 1.540, 1.210, 1.000, 0.790], [3.100, 2.200, 1.650, 1.300, 1.045, 0.840]
CASES = {  # car: (gears, final, Speed Metric of the program, top speed the game shows)
    "Z33": [(G0, 3.540), (G0, 3.015), (G0, 4.074)],
    "BNR34": [(B0, 3.347), (B0, 3.740)],
}


class SpeedMetricTest(unittest.TestCase):
    def test_values_checked_in_the_game(self):
        game = {("Z33", 3.540): 439.47, ("Z33", 3.015): 459.65, ("Z33", 4.074): 428.49,
                ("BNR34", 3.347): 467.43, ("BNR34", 3.740): 464.46}
        for car, cases in CASES.items():
            for gears, final in cases:
                levels = LEVELS | ({"LSD": "Level2"} if car == "Z33" else {})      # as measured
                result = sm.compute(car, levels, gears, final)
                self.assertAlmostEqual(result["speed_metric"], game[car, final], delta=0.05, msg=(car, final))

    def test_bad_input_gives_nothing(self):
        for gears, final in (([], 3.5), (G0, 0), ([3.0, -1.0], 3.5)):
            self.assertIsNone(sm.compute("Z33", LEVELS, gears, final))
        self.assertIsNone(sm.compute("ROCKET", LEVELS, G0, 3.5))

    def test_every_car_with_data_computes(self):
        for code in patch_constants.Cars:
            if sm.has_car(code):
                gears, final = sm.default_gears(code)[:2]
                self.assertGreater(sm.compute(code, LEVELS, gears, final)["top_speed"], 0, code)

    def test_road_gears_are_offered_only_for_known_cars(self):
        self.assertFalse(road_gears.available("ROCKET"))


class SymptomsTest(unittest.TestCase):
    def test_every_suggestion_stays_in_the_game_menus(self):
        from utils import limits
        current = {key[4:]: low for key, (low, high, step) in limits.RANGE.items()}
        top = {key[4:]: high for key, (low, high, step) in limits.RANGE.items()}
        for symptom in symptoms.SYMPTOMS:
            for values in (current, top):
                for strength in (0, 1, 2):
                    for key, old, new, _ in symptoms.suggest(symptom, values, strength)["changes"]:
                        low, high = limits.RANGE["set:" + key][:2]
                        self.assertTrue(low <= new <= high and new != old, (symptom, key, old, new))


if __name__ == "__main__":
    unittest.main()
