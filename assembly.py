"""Offline assembly of movable, plate-backed display modules. Coordinates in studs."""
import csv
import json
from collections import Counter
from pathlib import Path

from scene import digest, require

PLATES = {"3035":(8,4),"3033":(6,10),"3032":(6,4),"41539":(8,8)}
I = "1 0 0 0 1 0 0 0 1"
TURN = "0 0 -1 0 1 0 1 0 0"
BACK = "-1 0 0 0 1 0 0 0 -1"


def overlaps(a,b):
    return all(a[i]<b[i+2] and b[i]<a[i+2] for i in (0,1))


def place(size,target,limits,obstacles):
    """Nearest integer origin with an unobstructed straight slide from the front."""
    w,d = size
    valid = []
    for x in range(limits[0],limits[2]-w+1):
        for z in range(limits[1],limits[3]-d+1):
            sweep = (x,z,x+w,limits[3])
            if not any(overlaps(sweep,b) for b in obstacles):
                valid.append(((x-target[0])**2+(z-target[1])**2,[x,z,x+w,z+d]))
    require(valid,"no accessible position in display")
    return min(valid)[1]


def row(part,color,x,z,y,matrix=I):
    return f"1 {color} {-20*x:g} {y:g} {20*z:g} {matrix} {part}.dat"


def recipe(kind,color,x,z,animal):
    """Return component rows and the required base contacts in stud coordinates."""
    def at(part,c,y,dz=0,m=I):
        return row(part,c,x,z+dz,y,m)
    if kind=="mount":
        lines = []
        for line in animal.splitlines():
            r = line.split()
            if r and r[0]=="1":
                lines.append(row(r[-1][:-4],int(r[1]),x-int(r[2])/20,z+.8+int(r[4])/20,
                                 -65+int(r[3])," ".join(r[5:14])))
        require([r.split()[-1] for r in lines]==["10509p02.dat","4491b.dat"],"unsupported mount")
        # LDraw 10352c01 / 10354c01 foot sockets after the body translation.
        return lines,[(x-dx/20,z+.8+(40.9+dz)/20) for dx,dz in [(-10,-66.9),(10,13.1),(-10,-27.1)]]
    if kind=="wheel":
        # 4488 has a deeper front half. Support only the rear stud row.
        return [at("3004",70,-32,-.5),at("3004",70,-56,-.5),
                at("4488",0,-64,0,TURN),at("4489a",color,-59,1.5,BACK)],[(x-.5,z-.5),(x+.5,z-.5)]
    if kind in ("lamp","raised-lamp"):
        extra=2 if kind=="raised-lamp" else 0
        return ([at("3005",color,-32-24*i) for i in range(4+extra)]+
                [at(p,c,y-24*extra) for p,c,y in
                 [("6141",0,-112),("3062b",46,-136),("6141",0,-144),("4589",0,-168)]]),[(x,z)]
    if kind=="barrel":
        return [at("2489",color,-48)],[(x+i,z+j) for i in (-.5,.5) for j in (-.5,.5)]
    return [at({"stone":"98138","leaves":"32607"}[kind],color,-16)],[(x,z)]


def check_contacts(points,used):
    for x,z in points:
        key = (int(x//1),int(z//1))
        require(max(abs(x-key[0]-.5),abs(z-key[1]-.5))<=.011,"off grid")
        require(key not in used,"shared stud")
        used.add(key)


def geometry(lib):
    import numpy as np
    from functools import lru_cache

    @lru_cache(None)
    def extent(file,rotation):
        vertices = np.vstack([v for _,v in lib.faces(lib.lines(file))])
        vertices = vertices @ np.array(rotation,float).reshape(3,3).T
        return np.array([vertices.min(0),vertices.max(0)])

    def bounds(line):
        r = line.split()
        return extent(r[-1],tuple(r[5:14]))+np.array(r[2:5],float)
    return bounds


def assemble_module(mod,box,animal,bounds):
    import numpy as np
    x,z,u,v = box
    lines = [row(mod["plate"],19,(x+u)/2,(z+v)/2,-8,TURN if mod["plate"]=="3033" else I)]
    plate = bounds(lines[0])
    require(np.allclose(plate,[[-20*u,-12,20*z],[-20*x,0,20*v]]),"plate dimensions")
    used, groups, notes = set(),[],[]
    for kind,c,a,b in mod["content"]:
        parts,contacts = recipe(kind,c,x+a,z+b,animal)
        check_contacts(contacts,used)
        require(all(x<=i<u and z<=j<v for i,j in used),"unsupported contact")
        boxes = [bounds(line) for line in parts]
        require(abs(max(q[1,1] for q in boxes)+8)<.01,"floating or buried prop")
        for q in boxes:
            require(all(q[0,k]>=plate[0,k]-.01 and q[1,k]<=plate[1,k]+.01 for k in (0,2)),
                    kind+" exceeds base")
            for other,r in groups:
                require(not np.all(np.minimum(q[1],r[1])-np.maximum(q[0],r[0])>.01),
                        kind+" interferes with "+other)
        groups.extend((kind,q) for q in boxes)
        notes.append(dict(kind=kind,contacts=contacts,pieces=len(parts)))
        lines.extend(parts)
    return lines,notes


def inventory(lines):
    return Counter((t[-1],int(t[1])) for t in map(str.split,lines) if t and t[0]=="1")


def build(view,source,prior,supplement=None):
    from special_mesh import Library
    raw = view.read_bytes()
    cfg = json.loads(raw)
    base,scene = prior.read_bytes(),source.read_bytes()
    animal = supplement.read_bytes() if supplement else b""
    require(bool(animal)==any(p[0]=="mount" for m in cfg["modules"] for p in m["content"]),
            "supply a matched animal only for a mount")
    for k,data in zip(("model","scene","animal"),(base,scene,animal)):
        if data:
            require(digest(data)==cfg[k],k+" revision mismatch")
    doc = json.loads(scene)
    scope = next(s for s in doc["scopes"] if s["name"]==cfg["scope"])
    require(doc["model"]["sha256"]==cfg["model"],"wrong host")
    assigned = [doc["model"]["subject"]]+[k for m in cfg["modules"] for k in m["subjects"]]
    require(Counter(assigned)==Counter(scope["included"]),"scope reconciliation")
    library = Path("C:/Program Files/LeoCAD/library.bin")
    lib = Library(library)
    bounds = geometry(lib)
    host = base.decode().splitlines()
    obstacles = [cfg["clear"]]
    for line in host:
        if line.startswith("1 "):
            lo,hi = bounds(line)
            obstacles.append([round(-hi[0]/20,4),round(lo[2]/20,4),round(-lo[0]/20,4),round(hi[2]/20,4)])
    modules,report = [],[]
    require(all(b[0]>=cfg["limits"][0] and b[1]>=cfg["limits"][1] and
                b[2]<=cfg["limits"][2] and b[3]<=cfg["limits"][3] for b in obstacles),
            "host or path exceeds display")
    for m in cfg["modules"]:
        target = m.get("target") or doc["subjects"][m["subjects"][0]]["plan"][:2]
        box = place(PLATES[m["plate"]],target,cfg["limits"],obstacles)
        rows,notes = assemble_module(m,box,animal.decode(),bounds)
        obstacles.append(box)
        modules.append(rows)
        report.append(dict(name=m["name"],subjects=m["subjects"],target=target,box=box,
                           pieces=len(rows),components=notes))
    lib.zip.close()
    lines = host.copy()
    total = inventory(host)
    for group in modules:
        lines.extend(["0 STEP",*group])
        total.update(inventory(group))
    payload = ("\n".join(lines)+"\n").encode()
    require(inventory(payload.decode().splitlines())==total,"inventory mismatch")
    sha = digest(payload)
    out = Path("build/vignette")/digest(raw+payload)[:16]
    out.mkdir(parents=True,exist_ok=True)
    (out/"model.ldr").write_bytes(payload)
    for i,group in enumerate(modules,1):
        (out/f"module-{i}.ldr").write_text("0 Display module\n"+"\n".join(group)+"\n")
    audit = dict(sha256=sha,library=digest(library.read_bytes()),inputs=cfg,modules=report,
                 pieces=total.total(),variants=len(total),assemblies=1+len(modules),
                 status="Separate display modules. Internal fit, grip, stability and sourcing unresolved.")
    (out/"assembly.json").write_text(json.dumps(audit,indent=2))
    with (out/"inventory.csv").open("w",newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["LDraw","Color","Quantity"])
        for key,n in sorted(total.items()):
            writer.writerow([*key,n])
    print(out,total.total(),len(total),[m["box"] for m in report])
    return out
