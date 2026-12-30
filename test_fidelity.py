import unittest
import shutil
from pathlib import Path
import subprocess
import tempfile
try:
    import numpy as np
    from fidelity import box,overlap,palette,project,roofline
except ImportError:
    np=None


@unittest.skipIf(np is None,"Use bundled Python with NumPy")
class FidelityTests(unittest.TestCase):
    def test_camera(self):
        pts=np.array([[-20,0,0],[20,0,0],[20,0,5]])
        p=project(pts,[282,1444,665],[934,390],1900,40)
        np.testing.assert_allclose(p[:2,:2],[[282,665],[1444,665]])
        self.assertGreater(p[2,0],1444)
        with self.assertRaises(ValueError):
            project(pts,[282,1444,665],[934,390],100,40)

    def test_rectangles(self):
        mask=np.zeros((8,8),bool)
        self.assertIsNone(box(mask))
        mask[1:4,3:7]=True
        self.assertEqual(box(mask),[3,1,7,4])
        self.assertEqual(overlap(box(mask),[3,1,5,4]),.5)
        self.assertEqual(overlap(None,[3,1,5,4]),0)

    def test_profile(self):
        mask=np.zeros((8,5),bool)
        mask[3:]=True
        self.assertEqual(roofline(mask,[[0,3],[4,3]]),0)
        self.assertEqual(roofline(mask,[[0,1],[4,1]]),2)
        mask[:,0]=False
        self.assertEqual(roofline(mask,[[0,3],[4,3]]),1)

    def test_distribution(self):
        a=np.array([[10,20,30],[90,70,60]])
        self.assertEqual(palette(a,a[::-1]),0)
        self.assertEqual(palette(np.zeros((8,3)),np.full((2,3),255)),1)

    @unittest.skipUnless(shutil.which("pwsh"),"PowerShell required")
    def test_occlusion(self):
        with tempfile.TemporaryDirectory(dir=".") as tmp:
            p=Path(tmp)/"test.bin"
            with p.open("wb") as f:
                np.array([5,5],"<i4").tofile(f)
                for tag,z in [(1,2),(2,1)]:
                    np.array([tag,255],"<i4").tofile(f)
                    np.array([0,0,z,4,0,z,0,4,z],"<f4").tofile(f)
            subprocess.run(["pwsh","-NoProfile","-File","depth.ps1",str(p.parent.resolve())],check=True)
            ids,coverage,_=np.fromfile(str(p)+".raw",dtype="<i4",offset=75).reshape(3,5,5)
            self.assertEqual(ids[1,1],1)
            self.assertEqual(coverage[1,1],6)
            self.assertEqual(ids[4,4],0)
