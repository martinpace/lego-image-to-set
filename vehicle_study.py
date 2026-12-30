"""Controlled, offline generation of two-station vehicles and separate fit gauges."""
from pathlib import Path
import json
import csv
import numpy as np
from PIL import Image
from assembly import geometry,inventory
from special_mesh import Library
from scene import digest,require,compile_scene
from scene_review import render
from vehicle import vehicle,recognize,running_gear,Pose,rotation,X,B,D,G


def bounds_fn(lib):
    get=geometry(lib)
    return lambda p:get(p.line())


def gauge(z):
    # Arms down, bent legs. Float 5 LDU above floor surface for clearance testing.
    return [Pose(file+".dat",color,(0,y-2,z)) for file,color,y in
            [("73200b-f2",0,-64),("76382p00",1,-96),("3626cp01",14,-120),("40233",0,-120)]]


def radial_gap(box,axis):
    lo,hi=box
    yz=np.maximum(0,np.maximum(lo[1:]-axis,axis-hi[1:]))
    return float(np.linalg.norm(yz))


def retention(gear,bounds):
    """Check both axial stops and full hub engagement on a straight driven axle."""
    require(len(gear)==18,"two complete axle assemblies required")
    stops=[]
    for axle in (gear[:9],gear[9:]):
        shaft=axle[0]
        require(shaft.file=="50451.dat","16-stud shaft required")
        for side,group in [(-1,axle[1:5]),(1,axle[5:])]:
            require([p.file for p in group]==["3713.dat","32123.dat","4266.dat","4267.dat"],"wheel stack")
            for p in group:
                require(np.allclose(p.origin[1:],shaft.origin[1:]) and
                        np.allclose(p.R[:,2],[side,0,0]),"off axis")
            bush,half,rim,tire=group
            gap=side*bush.origin[0]-10-80
            require(0<gap<=2 and side*(half.origin[0]-bush.origin[0])==15 and
                    side*(rim.origin[0]-half.origin[0])==20 and rim.origin==tire.origin,"stop spacing")
            shaft_end=max(side*bounds(shaft)[:,0])
            margin=shaft_end-(side*rim.origin[0]+10.5)
            require(margin>0,"axle too short")
            stops.append(dict(end_play=gap,shaft_beyond_hub=float(margin)))
    return stops


def check_space(hull,gear,wells,bounds,n,extra):
    fixed=[(p,bounds(p)) for p in hull.parts+extra]
    body=np.vstack([bounds(p) for p in wells])
    low,high=body.min(0),body.max(0)
    require(all(not np.all(np.minimum(high,b)-np.maximum(low,a)>.001)
                for _,(a,b) in fixed),"blocked occupant")
    # The gauge must pass down through the opening before the roof locks it.
    require(all(not (a[1]<high[1] and all(a[j]<high[j] and b[j]>low[j] for j in (0,2)))
                for _,(a,b) in fixed if b[1]>-168),"blocked access before roof")
    tires=[]
    for tire in (p for p in gear if p.file=="4267.dat"):
        center=np.array(tire.origin)
        lo,hi=bounds(tire)
        # Full cylinder screen around the tread, including lateral clearance.
        radius=80.01  # cylinder enclosing the 4267 tread, checked against library vertices
        distances=[]
        for _,box in fixed:
            dx=max(0,box[0,0]-hi[0],lo[0]-box[1,0])
            distances.append(np.hypot(dx,max(0,radial_gap(box,center[1:])-radius)))
        require(min(distances)>.1,"tire sweep blocked")
        tires.append(dict(center=tire.origin,tread_radius=float(radius),clearance=float(min(distances))))
    require(len(tires)==4,"wheel count")
    return dict(wheels=tires,gauge=[low.tolist(),high.tolist()],
                ground_clearance=float(tires[0]["tread_radius"]-22-max(b[1,1] for _,b in fixed)),
                well_width=80,roof_gap=float(low[1]+168))


def generate(n,features,bounds):
    hull=vehicle(n,features)
    audit=hull.audit()
    gear,axes=running_gear(hull,[5,n-5])
    extra=[]
    for p in hull.parts:
        if p.file=="11211.dat":
            for x in (-10,10):
                if p.origin[2]>(n-4)*20:
                    for i in range(4):
                        extra.append(Pose("3062b.dat",B,tuple(p.point((x,10,-34-24*i))),tuple(rotation(X,90).flat)))
                else:
                    extra.append(Pose("6141.dat",330 if p.origin[2]<20 else B,
                                      tuple(p.point((x,10,-18))),tuple(rotation(X,90).flat)))
    well=gauge(n*10)
    audit.update(check_space(hull,gear,well,bounds,n,extra),axes=axes,stops=retention(gear,bounds))
    steps=[[p for p in hull.layers[y]] for y in sorted(hull.layers)]
    steps.extend([extra,gear[:9],gear[9:]])
    return steps,well,audit


def encode(steps):
    return ("0 Patrol carrier study\n"+"0 STEP\n".join("".join(p.line()+"\n" for p in step)
            for step in steps)).encode()


def build(source,view):
    photo=source.read_bytes()
    doc=compile_scene(json.loads(view.read_bytes()),photo)
    with Image.open(source) as img:
        evidence=recognize(doc,image=np.asarray(img.convert("L")))
    lib=Library(Path("C:/Program Files/LeoCAD/library.bin"))
    vertices=np.vstack([v for _,v in lib.faces(lib.lines("4267.dat"))])
    require(np.max(np.linalg.norm(vertices[:,:2],axis=1))<=80.01,"changed tread")
    bounds=bounds_fn(lib)
    models={}
    for choice in evidence["choices"]:
        n=choice["length"]
        steps,well,audit=generate(n,evidence["features"],bounds)
        payload=encode(steps)
        bom=inventory(payload.decode().splitlines())
        choice.update(audit,sha256=digest(payload),pieces=bom.total(),variants=len(bom),steps=len(steps))
        models[n]=payload,well
    lib.zip.close()
    best=evidence["choices"][0]
    n=best["length"]
    payload,well=models[n]
    evidence.update(selected=n,source=doc["image_sha256"],observations=digest(view.read_bytes()),
                    library=digest(Path("C:/Program Files/LeoCAD/library.bin").read_bytes()))
    raw=json.dumps(evidence,indent=2).encode()
    out=Path("build/vehicle")/digest(raw)[:16]
    out.mkdir(parents=True,exist_ok=True)
    for k,(data,_) in models.items():(out/f"carrier-{k}.ldr").write_bytes(data)
    (out/"model.ldr").write_bytes(payload)
    (out/"gauge.ldr").write_bytes(payload+encode([well]))
    (out/"cabin.ldr").write_bytes(encode([s for s in steps[:-3] if s[0].origin[1]>=-168]+[well]))
    (out/"study.json").write_bytes(raw)
    (out/"observations.json").write_text(json.dumps(doc,indent=2))
    (out/"reference.html").write_text(render(doc,photo),encoding="utf8")
    with (out/"inventory.csv").open("w",newline="") as f:
        writer=csv.writer(f)
        writer.writerow(["file","color","quantity"])
        for pair,q in sorted(inventory(payload.decode().splitlines()).items()):
            writer.writerow([*pair,q])
    print(out,n,best["pieces"],best["wheels"][0])
    return out
