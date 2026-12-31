"""Joint grid placement and seat assignment for assisted minifigure scenes."""
from itertools import product,permutations
from math import hypot
from pathlib import Path
import json
import gathering as kit
from scene import require,digest
from unified import key,inventory,placements

SLOTS=list(product((-1,1),(-5,0,5)))
FACES={"front":kit.BACK,"left":kit.LEFT,"right":kit.RIGHT,"rear":kit.I}
ROOT=Path("build/composition")

def observations(doc):
    if "reference" in doc:
        for field in ("reference","observations"):
            require(Path(doc[field]).name==doc[field],"local filename")
        cfg=json.loads(Path(doc["observations"]).read_bytes())
        scene=kit.interpret(cfg,(Path.home()/"Downloads"/doc["reference"]).read_bytes())
    else:
        scene=dict(subjects={n:dict(kind=v[0],look=v[1:]) for n,v in doc["cast"].items()})
    for n,item in scene["subjects"].items():
        item["head"]=doc.get("faces",{}).get(n,"3626cp01")
        require(item["head"] in ("3626cp01","3626cp88"),"head")
    return scene

def error(scene,name,x,z,h):
    box=scene["subjects"].get(name,{}).get("box")
    if not box:return 0
    a,b,c,d=box
    return hypot(500+19*(x-24)-(a+c)/2,265+9*(z-8)-.78*h-(b+d)/2)

def candidates(o,scene):
    name,kind=o["id"],o["kind"]
    if kind=="porch":
        yield (0,24,4,(4,0,44,8),[])
        return
    require(kind in ("barbecue","person","dining"),"unsupported recipe")
    for x,z in product(o["x"],o["z"]):
        require(type(x)==type(z)==int,"stud grid")
        if kind=="dining":
            guests=o["diners"]
            require(len(guests)<=6,"capacity")
            costs=[[error(scene,n,x+4*s,z+d,104.75) for s,d in SLOTS] for n in guests]
            value,choice=min((sum(costs[j][p] for j,p in enumerate(order)),order)
                             for order in permutations(range(6),len(guests)))
            slots=sorted((SLOTS[p],n) for p,n in zip(choice,guests))
            value+=error(scene,name,x,z,64)
            if o["meal"]:value+=error(scene,"food",x,z,96)
            box=(x-6,z-7,x+6,z+7)
        elif kind=="barbecue":
            side=o["side"]
            require(side in (-1,1),"operator side")
            value=error(scene,name,x,z,60)+error(scene,o["operator"],x+side*6,z+2,100)
            box=(x-(8 if side<0 else 4),z-2,x+(8 if side>0 else 4),z+4)
            slots=[]
        else:
            require(o["face"] in FACES,"orientation")
            value=error(scene,name,x,z,84 if scene["subjects"][name]["kind"]=="child" else 100)
            box=(x-2,z-2,x+2,z+2)
            slots=[]
        if box[0]>=4 and box[2]<=43 and box[1]>=8 and box[3]<=32:
            yield (value,x,z,box,slots)

def overlap(a,b):
    return all(a[i]<b[i+2] and b[i]<a[i+2] for i in (0,1))

def solve(doc,scene,excluded=()):
    require(doc["scale"]=="minifigure","scale")
    objects=doc["objects"]
    ids=[o["id"] for o in objects]
    require(ids and len(set(ids))==len(ids),"object ids")
    require(sum(o["kind"]=="porch" for o in objects)<=1,"single backdrop")
    cast=[]
    for o in objects:
        guests=o.get("diners",[])
        for n in guests:require(scene["subjects"][n]["kind"]=="adult","rigid child legs cannot sit")
        cast.extend(guests+[o[f] for f in ("operator","occupant") if f in o])
        if o["kind"]=="person":cast.append(o["id"])
    require(len(set(cast))==len(cast) and set(cast)=={n for n,v in scene["subjects"].items() if v.get("look")},"cast coverage")
    rules={"left":(1,1),"right":(1,-1),"behind":(2,1),"ahead":(2,-1)}
    for a,r,b in doc["relations"]:require(a in ids and b in ids and r in rules,"constraint")
    domains=[sorted(candidates(o,scene)) for o in objects]
    best=None
    visited=0
    def search(i,plan,cost):
        nonlocal best,visited
        if best and cost>=best[0]:return
        if i==len(ids):
            if key(plan) in excluded:return
            best=(cost,plan.copy())
            return
        for v in domains[i]:
            visited+=1
            if overlap(v[3],(16,14,18,18)) or any(overlap(v[3],p[3]) for p in plan.values()):continue
            plan[ids[i]]=v
            for a,r,b in doc["relations"]:
                axis,sign=rules[r]
                if a in plan and b in plan and sign*(plan[a][axis]-plan[b][axis])>=0:break
            else:search(i+1,plan,cost+v[0])
            del plan[ids[i]]
    search(0,{},0)
    require(best is not None,"no feasible layout")
    return best[1],visited

def compose(doc,excluded=()):
    if any(o["kind"]=="vehicle" for o in doc["objects"]):
        from vehicle_scene import build
        require("vehicle" in doc,"vehicle calibration required")
        require(not excluded,"no alternative road layout")
        return build(doc)
    require(not any("pose" in o or "support" in o for o in doc["objects"]),"unsupported pose or support")
    scene=observations(doc)
    plan,visited=solve(doc,scene,excluded)
    m=kit.Layout(scene)
    kit.ground(m)
    for o in doc["objects"]:
        n,k=o["id"],o["kind"]
        _,x,z,_,slots=plan[n]
        if k=="porch":
            kit.porch(m)
            if "occupant" in o:m.person(o["occupant"],16,4,16)
            kit.canopy(m)
        elif k=="barbecue":
            kit.grill(m,x,z)
            s=o["side"]
            m.person(o["operator"],x+s*6,z+2,8,kit.LEFT if s>0 else kit.RIGHT)
        elif k=="dining":
            kit.table(m,x,z)
            if o["meal"]:kit.meal(m,x,z)
            for (s,d),guest in slots:kit.seat(m,x+s*4,z+d,s,guest)
        else:m.person(n,x,z,8,FACES[o["face"]])
    require(len(m.tags)<=doc["budget"],"piece budget")
    return m,dict(plan=plan,visited=visited,brief=key(doc),pieces=len(m.tags),model=digest(m.data()))

def select(doc):
    rejected={}
    for _ in range(12):
        m,r=compose(doc,rejected)
        _,hits=kit.probe(m)
        bad=kit.collisions(m,hits)
        if not bad:
            r["rejected"]=rejected
            return m,r
        rejected[key(r["plan"])]=dict(plan=r["plan"],crossings=bad)
    raise ValueError("mesh retry limit")

def publish(path):
    from unified_book import booklet
    from zipfile import ZipFile,ZIP_DEFLATED
    import shutil
    doc=json.loads(path.read_bytes())
    m,r=select(doc)
    folder=kit.render(m.data())
    kit.checked_frames(folder)
    ROOT.mkdir(parents=True,exist_ok=True)
    out=ROOT/r["model"][:16]
    out.mkdir(exist_ok=True)
    b,checks=kit.audit(m,ROOT)
    for f in ("sweep.csv","sweep-paths.csv"):shutil.copyfile(ROOT/f,out/f)
    inv,supply,steps=kit.sequence(m,folder,b,out)
    road="poses" in r
    if road:
        turns=kit.read(ROOT/"sweep-turns.csv")
        lines=placements(m.data())
        require(all(lines[int(v["rotor"])].endswith(("3708.dat","50451.dat")) and lines[int(v["prior"])].endswith("3700.dat") for v in turns),"external wheel contact")
        checks["rotation_contacts"]=len(turns)
        start=checks["moves"]
        checks["vertical_controls"]=[v for v in checks["path_hits"] if start<=int(v["move"])<start+2]
        checks["preassembled_hits"]=[v for v in checks["path_hits"] if int(v["move"])>=start+2]
        checks["preassembled_moves"]=len(m.cast)
        require(not checks["preassembled_hits"],"blocked preassembly")
        require(len({v["move"] for v in checks["vertical_controls"]})==2,"missing blocked controls")
        for field in ("path_hits","between_subjects"):
            checks[field]=[v for v in checks[field] if int(v["move"])<checks["moves"]]
        require(not checks["between_subjects"],"blocked subject")
        shutil.copyfile(ROOT/"sweep-turns.csv",out/"sweep-turns.csv")
    deps=dict(model=r["model"],source=m.scene.get("image_sha256",key(doc)),family="road" if road else "composition",
              direction=dict(id="Utility" if "modules" in r else "GT Grid" if "features" in r else "Roadside" if road else "Gathering" if "reference" in doc else "Courtyard"),brief=r["brief"],
              observations=key(m.scene),frames=digest((folder/"artifacts.json").read_bytes()))
    report=dict(**r,**checks,dependencies=deps,revision=key(deps),provisional=True,release=False,
                variants=len(inv),steps=len(steps),supply=supply,warning="Loose figures and fruit. Check fit.",
                extent=[*b[:,:2].min(0).tolist(),*b[:,3:5].max(0).tolist()])
    if road:report["warning"]="Check axle fit and roof support." if not r["poses"] else "Brace figures. Check axle fit."
    elif "reference" in doc:report["layout_error"]=kit.score(m)
    for f,obj in [("report",report),("brief",doc),("assembly",steps),("subjects",m.tags)]:
        (out/(f+".json")).write_text(json.dumps(obj,indent=2))
    booklet(out,folder,steps,report)
    files="model.ldr hero.png assembly.pdf parts.csv supply.csv report.json brief.json assembly.json subjects.json sweep.csv sweep-paths.csv".split()
    if road:files.append("sweep-turns.csv")
    (out/"manifest.json").write_text(json.dumps({f:digest((out/f).read_bytes()) for f in files},indent=2))
    with ZipFile(out/"draft.zip","w",ZIP_DEFLATED) as z:
        for f in files+["manifest.json"]:z.write(out/f,f)
    return out
