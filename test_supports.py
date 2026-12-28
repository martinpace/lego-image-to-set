import csv,json,unittest
from pathlib import Path
from engineering import Placement as P,parse,validate,inventory
from spans import analyze,runs
from supports import bond,offers,optimize
import prototype,chest,barracks,barracks_v2,barracks_v3
from supply_v3 import revise,source

def prices():
    with source.open() as f:return offers(csv.DictReader(f))

def bridge(rot):
    return [[P("3003",72,0,0,0),P("3003",72,0 if rot else 6,6 if rot else 0,0)],
            [P("3034",72,0,0,3,rot)]]

class SupportTests(unittest.TestCase):
    def test_family(self):
        for raw in (prototype.tower().encode(),chest.model().encode(),barracks.design()[0],
                    barracks_v2.design()[0],barracks_v3.design()[0]):
            steps=parse(raw)
            partial=validate(steps)["partial_support"]
            spans=analyze(steps)
            self.assertEqual([r["index"] for r in spans["partial"]],[r["index"] for r in partial])
            self.assertEqual(spans["missing_studs"],sum(r["area"]-r["contacts"] for r in partial))

    def test_edges(self):
        self.assertEqual(runs({(i,0) for i in range(9)},{(1,0),(5,0),(6,0)},0),
                         dict(bridge=3,overhang=2,unborne_line=0))
        self.assertEqual(analyze(bridge(0))["partial"][0]["z"]["unborne_line"],2)

    def test_axes_and_budget(self):
        for rot in (0,1):
            original=bridge(rot)
            axis="xz"[rot]
            opts=dict(rect=[0,0,2,8] if rot else [0,0,8,2],across=axis,bottom=0,top=3,
                      colors=[72],max_walls=1,target=1)
            self.assertEqual(analyze(original)["partial"][0][axis]["bridge"],4)
            new,r=optimize(original,prices(),budget_cents=13,**opts)
            self.assertEqual(r["after"]["gap"],1)
            self.assertEqual(analyze(new)["max_bridge"],1)
            self.assertEqual(inventory(new)-inventory(original),{("3003.dat",72):1})
            self.assertEqual(optimize(original,prices(),budget_cents=12,**opts)[0],original)
            self.assertEqual(optimize(new,prices(),budget_cents=13,**opts)[0],new)

    def test_selection(self):
        t=prices()
        self.assertIsNone(bond(2,1,[379],t))
        self.assertEqual(bond(8,1,[72],t)[0],39)
        del t["3007.dat",72]
        self.assertEqual(bond(8,1,[72],t)[0],42)
        self.assertIsNone(bond(8,2,[72],{("3001.dat",72):t["3001.dat",72]}))
        with self.assertRaises(ValueError):offers([dict(ldraw="3001",code=0)])
        with self.assertRaises(ValueError):offers(list(t.values())*2)

    def test_benchmark(self):
        s=revise(parse(barracks_v3.design()[0]))
        opts=json.loads(Path("main-deck.json").read_text())
        new,r=optimize(s,prices(),**opts)
        self.assertEqual((r["before"]["gap"],r["after"]["gap"],r["added_cents"]),(7,3,2370))
        self.assertEqual((r["after"]["supported"],r["added_parts"]),(240,70))
        self.assertEqual(validate(new)["components"][3:],[1]*114)
        self.assertEqual([g for g in new if g in s],s)
        with self.assertRaises(ValueError):optimize(s,prices(),**dict(opts,top=31))
        with self.assertRaises(ValueError):optimize(s,prices(),**dict(opts,rect=[0,0,10,12]))
