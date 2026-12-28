"""Independent reference check using transformed stud centers in LDraw units."""
import unittest
from prototype import tower


class Geometry(unittest.TestCase):
    def test_contacts(self):
        steps = tower().split("0 STEP")
        self.assertEqual(len(steps), 10)
        previous = []
        for i, step in enumerate(steps):
            course = []
            for line in step.splitlines():
                if not line.startswith("1 "):
                    continue
                fields = line.split()
                self.assertEqual(fields[1], "15" if i in (2, 6) else "4")
                x, y, z, a, b, c, d, e, f, g, h, k = map(int, fields[2:14])
                self.assertEqual((y, b, d, e, f, h), (-24*i, 0, 0, 1, 0, 0))
                self.assertEqual(a*k - c*g, 1)
                studs = {(x+a*u+c*v, z+g*u+k*v)
                         for u in (-30, -10, 10, 30) for v in (-10, 10)}
                self.assertEqual(len(studs), 8)
                for lower in previous:
                    self.assertEqual(len(studs & lower), 4)
                course.append(studs)
            self.assertEqual(len(course), 2)
            axis = (-30, -10, 10, 30)
            self.assertEqual(course[0] | course[1], {(x,z) for x in axis for z in axis})
            previous = course
