import unittest
from facades import windows
from radial import compose,rotate
from engineering import parse,validate,inventory,Placement
from window_control import control,Fixture

class Refinery(unittest.TestCase):
    def test_windows(self):
        r=control()
        self.assertEqual([len(g) for g in r["window_rows"]],[2,2])
        self.assertEqual(windows(Fixture(True),(141,109,213,155)),[])
        raw,labels=compose(**r["parameters"])
        s=parse(raw)
        self.assertEqual(inventory(s)["3069b.dat",43],4)
        self.assertEqual(len(validate(s)["attachments"]),4)
        self.assertEqual(len(labels),len(s))

    def test_asymmetry(self):
        arms=control()["parameters"]["arms"]
        self.assertEqual([a["pods"] for a in arms],[[False,False],[False,False],[False,True],[True,False]])
        self.assertEqual([a["length"] for a in arms],[10,8,6,8])

    def test_orientation(self):
        for t in range(4):
            p=Placement("3039",71,-2,10,6,t)
            q=rotate(p,1)
            self.assertEqual(q.studs(),{(z,-x-1) for x,z in p.studs()})
            self.assertEqual(rotate(q,3),p)

    def test_roof_options(self):
        for l,kind,cap in [(6,"ramp","flat"),(8,"flat","fins"),(10,"ramp","fins"),(12,"flat","flat")]:
            arms=[dict(length=l,roof=kind,pods=[True,False],vents=1)]*4
            raw,_=compose(4,cap,arms,[])
            s=parse(raw)
            r=validate(s)
            self.assertEqual(len(r["partial_support"]),4)
            self.assertEqual(r["components"][-1],1)
            self.assertEqual(max(p.level+p.size[2] for g in s for p in g),31 if cap=="fins" else 26)
        with self.assertRaises(ValueError):compose(4,"flat",arms[:2],[])

