import unittest
from dataclasses import replace
from audit_v3 import catalog,quote,obstructs
from supply_v3 import revise,design
from engineering import parse,validate,inventory,encode,estimate

class SupplyChecks(unittest.TestCase):
    def setUp(self):
        self.steps=parse(design()[0])
        self.variant=revise(self.steps)

    def test_identity_and_cost(self):
        self.assertEqual(self.variant,parse(encode("test",self.variant)))
        counts=inventory(self.variant)
        self.assertEqual((sum(counts.values()),len(counts)),(998,48))
        self.assertEqual(counts["3069b.dat",43],146)
        self.assertEqual(quote(counts,catalog())["subtotal_cents"],20547)
        self.assertIsNone(quote(inventory(self.steps),catalog()))
        self.assertIsNone(estimate(inventory(self.steps),catalog()))

    def test_withdrawal(self):
        rows=catalog()
        rows["3069b.dat",43]["state"]="out-of-stock"
        self.assertIsNone(quote(inventory(self.variant),rows))

    def test_clip_pose(self):
        self.assertEqual(len(validate(self.variant)["attachments"]),18)
        group=self.variant[82]
        i=next(i for i,p in enumerate(group) if p.part=="44861")
        group[i]=replace(group[i],turn=2)
        with self.assertRaises(ValueError): validate(self.variant)

    def test_missing_pier(self):
        self.steps[11].remove(next(p for p in self.steps[11] if p.part=="3003" and p.color==379 and p.z==30))
        with self.assertRaises(ValueError):revise(self.steps)

    def test_sweep(self):
        flange=(-240,680,268,-200,688,288)
        plate=(-360,640,264,-200,680,276)
        self.assertFalse(obstructs(flange,plate,2))
        self.assertTrue(obstructs((-240,679,268,-200,687,288),plate,2))
        self.assertTrue(obstructs((0,0,0,10,10,10),(0,0,20,10,10,30),2))
        self.assertFalse(obstructs((0,0,0,10,10,10),(0,0,20,10,10,30),1))
