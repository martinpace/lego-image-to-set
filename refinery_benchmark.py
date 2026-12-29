"""Reproducible second real-image benchmark plus a distinct window control."""
import argparse,csv,json,zipfile,hashlib
from pathlib import Path
from copy import deepcopy
from reference import build_reference
from facades import radial
from radial import compose
from window_control import control
from engineering import export,parse,validate
from audit_v3 import audit,catalog,require
from supply_v3 import source

view=Path("refinery-view.json")
def interfaces(d):
    with (d/"modules.csv").open() as f:rows=list(csv.DictReader(f))
    groups=parse((d/"model.ldr").read_bytes())
    labels={}
    solids=set()
    index=0
    for parts,row in zip(groups,rows,strict=True):
        require(int(row["quantity"])==len(parts),"module size")
        for p in parts:
            index+=1
            labels[index]=row["module"].split(" / ")[0]
            solids.update((x,z,p.level) for x,z in p.cells())
    totals={}
    for i,j,count in validate(groups)["contacts"]:
        if labels[i]!=labels[j]:
            key=tuple(sorted((labels[i],labels[j])))
            totals[key]=totals.get(key,0)+count
    with (d/"interfaces.csv").open("w",newline="") as f:
        csv.writer(f).writerows([["module_a","module_b","stud_contacts"]]+[[*k,v] for k,v in sorted(totals.items())])
    for pod in {v for v in labels.values() if "pod" in v}:
        for other in ("Shoulders","Cross bonds"):
            require(totals.get(tuple(sorted((pod,other))),0)>0,"pod interface missing")
    flipped={(-x-1,z,h) for x,z,h in solids}
    return dict(module_pairs=len(totals),mirror_unmatched=len(solids-flipped),occupied_layer_cells=len(solids))
def sensitivity(image):
    from PIL import Image
    rows=[]
    cfg=json.loads(view.read_text())
    with Image.open(image) as im:
        for dx,dy in [(0,0),(-2,0),(2,0),(0,-2),(0,2)]:
            v=deepcopy(cfg)
            v["shaft"]=[a+b for a,b in zip(cfg["shaft"],[dx,dy,dx,dy])]
            for a in v["arms"]:
                for p in a["pods"]+a.get("strip",[]):
                    if p:p[0]+=dx;p[1]+=dy
            r=radial(im,v)
            p=r["parameters"]
            rows.append([dx,dy,p["courses"],len(p["windows"]),sum(sum(a["pods"]) for a in p["arms"]),
                         *[a["vents"] for a in p["arms"]]])
    return rows

def fixture():
    evidence=control()
    raw,_=compose(**evidence["parameters"])
    d=Path("build/supports")/hashlib.sha256(raw).hexdigest()[:16]
    export(raw,d,catalog().values(),source.name)
    (d/"model.ldr").write_bytes(raw)
    (d/"features.json").write_text(json.dumps(dict(evidence,family="radial",synthetic=True),indent=2))
    print("Synthetic window control",d)
    return d

def main(image,pack):
    require(hashlib.sha256(image.read_bytes()).hexdigest()=="4cc39e97ca8b6b92fddec44c6d68c2737e0b5e481c8dde0571b0c711a2fb19ea","benchmark source mismatch")
    actual=build_reference(image,view,source)
    test=fixture()
    rows=sensitivity(image)
    print(rows)
    with (actual/"sensitivity.csv").open("w",newline="") as f:
        csv.writer(f).writerows([["dx","dy","courses","window_rows","pods","front_vents","right_vents","rear_vents","left_vents"]]+rows)
    if not pack:return
    items={}
    for label,d in [("refinery",actual),("window-control",test)]:
        result=audit(d,catalog(),d,d)
        if d==actual:result.update(interfaces(d))
        info=json.loads((d/"validation.json").read_text())
        require(result["listed_cents"]==info["historical_estimate"]["subtotal_cents"],"snapshot mismatch")
        require(result["fittings"]==(4 if d==test else 0),"window discrepancy")
        require(hashlib.sha256((d/"plan.png").read_bytes()).hexdigest()==json.loads((d/"renders.json").read_text())["plan.png"].lower(),"plan mismatch")
        print(label,result)
        (d/"audit.json").write_text(json.dumps(result,indent=2))
        for name in "model.ldr hero.png plan.png features.json steps.csv inventory.csv candidate-costs.csv validation.json audit.json spans.json candidate-interfaces.csv parts.csv renders.json".split():
            items[label+"/"+name]=d/name
    for name in ("modules.csv","sensitivity.csv","interfaces.csv"):items["refinery/"+name]=actual/name
    for p in (view,source,Path("REFINERY.md")):items[p.name]=p
    out=Path("build/refinery-benchmark.zip")
    with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
        for name,p in items.items():z.write(p,name)
    with zipfile.ZipFile(out) as z:require(z.testzip() is None and set(z.namelist())==set(items),"archive")
    print(len(items),"verified files")

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("image",type=Path)
    parser.add_argument("--pack",action="store_true")
    a=parser.parse_args()
    main(a.image,a.pack)
