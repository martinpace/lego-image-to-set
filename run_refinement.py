import csv,json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image

from assembly import geometry,inventory
from fidelity_study import render,measure,TAGS,PROPS,Library,meshes
from fidelity_review import review
from refinement import proposals,search
from refine_ranch import host,layout
from resources import account,prices
from scale_study import layouts
from scene import digest,require


def build(source,prior,view,supplement):
    old=json.loads((prior/"results.json").read_bytes())
    cfg=old["config"]
    plan=json.loads(view.read_bytes())
    baseline=old["results"]["40-16-FFF"]
    photo=np.asarray(Image.open(source).convert("RGB"))
    require(digest(source.read_bytes())==cfg["image_sha256"] and
            digest(supplement.read_bytes())==plan["animal"],"reference or animal mismatch")
    library=Path("C:/Program Files/LeoCAD/library.bin")
    for file in ("fidelity.py","fidelity_study.py","special_mesh.py","PhotoDepth.cs","depth.ps1",library):
        require(digest(Path(file).read_bytes())==old["inputs"][Path(file).name],"refresh benchmark")
    snapshot=Path("barracks-us-20261228.csv")
    files=[prior/"results.json",view,supplement,snapshot,Path(__file__)]+[
        Path(name+".py") for name in ("refine_ranch","refinement","assembly","scale_study","timber","engineering","spans")]
    inputs={file.name:digest(file.read_bytes()) for file in files}
    out=Path("build/refinement")/digest(json.dumps(inputs).encode())[:16]
    out.mkdir(parents=True,exist_ok=True)
    print(out,flush=True)
    lib=Library(library)
    bounds,shape=geometry(lib),meshes(lib)
    table=prices(snapshot)
    results={}
    nominal=str(cfg["focals"][0])
    def evaluate(key,state):
        base,audit=host(state)
        lines=base.decode().splitlines()
        _,groups=layouts(lines,layout(plan,state),40,16,supplement.read_text(),bounds,
                         {m["name"]:[] for m in plan["modules"]})
        placements={}
        for variants in groups:
            name,box,parts=variants[0]
            placements[name]=box
            lines.extend(["0 STEP",*parts])
        data=("\n".join(lines)+"\n").encode()
        if key=="baseline":
            require(digest(data)==baseline["sha256"],"baseline mismatch")
        bom=inventory(lines)
        row=dict(id=key,state=state,host=audit,placements=placements,sha256=digest(data),
                 views={},**account(bom,table))
        with TemporaryDirectory(dir=out) as tmp:
            for focal,rgb,ids,cover,parts in render(cfg,data,40,16,shape,Path(tmp)):
                metrics=measure(cfg,TAGS,ids,cover,rgb,photo,PROPS)
                row["views"][str(focal)]=metrics
                if key=="baseline":
                    require(metrics==baseline["views"][str(focal)],"metric drift")
                if str(focal)==nominal:
                    edges=(parts!=np.roll(parts,1,0))|(parts!=np.roll(parts,1,1))
                    image=rgb.copy()
                    image[edges]=(image[edges]*.62).astype(np.uint8)
                    Image.fromarray(np.dstack([image,(ids!=0).astype(np.uint8)*255])).save(out/(key+".png"))
        (out/(key+".ldr")).write_bytes(data)
        (out/(key+"-host.ldr")).write_bytes(base)
        row["host_sha256"]=digest(base)
        with (out/(key+".csv")).open("w",newline="") as f:
            writer=csv.writer(f)
            writer.writerow(["file","color","quantity"])
            for pair,n in sorted(bom.items()):
                writer.writerow([*pair,n])
        results[key]=row
        print(key,state,row["pieces"],[round(v["loss"],5) for v in row["views"].values()],flush=True)
        return row
    initial=dict(drop=0,recess=False,light=False,windows=0,casks=0,horse=0,lamp=False)
    winner,history=search(initial,evaluate,lambda s,r:proposals(s,r["views"][nominal],cfg))
    lib.zip.close()
    cfg["models"]={"baseline":"Compact"}
    for trial in history:
        if trial["status"]=="accepted":
            cfg["models"][trial["id"]]=trial["id"]
    doc=dict(inputs=inputs,config=cfg,results=results,history=history,winner=winner["id"])
    (out/"results.json").write_text(json.dumps(doc,indent=2))
    review(out,source)
    print("Selected",winner["id"])
    return out
