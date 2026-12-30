import unittest,json
from pathlib import Path
from tempfile import TemporaryDirectory
from collections import Counter
try:
    from unified import (access,compare,decision,evaluate,key,validate,verify,ROOT,
                         placements,inventory,stages,digest)
except ModuleNotFoundError:
    ROOT=None

@unittest.skipIf(ROOT is None,"Bundled runtime required")
class ProjectTests(unittest.TestCase):
    def test_requirements(self):
        r=dict(required=["horse"],max_pieces=50,max_usd=20)
        self.assertEqual(evaluate(r,[],40,dict(partial_cents=100))["status"],"outside brief")
        self.assertEqual(evaluate(r,["horse"],40,dict(partial_cents=100))["status"],"unresolved")
        self.assertEqual(len(evaluate(r,["horse"],51,dict(partial_cents=2100))["failures"]),2)

    def test_decision_bound_to_revision(self):
        a=key(dict(model="a",limit=100))
        b=key(dict(model="a",limit=99))
        record=dict(revision=a,choice="advance",evidence="synthetic test")
        self.assertEqual(decision(a,None),"pending owner review")
        self.assertEqual(decision(a,record),"advance")
        self.assertEqual(decision(b,record),"stale decision")
        with self.assertRaises(ValueError):decision(a,dict(record,choice="purchase"))

    def test_named_briefs(self):
        doc=json.loads(Path("phase7.json").read_bytes())
        validate(doc)
        doc["projects"][0]["directions"][0]["id"]="../escape"
        with self.assertRaises(ValueError):validate(doc)

    def test_obstruction(self):
        def box(z):
            return dict(x0=0,y0=0,z0=z,x1=2,y1=2,z1=z+1)
        self.assertEqual(access([[1],[2]],[box(2),box(0)])[0]["above"],[1])
        self.assertFalse(access([[1],[2]],[box(0),box(2)]))

    def test_tamper(self):
        with TemporaryDirectory(dir=".") as tmp:
            d=Path(tmp)
            files=["model.ldr","hero.png","parts.csv","supply.csv","assembly.json","report.json","assembly.pdf"]
            for name in files:(d/name).write_bytes(b"old")
            (d/"manifest.json").write_text(json.dumps({f:digest(b"old") for f in files}))
            (d/"model.ldr").write_bytes(b"new")
            with self.assertRaisesRegex(ValueError,"changed model"):verify(d)

    def test_portfolio(self):
        path=ROOT/"portfolio.json"
        if not path.exists():self.skipTest("Generate benchmark portfolio first")
        portfolio=json.loads(path.read_bytes())
        if portfolio["brief"]!=json.loads(Path("phase7.json").read_bytes()):self.skipTest("Custom brief")
        rows=portfolio["directions"]
        self.assertEqual(len(rows),4)
        self.assertEqual(rows[1]["delta"]["removed"],11)
        self.assertEqual(rows[3]["delta"]["added"],215)
        for row in rows:
            d=ROOT/"revisions"/row["revision"]
            report=verify(d)
            self.assertEqual(report["release"],"blocked")
            groups=stages((d/"model.ldr").read_bytes())
            log=json.loads((d/"assembly.json").read_bytes())
            self.assertEqual(len(groups),len(log))
            for g,step in zip(groups,log):
                self.assertEqual(inventory(g),Counter({(r["file"],r["color"]):r["qty"] for r in step["parts"]}))
