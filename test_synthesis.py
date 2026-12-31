import unittest
from unittest.mock import patch
from zipfile import ZipFile
from pathlib import Path
from pypdf import PdfReader
from sensitivity18 import run,load
from composition import compose,ROOT
from synthesis import Assembly,architecture,rank
from scene import digest
import apc_v2

class VehicleSynthesis(unittest.TestCase):
    def test_features(self):
        self.assertEqual(len(run()["checks"]),9)

    def test_body_constraints(self):
        self.assertEqual(architecture({"split windshield","roof module"}),"tall")
        self.assertEqual(architecture({"vision slit","roof station"}),"low")
        self.assertRaises(ValueError,architecture,{"wheel"})
        self.assertEqual(rank(1.52,.74,"tall")[0]["span"],16)
        d=load("truck18.json")
        d["vehicle"]["lamps"]=2
        self.assertRaisesRegex(ValueError,"unmet",compose,d)

    def test_dimensions(self):
        _,r=compose(load("truck18.json"))
        v=r["modules"]
        for k,values in {"width":[12,16],"hood":[6,10],"cab_height":[2,4],"clearance":[17],"windows":[1,2,4]}.items():
            for value in values:
                with self.subTest(k=k,value=value):
                    h,_=Assembly(v|{k:value},26).compile()
                    h.audit()
        for n in (24,26,28,30):Assembly(v,n).compile()[0].audit()

    def test_road_regressions(self):
        for name,prefix in [("friends14","7b3d731bd659af7c"),("race16","ed69831d73773f33")]:
            doc=load(name+".json")
            m,r=compose(doc)
            self.assertEqual((ROOT/prefix/"model.ldr").read_bytes(),m.data())
            auto,_=compose(doc|{"vehicle":doc["vehicle"]|{"body":"auto"}})
            self.assertEqual(auto.data(),m.data())
        doc.update(objects=doc["objects"][:1],relations=[],observations="cast17-control.json",required=["closed","wing"])
        _,r=compose(doc)
        self.assertFalse(r["poses"])

    def test_apc_v2(self):
        # Capture the actual regenerated payload before build writes any files.
        expected=Path("build/vehicle/c35ebf5a034d0ec2/model.ldr").read_bytes()
        class Captured(Exception):pass
        def capture(data):
            self.assertEqual(data,expected)
            raise Captured
        baseline=Path('build/vehicle/b588380abcb8d304/model.ldr').read_bytes()
        def intercept(data):
            return digest(data) if data==baseline else capture(data)
        with patch.object(apc_v2,'digest',side_effect=intercept):
            self.assertRaises(Captured,apc_v2.build)

    def test_delivery(self):
        m,r=compose(load("truck18.json"))
        folder=ROOT/r["model"][:16]
        with ZipFile(folder/"draft.zip") as z:
            self.assertEqual(z.read("model.ldr"),m.data())
            for f,h in load(folder/"manifest.json").items():self.assertEqual(digest(z.read(f)),h)
        a=load(folder/"report.json")
        self.assertEqual(a["pieces"],485)
        self.assertEqual(len(PdfReader(folder/"assembly.pdf").pages),a["steps"]+1)
        self.assertFalse(a["path_hits"] or a["internal_pairs"] or a["release"])
        self.assertEqual(a["preassembled_moves"],0)
        self.assertEqual(len(a["axes"]),4)
