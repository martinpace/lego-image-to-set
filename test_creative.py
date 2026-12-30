import json
import unittest
from pathlib import Path
from zipfile import ZipFile
import numpy as np
from creative_score import fit,polygon,seam_rate,car_tag,score_car
from creative_review import OUT,records,review,shortlist,digest,FILES

class Creative(unittest.TestCase):
    def test_fit(self):
        p,error=fit(json.loads(Path("coupe-fidelity.json").read_bytes()))
        self.assertLess(error,12)
        self.assertTrue(25<p[0]<33)

    def test_mask(self):
        v=[[1,1],[4,1],[4,3],[1,3]]
        mask=polygon((5,6),v)
        self.assertEqual(mask.sum(),6)
        np.testing.assert_array_equal(mask,polygon((5,6),v[::-1]))

    def test_seams(self):
        self.assertEqual(seam_rate(np.array([[0,1,1,2,0]])),1/3)

    def test_inlet(self):
        self.assertEqual(car_tag("1 0 100 -8 380 3020.dat".split()),"trim")
        self.assertEqual(car_tag("1 0 130 -80 380 11477.dat".split()),"inlet")

    def test_empty(self):
        z=np.zeros((3,3))
        with self.assertRaises(ValueError):
            score_car(z,z,None,None,{},z)

    def test_gate(self):
        compile(Path("pipeline.py").read_bytes(),"pipeline.py","exec")
        rows=[dict(sha="a"*64)]
        self.assertIn("pending",review(rows,None))
        record=dict(revision="a"*64,choice="revise",evidence="test only")
        self.assertEqual(review(rows,record),"revise")
        for change in [dict(revision="b"*64),dict(choice="buy"),dict(evidence=" ")]:
            with self.assertRaises(ValueError):review(rows,record|change)

    @unittest.skipUnless((OUT/"phase9.zip").exists(),"generate Phase 9 first")
    def test_package(self):
        rows=records()
        self.assertEqual(len({r["sha"] for r in rows}),34)
        for r in rows:
            self.assertEqual(len(r["views"]),3)
            self.assertAlmostEqual(r["mean"],sum(v["loss"] for v in r["views"])/3)
        chosen=shortlist(rows)
        with ZipFile(OUT/"phase9.zip") as z:
            self.assertNotIn(b"data:image",z.read("index.html"))
            self.assertEqual(len(z.namelist()),3+6*len(FILES))
            for i,r in enumerate(chosen):
                root=r["sha"][:16]+"/"
                self.assertEqual(digest(z.read(root+"model.ldr")),r["sha"])
                self.assertEqual(json.loads(z.read(root+"score.json")),r)
                audit=json.loads(z.read(root+"audit.json"))
                self.assertEqual(audit["mesh"]["static_crossings"],0)
                self.assertEqual(audit["supply"]["unknown"],0)
                if i%3==1:self.assertLess(r["mean"],chosen[i-1]["mean"])
