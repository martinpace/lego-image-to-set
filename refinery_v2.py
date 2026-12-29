"""A larger, faceted refinery derived from the calibrated radial benchmark."""
from collections import defaultdict
from pathlib import Path
import csv,json
from engineering import Placement as P, BAR,BAR_X,FACE,encode,parse,export
from radial import rotate,fill
from supports import offers

D,L,S,K,B,M=72,71,379,0,272,315
out=Path("build/pipeline/refinery-v2")
snapshot=Path("barracks-us-20261228.csv")

def ring(r):
    return {(x,z) for x in range(-r,r,2) for z in range(-r,r,2) if abs(x+1)+abs(z+1)<=r+6}

def extent(a):
    return 16+a["length"]

def pods(arms):
    for k,a in enumerate(arms):
        for x,enabled in zip((-10,4),a["pods"],strict=True):
            if enabled:yield k,x

def base(arms):
    foot=ring(12)
    for k,a in enumerate(arms):
        for z in range(12,extent(a)-2,2):
            for x in range(-4,4,2):
                p=rotate(P("3003",D,x,z,0),k)
                foot.add((p.x,p.z))
    for k,x in pods(arms):
        for u in range(x,x+6,2):
            for v in (14,16,18):
                p=rotate(P("3003",D,u,v,0),k)
                foot.add((p.x,p.z))
    ground=foot.copy()
    for k,a in enumerate(arms):
        for x in range(-4,4,2):
            tie=rotate(P("2456",D,x,extent(a)-6,0,1),k)


            ground.difference_update((u,v) for u,v in tie.cells() if not u%2 and not v%2)
            yield tie
    yield from fill(ground,0,False)
    for k in (0,2):
        tie=rotate(P("3007",D,-4,extent(arms[k])-4,3),k)
        foot.difference_update((u,v) for u,v in tie.cells() if not u%2 and not v%2)
        yield tie
    yield from fill(foot,3,True)
    yield from fill(ring(12),6,False)

def arm(a):
    end=16+a["length"]
    for x in (-4,-2,0,2):
        yield P("3039",L,x,end-2,3,2)
        yield P("3039",L,x,end-4,6,2)
    for z,y in ((end-2,6),(end-4,9)):
        for x in (-4,0):yield P("2431",L,x,z,y)
    for z in range(12,end-4,2):
        for x,t in ((-4,3),(2,1)):yield P("3039",L,x,z,6,t)
        yield P("3001",D,-2,z,6)
        if z==end-6:
            for x in (-3,-1,1):yield P("3039",L,x,z,9,2)
            yield P("6636",L,-3,z,12)
            continue
        for x,t in ((-3,3),(1,1)):yield P("3039",L,x,z,9,t)
        yield P("3003",L,-1,z,9)
        # Recessed grill fields and thin service borders.
        for x in (-2,1):yield P("3069b",S,x,z,12,1)
        for j in (0,1):
            vent=(z-12)//2<a["vents"]
            yield P("2412b" if vent else "99563",K if vent else M,-1,z+j,12)

def hub(arms):
    for r,y in ((10,9),(8,12),(6,15)):
        yield from fill(ring(r),y,y==12)
        for k in range(4):
            for x in range(-6,6,2):
                if r==10 and ((x==-6 and arms[k]["pods"][0]) or (x==4 and arms[k]["pods"][1])):continue
                yield rotate(P("3039",L,x,r,y,2),k)
    # Corner steps outside the shoulder rings.
    for k in range(4):
        for x,z,y in [(-8,8,12),(6,8,12)]:
            yield rotate(P("3068b",S,x,z,y),k)
        for x in (-4,-2,0,2):
            yield rotate(P("99563",D,x,10,12),k)
            yield rotate(P("99563",M if x in (-4,2) else D,x,8,15),k)
        for x in (-6,-4,-2,0,2,4):
            yield rotate(P("99563",S,x,6,18),k)

def ports(x):
    return (4,6) if x>0 else (-8,-6)

def pod(x):
    for i in range(3):
        y=6+i*3
        for j in (0,2,4):
            if i==1:
                yield P("2456",D,x+j,14,y,1)
            else:
                yield P("3001",B,x,14+j,y)
                yield P("3004",B,x+4,14+j,y)
                yield P("3004",B,x+4,15+j,y)
    # Lower link and paired pipe saddles.
    for port in ports(x):
        for y in (9,12):
            yield P("3003",D,port,10,y)
        yield P("3795",D,port,10,15,1)
        for z in (11,14):
            yield P("44861",K,port,z,16,int(port%4==0)*2)
        for z in (10,15):yield P("99563",M,port,z,16)
    for z in (14,16,18):
        for u in range(x,x+6,2):
            if z==14 and u in ports(x):continue
            if z==18:yield P("3039",L,u,z,15,2)
            elif z==14:yield P("3039",L,u,z,15,0)
            else:yield P("3003",D,u,z,15)
    for u in range(x,x+6,2):
        if u in ports(x):
            yield P("3068b",S,u,16,18)
        else:yield P("3020",D,u,15,18,1)
        if u not in ports(x):
            for z in range(15,19):yield P("99563",M if z in (15,18) else D,u,z,19)

def pipe(k,port):
    pts=[rotate(P("44861",K,port,z,16,int(port%4==0)*2),k).clip_cell() for z in (11,14)]
    u,v=min(pts)
    return P("30374",L,u,v,17,BAR_X if k%2 else BAR)

def shaft():
    for i in range(8):
        y=18+i*3
        yield from fill(ring(4),y,i%2)
        for k in range(4):
            for x in (-4,-2,0,2):
                if x==2:
                    yield rotate(P("3010",D,x,4,y),k)
                    yield rotate(P("3004",379 if i in (0,7) else D,x,5,y),k)
                elif x==-4:
                    yield rotate(P("3003",D,x,4,y),k)
                elif k==0 and i in (1,6):
                    if x==-2:yield P("30414",D,x,4,y,2)
                    yield P("99563",315 if i==6 else D,x,4,y+3,FACE)
                else:
                    yield rotate(P("2877",D,x,4,y),k)
        if i==7:
            for k in range(4):
                yield rotate(P("99563",D,4,4,42),k)

def crown():
    for z in range(-6,6,2):
        if z in (-6,4):yield P("3034",D,-4,z,42)
        else:yield P("2445",D,-6,z,42)
    for k in range(4):
        for x in (-4,-2,0,2):
            if x in (-4,2):
                yield rotate(P("3003",D,x,4,43),k)
                yield rotate(P("3039",L,x,4,46,0),k)
            else:yield rotate(P("3068b",S,x,4,43),k)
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
            body=[p for p in body if p.level!=9 or not (u<=p.x<u+6 and v<=p.z<v+6)]
            for dz in (0,2):body.append(P("2456",D,u,v+dz,9))
            for dx in (0,4):body.append(P("3004",379,u+dx,v+4,9))
            body.extend([P("3004",D,u+2,v+4,9),P("30414",D,u,v+5,9,2),P("2877",D,u+4,v+5,9)])
            add("Clasp",[P("99563",M,u,v+5,12,FACE),P("2412b",K,u+2,v+5,12,FACE)])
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
    raw=encode("Brenodi refinery / 02",steps)
    if parse(raw)!=steps:raise ValueError("round trip")
    with snapshot.open() as f:prices=offers(csv.DictReader(f))
    r=export(raw,out,prices.values(),snapshot.name)
    (out/"model.ldr").write_bytes(raw)
    with (out/"modules.csv").open("w",newline="") as f:
        csv.writer(f).writerows([["step","module","level","quantity"]]+
            [[i,n,g[0].level,len(g)] for i,(n,g) in enumerate(zip(names,steps,strict=True),1)])
    print(r["pieces"],r["steps"],r["components"][-1],len(r["partial_support"]),r["historical_estimate"]["subtotal_cents"])

if __name__=="__main__":build()
