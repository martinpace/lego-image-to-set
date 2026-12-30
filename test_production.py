import unittest
from zipfile import ZipFile
from production import ROOT, PINS, source, plan, stages, placements, motions, verify, read, assemble

class Production(unittest.TestCase):
    def test_groups(self):
        for name,total in zip(PINS,(38,135)):
            raw=source(name)
            guide=plan(raw)
            self.assertEqual(placements(raw),placements(guide))
            self.assertEqual(len(stages(guide)),total)

    def test_wrong_review(self):
        with self.assertRaisesRegex(ValueError,"another model"):
            assemble("Slipstream",dict(revision=PINS["Lamplight"],choice="advance",evidence="synthetic"))

    def test_incomplete_axle(self):
        with self.assertRaisesRegex(ValueError,"unexpected module"):
            plan(b"0 Car\n1 0 0 -22 140 1 0 0 0 1 0 0 0 1 3708.dat\n")

    def test_axes_and_travel(self):
        for name in PINS:
            lines=placements(source(name))
            boxes=read(ROOT.parent/"parts"/PINS[name]/"model-bounds.csv")
            moves,n=motions(source(name),boxes)
            self.assertEqual(sum(m[1] for m in moves[:n]),len(lines))
            for i,count,x,y,z,length in moves[:n]:
                self.assertEqual(abs(x)+abs(y)+abs(z),1)
                if lines[i].endswith("3708.dat"):
                    self.assertEqual((x,y,z),(1,0,0))
                    self.assertGreater(length,239)
                if lines[i].endswith("56145.dat"):self.assertEqual(count,2)
                if lines[i].endswith("13564.dat"):self.assertEqual(abs(x),1)

    def test_hold_points(self):
        car,_=verify("Slipstream")
        ranch,_=verify("Lamplight")
        self.assertEqual((len(car["access_flags"]),car["blocked_controls"]),(18,2))
        self.assertEqual(car["insertion_hits"],[])
        self.assertTrue(ranch["joint"]["aligned"])
        self.assertEqual([r["offset"] for r in ranch["insertion_hits"]],["2"])
        for r in (car,ranch):
            self.assertGreater(r["rotation_pair_samples"],0)
            self.assertFalse(r["release"])
            self.assertEqual(r["unsupported_candidates"],[])
            self.assertEqual(r["supply"]["priced"]+r["supply"]["history_only"],r["pieces"])

    def test_archive(self):
        with ZipFile(ROOT/"phase10.zip") as z:
            self.assertEqual(z.read("PRODUCTION.md"),open_doc())
            for name in PINS:
                _,files=verify(name)
                for file in files:self.assertEqual(z.read(name+"/"+file),(ROOT/name/file).read_bytes())

def open_doc():
    from pathlib import Path
    return Path("PRODUCTION.md").read_bytes()
