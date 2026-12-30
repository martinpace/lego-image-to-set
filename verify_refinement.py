"""Audit independent exports and retain unresolved interfaces as release blockers."""
from pathlib import Path
import json,sys,csv
from collections import Counter
from zipfile import ZipFile, ZIP_DEFLATED
from audit_v3 import read,audit,catalog
from assembly import inventory
from scene import require,digest


def verify(root):
    study=json.loads((root/"results.json").read_bytes())
    key=study["winner"]
    row=study["results"][key]
    h,s=root/"host",root/"scene"
    data=(s/"model.ldr").read_bytes()
    require(digest(data)==row["sha256"] and digest((h/"model.ldr").read_bytes())==row["host_sha256"],"winner drift")
    table=catalog()
    for r in read(Path("timber-history.csv")):
        table.setdefault((r["file"],int(r["color"])),dict(design=r["file"].split(".")[0].rstrip("b"),
            element="",state="historical-only",cents="",source=r["source"]))
    with (h/"inventory.csv").open("w",newline="") as f:
        writer=csv.writer(f)
        writer.writerow(["ldraw_file","ldraw_color","quantity"])
        for pair,n in inventory((h/"model.ldr").read_text().splitlines()).items():
            writer.writerow([*pair,n])
    host=audit(h,table,h,h)
    hashes=json.loads((s/"renders.json").read_bytes())
    for name,value in hashes.items():
        require(digest((s/name).read_bytes())==value.lower(),"stale "+name)
    require((s/"checked.txt").read_text().strip()==hashes["scene.obj"],"stale scan")
    counts=inventory(data.decode().splitlines())
    require(counts==Counter({(p["file"],int(p["color"])):int(p["quantity"]) for p in read(root/(key+".csv"))}),
            "inventory mismatch")
    cad=Counter()
    for r in read(s/"parts.csv"):
        cad[r["Part ID"],int(r["Color Code"])]+=int(r["Quantity"])
    require(counts==cad and counts.total()==row["pieces"],"LeoCAD mismatch")
    files=[line.split()[-1] for line in data.decode().splitlines() if line.startswith("1 ")]
    flags=[dict(parts=[files[int(r[k])] for k in ("group_a","group_b")],crossings=int(r["crossings"]))
           for r in read(s/"mesh-pairs.csv") if int(r["crossings"])]
    checks=dict(host=host,scene_sha256=row["sha256"],pieces=counts.total(),variants=len(counts),
                scene_flags=flags,release="unverified",physical="untested")
    (root/"audit.json").write_text(json.dumps(checks,indent=2))
    with ZipFile(root/"study.zip","w",ZIP_DEFLATED) as z:
        for name in ["results.json","audit.json","scene/model.ldr","scene/hero.png","scene/parts.csv",
                     "scene/mesh-pairs.csv","host/candidate-interfaces.csv","host/candidate-costs.csv"]:
            z.write(root/name,name)
        for k in study["config"]["models"]:
            for ext in [".ldr",".csv",".png"]:
                z.write(root/(k+ext),k+ext)
    with ZipFile(root/"study.zip") as z:
        require(z.testzip() is None,"archive mismatch")
    print(checks)


if __name__=="__main__":
    verify(Path(sys.argv[1]))
