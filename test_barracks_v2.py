from collections import Counter
import csv
import hashlib
import unittest

import barracks
import barracks_v2
import engineering as eng


class BarracksStudy(unittest.TestCase):
    def test_baseline(self):
        data,_=barracks.design()
        self.assertEqual(hashlib.sha256(data).hexdigest(),
                         "96d9ec9497b9d3d0cba4b84ac2e1f657c71abde6db5564510193ac73201fe13c")

    def test_structure(self):
        data,captions=barracks_v2.design()
        steps=eng.parse(data)
        self.assertEqual(eng.encode("Brenodi barracks / 02",steps),data)
        result=eng.validate(steps)
        self.assertEqual((len(captions),len(steps),result["pieces"]),(82,82,770))
        self.assertEqual(result["components"],[20,30,5]+[1]*79)
        self.assertEqual(Counter(x["step"] for x in result["partial_support"]),
                         {54:2,57:1,58:16,59:12})
        for s in steps:
            self.assertEqual(len({p.level for p in s}),1)
            self.assertLessEqual(len(eng.inventory([s])),8)
        self.assertEqual(max(p.level+p.size[2] for s in steps for p in s),36)
        with open("catalog-history.csv",newline="") as f:
            historical={(r["file"],int(r["color"])) for r in csv.DictReader(f)}
        self.assertFalse(eng.inventory(steps).keys()-historical)

    def test_stations(self):
        steps=eng.parse(barracks_v2.design()[0])
        rows=Counter((p.turn,p.z) for s in steps for p in s if p.part=="3039")
        self.assertEqual(rows,{(direction,z):9 for direction in (1,3) for z in range(0,33,8)})

    def test_slope_origin(self):
        # 3039 has a two-stud width and extends from -30 to +10 in Z.
        data=b"1 71 -20 -24 30 1 0 0 0 1 0 0 0 1 3039.dat"
        slope=eng.parse(data)[0][0]
        self.assertEqual(slope.studs(),{(0,1),(1,1)})
        self.assertEqual(slope.cells(),{(0,0),(0,1),(1,0),(1,1)})
        with self.assertRaisesRegex(ValueError,"support"):
            eng.validate([[slope],[eng.Placement("3004",72,0,0,3)]])
