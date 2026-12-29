import unittest
from dataclasses import replace
from refinery_v2 import design,encode,parse,BAR_X,BAR,P
from engineering import inventory,estimate,validate
from test_supports import prices

class RefineryTwo(unittest.TestCase):
    def test_model(self):
        s,labels=design()
        self.assertEqual(parse(encode("V2",s)),s)
        r=validate(s)
        self.assertEqual((len(labels),r["pieces"],len(r["attachments"])),(117,1169,20))
        self.assertEqual(r["components"][10:],[1]*107)
        self.assertEqual({w["step"] for w in r["partial_support"]},{67,68,69,70,71,72,112})
        self.assertEqual(estimate(inventory(s),prices())["subtotal_cents"],20057)
        pipes=[p for g in s for p in g if p.part=="30374"]
        self.assertEqual([sum(p.turn==i for p in pipes) for i in (BAR,BAR_X)],[6,6])

    def test_perpendicular_clip_rejected(self):
        s=[[P("3001",72,0,0,0)],
           [P("44861",0,0,0,3,1),P("44861",0,3,0,3,1)],
           [P("30374",71,0,0,4,BAR_X)]]
        validate(s)
        s[1][0]=replace(s[1][0],turn=0)
        with self.assertRaisesRegex(ValueError,"clip spacing"):validate(s)

    def test_break_pipe(self):
        s,_=design()
        s[78].pop()
        with self.assertRaisesRegex(ValueError,"unfinished fittings"):validate(s)
