import unittest,csv
import refinery_v3p as p
from engineering import inventory,validate,estimate
from spans import analyze
from audit_v3 import catalog

class ModularRefinery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.steps,cls.names=p.design()
        cls.files=p.modular(cls.steps,cls.names)

    def test_dock(self):
        install=self.files["installation.ldr"]
        self.assertEqual(sum(install,[]),sum(self.steps,[]))
        self.assertEqual(validate(install)["components"][9:],[1]*(len(install)-9))
        for i in range(6):
            body=self.files["pod-%d.ldr"%(i+1)]
            self.assertEqual(validate(body)["components"][-1],1)
            dock=install[50+3*i]
            self.assertEqual(dock[:-2],sum(body,[]))
            for plate in dock[-2:]:
                self.assertEqual(plate.part,"3795")
                for groups in [body,install[:50]]:
                    studs=set().union(*(q.studs() for g in groups for q in g if q.level+q.size[2]==16))
                    self.assertEqual(len(plate.cells()&studs),4)

    def test_shell_and_span(self):
        original=sum(p.v.design()[0],[])
        current=sum(self.steps,[])
        for part in ("85080","15068","60481a","3298","3039","2877","30414","11211"):
            self.assertCountEqual([q for q in original if q.part==part],[q for q in current if q.part==part])
        self.assertEqual(analyze(self.steps)["max_bridge"],4)
        self.assertEqual(len(validate(self.steps)["partial_support"]),46)

    def test_us(self):
        prices=catalog()
        with p.extra.open() as f:prices.update(p.offers(csv.DictReader(f)))
        for steps,total in ((self.steps,18628),(p.v.design()[0],20003)):
            quote=estimate(inventory(steps),prices)
            self.assertEqual(quote["subtotal_cents"],total)
            self.assertEqual(sum(r["quantity"] for r in quote["lines"]),len(sum(steps,[])))
