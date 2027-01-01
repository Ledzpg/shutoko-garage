"""The window opens, every screen is built and what is typed stays inside what the game has. The window is never shown."""

import time
import unittest

from helpers import SaveCase
from utils import limits

try:
    from ui import app as window
except ImportError:                      # the libraries of the interface are not installed
    window = None


@unittest.skipIf(window is None, "customtkinter is not installed")
class WindowTest(SaveCase):
    def setUp(self):
        super().setUp()
        self.app = window.App(self.path, auto=False)
        self.addCleanup(self.app.destroy)
        self.app.withdraw()
        self.errors = []
        self.app.report_callback_exception = lambda kind, value, trace: self.errors.append(value)
        self.pump(lambda: self.app.save and not self.app.overlays)

    def pump(self, ready, seconds=30):
        end = time.time() + seconds
        while time.time() < end:
            self.app.update()
            if ready():
                return
            time.sleep(.01)
        self.fail(f"the window did not get there: {self.errors}")

    def test_screens_and_typed_values(self):          # one test: a program has one window
        for key, _, _ in window.AREAS:
            self.app.go(key)
            self.app.update()
        self.app.go("garage")
        garage = self.app.areas["garage"]
        for key, _, _ in garage.TABS:
            garage.show_tab(key)
            self.app.update()
        self.assertEqual(self.errors, [])
        self.app.go("garage")
        garage = self.app.areas["garage"]
        garage.show_tab("chassis")
        self.app.update()
        rows = {name: row for row in garage.pages["chassis"].rows for name in row.names}
        for name, typed in (("set:SpringFront", "99"), ("set:ToeRear", "-99"), ("set:RideHeightFront", "900")):
            rows[name].typed(name, typed)
            self.assertTrue(limits.allowed(garage.car, name, garage.car.get(name)), (name, garage.car.get(name)))
        self.assertNotEqual(garage.car.get("set:SpringFront"), 0)
        self.assertEqual(self.errors, [])


if __name__ == "__main__":
    unittest.main()
