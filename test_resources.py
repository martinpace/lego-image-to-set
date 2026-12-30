from collections import Counter
import unittest
from resources import account, assess, compare, frontier, scale_errors


class ResourceTests(unittest.TestCase):
    def test_partial(self):
        a,b = ("a",0),("a",1)
        r=account(Counter({a:4,b:7}),{a:(12,"pick")})
        self.assertEqual((r["subtotal"],r["priced"],r["pieces"]),(48,4,11))
        self.assertEqual(assess(r,{"cents":47}),"over cents")
        self.assertEqual(assess(r,{"cents":48}),"unknown price")
        self.assertEqual(assess(r,{"pieces":11}),"eligible")
        self.assertEqual(assess(r,{"objective":"cents"}),"unknown price")

    def test_full(self):
        r=account({"a":3},{"a":(10,"out-of-stock")})
        self.assertEqual(r["snapshot_flags"],["a"])
        self.assertEqual(assess(r,{"cents":30}),"eligible")
        self.assertEqual(assess(r,{"cents":29}),"over cents")
        with self.assertRaises(ValueError):
            assess(r,{"price":31})

    def test_scenarios(self):
        a=dict(id="a",loss=.1,pieces=11,width=9,depth=8)
        b=dict(a,id="b",loss=.3,pieces=9)
        c=dict(b,id="c",depth=10)
        rows=[a,b,c]
        opts=compare(rows,{"fit":{},"few":{"objective":"pieces","depth":8},"none":{"width":8}})
        self.assertEqual([r["selected"] for r in opts.values()],["a","b",None])
        self.assertEqual(frontier(rows),["a","b"])

    def test_scale(self):
        e,total=scale_errors({"one":(4,3,6),"two":(6,4,4)},{"one":3,"two":1})
        self.assertEqual(e,{"one":0,"two":.5})
        self.assertEqual(total,.125)
        with self.assertRaises(ValueError):
            scale_errors({"one":(3,4,2)},{"one":1})

    def test_protected_subjects(self):
        from scale_study import layouts
        plan={"modules":[{"plate":"3035","name":"X","target":[10,11]}]}
        with self.assertRaisesRegex(ValueError,"required subject"):
            layouts([],plan,40,20,"",None,{"X":["lamp"]})
