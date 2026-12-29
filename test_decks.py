import json,unittest
from pathlib import Path
from test_supports import prices
from decks import access,redesign
from engineering import Placement as P,inventory,validate,parse
from supply_v3 import revise,design
from structure import model

class DeckTests(unittest.TestCase):
    def test_combined(self):
        s=revise(parse(design()[0]))
        cfg=json.loads(Path("roof-study.json").read_text())
        candidate,r=redesign(s,prices(),**cfg)
        self.assertEqual((r["after"]["gap"],r["deck_after"]["four_way"]),(3,0))
        self.assertEqual((r["late_access_flags"],r["access_flags"]),(36,0))
        self.assertLess(r["deck_after"]["untied"],r["deck_before"]["untied"])
        self.assertEqual(validate(candidate)["pieces"],1053)
        self.assertLessEqual(r["added_cents"],cfg["deck"]["net_limit"])

    def test_preserve(self):
        s=parse(model()[0])
        cfg=json.loads(Path("roof-preserve.json").read_text())
        new,r=redesign(s,prices(),**cfg)
        self.assertEqual((r["deck_before"]["four_way"],r["deck_after"]["four_way"]),(2,0))
        self.assertEqual(r["deck_after"]["glass_changes"],0)
        self.assertEqual(r["added_cents"],-17)
        def retained(groups):
            return [p for g in groups for p in g if p.level!=32 or not 2<=p.z<26]
        self.assertEqual(retained(s),retained(new))
        self.assertEqual(inventory(new)["3069b.dat",43],146)
        t=prices()
        del t["3036.dat",72]
        alt,_=redesign(s,t,**cfg)
        self.assertLessEqual(inventory(alt)["3036.dat",72],inventory(s)["3036.dat",72])
        cfg["deck"]["net_limit"]=-5000
        self.assertIs(redesign(s,prices(),**cfg)[0],s)

    def test_access(self):
        p=P("3003",72,0,0,0)
        wall=P("3003",72,3,0,3)
        self.assertEqual(access([[wall],[p]],{p},1),[])
        self.assertEqual(access([[wall],[p]],{p},2)[0]["depth"],3)
        self.assertEqual(access([[p],[wall]],{p},2),[])

    def test_rotated(self):
        s=[[P("3001",72,z,0,0,1) for z in (0,2)],
           [P("3020",72,0,z,3) for z in (0,2)]]
        cfg=json.loads(Path("roof-preserve.json").read_text())
        cfg.update(rect=[0,0,4,4],bottom=0,top=3,across="z")
        new,r=redesign(s,prices(),**cfg)
        self.assertEqual(inventory(new)["3031.dat",72],1)
        self.assertEqual(r["deck_after"]["untied"],0)
        cfg["rect"]=[0,0,3,4]
        with self.assertRaises(ValueError):redesign(s,prices(),**cfg)
