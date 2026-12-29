import unittest
from vision import recognize,project,bands
from hall import Hall,compose
from engineering import parse,validate,inventory
from test_supports import prices

class Stripes:
    """Synthetic three-plane grayscale fixture without a decoder dependency."""
    width=height=360
    size=(360,360)
    def __init__(self,n):self.n=n
    def convert(self,mode):return self
    def getpixel(self,pt):
        x,y=pt
        if y<120:return 190 if (y*self.n)%120 in range(18,103) else 50
        if y<240:return 30 if 110<x<250 else 155
        return 200 if x%90 in range(28,56) else 50

class ReferenceTests(unittest.TestCase):
    def test_visual_signal(self):
        view={k:[[0,i/3],[1,i/3],[1,(i+1)/3],[0,(i+1)/3]] for i,k in enumerate(["roof","front","side"])}
        view["width"]=16
        for n in (2,3,6):
            r=recognize(Stripes(n),view)
            h=Hall(**r["parameters"])
            self.assertEqual((h.bays,h.braces,h.opening),(n,4,6))
            data,names=compose(h)
            self.assertEqual(sum(s.startswith("Glazing") for s in names),n)
            self.assertEqual(inventory(parse(data))["3069b.dat",43],n*24)
        del view["side"]
        self.assertEqual(recognize(Stripes(2),view)["parameters"]["braces"],0)

    def test_limits(self):
        self.assertEqual(bands([90]*120),[])
        for values in [(16,6,0,2,6),(16,6,2,9,4),(14,6,2,2,4)]:
            with self.assertRaises(ValueError):Hall(*values)
        with self.assertRaises(ValueError):project([(0,0)]*4)

    def test_module_interfaces(self):
        for h in [Hall(12,4,1,0,0),Hall(12,4,2,3,4),Hall(16,6,5,5,8),Hall(20,8,8,9,6)]:
            raw,names=compose(h)
            s=parse(raw)
            self.assertEqual(len(s),len(names))
            self.assertEqual(validate(s)["components"][-1],1)
            self.assertFalse(inventory(s).keys()-prices().keys())
            self.assertEqual(inventory(s)["3039.dat",71],2*h.braces*h.courses)
            self.assertTrue(all(len({p.level for p in g})==1 for g in s))
            if h.braces:
                self.assertTrue(any(p.x<0<p.x+p.size[0] and p.level==5 for g in s for p in g))
                self.assertTrue(any(p.x<h.width<p.x+p.size[0] and p.level==5 for g in s for p in g))

    def test_projective_corners(self):
        quad=[(.1,.6),(.9,.8),(.7,.1),(.3,.2)]
        mapping=project(quad)
        for uv,point in zip([(0,0),(1,0),(1,1),(0,1)],quad):
            for a,b in zip(mapping(*uv),point):self.assertAlmostEqual(a,b)
