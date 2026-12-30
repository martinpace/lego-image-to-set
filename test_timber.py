import unittest
import engineering as eng
from architecture import construct
from timber import compose,gable,plane,P
from spans import analyze
from timber_study import adapt

class Timber(unittest.TestCase):
    def test_depths(self):
        for d,pieces,step in ((16,1417,15),(20,1611,16)):
            groups,names=compose(depth=d)
            self.assertEqual(eng.parse(eng.encode("test",groups)),groups)
            report=eng.validate(groups)
            self.assertEqual(report["pieces"],pieces)
            self.assertEqual(len(report["attachments"]),3)
            self.assertEqual(report["components"][step-1:],[1]*(len(groups)-step+1))
            self.assertEqual(analyze(groups)["max_bridge"],8)
            self.assertEqual(len(groups),len(names))
            self.assertEqual(eng.inventory(groups)["13564.dat",15],2)

    def test_variation(self):
        # A wider building, different pane distribution and no ornament or dormer.
        groups,_=construct({"shed":dict(kind="timber",width=44,depth=16,porch_depth=8,
            windows=[[-16,2],[-2,0],[10,1]],dormer=False,emblem=False)})
        self.assertEqual(len(eng.validate(groups)["attachments"]),1)
        self.assertEqual(eng.inventory(groups)["3065.dat",40],12)

    def test_interpretation(self):
        parts={}
        def insert(k,kind,a,b,parent="wall",count=1):
            parts[k]=dict(kind=kind,profile=[[a,0],[b,.22]],parent=parent,count=count)
        insert("wall","wall",0,1,None)
        insert("outer","open gable",.24,.77)
        insert("left","side canopy",-.2,0)
        insert("right","side canopy",1,1.2)
        insert("steps","steps",.3,.7)
        insert("deck","deck",0,1)
        insert("portal","door",.44,.56)
        insert("window","window bank",.7,.9,count=3)
        src=dict(reference={},volumes=dict(main=dict(kind="elevation",components=parts)))
        self.assertEqual(adapt(src,40,16)["volumes"]["main"]["windows"],[[-2,0],[8,3]])
        insert("portal","door",.1,.2)
        with self.assertRaisesRegex(ValueError,"off-axis"):adapt(src,40,16)

    def test_horn_controls(self):
        brick=P("87087",15,0,0,0,1)
        horn=P("13564",15,1,0,3,9)
        self.assertEqual(eng.validate([[brick],[horn]])["contacts"],[[2,1,1]])
        with self.assertRaisesRegex(ValueError,"missing horn"):eng.validate([[horn]])
        with self.assertRaisesRegex(ValueError,"blocked horn"):
            eng.validate([[brick,P("3003",70,2,0,0)],[horn]])
        with self.assertRaisesRegex(ValueError,"unfinished"):eng.validate([[brick]])

    def test_geometry_bounds(self):
        with self.assertRaisesRegex(ValueError,"gable dimensions"):list(gable(0,0,0,5,4))
        with self.assertRaisesRegex(ValueError,"overlapping"):compose(windows=((-2,0),(1,2)))
        self.assertEqual(len([p for p in plane(0,0,3,8,10,True) if p.part=="3298"]),16)
