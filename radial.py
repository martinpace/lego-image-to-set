"""Parametric orthogonal process building. Arm zero projects toward +Z."""
from engineering import Placement as P,encode,validate
from hall import line

def rotate(p,n):
    x,z=p.x,p.z
    w,d,_=p.size
    for _ in range(n):x,z,w,d=z,-x-w,d,w
    return P(p.part,p.color,x,z,p.level,(p.turn-n)%4)

def pad(arms,extend=False):
    cells={(x,z) for x in range(-8,8,2) for z in range(-8,8,2) if abs(x+1)+abs(z+1)<=12}
    for k,arm in enumerate(arms):
        tip=2 if extend and arm["roof"]=="ramp" else 0
        for z in range(8,8+arm["length"]+tip,2):
            for x in range(-4,4,2):
                p=rotate(P("3003",72,x,z,0),k)
                cells.add((p.x,p.z))
        for x,active in zip((-8,4),arm["pods"],strict=True):
            if active:
                for i in (x,x+2):
                    for j in (10,12):
                        p=rotate(P("3003",72,i,j,0),k)
                        cells.add((p.x,p.z))
    return cells

def fill(cells,y,vertical):
    left=set(cells)
    while left:
        x,z=min(left)
        n=0
        while (x+int(not vertical)*n,z+int(vertical)*n) in left:
            left.remove((x+int(not vertical)*n,z+int(vertical)*n))
            n+=2
        if n>8 and (x if vertical else z)%4:
            yield P("3001",72,x,z,y,int(vertical))
            if vertical:z+=4
            else:x+=4
            n-=4
        yield from line(x,z,y,n,vertical)

def wing(a):
    end=8+a["length"]
    if a["roof"]=="ramp":
        for x in range(-4,4,2):yield P("3039",71,x,end,3,2)
    for z in range(8,end,2):
        if z==end-2 and a["roof"]=="ramp":
            for x in range(-4,4,2):yield P("3039",71,x,z,6,2)
        else:
            for x,t in ((-4,3),(2,1)):yield P("3039",71,x,z,6,t)
            yield P("3001",72,-2,z,6)
    for i,z in enumerate(range(8,end-(2 if a["roof"]=="ramp" else 0),2)):
        for x in (-3,1):yield P("3068b",379,x,z,9)
        for j in range(2):
            yield P("2412b" if i<a["vents"] else "99563",0 if i<a["vents"] else 315,-1,z+j,9)

def tank(x):
    port=x+2 if x<0 else x
    for i in range(3):
        for j in (0,2):
            yield P("3001",272 if i!=1 else 72,x+(j if i%2 else 0),10+(0 if i%2 else j),6+3*i,i%2)
    for j in (0,2):
        if x+j!=port:yield P("3068b",379,x+j,10,15)
        yield P("99563",315,x+j,12,15)
        yield P("2412b",0,x+j,13,15)
    yield P("3003",72,port,6,12)
    yield P("3795",72,port,6,15,1)
    for z in range(6,12):
        yield P("99563",315 if z in (7,10) else 72,port,z,16)

def shoulder(arms):
    for z in range(-8,8,2):
        a=6 if z in (-8,6) else 8
        yield from line(-a,z,6,2*a)
    for k in range(4):
        for x in range(-6,6,2):
            socket=(x==-6 and arms[k]["pods"][0]) or (x==4 and arms[k]["pods"][1])
            yield rotate(P("3003" if socket else "3039",71,x,6,9,2),k)
    for z in range(-6,6,2):yield from line(-6,z,9,12)

def shaft(courses,windows):
    for i in range(courses):
        y=12+3*i
        for k in range(4):
            yield rotate(P("3003",72,-5,3,y),k)
            if k==0:
                for x in (-3,2):yield P("3004",72,x,3,y,1)
                continue
            for x in (-3,-1,1):
                yield rotate(P("2877",72,x,4,y),k)
                yield rotate(P("3004",72,x,3,y),k)
        for z in (-3,-1,1):yield from line(-3,z,y,6)
        if i in windows:
            yield P("30414",72,-2,3,y,2)
            for x in (-2,0):yield P("3069b",43,x,3,y+3,4)
        else:
            yield P("3010",72,-2,3,y)
            if not windows:
                for x in (-2,0):yield P("2877",72,x,4,y)

def crown(y,kind):
    for z in range(-5,5,2):yield P("3832",72,-5,z,y)
    for k in range(4):
        for x in (-5,-3,-1,1):
            if kind=="fins" and x in (-5,-3):
                yield rotate(P("3003",72,x,3,y+1),k)
                yield rotate(P("3039",71,x,3,y+4,0),k)
            else:yield rotate(P("3068b",379,x,3,y+1),k)
    for z in range(-3,3):
        for x in (-3,-1,1):yield P("2412b",0,x,z,y+1)

def compose(courses,crown_style,arms,windows,*,tie_noses=False):
    if courses not in range(4,9) or crown_style not in ("flat","fins") or len(arms)!=4:
        raise ValueError("invalid radial geometry")
    if any(i not in range(courses) for i in windows):raise ValueError("window height")
    for a in arms:
        if a["length"] not in (6,8,10,12) or a["roof"] not in ("flat","ramp") or a["vents"] not in range(4):
            raise ValueError("invalid arm")
    groups={}
    def add(name,items):
        for p in items:
            level=p.level if p.turn<4 else p.level-1
            groups.setdefault((level,name),[]).append(p)
    cells=pad(arms)
    base=pad(arms,True)
    for k,a in enumerate(arms):
        if k%2 or a["roof"]!="ramp":continue
        for x in (-4,-2,0,2):
            long=tie_noses and x in (-2,0)
            tie=rotate(P("2456" if long else "3001",72,x,(4 if long else 6)+a["length"],0,1),k)
            base.difference_update((u,v) for u,v in tie.cells() if not u%2 and not v%2)
            add("Base",[tie])
    add("Base",fill(base,0,False))
    if tie_noses:
        for k,a in enumerate(arms):
            if k%2 or a["roof"]!="ramp":continue
            tie=rotate(P("3007",72,-4,6+a["length"],3),k)
            cells.difference_update(tie.cells())
            add("Cross bonds",[tie])
    add("Cross bonds",fill(cells,3,True))
    add("Shoulders",shoulder(arms))
    for k,a in enumerate(arms):
        label=("Front","Right","Rear","Left")[k]
        add(label+" wing",(rotate(p,k) for p in wing(a)))
        for j,x in enumerate((-8,4)):
            if a["pods"][j]:add(label+" pod "+str(j+1),(rotate(p,k) for p in tank(x)))
    add("Fluted shaft",shaft(courses,windows))
    add("Crown",crown(12+3*courses,crown_style))
    steps,names=[],[]
    for (level,name),parts in sorted(groups.items()):
        for i in range(0,len(parts),20):
            steps.append(parts[i:i+20])
            names.append(name+" / "+str(level))
    validate(steps)
    return encode("Brenodi refinery / radial study",steps),names
