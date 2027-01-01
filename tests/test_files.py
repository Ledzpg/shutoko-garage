"""Designs, license plates, tune profiles and preferences: what is read from files that anyone may have written."""

import json
import os
import unittest
from unittest import mock

from helpers import TempCase, factory_car
from utils import car_looks, i18n, look_file, patch_constants, plates, tune_profiles, updates


class DesignTest(TempCase):
    def design(self, change=lambda said: None, car=None):
        file = os.path.join(self.tmp, "a.sgdesign")
        look_file.write(car or factory_car(), file, "Name", "Author")
        with open(file, encoding="utf-8") as f:
            said = json.load(f)
        change(said)
        with open(file, "w", encoding="utf-8") as f:
            json.dump(said, f)
        return file

    def test_round_trip_leaves_nothing_out(self):
        car = factory_car()
        car.set("tire:front:Pulling_0", 20)
        look = look_file.read(self.design(car=car), factory_car())
        self.assertEqual((look.name, look.skipped, look.car.get("tire:front:Pulling_0")), ("Name", 0, 20))

    def test_values_the_game_does_not_have_are_replaced(self):
        def change(said):
            said["wheels"]["front"].update(Inchi=26, Pulling=99)
            said["wheels"]["rear"]["Width"] = 355
            said["aura"] = "Rainbow of doom"
            said["windows"] = {"-1": "x"}
        car = look_file.read(self.design(change), factory_car()).car
        clean = factory_car()
        for name in ("tire:front:Inchi_0", "tire:rear:Width_0", "tire:front:Pulling_0", "aura"):
            self.assertEqual(car.get(name), clean.get(name), name)

    def test_what_the_save_already_has_is_kept(self):
        own = factory_car()
        own.set("tire:front:AspectRatio_0", 68)              # some saves have a profile the table would not compute
        look = look_file.read(self.design(car=own), own)
        self.assertEqual((look.skipped, look.car.get("tire:front:AspectRatio_0")), (0, 68))

    def test_not_a_design(self):
        file = os.path.join(self.tmp, "bad.sgdesign")
        for text in ("", "[]", '{"format": "x"}', "[" * 100_000, " " * (look_file.LONGEST + 1)):
            with open(file, "w", encoding="utf-8") as f:
                f.write(text)
            with self.assertRaises(look_file.LookError):
                look_file.read(file, factory_car())
        for change in (lambda s: s.update(car="ROCKET"), lambda s: s.update(car=["AE86T"]), lambda s: s.update(version=9999)):
            with self.assertRaises(look_file.LookError):
                look_file.read(self.design(change), factory_car())

    def test_copying_the_look_of_another_car_gives_sizes_the_game_has(self):
        from utils import limits
        for code in ("ZN6", "BNR34", "KRPS13"):
            car = factory_car("AE86T")
            car_looks.copy_look(factory_car(code), car, list(car_looks.COPIES))
            self.assertEqual(limits.refused(car, factory_car("AE86T")), [], code)


class PlateTest(unittest.TestCase):
    def test_a_fixed_plate_has_no_problems(self):
        for code in ("AE86T", "BNR34", "KRPS13"):
            kind = plates.kind(code)
            area = next(iter(plates.areas()))
            plate = plates.draw(kind, area)
            self.assertEqual(plates.problems(kind, plate), [], code)
            wrong = dict(plate, PlateCategory_0=99, CharactorIndex_0=999, ClassNumber100_0=99, IndividualNumber0001_0=99)
            self.assertTrue(plates.problems(kind, wrong), code)
            self.assertEqual(plates.problems(kind, plates.fix(kind, wrong)), [], code)


class ProfileTest(TempCase):
    def setUp(self):
        super().setUp()
        patch = mock.patch.dict(os.environ, {"TXR_USE_PROFILES": os.path.join(self.tmp, "profiles.json")})
        patch.start()
        self.addCleanup(patch.stop)

    def test_save_and_damaged_file(self):
        tune_profiles.save_profile("AE86T", "C1", {"SpringFront": 2, "OffsetFront": 40}, {"ratios": [3.0, 2.0], "final": 4.1})
        saved = tune_profiles.get("AE86T")["C1"]
        self.assertEqual(saved["settings"], {"SpringFront": 2})
        self.assertTrue(tune_profiles.matches(saved, {"SpringFront": 2}, {"ratios": [3.0, 2.0], "final": 4.1}))
        with open(tune_profiles.store_path(), "w") as f:
            f.write("{broken")
        self.assertEqual(tune_profiles.get("AE86T"), {})


class PreferenceTest(TempCase):
    def test_saved_and_damaged(self):
        i18n.set_pref("theme", "light")
        self.assertEqual(i18n.get_pref("theme"), "light")
        self.assertFalse(os.path.exists(i18n.prefs_path() + ".tmp"))
        with open(i18n.prefs_path(), "w") as f:
            f.write("{broken")
        self.assertEqual(i18n.get_pref("theme", "dark"), "dark")


class UpdateTest(unittest.TestCase):
    def test_only_a_newer_version_is_announced(self):
        def latest(tag):
            answer = mock.MagicMock()
            answer.__enter__.return_value.read.return_value = json.dumps({"tag_name": tag}).encode()
            with mock.patch("urllib.request.urlopen", return_value=answer):
                return updates.newer("1.1.3")
        self.assertEqual(latest("v1.2.0"), "1.2.0")
        for tag in ("v1.1.3", "v1.0.0", "v2; rm", ""):
            self.assertIsNone(latest(tag), tag)


class TranslationTest(unittest.TestCase):
    def test_every_text_has_its_portuguese(self):
        import subprocess, sys
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        run = subprocess.run([sys.executable, "-X", "utf8", os.path.join(root, "ferramentas", "verificar_traducao.py")], capture_output=True, encoding="utf-8")
        self.assertEqual(run.returncode, 0, run.stdout)


if __name__ == "__main__":
    unittest.main()
