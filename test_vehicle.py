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

@unittest.skipIf(np is None,"Bundled Python required")
class ServiceTests(unittest.TestCase):
    def test_roof(self):
        h=vehicle(28,["rear detail","vision slit"],True)
        h.audit()
        self.assertEqual(sum(i>=h.split>j for i,j in h.links),4)
        for group in (set(range(h.split)),set(range(h.split,len(h.parts)))):
            seen={min(group)}
            while True:
                old=len(seen)
                for i,j in h.links:
                    if i in group and j in group and (i in seen or j in seen):
                        seen.update((i,j))
                if len(seen)==old:break
            self.assertEqual(seen,group)

    def test_unsupported_span(self):
        with self.assertRaises(ValueError):vehicle(26,[],True)

    def test_bore_interference(self):
        from review_v2 import bearing_band
        point=dict(group_a=12,y=-22,z=306)
        self.assertEqual(bearing_band([point])["samples"],1)
        with self.assertRaises(ValueError):bearing_band([dict(point,z=305.8)])

    def test_front_arch(self):
        h=vehicle(28,[],True)
        self.assertTrue(all((x,0,4) not in h.cells for x in (-6,5)))
        self.assertTrue(all((x,z,5) in h.studs for x in (-1,0) for z in (14,15)))

@unittest.skipIf(np is None,"Bundled Python required")
class WheelTests(unittest.TestCase):
    def test_price_gate(self):
        from wheel_systems import plan,catalog
        self.assertEqual(plan(4,72,catalog())[:2],(39,1))
        self.assertEqual(plan(4,70,catalog())[:2],(0,1))
        self.assertEqual(plan(4,70,{})[1],4)

    def test_rebuild(self):
        from wheel_systems import rebuild,catalog
        h=vehicle(28,["vision slit","rear detail"],True)
        o,cents=rebuild(h,catalog())
        self.assertEqual(set(o.cells),set(h.cells))
        self.assertEqual(cents,338)
        self.assertEqual(len(h.parts)-len(o.parts),146)
        for group in (set(range(o.split)),set(range(o.split,len(o.parts)))):
            seen={min(group)}
            while True:
                old=len(seen)
                for i,j in o.links:
                    if i in group and j in group and (i in seen or j in seen):seen.update((i,j))
                if len(seen)==old:break
            self.assertEqual(seen,group)

    def test_stacks(self):
        from wheel_systems import mounts,independent_gear,rebuild,catalog
        path=Path("C:/Program Files/LeoCAD/library.bin")
        if not path.exists():self.skipTest("LeoCAD required")
        lib=Library(path)
        self.addCleanup(lib.zip.close)
        bounds=bounds_fn(lib)
        chosen,options=mounts(bounds)
        self.assertEqual(mounts(bounds,None)[0]["part"],"44294")
        self.assertEqual(mounts(bounds,None,{})[0]["part"],"50451")
        self.assertIsNone(chosen["total_cents"])
        priced={(p+".dat",c):("snapshot","",10,"") for p in ["3700","3713","4266","4267","32123","44294","50451"] for c in [0,71,72,256]}
        self.assertEqual(mounts(bounds,None,priced)[0]["total_cents"],260)
        self.assertEqual(chosen["part"],"44294")
        self.assertEqual(mounts(bounds,False)[0]["part"],"50451")
        self.assertEqual(sum(not r["problems"] for r in options),2)
        for n in (24,26,28):
            h=vehicle(n,[])
            with self.assertRaises(ValueError):independent_gear(h,[5,n-5],bounds)
            for x in (-3,2):
                for z in (4,n-6):h.add("3700",72,x,z,1,1)
            groups,axes,stops=independent_gear(h,[5,n-5],bounds)
            self.assertEqual((len(groups),len(axes),len(stops)),(2,8,4))

@unittest.skipIf(np is None,"Bundled Python required")
class CoupeTests(unittest.TestCase):
    def test_projection(self):
        scene=dict(frame=[600,973],subjects={i:dict(box=box,kind="wheel",first=0)
                   for i,box in enumerate([[329,419,408,541],[518,345,567,443]])})
        with self.assertRaises(ValueError):recognize(scene,projection=0)
        self.assertEqual(recognize(scene,4.62,projection=.54,overhang=7)["choices"][0]["length"],30)

    def test_color(self):
        from coupe import paint_match
        self.assertEqual(paint_match([[245,96,5],[245,92,9],[10,12,18]]),25)
        self.assertEqual(paint_match([[10,82,172]]),1)

    def test_body_lengths(self):
        from coupe import shell
        for n in (30,32):
            h=shell(n)
            self.assertGreater(h.audit()["stud_contacts"],1000)
            self.assertEqual(len(h.bearings),4)
            self.assertEqual(sum(p.file=="4079.dat" for p in h.parts),2)
            self.assertEqual(sum(i>=h.split>j for i,j in h.links),16)

    def test_road_fit(self):
        from coupe import generate,shaft_options
        path=Path("C:/Program Files/LeoCAD/library.bin")
        if not path.exists():self.skipTest("LeoCAD required")
        lib=Library(path)
        self.addCleanup(lib.zip.close)
        b=bounds_fn(lib)
        with self.assertRaises(ValueError):shaft_options(b,180,[20],20)
        e=dict(paint=25,selected=dict(rim="56145",tire="55978",radius=46.18))
        with self.assertRaises(ValueError):generate(28,e,b)
        for n in (30,32):
            _,_,people,audit=generate(n,e,b)
            self.assertEqual(len(people),8)
            self.assertGreater(min(audit["clearance_ldu"]),3)
        e["selected"].update(tire="44309",radius=54)
        with self.assertRaises(ValueError):generate(30,e,b)
