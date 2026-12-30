from unittest import TestCase
from refinement import search,shift,improvement,proposals
from refine_ranch import shell
from engineering import encode,parse,validate
from scene import digest


class RefinementTests(TestCase):
    def test_camera_veto(self):
        def evaluate(name,state):
            if state==3:
                raise ValueError("failed geometry")
            a,b=[(.4,.4),(.1,.41),(.3,.35)][state]
            return dict(id=name,views={"front":{"loss":a},"wide":{"loss":b}})
        winner,trials=search(0,evaluate,lambda s,b:[("biased",1),("safe",2),("blocked",3)])
        self.assertEqual(winner["id"],"r1-safe")
        self.assertEqual([t["status"] for t in trials],["no consistent gain","accepted","invalid"])

    def test_no_change(self):
        def same(name,state):
            return dict(id=name,views={"front":{"loss":.3}})
        winner,_=search(0,same,lambda s,b:[("unchanged",1)])
        self.assertEqual(winner["id"],"baseline")
        with self.assertRaises(ValueError):
            improvement({"a":1},{"b":2})

    def test_feedback_direction(self):
        rect={"box":[100,210,200,310]}
        self.assertEqual(shift(rect,[50,110,150,210],1,30,-2,0),-2)
        self.assertEqual(shift(rect,[160,110,260,210],0,30,0,4),2)
        cfg={"targets":{k:[100,110,200,210] for k in ("lamp","horse","barrels","skull","single")},
             "wall":[282,1444,665]}
        view={"landmarks":dict.fromkeys(cfg["targets"],rect)}
        state=dict(drop=6,lamp=False,windows=2)
        self.assertTrue(dict(proposals(state,view,cfg))["yard"]["lamp"])

    def test_original(self):
        self.assertEqual(digest(encode("Timber ranch / 40",shell()))[:16],"a830b963e40ec764")

    def test_recess(self):
        steps=shell(6,True,True,2)
        self.assertEqual(parse(encode("Test",steps)),steps)
        self.assertEqual(validate(steps)["pieces"],1388)
        with self.assertRaises(ValueError):
            shell(5)
