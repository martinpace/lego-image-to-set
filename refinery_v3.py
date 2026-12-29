"""Rolled casings and split fin refinery using the calibrated V2 axes."""
from refinery_v2 import (P,D,L,S,K,B,M,FACE,rotate,hub,ports,pods,pipe,snapshot,
                         Path,json,csv,offers,defaultdict,encode,parse,export)
import refinery_v2 as previous

out=Path("build/pipeline/refinery-v3")

def base(arms):
    # Continuous curved columns avoid studs against the hollow corner cutouts.
    corners=[rotate(p,k) for k,x in pods(arms) for p in pod(x)
             if p.level==6 and p.part=="85080"]
    cut={(p.x,p.z) for p in corners}
    for y in (0,3):
        for p in corners:yield P(p.part,p.color,p.x,p.z,y,p.turn)
        foot=set()
        for p in previous.base(arms):
            if p.level!=y:continue
            cells={(x,z) for x,z in p.cells() if not x%2 and not z%2}
            if cells & cut:foot.update(cells)
            else:yield p
        yield from previous.fill(foot-cut,y,y==3)
    yield from previous.fill(previous.ring(12),6,False)

def arm(a):
    end=16+a["length"]
    for x in (-4,-2,0,2):
        yield P("3039",L,x,end-2,3,2)
        yield P("3298",L,x,end-4,6,2)
    for z in range(12,end-4,2):
        for x,t in ((-4,3),(2,1)):yield P("3039",L,x,z,6,t)
        if end==24 and z in (16,18):
            if z==16:
                for x in (-2,0):yield P("3001",D,x,z,6,1)
        else:yield P("3001",D,-2,z,6)
        if z==end-6:
            for x in (-3,-1,1):yield P("3298",L,x,z,9,2)
            yield P("6636",L,-3,z,12)
            continue
        for x,t in ((-3,3),(1,1)):yield P("3039",L,x,z,9,t)
        yield P("3003",L,-1,z,9)
        # Recessed grill fields and thin service borders.
        for x in (-2,1):yield P("3069b",S,x,z,12,1)
        for j in (0,1):
            vent=(z-12)//2<a["vents"]
            yield P("2412b" if vent else "99563",K if vent else M,-1,z+j,12)

def pod(x):
    for y in (6,9,12):
        for dx,dz,t in ((0,0,0),(4,0,1),(4,4,2),(0,4,3)):
            yield P("85080",D,x+dx,14+dz,y,t)
        for dx,dz in ((0,2),(2,0),(2,2),(2,4),(4,2)):
            if y==9:
                yield P("3003",D,x+dx,14+dz,y)
            else:
                for j in (0,1):yield P("3004",B,x+dx,14+dz+j,y)
    for p in previous.pod(x):
        if p.z<14 or p.part=="44861" or (p.level==16 and p.z==15):
            yield p
    edge=x if x not in ports(x) else x+4
    yield P("3020",D,edge,14,15,1)
    yield P("3020",D,min(ports(x)),16,15)
    yield P("3795",D,x,18,15)
    for z in (16,18):
        for dx,t in ((0,3),(4,1)):yield P("15068",D,x+dx,z,16,t)
    yield P("3020",D,x+2,16,16,1)
    for j in range(4):yield P("2412b" if j in (1,2) else "99563",K if j in (1,2) else D,x+2,16+j,17)

def shaft():
    for p in previous.shaft():
        if p.level==42:continue
        if p.part!="3010":yield p
    for y in range(18,42,3):
        for k in range(4):yield rotate(P("3004",D,2,4,y),k)

def crown():
    for z in range(-6,6,2):
        if z in (-6,4):yield P("3034",D,-4,z,42)
        else:yield P("2445",D,-6,z,42)
    for k in range(4):
        for x,t in ((-4,3),(2,1)):
            for z in (4,5):yield rotate(P("60481a",D,x,z,43,t),k)
        for x in (-2,0):yield rotate(P("3068b",S,x,4,43),k)
    for x in (-4,-2,0,2):
        for z in range(-4,4):
            yield P("2412b" if -2<=x<=0 else "99563",K if -2<=x<=0 else D,x,z,43)

def design():
    arms=json.loads(Path("refinery-v2-layout.json").read_text())["arms"]
    groups=defaultdict(list)
    def add(name,pieces):
        for p in pieces:groups[p.level,"Face trim" if p.turn==FACE else name].append(p)
    add("Footings",base(arms))
    add("Reactor collar",hub(arms))
    for k,a in enumerate(arms):add("Ramp "+str(k+1),(rotate(p,k) for p in arm(a)))
    for j,(k,x) in enumerate(pods(arms)):
        name="Separator "+str(j+1)
        body=[rotate(p,k) for p in pod(x)]
        u=min(p.x for p in body if p.level==6)
        v=min(p.z for p in body if p.level==6)
        if v>=4:
            body.remove(next(p for p in body if (p.x,p.z,p.level)==(u+2,v+4,9)))
            body.extend([P("3004",D,u+2,v+4,9),P("11211",B,u+2,v+5,9,2)])
            add("Clasp",[P("99563",M,u+2,v+5,12,FACE)])
        add(name,body)
        add("Return pipes",[pipe(k,p) for p in ports(x)])
    add("Stack",shaft())
    add("Crown",crown())
    steps,names=[],[]
    for (y,name),ps in sorted(groups.items()):
        for i in range(0,len(ps),16):
            names.append(name)
            steps.append(ps[i:i+16])
    return steps,names

def build():
    steps,names=design()
    raw=encode("Brenodi refinery / 03",steps)
    if parse(raw)!=steps:raise ValueError("round trip")
    with snapshot.open() as f:prices=offers(csv.DictReader(f))
    r=export(raw,out,prices.values(),snapshot.name,list(csv.DictReader(Path("refinery-v3-parts.csv").read_text().splitlines())))
    (out/"model.ldr").write_bytes(raw)
    with (out/"modules.csv").open("w",newline="") as f:
        csv.writer(f).writerows([["step","module","level","quantity"]]+
            [[i,n,g[0].level,len(g)] for i,(n,g) in enumerate(zip(names,steps,strict=True),1)])
    print(r["pieces"],r["steps"],r["components"][-1],len(r["partial_support"]),r["without_family_evidence"])

if __name__=="__main__":build()
