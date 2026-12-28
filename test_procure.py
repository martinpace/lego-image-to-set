import csv
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import procure


class Procurement(unittest.TestCase):
    def setUp(self):
        with (procure.ROOT/"pab-us-20261228.csv").open() as f:
            self.rows = list(csv.DictReader(f))
        self.data = procure.MODEL.read_bytes()

    def test_identity_and_cost(self):
        order, report, total = procure.prepare(self.data,self.rows)
        self.assertEqual((len(order),sum(r["quantity"] for r in order),total),(13,153,2767))
        self.assertIn(dict(elementId="4617860",quantity=4),order)
        self.assertIn(dict(elementId="4153827",quantity=45),order)
        self.assertEqual(len(report),13)

    def test_rejections(self):
        for data,rows in [(self.data+b" ",self.rows),(self.data,self.rows[:-1]),
                          (self.data,self.rows+self.rows[:1])]:
            with self.assertRaises(ValueError):
                procure.prepare(data,rows)

    def test_formats(self):
        with tempfile.TemporaryDirectory(dir=procure.MODEL.parent) as folder:
            out = Path(folder)
            with patch.object(procure,"OUT",out):
                procure.generate()
            raw = (out/"pick-a-brick.csv").read_bytes()
            self.assertTrue(raw.startswith(b"elementId,quantity\r\n"))
            items = json.loads((out/"pick-a-brick.json").read_text())
            self.assertEqual(items,[dict(elementId=e,quantity=int(q))
                                   for e,q in list(csv.reader(raw.decode().splitlines()))[1:]])
            for path in out.iterdir():
                self.assertLess(path.stat().st_size,5000000)

    def test_us_preview(self):
        with (procure.ROOT/"pab-preview-20261228.csv").open() as f:
            preview = list(csv.DictReader(f))
        _, report, total = procure.prepare(self.data,self.rows)
        self.assertCountEqual(preview, [
            {k:str(row[k]) for k in ("elementId","quantity","unit_usd")}
            for row in report])
        self.assertEqual(total,2767)
