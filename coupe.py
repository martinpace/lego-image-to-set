"""Photograph-driven low body family. Coordinates in studs and plate heights."""
from pathlib import Path
import json,csv,sys
from PIL import Image
import numpy as np
from vehicle import Hull,check,B,G,D,X,Port,Pose,rotation,recognize,require
from vehicle_study import Library,bounds_fn,encode,gauge,radial_gap,inventory,digest
from motion_report import read
from road_probe import fixture,pairs

O=25
ROOT=Path("build/vehicle")

def paint_match(samples):
    palette={25:(240,112,15),4:(195,35,28),14:(250,202,20),1:(12,78,157),0:(24,24,24)}
    center=np.median(samples,axis=0)
    return min(palette,key=lambda c:np.linalg.norm(center-palette[c]))

def shaft_options(bounds,half_width,spacers,hub):
    """Screen a through-shaft for engagement measured from the inboard hub face."""
    start=half_width+1+sum(spacers)
    trials=[]
    for part in ("3706","44294","3707","3737","3708","50451"):
        reach=float(bounds(Pose(part+".dat",B,(0,0,0)))[1,0])
        engagement=reach-start
        trials.append(dict(part=part,reach=reach,engagement=engagement,
                           accepted=.9*hub<=engagement<=hub))
    require(any(t["accepted"] for t in trials),"no flush axle reaches the hub")
    return trials

def measure(source,lib):
    scene=json.loads(Path("coupe.json").read_bytes())
    require(digest(source.read_bytes())==scene["image_sha256"],"reference mismatch")
    image=Image.open(source).convert("RGB")
    require(list(image.size)==scene["frame"],"frame")
    p=ROOT/"road"
    require((p/"pairs.ldr").read_bytes()==fixture(),"probe mismatch")
    hits={(int(r["group_a"]),int(r["group_b"])):int(r["crossings"]) for r in read(p/"mesh-pairs.csv")}
    choices=[]
    for i,(rim,tire) in enumerate(pairs):
        v=np.vstack([v for _,v in lib.faces(lib.lines(tire+".dat"))])
        radius=float(np.linalg.norm(v[:,:2],axis=1).max())
        choices.append(dict(rim=rim,tire=tire,radius=radius,crossings=hits[i*2+1,i*2],gap=72-22-radius))
    selected=min((v for v in choices if not v["crossings"] and v["gap"]>1),key=lambda v:v["radius"])
    evidence=recognize(scene,selected["radius"]/10,np.array(image.convert("L")),wheelbases=scene["wheelbases"],
                       projection=scene["projection"],overhang=scene["overhang"])
    rgb=[image.getpixel(tuple(pt)) for pt in scene["paint_samples"]]
    evidence.update(reference=scene,road_pairs=choices,selected=selected,rgb=rgb,paint=paint_match(rgb),
                    shaft_hits=[hits[i*3+10,i*3+8]+hits[i*3+10,i*3+9] for i in range(18)])
    return evidence

def roadgear(h,stations,selection,bounds,shaft_id):
    groups=[]
    for station in stations:
        z=20*station
        shaft=Pose(shaft_id+".dat",B,(0,-22,z))
        parts=[shaft]
        for side in (-1,1):
            matches=[p for p in h.bearings if p.origin==(50*side,-32,z)]
            require(len(matches)==1,"missing road bearing")
            port=Port("round-bore",(0,10,0),(0,0,1)).world(matches[0])
            require(check(port,Port("axle",(50*side,0,0),X).world(shaft))["aligned"],"alignment")
            face=tuple(rotation((0,1,0),-90*side).flat)
            for part,c,x in [("3713",G,71),("3713",G,91),(selection["rim"],G,101),(selection["tire"],256,101)]:
                parts.append(Pose(part+".dat",c,(side*x,-22,z),face))
            require(min(bounds(parts[-4])[:,0]*side)-60==1 and
                    18<=max(bounds(shaft)[:,0]*side)-101<=20,"stop spacing")
        groups.append(parts)
    return groups

def shell(n,paint=O,*,taper=False,lamps=False,fastback=False,carbon=False,mirror=False,inlet=False):
    require(n in (28,30,32),"unsupported length")
    h=Hull()
    a=h.add
    tail=n-10
    for z in (0,6,n-8,n-2):a("3795",B,-3,z,0)
    for z in (2,8,n-12,n-6):a("3032",B,-3,z,0)
    for z in range(0,n,2):
        if 12<=z<tail-2:
            a("3034",B,-7,z,0)
            a("3795",B,1,z,0)
        elif z==0:
            for x in (-5,3) if taper else (-6,3):
                a("3022",B,x,z,0)
                if not taper:a("3023b",B,x+2,z,0,1)
        elif z<4 or 10<=z<tail or z>=n-4:
            for x in (-7,3):a("3020",B,x,z,0)
    # Lap each floor seam along the center keel and across the outriggers.
    for x in (-3,-1,1):
        for z in (4,8,n-10,n-6):a("3003",B,x,z,1)
    for z in (6,n-8):
        for x in (-3,2):a("3700",B,x,z,1,1)
    for z in (0,2,n-4,n-2):
        if z==0:
            a("3001",B,-2,z,1)
            for x in (-4,3):a("3004",paint,x,z,1,1)
            for x in (-3,2):a("3004",B,x,z,1,1)
        else:
            a("3007",B,-4,z,1)
            for x in (-7,6):a("3004",paint,x,z,1,1)
        if taper and z==0:
            for x in (-5,4):a("3004",B,x,0,1,1)
        else:
            for x in (-6,4):a("3003",B,x,z,1)
    for z in (4,n-10):
        for x in (-3,-1,1):
            a("3795",B,x,z,4,1)
            a("2456",B,x,z,5,1)
            a("3795",paint,x,z,8,1)
        for j in range(z,z+6,2):
            a("3034",paint,-7,j,9)
            a("3795",paint,1,j,9)
    for z in (0,n-4):
        if z==0:
            if taper:
                a("3020",paint,-5,0,4)
                a("3795",paint,-1,0,4)
            else:
                for x in (-6,0):a("3795",paint,x,0,4)
            a("3034",paint,-7,2,4)
            a("3795",paint,1,2,4)
            for x in range(-5 if taper else -6,5 if taper else 6):
                a("50950",B if carbon and abs(x+.5)<1 else paint,x,0,5)
            if taper:
                for x in (-6,5):a("11477",paint,x,1,5)
            for x in (-7,-5,-3,-1,1,3,5):
                a("3004",paint,x,3,5)
                if lamps and x in (-5,3):
                    for u in (x,x+1):a("11477",47 if abs(u+.5)>4 else B,u,2,8)
                else:a("15068",47 if x in (-5,3) else B if carbon and x==-1 else paint,x,2,8)
            for x in (-7,6):a("11477",paint,x,1,5)
            continue
        for x in (-7,1):a("3032",paint,x,z,4)
        a("3020",paint,-1,z,4,1)
        for x in range(-7,7,2):
            a("3003",paint,x,z,5)
            a("3004",paint,x,z+2,5)
            a("3004",36 if abs(x+1)>2 else B,x,z+3,5)
            a("93273",paint,x,z,8,2)
            a("93273",paint,x+1,z,8,2)
    for x in range(-7,7):
        for z in (4,n-10):
            c=paint if z==4 or abs(x+.5)>3 else B
            if z!=4 and abs(x+.5)<4:
                if x%2==0:
                    a("3003",paint,x,z,10)
                    a("3004",paint,x,z+2,10)
                    a("3298",B if -2<=x<2 else paint,x,z,13,2)
                    a("3069b",B,x,z,16)
                a("50950",paint,x,z+3,10,2)
            elif z==4 and lamps and abs(x+.5) in (4.5,5.5):
                a("11477",47 if abs(x+.5)==5.5 else B,x,z,10)
                a("93273",paint,x,z+2,10)
            elif abs(x+.5)>4:
                a("50950",c,x,z,10)
                a("50950",c,x,z+3,10,2)
            else:
                c=B if carbon and abs(x+.5)<1 else c
                a("11477",c,x,z,10)
                a("93273",B if abs(x+.5)==3.5 else c,x,z+2,10)
    for z in (10,tail-2):
        for y in (1,4,7):
            a("3007",B,-4,z,y)
    for x in (-7,4):
        for j in range(10,tail):a("3622",paint,x,j,1)
        for u in range(x,x+3):
            start=10
            if u==x+1:
                a("3004",paint,u,10,4,1)
                start=12
            for j in range(start,tail,4):a("3010" if tail-j>=4 else "3004",paint,u,j,4,1)
        for z in range(10,tail,2):
            vent=tail-(2 if inlet else 4)
            for j in (z,z+1):a("3622",B if z==vent else paint,x,j,7)
            if z==(10 if mirror else 12):
                edge=-8 if x<0 else 4
                a("3020",paint,edge,z,10)
                a("15068",B,-8 if x<0 else 6,z,11)
                a("15068",paint,-6 if x<0 else 4,z,11)
                continue
            trim=B if carbon and z==vent else paint
            a("15068",trim,x,z,10,2 if z>=14 else 0)
            a("11477",B if z==vent else paint,x+2,z,10)
    # Removable black top on rear bulkhead, open side windows.
    for x in (-4,2):
        a("3003",B,x,tail-2,10)
        a("3003",B,x,tail-2,13)
    for x in (-2,0):
        a("3003",B,x,tail-2,10)
        a("3003",40,x,tail-2,13)
    for x in (-3,1):a("4079",B,x,tail-5,1)
    h.split=len(h.parts)
    a("41539",B,-4,tail-8,16)
    if fastback:
        for x in range(-4,4):
            for z in (tail-8,tail-4):a("2431",B,x,z,17,1)
        return h
    a("3035",B,-4,tail-6,17)
    for x in range(-4,4):
        a("11477",B,x,tail-8,17)
        a("2431",B,x,tail-6,18,1)
        a("11477",B,x,tail-2,17,2)
    return h

def generate(n,ev,b,**style):
    require(n>=30,"cabin needs ten studs")
    h=shell(n,ev["paint"],**style)
    report=h.audit()
    chosen=ev["selected"]
    report["shafts"]=shaft_options(b,60,[20,20],20)
    shaft=next(t["part"] for t in report["shafts"] if t["accepted"])
    groups=roadgear(h,[7,n-7],chosen,b,shaft)
    glass=Pose("7664.dat",40,(0,-128,260))
    require(all((x,10,10) in h.studs for x in range(-4,4)),"screen ledge")
    seats=[p for p in h.parts if p.file=="4079.dat"]
    require(len(seats)==2,"seat count")
    people=[p.move((s.origin[0],29.25,0)) for s in seats for p in gauge(s.origin[2]-12)]
    for i in (0,4):
        v=np.vstack([b(p) for p in people[i:i+4]])
        require(v[:,0].min()>-80 and v[:,0].max()<80 and v[:,2].min()>240 and
                v[:,2].max()<20*(n-12) and v[:,1].min()>-128,"blocked seat well")
    require(max(b(p)[1,0] for p in people[:4])<min(b(p)[0,0] for p in people[4:]),"seat overlap")
    fixed=[b(p) for p in h.parts+[glass]]
    margins=[]
    for tire in [p for p in sum(groups,[]) if p.file==chosen["tire"]+".dat"]:
        low,high=b(tire)
        margins.append(float(min(np.hypot(max(0,lo[0]-high[0]-1,low[0]-hi[0]-1),
                   max(0,radial_gap(np.array([lo,hi]),np.array(tire.origin[1:]))-chosen["radius"]))
                   for lo,hi in fixed)))
    require(min(margins)>.1,"tire clearance")
    report.update(clearance_ldu=margins,ground_mm=(chosen["radius"]-22)*.4)
    layers=[[p for p in h.layers[y] if p in h.parts[:h.split]] for y in sorted(h.layers)]
    lower=[s for s in layers if s]+groups
    roof=[[glass],h.parts[h.split:]]
    return lower,roof,people,report

def build(source):
    lib=Library("C:/Program Files/LeoCAD/library.bin")
    ev=measure(source,lib)
    for r in ev["choices"]:r["cabin_fit"]=r["length"]>=30
    ev["choices"].sort(key=lambda r:(not r["cabin_fit"],r["error"]))
    n=ev["choices"][0]["length"]
    lower,roof,people,report=generate(n,ev,bounds_fn(lib))
    lib.zip.close()
    data=encode(lower+roof)
    out=ROOT/digest(data)[:16]
    out.mkdir(exist_ok=True)
    for name,content in [("model",data),("gear",encode(lower[-2:]+[[p for step in lower for p in step if p.file=="3700.dat"]])),
                         ("cabin",encode(lower+[people])),("roof",encode(roof)),("fit",encode(lower+[people]+roof))]:
        (out/(name+".ldr")).write_bytes(content)
    bom=inventory(data.decode().splitlines())
    with (out/"inventory.csv").open("w",newline="") as f:
        w=csv.writer(f)
        w.writerow(["file","color","quantity"])
        for key,q in sorted(bom.items()):w.writerow([*key,q])
    ev["choices"][0].update(sha256=digest(data),pieces=bom.total(),variants=len(bom),**report)
    ev.update(revision=4,length=n)
    (out/"study.json").write_text(json.dumps(ev,indent=2))
    print(out,n,bom.total(),report)

if __name__=="__main__" and len(sys.argv)>1:build(Path(sys.argv[1]))
