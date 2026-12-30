import json,unittest
from pathlib import Path
from zipfile import ZipFile
from pypdf import PdfReader
from composition import ROOT,compose
from gt_scene import body
from scene import digest
from unified import inventory,placements

def brief():
    return json.loads(Path("race16.json").read_bytes())

class GT(unittest.TestCase):
    def test_view(self):
        m,r=compose(brief())
        self.assertEqual(r["wheelbase"],16)
        self.assertAlmostEqual(r["projection"],.376,places=3)
        self.assertEqual([v["side"] for v in r["poses"].values()],["far","far"])
        self.assertGreater(r["poses"]["leftdriver"]["base"][2],r["poses"]["rightdriver"]["base"][2])
        numbers=[s.split() for s in placements(m.data()) if "3070bpv" in s]
        self.assertEqual([s[-1] for s in numbers],["3070bpv5.dat","3070bpv7.dat"])
        self.assertTrue(all(s[5]=="1" for s in numbers))

    def test_modularity(self):
        v=brief()["vehicle"]
        for n in (30,32):
            a=body(n,v).audit()
            b=body(n,v|dict(wing=False,number=None)).audit()
            self.assertGreater(a["hull_parts"],b["hull_parts"])

    def test_required(self):
        d=brief()
        d["vehicle"]["wing"]=False
        with self.assertRaisesRegex(ValueError,"required feature"):compose(d)
        d=brief()
        d["objects"][1]["gesture"]="wave"
        with self.assertRaisesRegex(ValueError,"unhandled"):compose(d)
        d=brief()
        d["vehicle"]["body"]="convertible"
        with self.assertRaisesRegex(ValueError,"style"):compose(d)

    def test_regressions(self):
        for f,prefix in [("friends14","7b3d731bd659af7c"),("backyard12","24be1b742c78bc82"),("courtyard12","6524bb0d4217bec5")]:
            m,r=compose(json.loads(Path(f+".json").read_bytes()))
            self.assertEqual(r["model"][:16],prefix)

    def test_output(self):
        m,r=compose(brief())
        folder=ROOT/r["model"][:16]
        with ZipFile(folder/"draft.zip") as z:
            for f,h in json.loads(z.read("manifest.json")).items():
                self.assertEqual(digest(z.read(f)),h)
            a=json.loads(z.read("report.json"))
            self.assertEqual(z.read("model.ldr"),m.data())
            self.assertEqual(a["pieces"],419)
            self.assertEqual(a["variants"],len(inventory(placements(m.data()))))
            self.assertEqual(len(PdfReader(folder/"assembly.pdf").pages),a["steps"]+1)
            self.assertFalse(a["preassembled_hits"] or a["between_subjects"] or a["release"])
