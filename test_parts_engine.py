import unittest
from pathlib import Path
import json
try:
    from parts_engine import (interfaces,evidence,status,Pose,substitutions,optimize_group,
                              optimize,contact_screen)
    from unified import placements,verify,ROOT
except ModuleNotFoundError:
    ROOT=None

def line(file,x=0,y=-24,z=0,color=0):
    return Pose(file+".dat",color,(x,y,z)).line()

@unittest.skipIf(ROOT is None,"Bundled runtime required")
class ConstructionTests(unittest.TestCase):
    def setUp(self):
        self.db=evidence()

    def test_snapshot(self):
        self.assertEqual(status(self.db["3002.dat",25]),("snapshot",17))
        self.assertEqual(status(self.db["3003.dat",379]),("unavailable in snapshot",None))
        self.assertEqual(status(self.db["11477.dat",47]),("history",None))
        self.assertEqual(status([]),("unknown",None))
        self.assertEqual(status([dict(state="pick",element="123",cents=c) for c in (10,11)])[0],"conflict")

    def test_merge(self):
        before=[line("3003",x) for x in (-20,20)]
        after,moves,_,_=optimize_group(before,self.db)
        self.assertEqual(after,[line("3001")])
        self.assertEqual(interfaces(before),interfaces(after))
        self.assertEqual(moves[0]["saved_cents"],5)

    def test_cost(self):
        self.db["3001.dat",0]=[dict(state="pick",element="123",cents=99)]
        self.assertFalse(optimize_group([line("3003",x) for x in (-20,20)],self.db)[1])

    def test_barriers(self):
        for other in [line("3003",40),line("3003",20,color=25),line("3003",20,y=-48),
                      line("3700",20),line("3022",20),line("3068b",20)]:
            pair=[line("3003",-20),other]
            self.assertEqual(optimize_group(pair,self.db)[0],pair)
        with self.assertRaises(ValueError):optimize_group([line("3003")]*2,self.db)

    def test_step_boundary(self):
        model=("0 Test\n"+line("3003",-20)+"\n0 STEP\n"+line("3003",20)+"\n").encode()
        self.assertEqual(optimize(model,self.db)[0],model)

    def test_pair_needs_both_studs(self):
        lamp=line("15068",y=-64,color=47)
        empty=("0 Test\n"+lamp+"\n").encode()
        self.assertEqual(substitutions(empty,self.db)[1],[])
        supported=("0 Test\n"+line("3004",y=-64,z=10,color=25)+"\n0 STEP\n"+lamp+"\n").encode()
        proposal,moves=substitutions(supported,self.db)
        self.assertEqual(len(placements(proposal)),3)
        self.assertEqual(len(moves),1)

    def test_contact_screen(self):
        a=dict(x0=0,y0=0,z0=0,x1=20,y1=20,z1=24)
        self.assertEqual(contact_screen([a]),contact_screen([dict(a,x1=10),dict(a,x0=10)]))
        self.assertNotEqual(contact_screen([a]),contact_screen([dict(a,x1=9),dict(a,x0=10)]))

    def test_drafts(self):
        file=Path("build/parts/study.json")
        if not file.exists():self.skipTest("Build the CAD study first")
        study=json.loads(file.read_bytes())
        if study["brief"]!=json.loads(Path("phase8.json").read_bytes()):self.skipTest("Other project")
        self.assertEqual(len(study["items"]),5)
        for row in study["items"]:
            r=verify(ROOT/"revisions"/row["revision"])
            s=r["supply"]
            self.assertEqual(s["priced"]+s["history_only"]+s["unknown"],r["pieces"])
            details=r["construction"]
            if details["strategy"]!="retain":
                self.assertEqual(details["mesh"]["static_crossings"],0)
                self.assertLessEqual(details["after_access"],details["before_access"])
                self.assertTrue(details["edits"])
            if details["strategy"]=="propose":
                self.assertEqual(len(details["visual"]),3)
                self.assertEqual(s["unknown"],0)
