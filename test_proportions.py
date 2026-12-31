import csv
import unittest
from pathlib import Path
from zipfile import ZipFile
from pypdf import PdfReader
from composition import compose, ROOT
from sensitivity18 import load
from synthesis import Assembly, infer, interpret, resolve
from proportions import layouts
from scene import digest


class Proportions(unittest.TestCase):
    def setUp(self):
        self.doc=load("pickup21-default.json")

    def test_two_inputs(self):
        m,r=compose(self.doc)
        assisted,control=compose(load("pickup21-assisted.json"))
        self.assertEqual(m.data(),assisted.data())
        self.assertEqual(r["stations"],[0,10,20,34])
        self.assertEqual(r["front"],"right")
        self.assertEqual(control["optimization"]["selected"],r["optimization"]["selected"])
        self.assertLess(abs(1.4/(266/209)-1),.20)
        self.assertTrue({"long bed","single cab"}<=set(r["features"]))
        body=Assembly(r["modules"],r["length"])
        self.assertEqual(body.axles,(5,27))
        hull,_=body.compile()
        self.assertEqual(sorted(p.origin[2] for p in hull.bearings),[100,100,540,540])
        for side in (-7,6):
            windows={z for p,c,x,z,y,t in hull.calls if p=="3065" and x==side}
            self.assertEqual(windows,{15,17})
        self.assertEqual(sum(p=="11211" and t and y==15 for p,c,x,z,y,t in hull.calls),2)
        self.assertFalse(any(20<=z<32 and -5<=x<5 and y>=16 for x,z,y in hull.cells))

    def test_geometry_drives_fit(self):
        doc=infer(self.doc)
        s,r=interpret(doc)
        v=resolve(doc["vehicle"],r["observed"])
        def best():
            return layouts(s,r,doc["vehicle"],v)["candidates"][0]
        self.assertEqual(best()["bed"],14)
        s["subjects"]["bed"]["box"]=[120,166,338,341]
        self.assertLess(best()["bed"],14)
        r["span_estimates"]=[24.1,24.3]
        self.assertEqual(best()["span"],24)

    def test_conflicts(self):
        for change in (dict(rows=2),dict(windows=3),dict(bed=4),dict(hood=6)):
            with self.subTest(change=change):
                self.assertRaises(ValueError,compose,self.doc|{"vehicle":self.doc["vehicle"]|change})

    def test_five_prior_models(self):
        for name,folder in [("pickup19","baaee66b0a578f41"),("truck18","aeba6d644103c1a7"),
                            ("friends14","7b3d731bd659af7c"),("race16","ed69831d73773f33")]:
            self.assertEqual(compose(load(name+".json"))[0].data(),(ROOT/folder/"model.ldr").read_bytes())
        # The fifth model uses the standalone APC builder in test_synthesis.test_apc_v2.
        with ZipFile("build/phase21/baseline.zip") as archive:
            for name,h in load("phase21-freeze.json").items():
                self.assertEqual(digest(archive.read(name)),h)

    def test_delivery(self):
        m,r=compose(self.doc)
        d=ROOT/r["model"][:16]
        a=load(d/"report.json")
        self.assertEqual(a["optimization"],r["optimization"])
        with ZipFile(d/"draft.zip") as archive:
            self.assertEqual(archive.read("model.ldr"),m.data())
            for name,h in load(d/"manifest.json").items():
                self.assertEqual(digest(archive.read(name)),h)
        with (d/"parts.csv").open(encoding="utf-8-sig") as f:
            self.assertEqual(sum(int(row["Quantity"]) for row in csv.DictReader(f)),a["pieces"])
        self.assertEqual(sum(g["count"] for g in load(d/"assembly.json")),a["pieces"])
        self.assertEqual(len(PdfReader(d/"assembly.pdf").pages),a["steps"]+1)
        self.assertFalse(a["internal_pairs"] or a["path_hits"] or a["release"])
        self.assertEqual(len({v["move"] for v in a["vertical_controls"]}),2)
