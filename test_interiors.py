import unittest
from pathlib import Path
from interiors import classify, optimize, columns, eng, offers
from audit_v3 import read

P=eng.Placement
def fixture():
    return [[P("3036",72,0,0,0)],
            [P("3003",72,x,z,1) for x in range(0,8,2) for z in range(0,6,2)],
            [P("3036",72,0,0,4)]]

class Enclosure(unittest.TestCase):
    def setUp(self):
        self.table=offers(read(Path("barracks-us-20261228.csv")))
        self.steps=fixture()

    def test_tunnel_and_transparency(self):
        h,e=classify(self.steps)
        self.assertEqual(h,{P("3003",72,x,2,1) for x in (2,4)})
        self.assertEqual(len(e),12)
        self.steps[1].remove(P("3003",72,0,2,1))
        self.assertNotIn(P("3003",72,2,2,1),classify(self.steps)[0])
        self.steps[1].append(P("3003",43,0,2,1))
        self.assertNotIn(P("3003",72,2,2,1),classify(self.steps)[0])
        self.steps[1].remove(P("3003",72,2,2,1))
        self.assertFalse(classify(self.steps)[0])

    def test_join(self):
        result,r=optimize(self.steps,self.table)
        self.assertEqual(r["saved_cents"],5)
        self.assertEqual(len(result[1]),11)
        self.assertEqual(r["before"],r["after"])
        self.assertEqual(classify(result)[1],classify(self.steps)[1])
        self.assertEqual(len(self.steps[1]),12)
        self.assertEqual(optimize(self.steps,self.table,locked=[2])[0],self.steps)

    def test_unavailable(self):
        del self.table["3001.dat",72]
        self.assertEqual(optimize(self.steps,self.table)[0],self.steps)
        del self.table["3003.dat",72]
        with self.assertRaisesRegex(ValueError,"incomplete"):
            optimize(self.steps,self.table)

    def test_staggered_posts(self):
        s=[[P("3003" if i%2 else "3002",72,0,0,3*i)] for i in range(5)]
        self.assertEqual(columns(s)[0,0],5)
        self.assertEqual(columns(s)[2,0],1)

    def test_bridge_ceiling(self):
        self.steps[1].remove(P("3003",72,2,2,1))
        with self.assertRaisesRegex(ValueError,"bridge limit"):
            optimize(self.steps,self.table,bridge=1)

    def test_reject_sparse_extent(self):
        with self.assertRaisesRegex(ValueError,"cell budget"):
            classify([[P("3003",72,0,0,0),P("3003",72,5000,5000,1)]])

    def test_invalid_lock(self):
        with self.assertRaisesRegex(ValueError,"locked step"):
            optimize(self.steps,self.table,locked=[0])

    def test_refinery_core(self):
        from refinery_v3p import design,modular,extra
        steps,names=design()
        self.table.update(offers(read(extra)))
        s,r=optimize(steps,self.table,budget=2000)
        self.assertEqual((r["hidden"],r["saved_cents"]),(91,71))
        self.assertEqual(r["after"],(46,242,4,1,2))
        self.assertEqual(len(modular(s,names)["installation.ldr"]),97)
        self.assertEqual([i for i,(a,b) in enumerate(zip(steps,s),1) if a!=b],[8,9,17,139])
