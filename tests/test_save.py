"""Save writing, order, backups and files from other people. No game save needed: the converter is replaced by JSON.

Run: python -m unittest discover tests
"""

import copy
import datetime
import json
import os
import unittest
from unittest import mock

from helpers import SaveCase, factory_car, read
from utils import car_catalog, look_file, save_file as s


class SaveFileTest(SaveCase):
    def test_order_write_and_restore(self):
        before = read(self.path)
        self.save.car(3).set("final", 3.5)
        self.save.set_order([3, 1, 2])
        backup = self.save.write()
        self.assertEqual(self.save.moved, {3: 1, 1: 2, 2: 3})
        self.assertEqual(self.save.car(1).get("final"), 3.5)
        self.assertEqual(self.save.user["SelectedMyCarId_0"]["Int"], 2)
        self.assertEqual(read(backup), before)
        self.assertEqual(self.save._number_then(1, backup, self.save._number_log()), 3)
        self.save.restore(backup)
        self.assertEqual(read(self.path), before)

    def test_refuses_a_save_changed_outside(self):
        with open(self.path, "ab") as f:
            f.write(b" ")
        with self.assertRaises(s.SaveChangedError):
            self.save.write()

    def test_backups_of_the_same_second(self):
        folder = self.save.backup_folder()
        os.makedirs(folder)
        for end in ("", " 2", " 10"):
            open(os.path.join(folder, f"UserData_00 2026-01-31 10-20-30{end}.sav"), "w").close()
        self.assertEqual([os.path.basename(p)[31:] for p, _ in self.save.backups()], [" 10.sav", " 2.sav", ".sav"])

    def test_number_log_of_another_save_and_damaged(self):
        folder = self.save.backup_folder()
        os.makedirs(folder)
        log = os.path.join(folder, "car-numbers.json")
        self.save._log_numbers("UserData_01 2026-02-01 00-00-00.sav", {1: 2, 2: 1})
        self.assertEqual(self.save._number_then(1, "UserData_00 2026-01-01 00-00-00.sav", self.save._number_log()), 1)
        with open(log, "w") as f:
            f.write("[broken")
        self.save._log_numbers("UserData_00 2026-02-01 00-00-00.sav", {1: 2})
        aside = [n for n in os.listdir(folder) if n.endswith(".bad.json")]
        self.assertEqual(read(os.path.join(folder, aside[0])), b"[broken")
        self.assertEqual(len(self.save._number_log()), 1)

    def test_preset_round_trip_and_bad_values(self):
        file = os.path.join(self.tmp, "car.sb25_preset")
        self.save.export_preset(1, file)
        self.assertTrue(self.save.import_preset(2, file))
        self.assertFalse(self.save.changed)
        with open(file, encoding="utf-8") as f:
            good = json.load(f)
        for spoil in (lambda p: p["FrontWheelInfo_0"]["Struct"]["Struct"]["WheelId_0"].update(Name="NoSuchWheel"),
                      lambda p: p["EngineNameId_0"].update(Name="NoSuchEngine"),
                      lambda p: p.update(SettingInfo_0={"tag": 1}),
                      lambda p: p.update(IsReplacedEngine_0=5)):
            preset = copy.deepcopy(good)
            spoil(preset)
            with open(file, "w", encoding="utf-8") as f:
                json.dump(preset, f)
            with self.subTest(preset=str({k: v for k, v in preset.items() if v != good[k]})[:80]), self.assertRaises(s.SaveError):
                self.save.import_preset(2, file)
            self.assertFalse(self.save.changed)

    def test_crafted_design(self):
        car, file = self.save.car(1), os.path.join(self.tmp, "x.sgdesign")
        for spoil in (lambda d: d["plate"].update(Area_0=[1]), lambda d: d.update(windows={"²": "x"})):
            design = look_file.describe(car, plate=True)
            spoil(design)
            with open(file, "w", encoding="utf-8") as f:
                json.dump(design, f)
            self.assertGreater(look_file.read(file, car).skipped, 0)

    def _preset(self, change=lambda p: None):
        file = os.path.join(self.tmp, "preset.json")
        self.save.export_preset(1, file)
        preset = json.loads(read(file))
        change(preset)
        with open(file, "w", encoding="utf-8") as f:
            json.dump(preset, f)
        return file

    def test_preset_with_something_missing_or_unknown(self):
        before = json.dumps(self.save.car(2).entry)
        extra = {"key": {"Enum": "ECarSetting::Rocket"}, "value": {"Int": 0}}
        settings = lambda p: p["SettingInfo_0"]["Struct"]["Struct"]["Settings_0"]["Map"]
        for change in (lambda p: p["TuneInfos_0"].update(Map=[]), lambda p: settings(p).pop(0), lambda p: settings(p).append(extra)):
            with self.assertRaises(s.SaveError):
                self.save.import_preset(2, self._preset(change))
        self.assertEqual(json.dumps(self.save.car(2).entry), before)

    def test_preset_of_another_chassis(self):
        other = next(c for c in ("ZN6", "BNR34") if not car_catalog.settings_locked(c))
        self.save.car(1).entry["value"]["Struct"]["Struct"]["CarNameId_0"]["Name"] = other
        file = self._preset()
        self.assertFalse(self.save.import_preset(2, file))           # False: made for another chassis
        self.assertEqual(self.save.car(2).code, "AE86T")

    def test_missing_converter_is_not_blamed_on_the_preset(self):
        file = self._preset()
        with mock.patch("utils.paths.uesave", lambda: os.path.join(self.tmp, "nothing")):
            with self.assertRaisesRegex(s.SaveError, "uesave"):
                self.save.import_preset(2, file)


class GameRunningTest(unittest.TestCase):
    def test_says_when_it_cannot_tell(self):
        answer = lambda out: mock.patch("subprocess.run", return_value=mock.Mock(stdout=out))
        with mock.patch("os.name", "nt"):
            with answer("TokyoXtremeRacer-Win64-Shipping.exe   123"):
                self.assertTrue(s.game_running())
            with answer("explorer.exe   4"):
                self.assertFalse(s.game_running())
            with mock.patch("subprocess.run", side_effect=OSError):
                self.assertIsNone(s.game_running())


if __name__ == "__main__":
    unittest.main()
