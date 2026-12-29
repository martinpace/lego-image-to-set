"""Independent separator cassettes on a hollow core."""
import csv,json
from pathlib import Path
from dataclasses import replace
from collections import defaultdict
import refinery_v3 as v
from engineering import Placement as P,validate,encode,parse,export,FACE
from radial import rotate,fill
from supports import offers

out=Path("build/pipeline/refinery-v3p")
arms=json.loads(Path("refinery-v2-layout.json").read_text())["arms"]
def grid(x,z,n):
    return {(a,b) for a in range(x,x+n) for b in range(z,z+n)}
core=grid(-4,-4,8)

def housing(k,x):
    body=[]
    for y in range(0,15,3):
        for dx,dz,t in ((0,0,0),(4,0,1),(4,4,2),(0,4,3)):
            body.append(P("85080",72,x+dx,14+dz,y,t))
        if y in (6,12):
            for dx in (0,4):
                for j in (0,1):body.append(P("3004",272,x+dx,16+j,y))
            for z in ((14,19) if y==12 else (14,15,18,19)):body.append(P("3004",272,x+2,z,y))
            if y==12:body.append(P("3001",272,x+2,15,y,1))
        else:
            for dx,dz in ((0,2),(2,0),(2,4),(4,2)):
                body.append(P("3003",72,x+dx,14+dz,y))
    for z in (14,16,18):body.append(P("3795",72,x,z,15))
    body=[rotate(p,k) for p in body]
    u=min(p.x for p in body)
    z=min(p.z for p in body)
    if z>=4:
        body.remove(P("3003",72,u+2,z+4,9,(-k)%4))
        body.extend([P("3004",72,u+2,z+4,9),P("11211",272,u+2,z+5,9,2),P("99563",315,u+2,z+5,12,FACE)])
    for p in v.pod(x):
        if p.level>=16 and p.z>=16:body.append(rotate(p,k))
    return body

def design():
    main=[]; modules=[]; attachments={}
    footprints=set()
    for j,(k,x) in enumerate(v.pods(arms),1):
        links=[]
        body=housing(k,x)
        footprints.update(set.union(*(p.cells() for p in body)))
        modules.append(body)
        for p in v.pod(x):
            if p.z<14 and p.level<15:main.append(rotate(p,k))
            if p.z<14 and p.level>=15 or p.z in (14,15) and p.level==16:
                links.append(rotate(replace(p,level=p.level+1),k))
        main.append(rotate(P("3020",72,min(v.ports(x)),10,15),k))
        links.extend(replace(v.pipe(k,i),level=18) for i in v.ports(x))
        attachments[j]=links
    groups=defaultdict(list)
    def add(name,items,phase=0):
        for p in items:
            key=(phase or (8 if p.level>=16 else 0),p.level,"Face trim" if p.turn==FACE else name)
            groups[key].append(p)
    add("Pier",main)
    for name,parts in (("Footings",v.base(arms)),("Reactor collar",v.hub(arms)),("Stack",v.shaft())):
        for p in parts:
            skip=footprints if p.level==0 else footprints|core
            if p.level==3:skip=skip|grid(-20,-4,6)|grid(14,-4,6)|{(a,b) for a in (*range(-20,-14),*range(14,20)) for b in (2,3)}
            if p.turn==FACE or not p.cells()&skip:add(name,[p])
            elif p.cells()-skip:
                tiles={(a,b) for a,b in p.cells()-skip if a%2==b%2==0}
                add(name,fill(tiles,p.level,p.turn%2))
    add("Footings",[P("2456",72,x,z,3) for x in (-20,14) for z in range(-4,4,2)])
    for y in range(3,42,3):
        if y not in (9,18,27,36,39):
            add("Core posts",[P("3003",72,x,z,y) for x in (-4,2) for z in (-4,2)])
            continue
        add("Stack" if y>=18 else "Crossbeams",[rotate(P("3007",72,-4,z,y),(y//3)%2) for z in (-4,2)])
    for k,a in enumerate(arms):add("Ramp "+str(k+1),[rotate(p,k) for p in v.arm(a)])
    add("Crown",v.crown())
    for i,body in enumerate(modules,1):add("Pod "+str(i),body,i)
    for i,links in attachments.items():
        for p in links:add("Return pipes" if p.level==18 else "Dock "+str(i),[p],i+0.5)
    steps=[]; names=[]
    for (phase,y,name),ps in sorted(groups.items()):
        for i in range(0,len(ps),16):
            steps.append(ps[i:i+16])
            names.append((phase,name))
    return steps,names

extra=Path("refinery-v3p-us-20261228.csv")

def modular(steps,names):
    # Emit complete assemblies in their installed orientation. The two plates
    # lock the new housing to the pier in the same installation step.
    main=[]; pending=[]; result={}
    for n,(g,(phase,name)) in enumerate(zip(steps,names,strict=True),1):
        if phase in range(1,7):
            pending.append(g)
            continue
        if pending:
            check=validate(pending)
            assert len(g)==2 and all(p.part=="3795" for p in g)
            result[f"pod-{int(phase)}.ldr"]=pending
            main.append(sum(pending,[])+g)
            pending=[]
        else:main.append(g)
    assert not pending and len(result)==6
    check=validate(main)
    assert all(x==1 for x in check["components"][9:])
    assert sum(main,[])==sum(steps,[])
    result["installation.ldr"]=main
    return result

def build():
    steps,names=design()
    raw=encode("Brenodi refinery / 03P",steps)
    assert parse(raw)==steps
    with v.snapshot.open() as f:prices=offers(csv.DictReader(f))
    with extra.open() as f:prices.update(offers(csv.DictReader(f)))
    r=export(raw,out,prices.values(),[v.snapshot.name,extra.name])
    for filename,groups in modular(steps,names).items():
        data=encode("Refinery 03P / "+filename,groups)
        assert parse(data)==groups
        (out/filename).write_bytes(data)
    quote=r["historical_estimate"]
    with (out/"draft.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,["elementId","quantity"])
        w.writeheader()
        w.writerows(quote["lines"])
    print(quote["subtotal_cents"])
    (out/"model.ldr").write_bytes(raw)
    with (out/"modules.csv").open("w",newline="") as f:
        csv.writer(f).writerows([["step","phase","module","level","quantity"]]+
            [[i,*n,g[0].level,len(g)] for i,(n,g) in enumerate(zip(names,steps,strict=True),1)])
    print(r["pieces"],r["steps"],r["without_family_evidence"])
if __name__=="__main__":build()
