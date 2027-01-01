"""The 360° pictures come from the internet: only the exact file that was expected may be kept."""

import hashlib
import io
import os
import unittest
from unittest import mock

from helpers import TempCase
from utils import car_views, orbit

CONTENT = b"the pictures of a car" * 100


class DownloadTest(TempCase):
    def setUp(self):
        super().setUp()
        self.name = car_views.file_of("AE86T")
        table = {self.name: [len(CONTENT), hashlib.sha256(CONTENT).hexdigest()]}
        for patch in (mock.patch.object(orbit, "files", lambda: table), mock.patch.object(orbit, "_folder", lambda: self.tmp),
                      mock.patch.object(orbit, "offered", lambda code: True)):
            patch.start()
            self.addCleanup(patch.stop)

    def fetch(self, served, **how):
        with mock.patch("urllib.request.urlopen", return_value=io.BytesIO(served)):
            return orbit.fetch("AE86T", **how)

    def test_only_the_expected_file_stays(self):
        for served in (b"", CONTENT[:-1], CONTENT + b"x", b"x" * len(CONTENT)):
            self.assertFalse(self.fetch(served))
        self.assertFalse(self.fetch(CONTENT, stopped=lambda: True))
        self.assertFalse(any(n.endswith((".zip", ".part")) for n in os.listdir(self.tmp)), os.listdir(self.tmp))
        self.assertTrue(self.fetch(CONTENT))
        self.assertTrue(orbit.ready("AE86T"))

    def test_angles(self):
        self.assertEqual(orbit.snap(-3, 100), (0, 90))
        self.assertEqual(orbit.snap(91, -10), (90, 0))
        self.assertEqual(orbit.beside(orbit.AROUND[-1], 1), 0)


if __name__ == "__main__":
    unittest.main()
