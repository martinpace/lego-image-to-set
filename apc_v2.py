"""Rebuild from the selected V1 interpretation, keeping the fit fixture separate."""
from vehicle_study import *
from vehicle import R
from connectors import X

def build(optimize=False,independent=True):
    base=Path("build/vehicle/b588380abcb8d304")
    doc=json.loads((base/"study.json").read_bytes())
    require(digest((base/"model.ldr").read_bytes())==doc["choices"][0]["sha256"],"baseline drift")
    lib=Library("C:/Program Files/LeoCAD/library.bin")
    b=bounds_fn(lib)
    h=vehicle(28,doc["features"],True)
    stations=[5,23]
    if optimize:
        from wheel_systems import mounts,rebuild,catalog,independent_gear
        chosen,options=mounts(b,independent)
        split=chosen["independent"]
        extra=[("3700",D,x,z-1,1,1) for x in (-3,2) for z in stations] if split else []
        h,saved=rebuild(h,catalog(),extra)
        doc.update(mounts=options,selected_mount=chosen,brick_savings_cents=saved)
    audit=h.audit()
    if optimize and split:
        groups,axes,stops=independent_gear(h,stations,b)
        gear=sum(groups,[])
    else:
        gear,axes=running_gear(h,stations)
        stops=retention(gear,b)
    caps=[]
    for p in gear:
        if p.file=="4266.dat" and not (optimize and split):
            side=np.sign(p.origin[0])
            caps.append(pose:=Pose("3713.dat",D,(int(side)*147,*p.origin[1:]),p.matrix))
            require(max(side*b(pose)[:,0])<159.5,"cap overhang")
    front=[]
    top=[]
    for i,p in enumerate(h.parts):
        if p.file!="11211.dat":continue
        if p.origin[2]==150:
            if p.origin[0]<0:
                front.append(Pose("2431.dat",B,tuple(p.point((20,10,-18))),tuple(rotation(X,90).flat)))
            continue
        if abs(p.origin[0])==130:
            face=tuple((p.R@rotation(X,90)).flat)
            if optimize and p.origin[2] in (260,300):
                front.append(Pose("15068.dat",D,tuple(p.point((0,20,-10))),face))
                continue
            front.append(Pose("3068b.dat",R if p.origin[2] in (210,350) else D,
                              tuple(p.point((0,20,-18))),face))
            continue
        for x in (-10,10):
            if p.origin[2]>480:
                for j in range(4):
                    front.append(Pose("3062b.dat",D,tuple(p.point((x,10,-34-24*j))),tuple(rotation(X,90).flat)))
            elif i>=h.split:
                top.append(Pose("6141.dat",B,tuple(p.point((x,10,-18))),tuple(rotation(X,90).flat)))
            elif x==-10 or p.origin[2]<0:
                front.append(Pose("6141.dat",330,tuple(p.point((x,10,-18))),tuple(rotation(X,90).flat)))
            else:
                front.append(Pose("6141.dat",B,tuple(p.point((x,10,-18))),tuple(rotation(X,90).flat)))
    seat=Pose("4079.dat",B,(0,-48,300))
    require(all((x,z,5) in h.studs for x in (-1,0) for z in (14,15)),"seat foundation")
    person=[p.move((0,-2.75,0)) for p in gauge(288)]
    audit.update(check_space(h,gear,person,b,28,front+top),axes=axes,stops=stops,
                 outer_stops=4,roof_contacts=4)
    lower=[[p for p in h.layers[y] if p in h.parts[:h.split]] for y in sorted(h.layers)]
    lower=[s for s in lower if s]
    if optimize and split:
        lower[2:2]=groups
        lower.extend([front,[seat]])
    else:lower.extend([front,gear[:9],gear[9:],caps,[seat]])
    roof=[h.parts[h.split:]+top]
    payload=encode(lower+roof)
    out=Path("build/vehicle")/digest(payload)[:16]
    out.mkdir(exist_ok=True)
    for name,data in [("model",payload),("carrier-28",payload),("cabin",encode(lower+[person])),
                      ("roof",encode(roof)),("fixture",encode([[seat]+person]))]:
        (out/(name+".ldr")).write_bytes(data)
    bom=inventory(payload.decode().splitlines())
    with (out/"inventory.csv").open("w",newline="") as f:
        writer=csv.writer(f)
        writer.writerow(["file","color","quantity"])
        for pair,q in sorted(bom.items()):writer.writerow([*pair,q])
    best=dict(doc["choices"][0],**audit)
    best.update(sha256=digest(payload),pieces=bom.total(),variants=len(bom),steps=len(lower+roof))
    doc.update(choices=[best],revision=3 if optimize else 2)
    if optimize:
        (out/"gear.ldr").write_bytes(encode([h.bearings,gear+caps]))
    (out/"study.json").write_text(json.dumps(doc,indent=2))
    print(out,best["pieces"],best["partial_bearings"])
    return out

if __name__=="__main__":build()
