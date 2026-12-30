"""Controlled design axes over two reviewed Phase 8 assemblies."""
import json,subprocess
from pathlib import Path
from itertools import product
from unified import placements,stages,verify,ROOT
from scene import digest,require
from connectors import Pose
from coupe import generate,encode,Library,bounds_fn
from parts_engine import optimize,substitutions,evidence,mesh
from functools import lru_cache

OUT=Path("build/concepts")
SEEDS={"coupe":"59a65c5e6582c5fd9f188da58d4152962328f578728689394ca47eab564335d1",
       "ranch":"e8d73d3ccae310adb4ab0b812630b32e1aac8b28204f635ad3a2d3a0b4f526f0"}

@lru_cache(None)
def seed(family):
    path=ROOT/"revisions"/SEEDS[family]
    verify(path)
    return (path/"model.ldr").read_bytes()

def coupe(style,bounds,db):
    ev=json.loads(Path("build/vehicle/50c086181405474c/study.json").read_bytes())
    low,roof,people,report=generate(30,ev,bounds,**style)
    raw=encode(low+roof).replace(b"0 Patrol carrier study",b"0 Road coupe")
    packed,_=optimize(raw,db)
    ready,changes=substitutions(packed,db)
    require(b"1 47 0 -128 260" in ready and b"15068.dat" in ready,"glazing")
    if not any(style.values()):require(ready==seed("coupe"),"baseline drift")
    return ready,report

def ranch(style):
    result=[]
    for i,g in enumerate(stages(seed("ranch")),1):
        out=[]
        for line in g:
            p=Pose.parse(line)
            if i==127:
                p=p.move((style["horse"],0,style.get("approach",0)))
            if i==124:
                p=p.move((style["casks"],0,0))
            if i==125 and style.get("lamp") and p.origin[0]==-170 and p.origin[1]<-152:
                if p.origin[1]==-160:
                    out.append(Pose("3005.dat",70,(-170,-176,350)).line())
                p=p.move((0,-24,0))
                line=p.line()
            if style["posts"] and p.file=="3003.dat" and abs(p.origin[0])==140 and p.origin[2]==300:
                p=Pose(p.file,19,p.origin,p.matrix)
            out.append(p.line() if i in (124,127) or p.color!=int(line.split()[1]) else line)
        result.append("\n".join(out)+"\n")
    data=("0 Vignette\n"+"0 STEP\n".join(result)).encode()
    if not any(style.values()):require(placements(data)==placements(seed("ranch")),"baseline drift")
    return data,dict(modules="rigid translation",posts="tan" if style["posts"] else "dark tan")

def variants():
    lib=Library("C:/Program Files/LeoCAD/library.bin")
    try:
        b=bounds_fn(lib)
        db=evidence()
        for name,axes in [("coupe",dict(taper=[False,True],lamps=[False,True],fastback=[False,True],carbon=[False,True])),
                          ("ranch",dict(horse=[0,-40],casks=[0,40],posts=[False,True]))]:
            for vals in product(*axes.values()):
                style=dict(zip(axes,vals))
                data,report=coupe(style,b,db) if name=="coupe" else ranch(style)
                yield name,style,data,report
    finally:lib.zip.close()
