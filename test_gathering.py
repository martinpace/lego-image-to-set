import unittest,json
from pathlib import Path
from zipfile import ZipFile
from pypdf import PdfReader
from gathering import (OUT,benchmark,baseline,relations,score,collisions,interpret,
                       digest,placements,inventory,read,Counter)

class Gathering(unittest.TestCase):
    def test_family_boundary(self):
        self.assertEqual(baseline(),"Rejected at family validation")

    def test_binding(self):
        with self.assertRaisesRegex(ValueError,"image or version"):
            interpret(json.loads(Path("gathering.json").read_bytes()),b"other")

    def test_people(self):
        for m in benchmark().values():
            self.assertTrue(all(relations(m).values()))
            self.assertEqual(sum(l.endswith("73200b-f2.dat") for l in placements(m.data())),6)
            self.assertEqual(sum(l.endswith("41879b.dat") for l in placements(m.data())),2)
            self.assertEqual(sum(l.endswith("73200b.dat") for l in placements(m.data())),2)
            self.assertEqual(set(m.anchors),set(m.scene["subjects"]))

    def test_layout(self):
        models=benchmark()
        m=models["spread"]
        self.assertLess(score(m)["mean"],score(models["centered"])["mean"])
        m.anchors["runner"]=(0,0,0)
        self.assertFalse(relations(m)["children_right"])

    def test_cross_subject_collision(self):
        m=benchmark()["spread"]
        pair=(m.tags.index("host"),0,2)
        self.assertEqual(collisions(m,[pair]),[pair])

    def test_publication(self):
        with ZipFile(OUT/"phase11.zip") as z:
            self.assertIsNone(z.testzip())
            for f,h in json.loads(z.read("manifest.json")).items():
                self.assertEqual(digest(z.read(f)),h)
            self.assertFalse(any(n.endswith(".jpg") for n in z.namelist()))
            report=json.loads(z.read("report.json"))
            model=z.read("model.ldr")
            self.assertEqual(model,benchmark()[report["chosen"]].data())
            self.assertFalse(report["release"])
            self.assertFalse(report["between_subjects"])
            self.assertEqual(report["moves"],375)
            self.assertEqual(len(report["path_hits"]),8)
            self.assertEqual(len(PdfReader(OUT/"assembly.pdf").pages),report["steps"]+1)
            self.assertEqual(inventory(placements(model)),Counter({(r["ldraw"],int(r["color"])):int(r["quantity"]) for r in read(OUT/"supply.csv")}))
