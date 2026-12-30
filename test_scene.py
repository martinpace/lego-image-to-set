import io
import json
import unittest
from pathlib import Path

from scene import compile_scene, digest
from scene_review import render


class SceneTest(unittest.TestCase):
    def setUp(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Use the bundled Python with Pillow")
        out = io.BytesIO()
        Image.new("RGB",(20,10),(33,44,55)).save(out,"PNG")
        self.photo = out.getvalue()
        self.subject = dict(id="pilot",kind="humanoid",box=[1,0,11,10],confidence="low",
                            importance=5,relation="",first=0,plan=[0,0,2,2],pieces=[3,5],
                            evidence="Possible helmet",strategy="Try a minifigure")
        self.doc = dict(version=1,image_sha256=digest(self.photo),frame=[20,10],
                        basis=[0,20,8],review="</script>",scopes=["Solo","Pair"],
                        subjects=[self.subject,dict(self.subject,id="tool",kind="prop",
                            first=1,relation="held by pilot",plan=None,pieces=[1,1])])

    def run_scene(self):
        return compile_scene(self.doc,self.photo)

    def test_non_architectural(self):
        report = self.run_scene()
        self.assertEqual([s["pieces"] for s in report["scopes"]],[[3,5],[4,6]])
        self.assertEqual(report["subjects"]["pilot"]["projected_width"],4)
        self.assertEqual(report["subjects"]["pilot"]["region_rgb"],[33,44,55])
        page = render(report,self.photo)
        self.assertEqual(page.count("</script>"),1)
        self.assertIn("data:image/png;base64,",page)

    def test_unknown(self):
        self.subject["pieces"] = None
        self.assertIsNone(self.run_scene()["scopes"][1]["pieces"])

    def test_reject(self):
        for field,value in [("id","tool"),("relation","on pilot"),("relation","on ghost"),
                            ("box",[1,0,21,9]),("pieces",[5,3]),("first",None)]:
            with self.subTest(field=field):
                old = self.subject[field]
                self.subject[field] = value
                with self.assertRaises(ValueError):
                    self.run_scene()
                self.subject[field] = old
        self.doc["image_sha256"] = "wrong"
        with self.assertRaises(ValueError):
            self.run_scene()

    def test_ranch_structure(self):
        doc = json.loads(Path("ranch-scene.json").read_text(encoding="utf8"))
        from PIL import Image
        stream = io.BytesIO()
        Image.new("RGB",doc["frame"]).save(stream,"PNG")
        photo = stream.getvalue()
        doc["image_sha256"] = digest(photo)
        model = b"1 72 480 -24 -180 1 0 0 0 1 0 0 0 1 3007.dat\n"*1611
        doc["model"]["sha256"] = digest(model)
        with self.assertRaises(ValueError):
            compile_scene(doc,photo,model+b"0 STEP")
        scopes = compile_scene(doc,photo,model)["scopes"]
        self.assertEqual([s["pieces"] for s in scopes],[[1611]*2,[1620,1648],[1763,2092]])
        self.assertEqual(scopes[1]["bounds"],[-28,-10,28,27])
        for s in scopes:
            self.assertEqual(len(s["included"])+len(s["omitted"]),16)
            self.assertIsNone(s["cost_usd"])
