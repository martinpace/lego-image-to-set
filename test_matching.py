import json
from pathlib import Path
import unittest

from matching import rank, bind, brick_horse
from scene import digest


def load(name):
    return json.loads(Path(name+".json").read_bytes())


class MatchingTests(unittest.TestCase):
    def setUp(self):
        self.parts = load("special-parts")["items"]
        self.horse = load("horse-match")

    def test_compatibility_before_score(self):
        results, reasons = rank(self.horse,self.parts)
        self.assertEqual(len(results),4)
        self.assertEqual(results[0]["label"],"articulated-leather")
        self.assertEqual(results[0]["score"],9)
        self.assertTrue(all(r["history_complete"] and r["us_stock"] is None
                            and r["price"] is None for r in results))
        for key in ["foal","skeleton","articulated-friends"]:
            self.assertIn(key,dict(reasons))
        self.assertEqual(len(brick_horse()),14)

    def test_dependent_preferences(self):
        self.horse["slots"]["seat"]["weights"]={"black":3}
        self.assertEqual(rank(self.horse,self.parts)[0][0]["label"],"articulated-black")
        self.horse["slots"]["body"]["required"].append("wings")
        self.assertFalse(rank(self.horse,self.parts)[0])

    def test_miner(self):
        brief = load("miner-match")
        results,_ = rank(brief,self.parts)
        self.assertEqual(results[0]["label"],"legs-workshirt-grin-helmet-pick")
        self.assertFalse(results[0]["history_complete"])
        brief["slots"]["head"]["required"]=["tentacles"]
        self.assertFalse(rank(brief,self.parts)[0])

    def test_portrait(self):
        brief = load("human-match")
        results,_ = rank(brief,self.parts)
        self.assertEqual(len(results),4)
        self.assertEqual(results[0]["label"],"denim-tee-beard-tousled")
        self.assertEqual(results[0]["missed"],["legs.brown-shoes","legs.belt",
                                              "torso.short-sleeves","head.neutral"])
        self.assertTrue(results[0]["history_complete"])
        self.assertIsNone(results[0]["us_stock"])

    def test_webp(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Pillow required")
        import io
        from scene import compile_scene
        from scene_review import render
        doc = load("human-scene")
        buf = io.BytesIO()
        Image.new("RGB",doc["frame"]).save(buf,"WEBP")
        photo = buf.getvalue()
        doc["image_sha256"] = digest(photo)
        report = compile_scene(doc,photo)
        self.assertIn("data:image/webp;base64,",render(report,photo))
        self.assertEqual(len(bind(load("human-match") | {"scene_sha256":digest(json.dumps(report).encode())},
                                  json.dumps(report).encode())),4)

    def test_scope(self):
        scene = b'{"scopes":[{"name":"Vignette","included":["horse"]}]}'
        with self.assertRaisesRegex(ValueError,"revision"):
            bind(self.horse,scene)
        self.horse["scene_sha256"] = digest(scene)
        with self.assertRaisesRegex(ValueError,"outside"):
            bind(self.horse,scene)

    def test_nominal_saddle(self):
        try:
            from special_mesh import Library, np
        except ImportError:
            self.skipTest("Bundled runtime required")
        path = Path("C:/Program Files/LeoCAD/library.bin")
        if not path.exists():
            self.skipTest("Local geometry library required")
        library = Library(path)
        self.addCleanup(library.zip.close)

        def studs(name,origin,matrix):
            if name.lower()=="stud2.dat":
                yield tuple(origin)
            for row in library.lines(name):
                if row[0]=="1":
                    yield from studs(row[14],origin+matrix@np.array(row[2:5],float),
                                     matrix@np.array(row[5:14],float).reshape(3,3))
        for name in ["10509p02.dat","4493c01.dat"]:
            self.assertEqual(sorted(studs(name,np.zeros(3),np.eye(3))),[(-10,0,0),(10,0,0)])
        faces = library.faces(library.lines("4491b.dat"))
        offset = self.horse["slots"]["seat"]["offset"]
        self.assertEqual(offset,[0,-8,0])
        self.assertEqual(max(p[:,1].max() for _,p in faces)+offset[1],0)
