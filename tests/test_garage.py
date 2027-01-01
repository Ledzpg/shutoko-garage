"""Cars, the player and what can be unlocked: everything else that the program writes in a save."""

import unittest

from helpers import SaveCase, factory_car, read
from utils import car_looks, limits, patch_constants, save_file as s


class GarageTest(SaveCase):
    def test_add_remove_and_reset_cars(self):
        added = self.save.add_cars(["ZN6", "BNR34"])
        self.assertEqual([self.save.car(i).code for i in added], ["ZN6", "BNR34"])
        self.assertEqual(len({c.id for c in self.save.cars()}), 5)
        for i in added:
            self.assertEqual(limits.refused(self.save.car(i)), [], self.save.car(i).code)
        self.save.car(1).set("final", 3.0)
        self.save.reset_car(1)
        self.assertEqual(self.save.car(1).get("final"), self.save.saved_car(1).get("final"))
        for i in (1, 2, 3, added[0]):
            self.save.remove_car(i)
        self.assertEqual(self.save.user["SelectedMyCarId_0"]["Int"], added[1])
        with self.assertRaises(s.SaveError):
            self.save.remove_car(added[1])

    def test_player_values_stay_inside_the_save(self):
        self.save.set_player("Cp_0", 500)
        self.assertEqual(self.save.player("Cp_0"), 500)
        for value in (-1, 2 ** 63):
            with self.assertRaises(ValueError):
                self.save.set_player("Cp_0", value)
        self.save.set_player("Cp_0", 0)                      # back to what the file has: nothing to save
        self.assertFalse(self.save.changed)

    def test_unlock_and_undo(self):
        for which in s.UNLOCKS:
            self.save.unlock(which)
            self.assertEqual(sum(self.save.pending_unlock(which)), 0, which)          # nothing left to add
            self.save.undo_unlock(which)
        self.assertFalse(self.save.changed)

    def test_write_keeps_what_was_changed(self):
        self.save.set_player("Cp_0", 500)
        self.save.add_cars(["ZN6"])
        self.save.write()
        again = s.SaveFile(self.path)
        self.assertEqual((again.player("Cp_0"), len(again.cars())), (500, 4))


class StickerTest(unittest.TestCase):
    def setUp(self):
        self.car = factory_car("AE86T")
        self.logo = car_looks.logo_sheet()["names"][0]

    def test_the_body_takes_only_the_layers_the_game_has(self):
        spot = (self.logo, "left", 0.0, 50.0)
        self.assertTrue(car_looks.add_logos(self.car, [spot] * car_looks.BODY_SLOTS))
        before = car_looks.vinyl_count(self.car)
        self.assertFalse(car_looks.add_vinyl(self.car, self.logo))
        self.assertEqual((before, car_looks.vinyl_count(self.car)), (40, 40))
        self.assertTrue(car_looks.add_logos(self.car, [spot], replace=True))
        self.assertEqual(car_looks.vinyl_count(self.car), 1)

    def test_windows_fill_up(self):
        results = [car_looks.add_window_sticker(self.car, self.logo) for _ in range(car_looks.WINDOW_SLOTS + 1)]
        self.assertTrue(results[0])
        self.assertFalse(results[-1])
        self.assertTrue(set(car_looks.window_stickers(self.car)) <= set(range(car_looks.WINDOW_SLOTS)))

    def test_every_arrangement_of_every_car_fits(self):
        logos = car_looks.logo_sheet()["names"][:3]
        for code in patch_constants.Cars:
            for design in car_looks.designs_for(code):
                spots = car_looks.layout(design, logos, car_looks.rows_for(design, code)[0] if car_looks.rows_for(design, code) else 0, False, code)
                self.assertTrue(0 < len(spots) <= car_looks.BODY_SLOTS, (code, design))

    def test_neon_and_wheels(self):
        car_looks.set_neon(self.car, list(car_looks.NEON_PLACES), 1, 2)
        self.assertEqual(set(car_looks.neon(self.car).values()), {(1, 2)})
        model = next(iter(car_looks.wheel_models()))
        car_looks.set_wheels(self.car, ["front", "rear"], model)
        self.assertEqual(limits.refused(self.car, factory_car("AE86T")), [])

    def test_stickers_the_game_takes_off_some_makers(self):
        self.assertFalse(car_looks.accepts("AE86T", "sk_35"))
        self.assertTrue(car_looks.accepts("AE86T", "sk_23"))


if __name__ == "__main__":
    unittest.main()
