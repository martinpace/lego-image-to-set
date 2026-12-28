"""Reconcile the local support study and package its evidence."""
from pathlib import Path
import csv,json,zipfile
import prototype,chest,barracks,barracks_v2,barracks_v3
from engineering import parse,validate
from supports import study,analyze
from audit_v3 import audit,catalog,require
from supply_v3 import root,source

def benchmark():
    policy=Path("main-deck.json")
    candidate=study(root/"model.ldr",source,policy)
    manual=Path("output/barracks-3ps/model.ldr")
    control=study(manual,source,policy)
    require((control/"model.ldr").read_bytes()==manual.read_bytes(),"control changed")
    info=json.loads((candidate/"study.json").read_text())
    report=audit(candidate,catalog(),candidate,candidate)
    require(report["listed_cents"]==info["total_cents"] and report["sha256"].lower()==info["candidate_sha256"],"wrong study")
    (candidate/"audit.json").write_text(json.dumps(report,indent=2))
    models={"tower":prototype.tower().encode(),"chest":chest.model().encode(),
            "01":barracks.design()[0],"02":barracks_v2.design()[0],"03":barracks_v3.design()[0],
            "03P":(root/"model.ldr").read_bytes(),"automatic":(candidate/"model.ldr").read_bytes(),
            "03PS":manual.read_bytes()}
    with (candidate/"comparison.csv").open("w",newline="") as f:
        writer=csv.writer(f)
        writer.writerow(["model","pieces","partial_bearings","max_piece_bridge","unsupported_positions","special_excluded"])
        for name,data in models.items():
            steps=parse(data)
            r=analyze(steps)
            writer.writerow([name,validate(steps)["pieces"],r["partial_count"],r["max_bridge"],r["missing_studs"],r["special_excluded"]])
    package=Path("build/support-study.zip")
    with zipfile.ZipFile(package,"w",zipfile.ZIP_DEFLATED) as z:
        for item in "study.json validation.json spans.json inventory.csv steps.csv model.ldr hero.png parts.csv renders.json audit.json candidate-costs.csv candidate-interfaces.csv comparison.csv".split():
            z.write(candidate/item,item)
        z.write(control/"study.json","03PS-control.json")
        for path in (source,policy,Path("SUPPORTS.md")):z.write(path,path.name)
    with zipfile.ZipFile(package) as z:require(z.testzip() is None and len(z.namelist())==17,"archive")
if __name__=="__main__":benchmark()
