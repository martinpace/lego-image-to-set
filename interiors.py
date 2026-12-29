"""Offline interior studies on canonical stud/plate grids."""
from collections import Counter, deque
from dataclasses import replace
from pathlib import Path
import csv, json, hashlib
import engineering as eng
from spans import analyze
from supports import offers

BRICKS=set("3001 3002 3003 3004 3006 3007 2456 3010 3009".split())
SOLID=BRICKS | set("2877 30414 3028 3032 3031 3020 3022 3832 2445 3795 3710 3035 3036 3034 3460".split())
OPAQUE={0,4,14,15,25,71,72,272,315,379}

def classify(steps):
    """Six-connected air from a padded box. Unknown surfaces never seal air."""
    walls={}
    for g in steps:
        for p in g:
            if p.part in SOLID and p.color in OPAQUE and p.turn<4:
                for a,b in p.cells():
                    for h in range(p.level,p.level+p.size[2]):
                        walls[a,b,h]=p
    if not walls:return set(),set()
    axes=list(zip(*walls))
    low=tuple(min(a)-1 for a in axes)
    high=tuple(max(a)+1 for a in axes)
    if (high[0]-low[0]+1)*(high[1]-low[1]+1)*(high[2]-low[2]+1)>2000000:
        raise ValueError("exterior scan exceeds cell budget")
    air={low}
    queue=deque([low])
    exposed=set()
    while queue:
        x,z,y=queue.popleft()
        for cell in ((x-1,z,y),(x+1,z,y),(x,z-1,y),(x,z+1,y),(x,z,y-1),(x,z,y+1)):
            if cell in walls:exposed.add(walls[cell])
            elif cell not in air and all(low[i]<=cell[i]<=high[i] for i in range(3)):
                air.add(cell)
                queue.append(cell)
    return set(walls.values())-exposed,exposed

def cost(parts,table):
    return sum(int(table[p.key]["cents"]) for p in parts)

def options(group,hidden,table):
    """Same-color, full-height moves confined to original hidden brick volumes."""
    editable=[p for p in group if p in hidden and p.part in BRICKS]
    for i,p in enumerate(editable):
        if len(group)>1:yield "remove",(p,),()
        w,d,_=p.size
        vertical=d>w
        length=max(w,d)
        if min(w,d)!=2:continue
        for part in sorted(BRICKS):
            n,width,_=eng.catalog[part]
            if (part+".dat",p.color) not in table or width!=2:continue
            def at(offset):
                return replace(p,part=part,turn=int(vertical),x=p.x+offset*int(not vertical),
                               z=p.z+offset*int(vertical))
            if n<length:
                for j in range(length-n+1):yield "shorten",(p,),(at(j),)
                if 2*n<length:yield "end posts",(p,),(at(0),at(length-n))
            if n>length:
                for q in editable[i+1:]:
                    if (p.color,p.level)!=(q.color,q.level):continue
                    union=p.cells()|q.cells()
                    if len(union)!=2*n:continue
                    for turn in (0,1):
                        r=eng.Placement(part,p.color,min(p.x,q.x),min(p.z,q.z),p.level,turn)
                        if union==r.cells():yield "join",(p,q),(r,)

def limits(report):
    return (report["partial_count"],report["missing_studs"],report["max_bridge"],
            *(max((r[a][key] for r in report["partial"] for a in "xz"),default=0)
              for key in ("overhang","unborne_line")))

def columns(steps):
    """Count consecutive short courses per stud, including staggered posts."""
    caps={}
    heights=Counter()
    for g in steps:
        for p in g:
            if p.part in BRICKS and max(p.size[:2])<4:
                for key in p.cells():
                    n=caps.get((key,p.level),0)+1
                    caps[key,p.level+3]=n
                    heights[key]=max(heights[key],n)
    return heights

def optimize(steps,table,*,bridge=4,locked=(),budget=350):
    if type(budget)!=int or type(bridge)!=int or not 1<=budget<=5000 or bridge<0:
        raise ValueError("invalid study limits")
    if not isinstance(locked,(list,tuple)) or any(type(i)!=int or not 1<=i<=len(steps) for i in locked):
        raise ValueError("invalid locked step")
    base=eng.validate(steps)
    if not eng.estimate(eng.inventory(steps),table):raise ValueError("incomplete selectable catalog")
    hidden,visible=classify(steps)
    bounds=limits(analyze(steps))
    if bounds[2]>bridge:raise ValueError("source exceeds bridge limit")
    max_stack=columns(steps)
    current=[list(g) for g in steps]
    rejects=Counter()
    log=[]
    attempts=0
    # Original IDs are stable. A part participates in at most one accepted move.
    moves=[]
    for i,g in enumerate(steps):
        if i+1 in locked:continue
        for kind,old,new in options(g,hidden,table):
            saving=cost(old,table)-cost(new,table)
            if saving>0:moves.append((i,kind,old,new,saving))
    for i,kind,old,new,saving in sorted(moves,key=lambda m:(m[1] not in ("end posts","join"),-m[4],-m[0])):
        if attempts>=budget:break
        if not all(p in current[i] for p in old):continue
        attempts+=1
        group=[p for p in current[i] if p not in old]
        group.extend(new)
        if not group or len(group)>max(16,len(steps[i])):
            rejects["step size"]+=1
            continue
        trial=current.copy()
        trial[i]=group
        # Only changed bricks and bricks resting directly on them can lose grip.
        y=old[0].level
        lost=set().union(*(p.cells() for p in old))-set().union(*(p.cells() for p in new))
        top=set()
        invalid=False
        for g in trial:
            for p in g:
                if p.turn>=4:continue
                if p.level==y+3 and p.bearing_cells()&lost:
                    contacts=p.bearing_cells()&top
                    if len(contacts)<2:
                        invalid=True
                        break
                if p.level+p.size[2]==y+3:top.update(p.studs())
            if invalid:break
        if invalid:
            rejects["grip"]+=1
            continue
        if any(a>b for a,b in zip(limits(analyze(trial)),bounds)):
            rejects["span"]+=1
            continue
        if any(n>max(3,max_stack[k]) for k,n in columns(trial).items()):
            rejects["post height"]+=1
            continue
        try:check=eng.validate(trial)
        except ValueError:
            rejects["geometry or connection"]+=1
            continue
        if any(a>b for a,b in zip(check["components"],base["components"])):
            rejects["assembly sequence"]+=1
            continue
        current=trial
        log.append(dict(step=i+1,kind=kind,saved_cents=saving,
                        removed=[p.line() for p in old],added=[p.line() for p in new]))
    if classify(current)[1]!=visible:raise ValueError("exterior changed")
    return current,dict(hidden=len(hidden),exposed=len(visible),before=limits(analyze(steps)),
        after=limits(analyze(current)),stack_before=max(max_stack.values(),default=0),stack_after=max(columns(current).values(),default=0),
        moves=len(moves),attempts=attempts,rejections=dict(rejects),changes=log,
        saved_cents=sum(r["saved_cents"] for r in log))


def study(model,snapshot,supplement=None,policy=None):
    data=model.read_bytes()
    steps=eng.parse(data)
    if [s.split() for s in data.decode("ascii").splitlines() if s.split()[:1]==["1"]]!=[
            p.line().split() for g in steps for p in g]:
        raise ValueError("expected canonical poses and zero floor")
    rows=[]
    digest=lambda b:hashlib.sha256(b).hexdigest()
    catalogs={}
    for f in [snapshot]+([supplement] if supplement else []):
        with f.open(encoding="utf-8-sig",newline="") as stream:rows.extend(csv.DictReader(stream))
        if f.name in catalogs:raise ValueError("duplicate snapshot filename")
        catalogs[f.name]=digest(f.read_bytes())
    table=offers(rows)
    config=json.loads(policy.read_text()) if policy else {}
    trial,report=optimize(steps,table,**config)
    raw=eng.encode("Interior cost study",trial) if report["changes"] else data
    if eng.parse(raw)!=trial:raise ValueError("round trip")
    report.update(policy=config,source_sha256=digest(data),candidate_sha256=digest(raw),
                  catalogs=catalogs,physical="untested")
    folder=Path("build/supports")/digest(json.dumps(report,sort_keys=True).encode())[:16]
    result=eng.export(raw,folder,table.values(),list(catalogs))
    (folder/"model.ldr").write_bytes(raw)
    quote=result["historical_estimate"]
    report["original_cents"]=eng.estimate(eng.inventory(steps),table)["subtotal_cents"]
    report["candidate_cents"]=quote["subtotal_cents"]
    if report["original_cents"]-report["candidate_cents"]!=report["saved_cents"]:
        raise ValueError("cost delta")
    h,e=classify(steps)
    with (folder/"visibility.csv").open("w",newline="") as stream:
        writer=csv.writer(stream)
        writer.writerow(["step","placement","visibility","editable"])
        for i,g in enumerate(steps,1):
            for p in g:
                writer.writerow([i,p.line(),"hidden" if p in h else "exposed" if p in e else "protected",
                    p in h and p.part in BRICKS and i not in config.get("locked",[])])
    (folder/"study.json").write_text(json.dumps(report,indent=2))
    print(folder,report["saved_cents"],report["after"],result["pieces"])
    return folder

