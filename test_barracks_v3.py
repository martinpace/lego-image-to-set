import csv
import hashlib
import unittest
from dataclasses import replace
import barracks_v2,barracks_v3
import engineering as e

class Fittings(unittest.TestCase):
    def setUp(self):
        self.data,self.captions=barracks_v3.design()
        self.steps=e.parse(self.data)

    def test_release(self):
        self.assertEqual(hashlib.sha256(barracks_v2.design()[0]).hexdigest(),
                         "7eefbb09d8bfb09fd05068a128fb4785b17ef836615cc42e5ef0cee96051c028")
        self.assertEqual(e.encode("Brenodi barracks / 03",self.steps),self.data)
        info=e.validate(self.steps)
        self.assertEqual(info["pieces"],1016)
        self.assertEqual(len(info["attachments"]),18)
        self.assertEqual(len(self.captions),len(self.steps))
        self.assertEqual(info["components"],[20,30,5]+[1]*104)
        with open("catalog-history.csv",newline="") as f:
            keys={(r["file"],int(r["color"])) for r in csv.DictReader(f)}
        self.assertFalse(e.inventory(self.steps).keys()-keys)

    def test_coordinates(self):
        # Host on row 33 ends at Z=680. Side surface offset is 0 or 4 units.
        self.assertEqual(self.steps[73][0].line(),"1 315 -260 -246 688 1 0 0 0 0 1 0 -1 0 99563.dat")
        self.assertEqual(self.steps[89][0].line(),"1 43 -220 -278 692 1 0 0 0 0 1 0 -1 0 3069b.dat")
        self.assertEqual(self.steps[84][0].line(),"1 71 -210 -286 60 1 0 0 0 0 -1 0 1 0 30374.dat")

    def test_shifted_bar(self):
        self.steps[84][0]=replace(self.steps[84][0],z=4)
        with self.assertRaisesRegex(ValueError,"clip spacing"):e.validate(self.steps)

    def test_wrong_face_depth(self):
        self.steps[89][0]=replace(self.steps[89][0],turn=e.FACE)
        with self.assertRaisesRegex(ValueError,"missing side studs"):e.validate(self.steps)

    def test_duplicate(self):
        self.steps[73].append(self.steps[73][0])
        with self.assertRaisesRegex(ValueError,"missing side studs"):e.validate(self.steps)

    def test_missing(self):
        self.steps[93].pop()
        with self.assertRaisesRegex(ValueError,"unfinished fittings"):e.validate(self.steps)

    def test_obstructed(self):
        host=e.Placement("11211",72,0,0,0,2)
        trim=e.Placement("99563",315,0,0,3,e.FACE)
        wall=e.Placement("3003",72,0,2,0)
        with self.assertRaisesRegex(ValueError,"blocked face insertion"):
            e.validate([[host,wall],[trim]])

    def test_bad_matrix(self):
        with self.assertRaises(ValueError):
            e.parse(self.data.replace(b"688 1 0 0 0 0 1",b"688 1 0 0 0 0 -1",1))
