import unittest
import engineering as e
from refinery_v3 import design,P,D

class RefineryThree(unittest.TestCase):
    def test_turns_and_contact_rows(self):
        for t in range(4):
            corner=P("85080",D,0,0,0,t)
            self.assertEqual(corner.studs(),{(0,0),(1,1)} if t%2 else {(0,1),(1,0)})
            curve=P("15068",D,0,0,0,t)
            self.assertFalse(curve.studs())
            self.assertEqual(curve.bearing_cells(),P("3039",D,0,0,0,t).studs())
            group=[corner,curve,P("60481a",D,4,2,0,t)]
            self.assertEqual(e.parse(e.encode("turn",[group])),[group])

    def test_no_grip_on_low_edge(self):
        with self.assertRaisesRegex(ValueError,"insufficient support"):
            e.validate([[P("3004",D,0,0,0)],[P("15068",D,0,0,3)]])

    def test_release(self):
        steps,names=design()
        result=e.validate(steps)
        self.assertEqual((result["pieces"],len(names)),(1275,110))
        self.assertEqual(result["components"].index(1),71)
        self.assertEqual(len(result["attachments"]),18)
        self.assertEqual(len(result["partial_support"]),28)
        bom=e.inventory(steps)
        for part,n in [("85080",120),("15068",24),("60481a",16)]:
            self.assertEqual(bom[part+".dat",D],n)
        self.assertEqual(bom["3298.dat",71],28)
