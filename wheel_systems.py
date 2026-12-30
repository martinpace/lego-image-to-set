"""Bounded wheel-stack selection and exact-coverage chassis retiling."""
from collections import defaultdict
from functools import lru_cache
import csv
from pathlib import Path
import numpy as np
from vehicle import Hull,Pose,D,G,B,X,Z,Port,check,rotation,require

def catalog():
    offers={}
    for name in ("catalog-history","timber-history","wheel-history"):
        with open(name+".csv") as f:
            for r in csv.DictReader(f):
                offers[r["file"],int(r["color"])]=("history","","",r["source"])
    for name in ("pab-us","barracks-us","refinery-v3p-us"):
        path=name+"-20261228.csv"
        with open(path) as f:
            for r in csv.DictReader(f):
                key=r["ldraw"]+".dat",int(r["code"])
                if r.get("state","pick")=="pick":
                    offers[key]=("snapshot",r["element"],int(r["cents"]),path)
    return offers

def plan(count,color,offers):
    """Minimize known cents then pieces. Keep price classes comparable."""
    original=offers.get(("3003.dat",color))
    @lru_cache(None)
    def solve(n):
        if n==0:return (0,0,())
        options=[]
        for size,p in enumerate(("3003","3001","2456","3007"),1):
            entry=offers.get((p+".dat",color))
            if size>n or (size>1 and (not original or not entry or entry[0]!=original[0])):continue
            cost,q,parts=solve(n-size)
            options.append((cost+int(entry[2] or 0) if entry else cost,q+1,((p,size),)+parts))
        return min(options)
    return solve(count)

def rebuild(h,offers,extra=()):
    runs=defaultdict(list)
    for i,(p,x,z,y,_,_) in enumerate(h.support):
        if p=="3003":runs[x,y,h.parts[i].color,z%2].append((z,i))
    edits={}
    saving=0
    for (x,y,c,_),items in runs.items():
        items.sort()
        while items:
            n=1
            while n<len(items) and items[n][0]==items[0][0]+2*n:n+=1
            cost,_,pieces=plan(n,c,offers)
            saving+=n*int(offers.get(("3003.dat",c),[0,0,0])[2] or 0)-cost
            k=0
            for p,size in pieces:
                z,index=items[k]
                edits[index]=(p,c,x,z,y,int(size>1))
                for _,skip in items[k+1:k+size]:edits[skip]=None
                k+=size
            items=items[n:]
    out=Hull()
    order=sorted(range(h.split),key=lambda i:h.calls[i][4])
    first=next(j for j in order if h.calls[j][4]==1)
    for i in order+list(range(h.split,len(h.calls))):
        args=h.calls[i]
        if i==h.split:out.split=len(out.parts)
        if i==first:
            for part in extra:out.add(*part)
        part=edits.get(i,args)
        if part:out.add(*part)
    def colors(a):return {k:a.parts[i].color for k,i in a.cells.items()}
    original,new=colors(h),colors(out)
    require(all(new[k]==v for k,v in original.items()) and len(new)==len(original)+6*len(extra),"coverage")
    require(sum(i>=out.split>j for i,j in out.links)==4,"clutch")
    out.audit()
    return out,saving

def mounts(bounds,independent=True,offers=None):
    # 4266 hub spans +/-10.5 around 126. Demand the outer bush to 157.
    options=[]
    for part,bearings,center,free,friction in [
        ("50451",2,0,False,False),("3749",1,80,True,False),("43093",1,80,True,True),
        ("3706",1,98,True,False),("44294",2,88,True,False)]:
        lo,hi=map(float,bounds(Pose(part+".dat",B,(center,0,0)))[:,0])
        issues=[]
        if hi<136.5:issues.append("insufficient hub reach")
        if hi<157:issues.append("outer stop unsupported")
        if friction:issues.append("friction pin")
        if bearings<2:issues.append("single bearing")
        if free and lo>80-20*bearings-21:issues.append("inner stop unsupported")
        options.append(dict(part=part,bearings=bearings,independent=free,extent=[lo,hi],
                            problems=issues,gear_pieces=None if issues else (36 if free else 26)))
    viable=[r for r in options if not r["problems"]]
    if offers is None:offers=catalog()
    for r in viable:
        free=r["independent"]
        quantities={("3700",D):8 if free else 4,("3713",G):8 if free else 4,
                    ("32123",D):4,("3713",D):4,("4266",B):4,("4267",256):4,
                    (r["part"],G if free else B):4 if free else 2}
        require(sum(quantities.values())==r["gear_pieces"],"mount inventory")
        unknown=unpriced=cents=0
        for (part,c),n in quantities.items():
            offer=offers.get((part+".dat",c))
            if not offer:unknown+=n
            if not offer or offer[0]!="snapshot":unpriced+=n
            else:cents+=n*offer[2]
        r.update(unknown=unknown,unpriced=unpriced,total_cents=None if unpriced else cents)
    comparable=all(not r["unpriced"] for r in viable)
    return min(viable,key=lambda r:(independent is not None and r["independent"]!=independent,
               r["total_cents"] if comparable else r["unknown"],r["gear_pieces"])),options

def independent_gear(h,stations,bounds):
    groups=[]
    axes=[]
    stops=[]
    for z in stations:
        group=[]
        for side in (-1,1):
            shaft=Pose("44294.dat",G,(88*side,-22,z*20))
            group.append(shaft)
            orient=tuple(rotation((0,1,0),90*side).flat)
            for x in (50,70):
                matches=[p for p in h.bearings if p.origin==(side*x,-32,z*20)]
                require(len(matches)==1,"missing bearing")
                q=check(Port("round-bore",(0,10,0),Z).world(matches[0]),
                        Port("axle",(side*(x-88),0,0),X).world(shaft))
                require(q["aligned"],"misaligned shaft")
                axes.append(q)
            for p,c,x in [("3713",G,29),("3713",G,91),("32123",D,106),("4266",B,126),("4267",256,126),("3713",D,147)]:
                group.append(Pose(p+".dat",c,(side*x,-22,z*20),orient))
            lo,hi=sorted(bounds(shaft)[:,0]*side)
            inner,outer=group[-6],group[-5]
            gaps=[40-max(bounds(inner)[:,0]*side),min(bounds(outer)[:,0]*side)-80]
            require(np.allclose(gaps,1) and lo<=19 and hi>=157,"stop engagement")
            stops.append(dict(end_play=float(max(gaps)),shaft_overhang=float(min(19-lo,hi-157))))
        groups.append(group)
    return groups,axes,stops
