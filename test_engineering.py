import unittest
import csv
from pathlib import Path
import engineering as e
from engineering import Placement as P
import barracks,chest,prototype

class Shared(unittest.TestCase):
    def test_old_models(self):
        for data,inspect in [(prototype.tower(),prototype.inspect),(chest.model(),chest.inspect)]:
            steps=e.parse(data.encode())
            self.assertEqual(e.inventory(steps),inspect(data))
            self.assertEqual(e.validate(steps)["components"][-1],1)

    def test_barracks(self):
        data,tips=barracks.design()
        s=e.parse(data)
        self.assertEqual(e.encode("Brenodi barracks",s),data)
        r=e.validate(s)
        self.assertEqual((len(tips),len(s),r["pieces"],len(e.inventory(s))),(30,30,200,24))
        self.assertEqual(r["components"],[8,2]+[1]*28)
        self.assertEqual({p["step"] for p in r["partial_support"]},{15,16})

    def test_slope(self):
        # Fixed library origin at the high row, slope extending along local -Z.
        s=e.parse(b"1 71 -20 -24 50 1 0 0 0 1 0 0 0 1 3298.dat")
        self.assertEqual(s[0][0].studs(),{(0,2),(1,2)})
        for turn in range(4):
            p=P("3298",71,0,0,0,turn)
            self.assertEqual(e.parse(e.encode("s",[[p]])),[[p]])
            x,z=min(p.studs())
            e.validate([[p],[P("3004",72,x,z,3,turn%2)]])
        with self.assertRaisesRegex(ValueError,"support"):
            e.validate(s+[[P("3004",72,0,0,3)]])

    def test_invalid(self):
        base=P("3001",0,0,0,0)
        for reason,s in [
            ("collision",[[base,base]]),
            ("blocked",[[base,P("3001",0,8,0,0)],[P("2445",72,0,0,3)],[P("3001",0,4,0,0)]]),
            ("disconnected",[[base,P("3001",0,6,0,0)]]),
            ("support",[[P("3068b",72,0,0,0)],[P("3003",0,0,0,1)]]),
            ("bearing",[[P("3003",0,0,0,0)],[P("3007",0,0,0,3)]])]:
            with self.subTest(reason=reason),self.assertRaisesRegex(ValueError,reason):
                e.validate(s)
        for line in [b"0 FILE a.ldr",b"1 0 1 0 0 1 0 0 0 1 0 0 0 1 3001.dat",
                     b"1 0 0 0 0 -1 0 0 0 1 0 0 0 1 3001.dat"]:
            with self.assertRaises(ValueError):e.parse(line)

    def test_procurement(self):
        with Path("pab-us-20261228.csv").open() as f:
            m={(r["ldraw"]+".dat",int(r["code"])):r for r in csv.DictReader(f)}
        self.assertIsNone(e.estimate(e.inventory(e.parse(barracks.design()[0])),m))
        draft=e.estimate(e.inventory(e.parse(chest.model().encode())),m)
        self.assertEqual(draft["subtotal_cents"],2767)
        with open("pab-preview-20261228.csv") as f:
            self.assertEqual({r["elementId"]:r["quantity"] for r in draft["lines"]},
                             {r["elementId"]:int(r["quantity"]) for r in csv.DictReader(f)})

