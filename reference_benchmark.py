"""Rebuild the three scales, bind prior local CAD exports and package the evidence."""
from pathlib import Path
import argparse,json,csv,zipfile,hashlib
from reference import build_reference
from audit_v3 import audit,catalog,require
from supply_v3 import source

def scales(image):
    template=Path("brenodi-view.json")
    for width in (12,16,20):
        view=template
        if width!=16:
            view=Path("build")/f"view-{width}.json"
            view.parent.mkdir(exist_ok=True)
            view.write_text(json.dumps(dict(json.loads(template.read_text()),width=width)))
        yield width,build_reference(image,view,source),view

def pack(image):
    items={}
    records=[]
    for width,d,view in scales(image):
        result=audit(d,catalog(),d,d)
        feature=json.loads((d/"features.json").read_text())
        validation=json.loads((d/"validation.json").read_text())
        require(feature["model_sha256"]==result["sha256"].lower(),"model changed")
        require(feature["image_sha256"]=="cc96ab70e3907fdb7513b364303da21fb998090265291c9df74d20f60ad49d21","wrong reference")
        require(result["listed_cents"]==validation["historical_estimate"]["subtotal_cents"],"quote mismatch")
        with (d/"modules.csv").open() as f:modules=list(csv.DictReader(f))
        require(len(modules)==result["steps"] and sum(int(m["quantity"]) for m in modules)==result["pieces"],"module mismatch")
        (d/"audit.json").write_text(json.dumps(result,indent=2))
        p=feature["selected"]
        records.append([width,p["courses"],p["bays"],p["braces"],p["opening"],result["pieces"],
                        result["steps"],result["partial_bearings"],result["listed_cents"],result["sha256"]])
        items[f"{width}/view.json"]=view
        for name in "model.ldr hero.png modules.csv features.json steps.csv inventory.csv candidate-costs.csv validation.json spans.json audit.json candidate-interfaces.csv renders.json parts.csv".split():
            items[f"{width}/{name}"]=d/name
    out=Path("build/hall-comparison.csv")
    with out.open("w",newline="") as f:
        csv.writer(f).writerows([["width","courses","bays","brace_pairs","opening","pieces","steps","partial","USD_cents","sha256"]]+records)
    for p in (out,source,Path("REFERENCE.md"),Path("calibrate.html")):items[p.name]=p
    archive=Path("build/reference-halls.zip")
    with zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED) as z:
        for name,path in items.items():z.write(path,name)
    with zipfile.ZipFile(archive) as z:
        require(z.testzip() is None and set(z.namelist())==set(items),"archive")
        print(len(items),"verified members")

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("image",type=Path)
    parser.add_argument("--pack",action="store_true")
    args=parser.parse_args()
    if args.pack:pack(args.image)
    else:list(scales(args.image))
