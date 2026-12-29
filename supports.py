"""Offline study of parallel, two-stud-thick internal walls."""
import argparse,csv,hashlib,json
from pathlib import Path
from functools import lru_cache
from itertools import combinations
import engineering as eng
from spans import runs,analyze

def offers(rows):
    table={}
    ids={}
    for r in rows:
        key=r["ldraw"]+".dat",int(r["code"])
        if key in table or r.get("state") not in ("pick","out-of-stock","no-design-result"):
            raise ValueError("duplicate or unclassified listing")
        table[key]=r
        if r["state"]!="pick":continue
        if not r["element"].isdigit() or int(r["cents"])<=0 or ids.setdefault(r["element"],key)!=key:
            raise ValueError("invalid or ambiguous element")
    return {k:r for k,r in table.items() if r["state"]=="pick"}

def bond(length,height,colors,table):
    # Shortest path through two alternating courses. Advance the shorter
    # course so a joint can never cross an equal endpoint undetected.
    options=[]
    for part in ("3003","3002","3001","2456","3007","3006"):
        for color in colors:
            row=table.get((part+".dat",color))
            if row:options.append((eng.catalog[part][0],int(row["cents"]),part,color))
    repeats=((height+1)//2,height//2)
    @lru_cache(None)
    def solve(a,b):
        if a==b==length:return (0,0,(),())
        side=int(a>b)
        best=None
        for size,cents,part,color in options:
            pos=[a,b]
            pos[side]+=size
            if pos[side]>length or pos[0]==pos[1]<length:continue
            tail=solve(*pos)
            if tail is None:continue
            cost,n,*rows=tail
            rows[side]=((part,color),)+rows[side]
            choice=(cost+cents*repeats[side],n+repeats[side],*rows)
            if best is None or choice<best:best=choice
        return best
    return solve(0,length if height==1 else 0)

def optimize(steps,table,*,rect,bottom,top,across,colors,max_walls,budget_cents,target,alternatives=None):
    eng.validate(steps)
    if across not in ("x","z") or not 0<=bottom<top or (top-bottom)%3:
        raise ValueError("axis or course height")
    a=int(across=="z")
    start,end=rect[a],rect[a+2]
    lo,hi=rect[1-a],rect[3-a]
    if not (2<=end-start<=64 and 2<=hi-lo<=128 and 0<=max_walls<=3 and
            budget_cents>=0 and target>=0):raise ValueError("invalid search bounds")
    def xy(u,v):return (v,u) if a else (u,v)
    zone={xy(u,v) for u in range(start,end) for v in range(lo,hi)}
    deck=set()
    bearing=set()
    foundation=set()
    occupied=set()
    first=len(steps)
    last=-1
    for i,g in enumerate(steps):
        for p in g:
            if p.turn>=eng.FACE:continue
            limit=p.level+p.size[2]
            if limit==top:bearing.update(p.studs())
            if limit==bottom and p.studs()&zone:
                foundation.update(p.studs())
                last=max(i,last)
            if p.level<top and limit>bottom:occupied.update(p.cells())
            if p.level==top and p.cells()&zone:
                deck.update(p.cells())
                first=min(first,i)
    if not zone<=deck or last>=first:raise ValueError("need a continuous deck after its foundation")
    def metrics(hits):
        r=runs(zone,hits,a)
        return dict(gap=max(r.values()),supported=len(hits&zone),area=len(zone),**r)
    before=metrics(bearing)
    height=(top-bottom)//3
    plan=bond(hi-lo,height,colors,table)
    report=dict(before=before,after=before,positions=[],added_cents=0,added_parts=0,
                trials=0,rejected=0,target_met=before["gap"]<=target)
    if report["target_met"] or not plan:
        report["reason"]="already within target" if report["target_met"] else "no listed staggered bond"
        return steps,report
    cost,n,*courses=plan
    footprints={}
    for u in range(start,end-1):
        cells={xy(x,v) for x in (u,u+1) for v in range(lo,hi)}
        if not cells&occupied and (not bottom or cells<=foundation):footprints[u]=cells
    report.update(feasible_starts=list(footprints),wall_cost_cents=cost)
    layouts=[]
    for k in range(1,min(max_walls,budget_cents//cost)+1):
        for positions in combinations(footprints,k):
            if any(y-x<2 for x,y in zip(positions,positions[1:])):continue
            hits=bearing.union(*(footprints[u] for u in positions))
            m=metrics(hits)
            # Minimize remaining target violation, then spend, then actual span.
            if m["gap"]<before["gap"]:
                layouts.append(((max(m["gap"]-target,0),k*cost,m["gap"],positions),m))
    report["improving_layouts"]=len(layouts)
    for ((shortfall,price,gap,positions),m) in sorted(layouts):
        if alternatives is not None and shortfall:break
        report["trials"]+=1
        walls=[]
        for h in range(height):
            group=[]
            for u in positions:
                v=lo
                for part,color in courses[h%2]:
                    group.append(eng.Placement(part,color,*xy(u,v),bottom+h*3,1-a))
                    v+=eng.catalog[part][0]
            walls.append(group)
        if alternatives is not None:
            # The deck planner validates after rescheduling the courses.
            alternatives.append((walls,list(positions),m,price))
            continue
        trial=steps[:first]+walls+steps[first:]
        try:eng.validate(trial)
        except ValueError:
            report["rejected"]+=1
            continue
        report.update(after=m,positions=list(positions),added_cents=price,added_parts=n*len(positions),
                      target_met=not shortfall,first_added_step=first+1,courses=height)
        return trial,report
    report["reason"]="no feasible improvement within limits"
    return steps,report

def study(model,snapshot,policy):
    data=model.read_bytes()
    config=json.loads(policy.read_text())
    with snapshot.open(newline="",encoding="utf-8-sig") as f:table=offers(csv.DictReader(f))
    steps=eng.parse(data)
    records=[line.split() for line in data.decode("ascii").splitlines() if line.startswith("1 ")]
    if records!=[p.line().split() for group in steps for p in group]:
        raise ValueError("support studies require canonical LDraw with floor at zero")
    if "deck" in config:
        from decks import redesign
        trial,report=redesign(steps,table,**config)
    else:
        trial,report=optimize(steps,table,**config)
    raw=data if trial is steps else eng.encode("Deck study" if "deck" in config else "Internal support study",trial)
    if eng.parse(raw)!=trial:raise ValueError("candidate round trip")
    digest=lambda b:hashlib.sha256(b).hexdigest()
    report.update(policy=config,source_sha256=digest(data),candidate_sha256=digest(raw),
                  catalog=snapshot.name,catalog_sha256=digest(snapshot.read_bytes()),physical="untested")
    folder=Path("build/supports")/digest(data+policy.read_bytes()+snapshot.read_bytes())[:16]
    result=eng.export(raw,folder,table.values(),snapshot.name)
    (folder/"model.ldr").write_bytes(raw)
    baseline=eng.estimate(eng.inventory(steps),table)
    quote=result["historical_estimate"]
    if baseline and (not quote or quote["subtotal_cents"]-baseline["subtotal_cents"]!=report["added_cents"]):
        raise ValueError("pricing mismatch")
    report["total_cents"]=quote["subtotal_cents"] if quote else None
    report["partial_before"]=analyze(steps)["partial_count"]
    report["partial_after"]=len(result["partial_support"])
    report["removed"]=[dict(part=k[0],color=k[1],quantity=q) for k,q in sorted(
                          (eng.inventory(steps)-eng.inventory(trial)).items())]
    report["added"]=[dict(part=k[0],color=k[1],element=table[k]["element"],quantity=q,
                          cents=q*int(table[k]["cents"])) for k,q in sorted(
                          (eng.inventory(trial)-eng.inventory(steps)).items())]
    (folder/"study.json").write_text(json.dumps(report,indent=2))
    print(folder,report["after"],report["added_cents"],report["total_cents"])
    return folder

if __name__=="__main__":
    cli=argparse.ArgumentParser()
    for arg in ("model","snapshot","policy"):cli.add_argument(arg,type=Path)
    study(**vars(cli.parse_args()))
