"""Project original flat ranch revisions without changing their geometry."""
import json
from pathlib import Path
import re
import subprocess
from functools import lru_cache
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image
from fidelity import project,measure
from special_mesh import Library
from scene import digest,require

TAGS="empty structure door single bank skull stairs horse barrels wheel lamp roof siding post".split()
PROPS={"horse","barrels","wheel","lamp"}


def classify(r,d,extras):
    c=int(r[1])
    x,y,z=map(float,r[2:5])
    p=r[-1].split(".")[0]
    if extras:
        if p in ("10509p02","4491b"):return "horse"
        if p=="2489":return "barrels"
        if p=="4489a":return "wheel"
        if p in ("6141","3062b","4589"):return "lamp"
    else:
        if c==40 and z>=d-30:return "single" if x>0 else "bank"
        if c==15:return "skull"
        if z>d+160 and y>=-32:return "stairs"
        if z==d-30 and abs(x)<=20 and -176<=y<=-56:return "door"
        if z==d+140 and abs(x)==140 and p=="3003":return "post"
        if c==19 and z==d-20 and y>=-200:return "siding"
        if p=="3298" and z>0:return "roof"
    return "structure"


def meshes(lib):
    palette={int(i):[int(h[j:j+2],16) for j in (0,2,4)] for i,h in re.findall(
        r"CODE\s+(\d+)\s+VALUE\s+#(\w{6})",lib.zip.read("ldraw/LDConfig.ldr").decode())}
    @lru_cache(None)
    def shape(file,color):
        faces=[]
        paints=[]
        for c,v in lib.faces(lib.lines(file),color):
            for i in range(1,len(v)-1):
                faces.append(v[[0,i,i+1]])
                paints.append(palette[c])
        return np.array(faces),np.array(paints)
    return shape


def tagged(data,d,shape):
    steps=data.decode().split("0 STEP")
    for i,step in enumerate(steps):
        for line in step.splitlines():
            r=line.split()
            if not r or r[0]=="0":continue
            require(r[0]=="1" and len(r)==15,"flat LDraw only")
            tag=TAGS.index(classify(r,d,i>=len(steps)-3))
            tri,paint=shape(r[-1],int(r[1]))
            world=tri@np.array(r[5:14],float).reshape(3,3).T+np.array(r[2:5],float)
            pts=(world-[0,-32,d])*[-.05,-.05,.05]
            norm=np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0])
            norm/=np.maximum(1e-8,np.linalg.norm(norm,axis=1))[:,None]
            light=.66+.34*np.abs(norm@np.array([-.32,.65,.68]))
            color=(paint*light[:,None]).astype(np.int32)@np.array([1,256,65536])
            yield tag,color,pts


def render(cfg,data,w,d,shape,tmp):
    width,height=cfg["frame"]
    for focal in cfg["focals"]:
        with (tmp/f"{focal}.bin").open("wb") as f:
            np.array([width,height],"<i4").tofile(f)
            for index,(tag,color,pts) in enumerate(tagged(data,d*10,shape),1):
                a=np.empty((len(pts),11),"<f4")
                a.view("<i4")[:,0]=tag+32*index
                a.view("<i4")[:,1]=color
                a[:,2:]=project(pts,cfg["wall"],cfg["vanishing"],focal,w).reshape(-1,9)
                f.write(a.tobytes())
    subprocess.run(["pwsh","-NoProfile","-File","depth.ps1",str(tmp)],check=True)
    n=width*height
    for focal in cfg["focals"]:
        data=(tmp/f"{focal}.bin.raw").read_bytes()
        rgb=np.frombuffer(data,np.uint8,count=3*n).reshape(height,width,3)
        ids,cover,parts=np.frombuffer(data,"<i4",offset=3*n).reshape(3,height,width)
        yield focal,rgb,ids,cover,parts


def build(source,view,prior):
    cfg=json.loads(view.read_bytes())
    study=json.loads((prior/"study.json").read_bytes())
    photo=source.read_bytes()
    require(digest(photo)==cfg["image_sha256"],"wrong reference")
    original=np.asarray(Image.open(source).convert("RGB"))
    require(list(original.shape[:2][::-1])==cfg["frame"],"frame mismatch")
    library=Path("C:/Program Files/LeoCAD/library.bin")
    lib=Library(library)
    shape=meshes(lib)
    inputs={p.name:digest(p.read_bytes()) for p in [view,prior/"study.json",library,Path(__file__),
            Path("fidelity.py"),Path("PhotoDepth.cs"),Path("special_mesh.py"),Path("depth.ps1")]}
    out=Path("build/fidelity")/digest(json.dumps(inputs).encode())[:16]
    out.mkdir(parents=True,exist_ok=True)
    results={}
    for k in cfg["models"]:
        row,=[v for v in study["candidates"] if v["id"]==k]
        data=(prior/(k+".ldr")).read_bytes()
        require(digest(data)==row["sha256"],"stale model")
        results[k]=dict(sha256=digest(data),pieces=row["pieces"],views={})
        with TemporaryDirectory(dir=out) as folder:
            for focal,rgb,ids,cover,parts in render(cfg,data,row["wall"],row["shell"],shape,Path(folder)):
                metrics=measure(cfg,TAGS,ids,cover,rgb,original,PROPS)
                results[k]["views"][str(focal)]=metrics
                if focal==cfg["focals"][0]:
                    edges=(parts!=np.roll(parts,1,0)) | (parts!=np.roll(parts,1,1))
                    display=rgb.copy()
                    display[edges]=(display[edges]*.62).astype(np.uint8)
                    Image.fromarray(np.dstack((display,(ids!=0).astype(np.uint8)*255))).save(out/(k+".png"))
                print(k,focal,round(metrics["loss"],4),round(metrics["roof_pixels"],1),flush=True)
    lib.zip.close()
    (out/"results.json").write_text(json.dumps(dict(inputs=inputs,config=cfg,results=results),indent=2))
    print(out)
    from fidelity_review import review
    review(out,source)
    return out
