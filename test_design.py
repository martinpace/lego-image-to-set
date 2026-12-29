import json,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from audit_v3 import read
from design_search import solve,study,eng,offers,write
from architecture import variants,construct

snapshot=Path("barracks-us-20261228.csv")
def brief(name):
    return json.loads(Path("design-"+name+".json").read_text())

class DesignFramework(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.table=offers(read(snapshot))

    def test_revision(self):
        spec=brief("barracks")
        spec["choices"]=spec["choices"][1:]
        with TemporaryDirectory(dir=".") as tmp:
            root=Path(tmp)
            path=root/"test.json"
            write(path,spec)
            first=study(path,snapshot,root=root)
            raw=(first/"model.ldr").read_bytes()
            self.assertEqual(eng.inventory(eng.parse(raw)).total(),577)
            spec["requirements"]["budget_cents"]=9000
            write(path,spec)
            second=study(path,snapshot,first,root)
            report=json.loads((second/"decision.json").read_text())
            self.assertEqual(report["parent"],first.name)
            self.assertEqual(report["resolved"]["main"]["courses"],4)
            self.assertEqual(report["resolved"]["main"]["roof"],{"bays":5})
            self.assertEqual((first/"model.ldr").read_bytes(),raw)
            self.assertNotEqual(raw,(second/"model.ldr").read_bytes())
            self.assertEqual(study(path,snapshot,first,root),second)
            (first/"brief.json").write_text("{}")
            with self.assertRaisesRegex(ValueError,"stale parent"):study(path,snapshot,first,root)

    def test_radial_scale_and_ties(self):
        s=brief("refinery")
        s["choices"]=s["choices"][1:]
        s["requirements"].update(pieces=570,depth_studs=32)
        rows,(_,nodes,raw,labels)=solve(s,self.table)
        self.assertEqual([r["pieces"] for r in rows],[566,575,585])
        self.assertEqual(nodes["main"]["wings"]["front"]["length"],8)
        self.assertEqual(len({i.split(" / ")[1] for i in labels if " pod " in i}),6)
        self.assertEqual(eng.validate(eng.parse(raw))["components"][-1],1)
        self.assertEqual(s["volumes"]["main"]["wings"]["front"]["length"],10)

    def test_adjacent(self):
        spec=brief("depot")
        steps,labels=construct(spec["volumes"])
        self.assertEqual(eng.validate(steps)["pieces"],551)
        seam=spec["volumes"]["main"]["width"]
        self.assertEqual(labels[0],"Shared foundation")
        self.assertEqual(len([p for p in steps[0] if p.x<seam<p.x+p.size[0]]),7)
        spec["volumes"]["annex"]["right_of"]="missing"
        with self.assertRaisesRegex(ValueError,"unreachable"):construct(spec["volumes"])

    def test_infeasible(self):
        s=brief("depot")
        s["choices"]=[]
        s["requirements"].update(budget_cents=1,exclude_parts=["3069b"])
        with TemporaryDirectory(dir=".") as tmp:
            path=Path(tmp)/"test.json"
            write(path,s)
            folder=study(path,snapshot,root=Path(tmp))
            self.assertFalse((folder/"model.ldr").exists())
            report=json.loads((folder/"decision.json").read_text())
            self.assertIsNone(report["selected"])
            self.assertCountEqual(report["candidates"][0]["rejected"],["budget_cents","exclude_parts"])
        self.assertIsNone(solve(s,{})[1])

    def test_objectives(self):
        spec=brief("barracks")
        spec["choices"]=spec["choices"][:1]
        spec["requirements"]=dict(objective="cost")
        self.assertEqual(solve(spec,self.table)[1][0]["pieces"],480)
        spec["requirements"].update(min_pieces=600)
        self.assertEqual(solve(spec,self.table)[1][0]["pieces"],667)

    def test_invalid(self):
        spec=brief("refinery")
        spec["requirements"]["piece_limit"]=100
        with self.assertRaisesRegex(ValueError,"unknown"):solve(spec,self.table)
        spec["choices"][0]["path"]="main.missing"
        with self.assertRaisesRegex(ValueError,"invalid choice"):list(variants(spec))
        spec=brief("depot")
        spec["choices"][0]["values"]=list(range(300))
        with self.assertRaisesRegex(ValueError,"256"):list(variants(spec))
