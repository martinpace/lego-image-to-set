import unittest
try:
    import numpy as np
except ImportError:
    np=None
if np is not None:
    from connectors import Pose,Port,check,mate,rotation,I,X,Y,Z
    from mechanisms import mounts,interfaces
    from motion_report import band


@unittest.skipIf(np is None,"Use bundled Python")
class ConnectorTests(unittest.TestCase):
    def setUp(self):
        self.hub=Port("wheel-hub",(0,0,8),(0,0,-1))
        self.pin=Port("wheel-pin",(22,5,0),X)
        self.holder=Pose("4488.dat",0,(-220,-64,340),(0,0,-1,0,1,0,1,0,0))
        self.wheel=Pose("4489a.dat",19,(0,0,0))

    def test_position_and_spin(self):
        seated=mate(self.holder,self.pin,self.wheel,self.hub,rotation(Y,180))
        np.testing.assert_allclose(seated.origin,[-220,-59,370])
        pivot=self.pin.world(self.holder)
        for angle in (0,5,90,135,359):
            moved=pivot.turn(seated,angle)
            self.assertTrue(check(pivot,self.hub.world(moved))["aligned"])
            np.testing.assert_allclose(moved.origin,seated.origin)

    def test_wrong_direction_and_profile(self):
        with self.assertRaises(ValueError):
            mate(self.holder,self.pin,self.wheel,self.hub,I)
        self.assertFalse(check(self.pin,Port("bar",self.pin.center,X))["aligned"])
        self.assertFalse(check(self.pin,Port("wheel-hub",(22,5,1),X))["aligned"])
        self.assertFalse(check(self.pin,Port("wheel-hub",(23,5,0),X))["aligned"])

    def test_no_scale_or_mirror(self):
        for factor in (-1,2):
            with self.assertRaises(ValueError):
                Pose("bad.dat",0,(0,0,0),(factor,0,0,0,1,0,0,0,1))

    def test_hinge_arc(self):
        a=Port("three-finger",(30,4,0),Z)
        b=Pose("4276b.dat",72,(60,0,0))
        np.testing.assert_allclose(a.turn(b,90).origin,[34,34,0])

    def test_contact_limits(self):
        self.assertTrue(band([3.95,0,5],[0,0,0],2,4,(0,11)))
        for point in ([3.7,0,5],[4.1,0,5],[4,0,12]):
            self.assertFalse(band(point,[0,0,0],2,4,(0,11)))

    def test_support(self):
        b=Pose("3033.dat",19,(-460,-8,440),(0,0,-1,0,1,0,1,0,0))
        h=Pose("10509p02.dat",0,(-460,-65,456))
        s=Pose("4491b.dat",70,(-460,-73,456))
        parts=mounts(b,h,s,2,1,False)
        result=interfaces(parts)
        self.assertTrue(all(c["aligned"] for c in result))
        self.assertEqual(sum(c["mode"]=="rest only" for c in result),1)
        parts[-1]=parts[-1].move((0,-1,0))
        self.assertFalse(all(c["aligned"] for c in interfaces(parts)))
