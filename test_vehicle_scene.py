import json,unittest
from pathlib import Path
from zipfile import ZipFile
from composition import compose,ROOT
from vehicle_scene import chassis,profile
from scene import digest
from unified import placements,inventory
from pypdf import PdfReader

def brief():
    return json.loads(Path("friends14.json").read_bytes())

class Roadside(unittest.TestCase):
    def test_wheels(self):
        scene,r=profile(brief())
        self.assertEqual(scene["frame"],[800,534])
        self.assertEqual(scene["basis"],[246,715,20])
        self.assertAlmostEqual(r["ratio"],4.30,places=2)
        self.assertEqual(r["length"],30)

    def test_structure(self):
        for n in range(26,39,2):
            h=chassis(n,379)
            self.assertEqual(len(h.bearings),4)
            self.assertEqual(h.audit()["single_contacts"],0)

    def test_invalid_requirements(self):
        for change in (dict(pose="kneel"),dict(support="tree"),dict(face="rear")):
            b=brief()
            b["objects"][1].update(change)
            with self.assertRaises(ValueError):compose(b)
        b=json.loads(Path("friends13-control.json").read_bytes())
        b["objects"][0].update(pose="seated",support="missing")
        with self.assertRaisesRegex(ValueError,"unsupported pose"):compose(b)

    def test_direction(self):
        b=brief()
        b["objects"][0]["face"]="left"
        with self.assertRaisesRegex(ValueError,"direction"):compose(b)
        v=b["vehicle"]
        v["front"],v["rear"]=v["rear"],v["front"]
        m,r=compose(b)
        self.assertTrue(all(v["hip"][0]>0 for v in r["poses"].values()))
        self.assertTrue(m.data().startswith(b"0 Vignette Roadside Left"))

    def test_archive(self):
        m,r=compose(brief())
        self.assertEqual([o["pose"] for o in r["poses"].values()],["lean","seated","seated","lean"])
        folder=ROOT/r["model"][:16]
        with ZipFile(folder/"draft.zip") as z:
            self.assertEqual(z.read("model.ldr"),m.data())
            for f,h in json.loads(z.read("manifest.json")).items():
                self.assertEqual(digest(z.read(f)),h)
            a=json.loads(z.read("report.json"))
            self.assertFalse(a["release"])
            self.assertFalse(a["preassembled_hits"])
            self.assertFalse(a["between_subjects"])
            self.assertEqual(a["preassembled_moves"],4)
            self.assertEqual(a["pieces"],282)
            self.assertEqual(len(inventory(placements(m.data()))),a["variants"])
            self.assertEqual(len(PdfReader(folder/"assembly.pdf").pages),1+a["steps"])
