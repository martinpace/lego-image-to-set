import json
from pathlib import Path
import unittest

from assembly import place, check_contacts, assemble_module, geometry, inventory, recipe


class AssemblyTests(unittest.TestCase):
    def test_slide(self):
        self.assertEqual(place((2,2),(1,0),(0,0,3,8),[(0,3,3,5)]),[1,5,3,7])
        with self.assertRaisesRegex(ValueError,"accessible"):
            place((2,2),(1,0),(0,0,3,6),[(0,3,3,5)])

    def test_path(self):
        self.assertEqual(place((2,3),(-2,1),(-5,0,5,6),[(-2,0,2,6)]),[-4,1,-2,4])

    def test_contacts(self):
        used = set()
        check_contacts([(-.5,.5)],used)
        self.assertEqual(used,{(-1,0)})
        for bad in [(-.5,.5),(.5,.3)]:
            with self.assertRaises(ValueError):
                check_contacts([bad],used)

    def test_wheel(self):
        rows,_ = recipe("wheel",19,0,0,"")
        axle,wheel = (r.split() for r in rows[-2:])
        self.assertEqual(int(axle[3])+5,int(wheel[3]))
        self.assertEqual(int(wheel[4])-8,int(axle[4])+22)
        self.assertLess(int(wheel[3])+42,-12)
        self.assertEqual(inventory(rows)["3004.dat",70],2)

    def test_modules(self):
        try:
            from special_mesh import Library
        except ImportError:
            self.skipTest("Bundled runtime required")
        path = Path("C:/Program Files/LeoCAD/library.bin")
        if not path.exists():
            self.skipTest("Installed LDraw required")
        lib = Library(path)
        self.addCleanup(lib.zip.close)
        bounds = geometry(lib)
        cfg = json.loads(Path("vignette.json").read_bytes())
        animal = "1 0 0 0 0 1 0 0 0 1 0 0 0 1 10509p02.dat\n1 70 0 -8 0 1 0 0 0 1 0 0 0 1 4491b.dat"
        for m,box,count in zip(cfg["modules"],[[-22,18,-14,22],[8,18,16,22],[22,19,28,29]],[7,15,7]):
            rows,notes = assemble_module(m,box,animal,bounds)
            self.assertEqual(len(rows),count)
            self.assertEqual(sum(n["pieces"] for n in notes)+1,count)
        casks = cfg["modules"][0]
        casks["content"][3][2]=6.5
        with self.assertRaisesRegex(ValueError,"interferes"):
            assemble_module(casks,[-22,18,-14,22],animal,bounds)
