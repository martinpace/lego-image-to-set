"""External evaluation only. Run after the frozen vehicle and CAD review commands."""
import hashlib,json
from pathlib import Path
from zipfile import ZipFile
from collections import Counter
from copy import deepcopy
from itertools import product

OUT=Path("build/phase17")
LEGACY=Path("build/vehicle/8ecafa63b5df032d")
def load(p):return json.loads(Path(p).read_bytes())
def freeze():
    pins=load("phase17-freeze.json")
    with ZipFile(OUT/"baseline.zip") as z:
        for name,h in pins.items():
            data=Path(name).read_bytes()
            if hashlib.sha256(data).hexdigest()!=h or z.read(name)!=data:raise RuntimeError(name)
    return len(pins)

def reject(fn):
    try:fn()
    except ValueError as e:return str(e)
    raise AssertionError("unexpected acceptance")

def run():
    results={"files":freeze()}
    from scene import digest,require,compile_scene
    from composition import compose
    from vehicle import recognize
    from vehicle_scene import profile
    from vehicle_study import generate,encode,Library,bounds_fn
    from PIL import Image
    import numpy as np
    doc=load("truck17-brief.json")
    src=Path.home()/"Downloads"/doc["reference"]
    photo=src.read_bytes()
    scene=compile_scene(load("truck17-scene.json"),photo)
    require(scene==load(LEGACY/"observations.json"),"legacy scene")
    results["primary"]=reject(lambda:compose(doc))
    require(results["primary"]=="unsupported body","unexpected rejection")
    # Isolate the existing oblique profile without generating substitute CAD.
    probe=deepcopy(doc)
    probe["vehicle"]["body"]="gt"
    results["profile_only"]=reject(lambda:profile(probe))
    empty=load("race16.json")
    empty.update(objects=empty["objects"][:1],relations=[],observations="cast17-control.json")
    empty["required"]=["closed","wing","contrast","number"]
    results["empty_cast_gt"]=reject(lambda:compose(empty))
    require(results["empty_cast_gt"]=="driver placement","empty cast probe")
    im=np.asarray(Image.open(src).convert("L"))
    study=load(LEGACY/"study.json")
    a=recognize(scene,image=im)
    require(a["wheel_fits"]==study["wheel_fits"],"wheel drift")
    results["wheels"]=a
    trials=[]
    for rear,front in product((-4,0,4),repeat=2):
        copy=deepcopy(scene)
        for name,pad in (("rear",rear),("front",front)):
            row=copy["subjects"][name]
            row["box"]=[v+pad*s for v,s in zip(row["box"],(-1,-1,1,1))]
        try:
            f=recognize(copy,image=im)
            trials.append([rear,front,f["front"],f["choices"][0]["length"]])
        except ValueError as e:trials.append([rear,front,str(e),None])
    results["sensitivity"]=trials
    reduced=dict(scene,subjects={k:v for k,v in scene["subjects"].items() if v["kind"]=="wheel"})
    stripped=recognize(reduced,image=im)
    lib=Library("C:/Program Files/LeoCAD/library.bin")
    try:
        steps,_,_=generate(stripped["choices"][0]["length"],stripped["features"],bounds_fn(lib))
        results["wheels_only_identical"]=encode(steps)==(LEGACY/"model.ldr").read_bytes()
    finally:lib.zip.close()
    results["control"]=load(LEGACY/"audit.json")
    require(results["control"]["model"]==digest((LEGACY/"model.ldr").read_bytes()),"control drift")
    for name,folder in [("backyard12","24be1b742c78bc82"),("courtyard12","6524bb0d4217bec5"),("friends14","7b3d731bd659af7c"),("race16","ed69831d73773f33")]:
        m,r=compose(load(name+".json"))
        require(m.data()==(Path("build/composition")/folder/"model.ldr").read_bytes(),"regression "+name)
        results[name]=r["model"]
    require(freeze()==results["files"],"freeze")
    (OUT/"results.json").write_text(json.dumps(results,indent=2))
    print(results["profile_only"],results["empty_cast_gt"],results["wheels_only_identical"],trials)

if __name__=="__main__":run()
