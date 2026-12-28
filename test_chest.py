import unittest
from chest import inspect, model


class Chest(unittest.TestCase):
    def test_inventory(self):
        for revision, total in enumerate([155,155,149,153],1):
            self.assertEqual(inspect(model(revision)).total(),total)
        counts = inspect(model())
        self.assertEqual(len(counts),13)
        self.assertEqual(counts["3002.dat",71],3)
        self.assertEqual(counts["3006.dat",0],4)
        self.assertEqual(counts["3006.dat",25],0)

    def test_failures(self):
        lines = model().splitlines()
        beam = next(line for line in lines if line.endswith("3006.dat"))
        for change,reason in ((beam+"\n"+beam,"overlap"),
                              (beam.replace("-192","-191"),"grid"),
                              (beam.replace("1 0 0 ","1 0 400 ",1),"bearing")):
            with self.subTest(reason=reason), self.assertRaisesRegex(ValueError,reason):
                inspect(model().replace(beam,change,1))

    def test_split(self):
        with self.assertRaisesRegex(ValueError,"split"):
            inspect(model().split("0 STEP")[0])
