"""External scoring only. No generation hooks or geometry edits."""
from pathlib import Path
from zipfile import ZipFile
from itertools import product
from copy import deepcopy
import json,hashlib

OUT=Path("build/phase15")
def load(path):return json.loads(Path(path).read_bytes())
def check():
    pins=load("phase15-freeze.json")
    with ZipFile(OUT/"baseline.zip") as archive:
        for name,h in pins.items():
            data=Path(name).read_bytes()
            if hashlib.sha256(data).hexdigest()!=h or data!=archive.read(name):raise RuntimeError(name)
    return len(pins)

def run():
    result=dict(frozen=check())
    from composition import compose,ROOT
    from scene import digest,require
    from scene_review import render
    from vehicle import wheel_fit,recognize
    from PIL import Image
    import numpy as np
    from pypdf import PdfReader
    brief=load("race15-brief.json")
    obs=load(brief["observations"])
    src=Path.home()/"Downloads"/brief["reference"]
    raw=src.read_bytes()
    require(digest(raw)==obs["image_sha256"],"wrong image")
    img=Image.open(src).convert("RGB")
    require(list(img.size)==obs["frame"],"frame")
    pixels=np.asarray(img)
    subjects={}
    def add(n,k,b,note):
        subjects[n]=dict(kind=k,box=b,first=0,confidence="medium",importance=5,evidence=note,
            plan=[0,0,30,14] if n=="racecar" else None,relation="" if n=="racecar" else "Associated with racecar",strategy="Manual region",pieces=None,source="observation",
            projected_width=round((b[2]-b[0])*30/681,1),region_rgb=list(img.crop(b).resize((1,1)).getpixel((0,0))))
    for (n,k,b,_,_),note in zip(obs["roles"],["Closed race car in a front three-quarter view.",
        "Light hair, yellow suit. Lower body occluded. Hand near car.",
        "Dark hair, yellow suit. Hand on hip. Lower legs partly occluded."],strict=True):add(n,k,b,note)
    for wheel in ("rear","front"):add(wheel,"wheel",brief["vehicle"][wheel],"Assisted visible tire extent")
    add("wing","aero",[224,245,509,309],"Raised rear wing")
    add("glass","canopy",[370,280,722,437],"Enclosed cockpit")
    add("number","marking",[605,431,693,478],"Green and white 57 panel")
    scene=dict(subjects=subjects,frame=obs["frame"],basis=[224,905,30],
        review="Observation only. Illustrative scale. No race-car model was generated.",
        scopes=[dict(name="Observed",included=list(subjects),omitted={},bounds=[0,0,30,14],pieces=None)])
    (OUT/"review.html").write_text(render(scene,raw),encoding="utf8")
    (OUT/"annotations.json").write_text(json.dumps(scene,indent=2))
    fits=[wheel_fit(pixels,brief["vehicle"][n]) for n in ("rear","front")]
    dx,dy=np.subtract(fits[1]["center"],fits[0]["center"])
    result.update(fits=fits,dx=dx,dy=dy,mean_diameter=sum(v["diameter"] for v in fits)/2)
    trials=[]
    for rear,front,proj in product((-6,0,6),(-6,0,6),(.45,.8,1)):
        case=deepcopy(brief)
        for n,pad in [("rear",rear),("front",front)]:
            case["vehicle"][n]=[v+pad*s for v,s in zip(brief["vehicle"][n],(-1,-1,1,1))]
        case["vehicle"]["projection"]=proj
        try:compose(case)
        except ValueError as e:outcome=str(e)
        else:outcome="generated"
        trials.append([rear,front,proj,outcome])
    result["trials"]=trials
    require(all(t[-1]!="generated" for t in trials),"re-evaluate coverage")
    result["oblique"]=recognize(scene,image=np.asarray(img.convert("L")),projection=.45)
    control=load("pose15-brief.json")
    m,r=compose(control)
    folder=ROOT/r["model"][:16]
    report=load(folder/"report.json")
    with ZipFile(folder/"draft.zip") as z:
        require(z.read("model.ldr")==m.data(),"control model")
        for f,h in json.loads(z.read("manifest.json")).items():require(digest(z.read(f))==h,f)
    control["objects"][0]["style"]=brief["objects"][0]["style"]
    alternative,_=compose(control)
    result["style_unchanged"]=alternative.data()==m.data()
    result["control"]={k:report[k] for k in ("poses","model","pieces","variants","steps","rotation_contacts","between_subjects","preassembled_hits","internal_pairs","path_hits","supply","release")}
    result["control"]["pages"]=len(PdfReader(folder/"assembly.pdf").pages)
    for name,folder in [("backyard12","24be1b742c78bc82"),("courtyard12","6524bb0d4217bec5"),("friends14","7b3d731bd659af7c")]:
        _,r=compose(load(name+".json"))
        require(r["model"]==load(ROOT/folder/"report.json")["model"],"regression")
        result[name]=r["model"]
    require(check()==result["frozen"],"freeze")
    (OUT/"results.json").write_text(json.dumps(result,indent=2))
    print(result["control"],result["oblique"]["front"],result["style_unchanged"])

if __name__=="__main__":run()
