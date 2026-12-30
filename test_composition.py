import unittest,json
from pathlib import Path
from zipfile import ZipFile
from composition import compose,ROOT,digest,key,kit,inventory,placements

def brief(name="backyard"):
    return json.loads(Path(name+"12.json").read_bytes())

class Composition(unittest.TestCase):
    def test_regression(self):
        old=kit.benchmark()["spread"]
        self.assertEqual(digest(old.data()),"74cdf5bdfd85c58e97c8e50ceecf050cbe7158468dd5e2a9fedf90c5b0465709")
        new,r=compose(brief())
        self.assertEqual(inventory(placements(new.data())),inventory(placements(old.data())))
        self.assertTrue(all(kit.relations(new).values()))
        self.assertLess(kit.score(new)["mean"],kit.score(old)["mean"])
        self.assertGreater(new.anchors["red"][0],new.anchors["table"][0])

    def test_exclusion(self):
        d=brief()
        _,r=compose(d)
        _,retry=compose(d,{key(r["plan"])})
        self.assertNotEqual(r["model"],retry["model"])

    def test_contradiction(self):
        d=brief("courtyard")
        d["relations"].append(["child","left","picnic"])
        with self.assertRaisesRegex(ValueError,"no feasible"):compose(d)

    def test_cast(self):
        for person in ("child","reader"):
            d=brief("courtyard")
            d["objects"][1]["diners"].append(person)
            with self.assertRaises(ValueError):compose(d)

    def test_budget_and_scale(self):
        for change in (dict(budget=20),dict(scale="micro")):
            with self.assertRaises(ValueError):compose(brief("courtyard")|change)

    def test_delivery(self):
        for name,total in [("backyard",375),("courtyard",325)]:
            m,r=compose(brief(name))
            with ZipFile(ROOT/r["model"][:16]/"draft.zip") as z:
                self.assertEqual(z.read("model.ldr"),m.data())
                for f,h in json.loads(z.read("manifest.json")).items():
                    self.assertEqual(digest(z.read(f)),h)
                report=json.loads(z.read("report.json"))
                self.assertEqual(report["moves"],total)
                self.assertFalse(report["release"])
                self.assertFalse(report["between_subjects"])
                self.assertEqual(sum(g["count"] for g in json.loads(z.read("assembly.json"))),total)
