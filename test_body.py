import csv
import unittest
from zipfile import ZipFile
from pypdf import PdfReader
from composition import compose, ROOT
from sensitivity18 import load
from synthesis import Assembly
from scene import digest
from unified import placements


class Body(unittest.TestCase):
    def setUp(self):
        self.doc=load("pickup19.json")

    def variant(self, **settings):
        return self.doc | {"vehicle":self.doc["vehicle"] | settings}

    def test_layout(self):
        _,r=compose(self.doc)
        self.assertEqual(r["stations"],[0,10,24,32])
        self.assertEqual((r["front"],r["wheelbase"]),("left",22))
        self.assertTrue(set(self.doc["required"])<=set(r["features"]))
        h,_=Assembly(r["modules"],32).compile()
        # No upper cabin over the cargo floor. One stud of step beyond each sill.
        self.assertFalse(any(z>=24 and -5<=x<5 and y>=16 and z<30 for x,z,y in h.cells))
        for x in (-8,7):
            self.assertTrue(all((x,z,5) in h.cells for z in range(10,22)))
        for z in (16,20):
            self.assertEqual(sum(p=="11211" and pos==z and y==15 for p,c,x,pos,y,t in h.calls),2)

    def test_options(self):
        base=placements(compose(self.doc)[0].data())
        for option in (dict(boards=False),dict(rows=1,windows=1),dict(bed=0),
                       dict(arches=False),dict(bed=6),dict(hood=8),dict(bed=12,rows=1,windows=1)):
            with self.subTest(option=option):
                changed=self.variant(**option)
                m,r=compose(changed | {"required":[]})
                self.assertNotEqual(base,placements(m.data()))
                if option.get("boards")==False or option.get("rows")==1 or option.get("bed")==0:
                    self.assertRaisesRegex(ValueError,"unmet",compose,changed)
        for bad in (dict(bed=9),dict(bed=14),dict(rows=3),dict(boards=1)):
            self.assertRaises(ValueError,compose,self.variant(**bad))

    def test_span_range(self):
        v=compose(self.doc)[1]["modules"]
        for n in range(32,41,2):
            for w in (12,14,16):
                Assembly(v|{"width":w},n).compile()[0].audit()

    def test_delivery(self):
        m,r=compose(self.doc)
        folder=ROOT/r["model"][:16]
        a=load(folder/"report.json")
        with ZipFile(folder/"draft.zip") as archive:
            self.assertEqual(archive.read("model.ldr"),m.data())
            for name,h in load(folder/"manifest.json").items():
                self.assertEqual(digest(archive.read(name)),h)
        with (folder/"parts.csv").open(encoding="utf-8-sig") as f:
            self.assertEqual(sum(int(row["Quantity"]) for row in csv.DictReader(f)),a["pieces"])
        self.assertEqual(sum(g["count"] for g in load(folder/"assembly.json")),a["pieces"])
        self.assertEqual(len(PdfReader(folder/"assembly.pdf").pages),a["steps"]+1)
        self.assertFalse(a["internal_pairs"] or a["path_hits"] or a["release"])
        self.assertEqual(len({v["move"] for v in a["vertical_controls"]}),2)
