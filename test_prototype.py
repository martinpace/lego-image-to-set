import unittest

from prototype import inspect, tower


class TowerTests(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual(tower().count("0 STEP"), 9)
        self.assertEqual(inspect(tower()), {("3001.dat", 4): 16, ("3001.dat", 15): 4})

    def test_rejections(self):
        for old, new, reason in [
            ("3001.dat", "999.dat", "unsupported"),
            ("1 4 ", "1 99 ", "unsupported"),
            ("0 0 -20", "0 0 20", "collision"),
            ("-20 -24", "-40 -24", "support"),
            ("-20 -24", "-19 -24", "pose"),
            ("-20 -24", "-20 -48", "pose"),
            ("0 STEP", "0 STEP\n0 STEP", "empty"),
        ]:
            with self.subTest(old=old, new=new), self.assertRaisesRegex(ValueError, reason):
                inspect(tower().replace(old, new, 1))

    def test_split_base(self):
        with self.assertRaisesRegex(ValueError, "disconnected"):
            inspect(tower().split("0 STEP")[0])
