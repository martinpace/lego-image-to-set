import unittest
from structure_check import measures
from structure import model,root,parse,validate

class StructureTests(unittest.TestCase):
    def test_deck(self):
        old=measures((root/"model.ldr").read_bytes())
        new=measures(model()[0])
        self.assertEqual((old["max_gap"],new["max_gap"]),(7,3))
        self.assertEqual((new["main_supported"],new["partial"]),(240,17))

    def test_bond(self):
        s=parse(model()[0])
        self.assertEqual(validate(s)["components"][3:],[1]*104)
        for x in (15,23):
            last=set()
            for y in range(2,32,3):
                parts=[p for g in s for p in g if p.x==x and p.level==y and 2<=p.z<26]
                self.assertEqual(sum(p.size[1] for p in parts),24)
                joints={p.z for p in parts}-{2}
                self.assertFalse(joints & last)
                last=joints
