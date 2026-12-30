import unittest

try:
    import numpy as np
except ImportError:
    np=None
if np is not None:
    from vehicle import recognize,vehicle,wheel_fit,Hull,running_gear
    from vehicle_study import generate,retention,bounds_fn,Library,Path


@unittest.skipIf(np is None,"Bundled Python required")
class VehicleTests(unittest.TestCase):
    def test_unseen_wheels(self):
        a=np.ones((180,320))*130
        y,x=np.indices(a.shape)
        for cx,cy in [(70,100),(235,80)]:
            a[(x-cx)**2+(y-cy)**2<40**2]=25
        scene=dict(frame=[320,180],subjects={i:dict(box=[u-40,v-40,u+40,v+40],
                   kind="wheel",first=0) for i,(u,v) in enumerate([(70,100),(235,80)])})
        result=recognize(scene,image=a)
        self.assertEqual(result["front"],"left")
        self.assertGreater(result["wheel_fits"][0]["contrast"],20)
        with self.assertRaises(ValueError):
            wheel_fit(np.zeros_like(a),[30,60,110,140])
        scene["subjects"].pop(1)
        with self.assertRaises(ValueError):
            recognize(scene)

    def test_collision_and_disconnect(self):
        h=Hull()
        h.add("3003",0,0,0,0)
        with self.assertRaises(ValueError):
            h.add("3003",0,0,0,0)
        h.add("3003",0,4,4,0)
        with self.assertRaises(ValueError):
            h.audit()

    def test_reusable_hull(self):
        for n in (24,26,28):
            h=vehicle(n,[])
            self.assertFalse(h.audit()["single_contacts"])
            h.bearings.pop()
            with self.assertRaises(ValueError):
                running_gear(h,[5,n-5])
        with self.assertRaises(ValueError):
            vehicle(22,[])

    def test_roll_and_fit(self):
        path=Path("C:/Program Files/LeoCAD/library.bin")
        if not path.exists():
            self.skipTest("Local LDraw required")
        lib=Library(path)
        self.addCleanup(lib.zip.close)
        bounds=bounds_fn(lib)
        for n in (24,26,28):
            steps,_,audit=generate(n,["vision slit","rear detail","roof station"],bounds)
            self.assertTrue(all(w["clearance"]>1 for w in audit["wheels"]))
            self.assertGreater(audit["roof_gap"],0)
            self.assertEqual(len(audit["axes"]),4)
            gear=steps[-2]+steps[-1]
            gear[1]=gear[1].move((0,2,0))
            with self.assertRaises(ValueError):
                retention(gear,bounds)
