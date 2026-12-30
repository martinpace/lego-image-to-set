import json,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from architecture import construct
from interpretation import edge,intersect,pitch,resolve,grid,interpret,measure
try:
    import numpy as np
    from PIL import Image
except ImportError:
    np=None

class Geometry(unittest.TestCase):
    def test_clipped_peak(self):
        self.assertEqual(intersect([[0,5],[4,1]],[[6,1],[10,5]]),[5,0])
        with self.assertRaises(ValueError):intersect([[0,0],[2,1]],[[0,1],[2,2]])

    def test_no_fabrication(self):
        with self.assertRaisesRegex(ValueError,"unresolved depth"):construct({"main":{"kind":"elevation"}})

    def test_narrow(self):
        n={"components":{"pole":dict(profile=[[0,0],[.01,0],[.01,.25],[0,.25]],front=0,depth=.01)}}
        self.assertEqual(grid(n,32)["collapsed"],["pole"])
        self.assertFalse(grid(n,100)["collapsed"])

@unittest.skipIf(np is None,"run with project image runtime")
class Evidence(unittest.TestCase):
    def test_synthetic(self):
        a=np.zeros((120,180),dtype=float)
        a[:,80:]=150
        g=edge(a,[[73,7],[73,105],15],1)
        self.assertEqual(g["status"],"supported")
        self.assertLessEqual(abs(g["position"]-80),2)
        self.assertEqual(edge(a,[[22,7],[22,105],10],1)["status"],"prior only")
        a[:]=80
        a[::12]=10
        self.assertEqual(pitch(a,[10,5,100,115],[8,18],1)["period"],12)

    def test_blank(self):
        obs=json.loads(Path("house-observations.json").read_text())
        with TemporaryDirectory(dir=".") as folder:
            f=Path(folder)
            p=f/"blank.png"
            Image.new("RGB",tuple(obs["frame"])).save(p)
            with self.assertRaisesRegex(ValueError,"wrong reference"):
                interpret(p,Path("house-observations.json"),f)
            del obs["image_sha256"]
            (f/"test.json").write_text(json.dumps(obs))
            with self.assertRaisesRegex(ValueError,"no stable image"):
                interpret(p,f/"test.json",f)

    def test_house(self):
        p=Path.home()/"Downloads/rdr2_house.jpg"
        if not p.exists():self.skipTest("private reference unavailable")
        with TemporaryDirectory(dir=".") as folder:
            d=interpret(p,Path("house-observations.json"),Path(folder))
            r=json.loads((d/"evidence.json").read_text())
            self.assertTrue(r["junctions"]["apex"]["outside"])
            self.assertEqual(r["pitch_checks"][0]["suggested_count"],3)
            self.assertEqual(r["preferred_wall_studs"],40)
            self.assertTrue(r["guides"]["floor"]["review"])
            self.assertGreater(r["boundaries"]["aligned"]-r["boundaries"]["displaced"],.20)
            self.assertEqual(r["texture"]["main"]["period"],14)
            self.assertEqual(r["guides"]["floor"]["used"],665)
            self.assertFalse((d/"model.ldr").exists())
