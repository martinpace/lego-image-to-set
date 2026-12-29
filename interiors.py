"""Offline interior studies on canonical stud/plate grids."""
from collections import Counter, defaultdict, deque
from dataclasses import replace
from pathlib import Path
import csv, json, hashlib
import engineering as eng
from spans import analyze, runs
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
    """Maximum uninterrupted stack of identical small footprints."""
    caps={}
    height=0
    for g in steps:
        for p in g:
            if p.part in BRICKS and len(p.cells())<=4:
                key=frozenset(p.cells())
                n=caps.get((key,p.level),0)+1
                caps[key,p.level+3]=n
                height=max(height,n)
    return height

def optimize(steps,table,*,bridge=4,locked=(),budget=350):
    if not 1<=budget<=5000 or bridge<0:raise ValueError("invalid study limits")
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
    for i,kind,old,new,saving in sorted(moves,key=lambda m:(m[1]!="end posts",-m[4],-m[0])):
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
        if columns(trial)>max_stack:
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
        after=limits(analyze(current)),stack_before=max_stack,stack_after=columns(current),
        moves=len(moves),attempts=attempts,rejections=dict(rejects),changes=log,
        saved_cents=sum(r["saved_cents"] for r in log))

