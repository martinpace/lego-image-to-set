"""Read-only benchmark harness for the frozen Phase 12 compiler."""
import json
from pathlib import Path
from zipfile import ZipFile
import hashlib

def load(name):
    return json.loads(Path(name).read_bytes())

def freeze():
    pins=load("phase13-freeze.json")
    changed=[n for n,h in pins.items() if hashlib.sha256(Path(n).read_bytes()).hexdigest()!=h]
    if changed:raise RuntimeError(changed)
    return len(pins)

def run():
    before=freeze()
    from composition import compose,ROOT
    from scene import compile_scene,require,digest
    from scene_review import render
    import vehicle
    from PIL import Image
    import numpy as np
    from pypdf import PdfReader
    out=Path("build/phase13")
    out.mkdir(exist_ok=True,parents=True)
    result=dict(frozen=before,full_scene=False)
    for label,name,expected in [("photo","brief","scale"),("dispatch","dispatch","unsupported recipe")]:
        try:compose(load("friends13-"+name+".json"))
        except ValueError as e:
            require(str(e)==expected,"unexpected outcome")
            result[label]=str(e)
        else:raise RuntimeError("baseline changed")
    cfg=load("friends13.json")
    src=Path.home()/"Downloads/friends_and_car.webp"
    photo=src.read_bytes()
    notes=["Blue open car in side view. Front end cropped at right.",
           "Cap, dark jeans, bent leg and hanging camera. One arm across a friend.",
           "Dark hair and pale skirt. Raised seat inferred from leg position.",
           "Light hair and sunglasses. Appears seated on the car.",
           "Hat, blue jacket and light trousers. Leaning with ankles crossed."]
    subjects=[]
    for (n,k,b,r,_),note in zip(cfg["roles"],notes,strict=True):
        subjects.append(dict(id=n,kind=k,box=b,relation=r,importance=5,confidence="high" if n=="car" else "medium",
            evidence=note,first=0,plan=[0,0,40,10] if n=="car" else None,pieces=None,
            strategy="Observation only. No accepted construction."))
    for n,b in [("rear",[189,356,296,455]),("front",[663,358,774,465])]:
        subjects.append(dict(id=n,kind="wheel",box=b,relation="part of car",importance=4,confidence="medium",
                    evidence="Estimated outer tire boundary",first=0,plan=None,pieces=None,strategy="Ellipse probe"))
    scene=compile_scene(dict(version=1,image_sha256=cfg["image_sha256"],frame=cfg["frame"],
          review="Manual observations. The 40-stud car span is hypothetical.",basis=[19,800,40],
          scopes=["Reference"],subjects=subjects),photo)
    (out/"review.html").write_text(render(scene,photo),encoding="utf8")
    (out/"observations.json").write_text(json.dumps(scene,indent=2))
    rgb=np.asarray(Image.open(src).convert("RGB"))
    fits=[vehicle.wheel_fit(rgb,v["box"]) for v in subjects[-2:]]
    result["fits"]=fits
    result["spacing_ratio"]=float(np.linalg.norm(np.subtract(*[f["center"] for f in fits]))/np.mean([f["diameter"] for f in fits]))
    try:result["recognizer"]=vehicle.recognize(scene,image=rgb)
    except ValueError as e:result["recognizer"]=str(e)
    control=load("friends13-control.json")
    m,r=compose(control)
    pose_probe=load("friends13-dispatch.json")
    pose_probe["objects"]=pose_probe["objects"][1:]
    posed,_=compose(pose_probe)
    result["ignored_seating_fields"]=posed.data()==m.data()
    require(result["ignored_seating_fields"],"pose behavior changed")
    unanchored=[dict(s,plan=None) for s in subjects[:5]]
    try:
        compile_scene(dict(version=1,image_sha256=cfg["image_sha256"],frame=cfg["frame"],
            review="Scale isolation",basis=[19,800,40],scopes=["Reference"],subjects=unanchored),photo)
    except ValueError as e:result["corrected_scale_without_house"]=str(e)
    outdir=ROOT/r["model"][:16]
    audit=load(outdir/"report.json")
    with ZipFile(outdir/"draft.zip") as z:
        require(z.read("model.ldr")==m.data(),"control geometry")
        for f,h in json.loads(z.read("manifest.json")).items():require(digest(z.read(f))==h,"package")
    require([m.anchors[n][0] for n in control["cast"]]==[18,22,26,30],"order")
    result["control"]={k:audit[k] for k in ("model","pieces","steps","variants","supply","internal_pairs","path_hits","between_subjects","release")}
    result["control"]["pages"]=len(PdfReader(outdir/"assembly.pdf").pages)
    for name,pin in [("backyard","24be1b742c78bc82"),("courtyard","6524bb0d4217bec5")]:
        _,r=compose(load(name+"12.json"))
        require(r["model"]==load(ROOT/pin/"report.json")["model"],"regression")
        result[name]=r["model"]
    require(freeze()==before,"freeze")
    (out/"results.json").write_text(json.dumps(result,indent=2))
    print(result)

if __name__=="__main__":run()
