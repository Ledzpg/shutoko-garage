"""Save writing, order, backups and files from other people. No game save needed: the converter is replaced by JSON.

Run: python -m unittest discover tests
"""

import copy
import datetime
import json
import os
import shutil
import tempfile
import unittest
from unittest import mock

from utils import constants, look_file, paths, save_file as s


def entry(number, code="AE86T"):
    out = copy.deepcopy(constants.PLC_TEMPLATE)
    out["key"]["Int"] = number
    car = out["value"]["Struct"]["Struct"]
    car["CarNameId_0"]["Name"] = car["EngineNameId_0"]["Name"] = code
    return out


def garage(*numbers):
    user = {"MyCars_0": {"Map": [entry(n) for n in numbers]}, "SelectedMyCarId_0": {"Int": numbers[0]}}
    return {"root": {"properties": {"user_info_0": {"Struct": {"Struct": user}}}}}


def read(path):
    with open(path, "rb") as f:
        return f.read()


class SaveCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)
        for patch in (mock.patch.object(s, "_data_to_payload", lambda d: b"GVAS" + json.dumps(d).encode()),
                      mock.patch.object(s, "_payload_to_data", lambda p: json.loads(p[4:])),
                      mock.patch.object(paths, "game_folder", lambda: self.tmp)):
            patch.start()
            self.addCleanup(patch.stop)
        os.makedirs(os.path.join(self.tmp, "account"))
        self.path = os.path.join(self.tmp, "account", "UserData_00.sav")
        with open(self.path, "wb") as f:
            f.write(b"GVAS" + json.dumps(garage(1, 2, 3)).encode())
        self.save = s.SaveFile(self.path)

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
        self.assertEqual(read(log), b"[broken")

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


if __name__ == "__main__":
    unittest.main()
