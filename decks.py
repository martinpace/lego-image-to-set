"""Bounded strip search for a single rectangular studded plate layer."""
from collections import Counter
from functools import lru_cache
import engineering as e
from supports import optimize

def access(steps,tracked,margin):
    """Check an overhead rectangular grip envelope against earlier work."""
    high={}
    issues=[]
    for step,g in enumerate(steps,1):
        for p in g:
            w,d,h=p.size
            if p in tracked:
                peak=max(high.get((x,z),0) for x in range(p.x-margin,p.x+w+margin)
                         for z in range(p.z-margin,p.z+d+margin))
                if peak>p.level+h:
                    issues.append(dict(step=step,part=p.part,x=p.x,z=p.z,depth=peak-p.level-h))
            for c in p.cells():high[c]=max(high.get(c,0),p.level+h)
    return issues

def schedule(steps,old,walls,rows,early):
    out=[]
    pending=list(walls)
    placed=False
    for g in steps:
        if early:
            while pending and any(p.level>=pending[0][0].level for p in g):
                out.append(pending.pop(0))
        if not placed and old.intersection(g):
            out.extend(pending)
            pending=[]
            out.extend(rows)
            placed=True
        keep=[p for p in g if p not in old]
        if keep:out.append(keep)
    return out

def redesign(steps,table,*,deck,**policy):
    top=policy["top"]
    axis=int(policy["across"]=="z")
    bounds=policy["rect"]
    left,right=bounds[axis],bounds[axis+2]
    rear,front=bounds[1-axis],bounds[3-axis]
    if policy["max_walls"]>2 or right-left>32:
        raise ValueError("joint search supports up to two walls and 32 studs across")
    def xy(u,v):return (v,u) if axis else (u,v)
    zone={xy(u,v) for u in range(left,right) for v in range(rear,front)}
    parts=[p for g in steps for p in g if p.turn<e.FACE]
    old={p for p in parts if p.level==top and p.cells()&zone}
    plates={k for k,(_,_,h) in e.catalog.items() if h==1 and k not in e.tiles|e.anchors|e.clip_parts|{"30374"}}
    if not old or any(p.part not in plates or not p.cells()<=zone for p in old):
        raise ValueError("zone must contain whole ordinary plates")
    if not 0<=deck["clearance"]<=8 or min(deck["beam"],deck["strip_choices"])<1:
        raise ValueError("access or search limits")
    if any(p.key not in table for p in old):raise ValueError("cannot price original deck")
    original={c:p.color for p in old for c in p.cells()}
    glass={c for p in parts if p.level==top+1 and p.color==43 for c in p.cells()}
    upper={c:p for p in parts if p.level==top+1 and p.part in plates for c in p.cells()}
    below={c:p for p in parts if p.level+p.size[2]==top for c in p.studs()}
    choices={}
    for (file,color),row in table.items():
        if file[:-4] not in plates or color not in deck["palette"]:continue
        for turn in (0,1):
            p=e.Placement(file[:-4],color,0,0,top,turn)
            w,d,_=p.size
            key=(d,w) if axis else (w,d)
            choices.setdefault(key,[]).append((int(row["cents"]),p.part,color,turn))
    def cents(p):return int(table[p.key]["cents"])
    base=sum(map(cents,old))
    walls=[]
    _,initial=optimize(steps,table,alternatives=walls,**policy)
    if initial["target_met"]:walls.append(([],[],initial["before"],0))
    if len(walls)>64:raise ValueError("narrow wall search to at most 64 target layouts")
    def edges(ps):
        return {(c,other) for p in ps for c in p.cells() for dx,dz in ((1,0),(0,1))
                if (other:=(c[0]+dx,c[1]+dz)) in zone and other not in p.cells()}
    def cutscore(edge,lower):
        a,b=edge
        tied=any(a in layer and layer[a]==layer.get(b) for layer in (lower,upper))
        return int(not tied)
    def measure(ps,lower):
        seams=edges(ps)
        owners={c:p for p in ps for c in p.cells()}
        crosses=sum(len({owners[xy(u+i,v+j)] for i in (0,1) for j in (0,1)})==4
                    for u in range(left,right-1) for v in range(rear,front-1))
        return dict(plates=len(ps),seam_units=len(seams),untied=sum(cutscore(k,lower) for k in seams),
                    four_way=crosses,
                    glass_changes=sum(original[c]!=p.color for p in ps for c in p.cells()&glass),
                    cents=sum(map(cents,ps)))
    before=measure(old,below)
    def balanced(ps):
        backing={c:p.color for p in ps for c in p.cells()}
        for c in glass & zone:
            mirror=xy(left+right-1-c[axis],c[1-axis])
            if mirror in glass and backing[c]!=backing[mirror]:return False
        return True
    ranked=[]
    stats=Counter()
    for layers,positions,metrics,price in walls:
        lower=below.copy()
        if layers:lower.update({c:p for p in layers[-1] for c in p.studs()})
        # Each outer edge column must bear along its full length.
        supported={u for u in range(left,right) if all(xy(u,v) in lower for v in range(rear,front))}
        @lru_cache(None)
        def strips(u,w,v):
            if v==front:return [(0,0,0,0,())]
            result=[]
            for (width,d),items in choices.items():
                if width!=w or v+d>front:continue
                hits=[k for k in supported if u<=k<u+w]
                if not hits or not min(hits)<=(2*u+w-1)/2<=max(hits):continue
                cells={xy(i,j) for i in range(u,u+w) for j in range(v,v+d)}
                def mismatch(item):return sum(original[c]!=item[2] for c in cells&glass)
                item=min(items,key=lambda t:(mismatch(t),t[0],sum(original[c]!=t[2] for c in cells),t))
                cost,part,color,turn=item
                seam=sum(cutscore((xy(i,v-1),xy(i,v)),lower) for i in range(u,u+w)) if v>rear else 0
                for bad,money,changed,n,seq in strips(u,w,v+d):
                    result.append((bad+seam,money+cost,changed+mismatch(item),n+1,
                                   ((v,part,color,turn),)+seq))
            return sorted(result,key=lambda r:(r[0]*10+r[1]+r[2]*2+r[3]*4,r))[:deck["strip_choices"]]
        # Bound partial layouts per completed width. Penalize continuous seams.
        states={left:[(0,0,0,0,0,(),())]}
        def rank(r):
            bad,money,changed,n,aligned,*_=r
            return bad*10+money+2*changed+4*n+aligned*100
        for u in range(left,right):
            if u not in states or u not in supported:continue
            for w in sorted({k[0] for k in choices}):
                if u+w>right or u+w-1 not in supported:continue
                band=strips(u,w,rear)
                if not band:continue
                vertical=sum(cutscore((xy(u-1,v),xy(u,v)),lower) for v in range(rear,front)) if u>left else 0
                dest=states.setdefault(u+w,[])
                for bad,money,changed,n,aligned,last,path in states[u]:
                    for b,m,c,k,seq in band:
                        if price+money+m-base>deck["net_limit"] or changed+c>deck["max_recolored_glass"]:continue
                        joints=tuple(row[0] for row in seq[1:])
                        dest.append((bad+b+vertical,money+m,changed+c,n+k,aligned+len(set(last)&set(joints)),
                                     joints,path+((u,seq),)))
                states[u+w]=sorted(dest,key=lambda r:(rank(r),r))[:deck["beam"]]
        for state in states.get(right,[]):
            path=state[-1]
            rows=[[e.Placement(part,color,*xy(u,v),top,turn) for v,part,color,turn in seq] for u,seq in path]
            new=set(sum(rows,[]))
            if sum(len(p.cells()) for p in new)!=len(zone) or set().union(*(p.cells() for p in new))!=zone:
                raise ValueError("incomplete tiling")
            if deck.get("mirror_glass") and not balanced(new):
                stats["asymmetric"]+=1
                continue
            if not layers and (state[0],state[1],len(new)) >= (before["untied"],base,len(old)):continue
            if state[0]>before["untied"]:continue
            ranked.append((rank(state)+price,layers,rows,positions,metrics,price,state,lower))
    stats["wall_layouts"]=len(walls)
    stats["finalists"]=len(ranked)
    for score,layers,rows,positions,metrics,price,state,lower in sorted(ranked,key=lambda r:r[0]):
        tracked=set(sum(layers+rows,[]))
        late=schedule(steps,old,layers,rows,False)
        late_flags=access(late,tracked,deck["clearance"])
        for early in ([True,False] if layers else [False]):
            trial=schedule(steps,old,layers,rows,early)
            if access(trial,tracked,deck["clearance"]):
                stats["access_rejected"]+=1
                continue
            try:e.validate(trial)
            except ValueError:
                stats["geometry_rejected"]+=1
                continue
            after=measure(sum(rows,[]),lower)
            if after["untied"]!=state[0] or after["four_way"]!=state[4]:raise ValueError("score mismatch")
            return trial,dict(before=initial["before"],after=metrics,positions=positions,
                deck_before=before,deck_after=after,aligned_junctions=state[4],search=stats,
                wall_cents=price,added_cents=price+after["cents"]-base,
                schedule="interleaved" if early else "deck stage",late_access_flags=len(late_flags),
                access_flags=0,target_met=True,score=score,
                changed_steps=[i for i,g in enumerate(trial,1) if tracked.intersection(g)])
    return steps,dict(before=initial["before"],after=initial["before"],added_cents=0,
        deck_before=before,deck_after=before,search=stats,target_met=initial["target_met"],
        reason="no admissible redesign")
