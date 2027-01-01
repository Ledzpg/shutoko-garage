"""A made-up garage and a stand-in for the save converter, so no test needs a game save."""

import copy
import json
import os
import shutil
import tempfile
import unittest
from unittest import mock

from utils import car_setup, car_specs, constants, i18n, paths, save_file as s


def entry(number, code="AE86T"):
    out = copy.deepcopy(constants.PLC_TEMPLATE)
    out["key"]["Int"] = number
    car = out["value"]["Struct"]["Struct"]
    car["CarNameId_0"]["Name"] = car["EngineNameId_0"]["Name"] = code
    return out


def factory_car(code="AE86T", number=1):
    """A car with the gears and tires it leaves the factory with."""
    car = s.Car(entry(number, code))
    spec = car_specs.get(code)
    car_setup._transmission(car.s)["GearRatios_0"]["Array"]["Base"]["Float"] = [float(g) for g in spec["gears"]]
    car.set("final", spec["final"])
    car.set("reverse", spec["reverse"])
    for side in ("front", "rear"):
        width, aspect, inch = car_specs.tire(code, side)
        for key, value in (("Width_0", width), ("AspectRatio_0", aspect), ("Inchi_0", inch), ("Pulling_0", 0)):
            if car.has(f"tire:{side}:{key}"):
                car.set(f"tire:{side}:{key}", value)
        if car.has(f"disc:{side}:RotorScale_0"):
            car.set(f"disc:{side}:RotorScale_0", 100)
            car.set(f"disc:{side}:CaliperAngle_0", 0)
    return car


def garage(*numbers):
    user = {"MyCars_0": {"Map": [factory_car(number=n).entry for n in numbers]}, "SelectedMyCarId_0": {"Int": numbers[0]},
            "MaxGarageMyCarNum_0": {"Int": 10}, "MyCarIdSrc_0": {"Int": max(numbers)},
            "Perk_0": {"Struct": {"Struct": {"AcquiredPerks_0": {"Map": []}, "CategoryStatuses_0": {"Map": []}}}}}
    return {"root": {"properties": {"user_info_0": {"Struct": {"Struct": user}}}}}


def read(path):
    with open(path, "rb") as f:
        return f.read()


class TempCase(unittest.TestCase):
    """Everything the program writes goes to a folder of this test."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)
        converter = os.path.join(self.tmp, "uesave.exe")
        open(converter, "w").close()
        language = i18n.language()
        i18n.set_language("en", remember=False)
        self.addCleanup(i18n.set_language, language, False)
        for patch in (mock.patch.object(s, "_data_to_payload", lambda d: b"GVAS" + json.dumps(d).encode()),
                      mock.patch.object(s, "_payload_to_data", lambda p: json.loads(p[4:])),
                      mock.patch.object(paths, "game_folder", lambda: self.tmp),
                      mock.patch.object(paths, "uesave", lambda: converter),
                      mock.patch.object(i18n, "prefs_path", lambda: os.path.join(self.tmp, "prefs.json"))):
            patch.start()
            self.addCleanup(patch.stop)


class SaveCase(TempCase):
    def setUp(self):
        super().setUp()
        os.makedirs(os.path.join(self.tmp, "account"))
        self.path = os.path.join(self.tmp, "account", "UserData_00.sav")
        with open(self.path, "wb") as f:
            f.write(b"GVAS" + json.dumps(garage(1, 2, 3)).encode())
        self.save = s.SaveFile(self.path)
