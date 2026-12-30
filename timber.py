"""Stud-grid components for front-facing timber buildings. +Z faces the viewer."""
from engineering import Placement as P
from hall import lengths
from collections import defaultdict


WOOD,WALL,TRIM,GLASS,STONE,BLACK,WHITE=70,19,28,40,72,0,15
brick={8:"3007",6:"2456",4:"3001",3:"3002",2:"3003",1:"3004"}
plate={8:"3034",6:"3795",4:"3020"}
tile={8:"4162",6:"6636",4:"2431",2:"3069b"}

def strip(x,z,y,n,color=WOOD,vertical=False,stock=brick,offset=False):
    sizes=lengths(n,tuple(stock), (n-8,) if offset and n>8 else ())
    if not sizes:raise ValueError(f"no bond {n}")
    for size in sizes:
        yield P(stock[size],color,x,z,y,int(vertical)^(stock is brick and size==1))
        if vertical:z+=size
        else:x+=size

def platform(w,d,side,porch):
    # Recess the stair tongue into the foundation, then cross the seam at deck level.
    for z in range(-d,d+porch,2):
        a=w+side if z<d else w
        if z>=d+porch-4:
            for x in (-w,8):yield from strip(x,z,0,w-8,STONE)
        else:yield from strip(-a,z,0,2*a,STONE,offset=(z+d)%4==2)
    for x in range(-8,8,2):
        yield P("3034",WOOD,x,d+porch-4,0,1)
        for y in (1,2):yield P("3795",WOOD,x,d+porch-4,y,1)
    for x in range(-w-side,w+side,2):
        if -w<=x<w and x%4==0:
            yield from strip(x,-d,3,2*d-4,WOOD,True,plate)
            yield P("3034",WOOD,x,d-4,3,1)
            yield P("3020",WOOD,x,d+4,3,1)
        else:
            yield from strip(x,-d,3,2*d,WOOD,True,plate,offset=x%4==2)
            if -w<=x<w:yield from strip(x,d,3,porch,WOOD,True,plate)
    for z,y in [(d+porch,3),(d+porch+2,1)]:
        for j in (0,1):yield from strip(-8,z+j,y,16,WOOD,False,tile)

def glazed(x,z,y,n):
    """Two-stud pane units with a one-stud mullion between neighboring units."""
    for j in range(n):
        for dz in (0,1):yield P("3065",GLASS,x+3*j,z+dz,y)
        if j<n-1:yield P("3004",WOOD,x+3*j+2,z,y,1)

def wall(w,d,windows):
    for i in range(7):
        y=4+3*i
        yield from strip(-w,-d,y,2*w,WALL,offset=i%2)
        for x in (-w,w-2):
            yield from strip(x,-d+2,y,2*d-4,WALL,True,offset=i%2)
        # Central bearing wall supports the roof ties on both sides of the ridge.
        for z in (-2,0):yield from strip(-w+2,z,y,2*w-4,STONE,offset=i%2)
        z=d-2
        if i==6:
            yield from strip(-w,z,y,2*w,WALL,offset=True)
            continue
        left=-w
        for x,n in windows:
            yield from strip(left,z,y,x-left,WALL,offset=i%2)
            if n==0:
                # Set the door one stud behind the cladding.
                if i==3:
                    yield P("3004",WOOD,x,z,y)
                    yield P("11211",272,x+2,z,y,2)
                    yield P("99563",315,x+2,z,y+3,4)
                else:yield P("3010",WOOD,x,z,y)
                left=x+4
                continue
            width=3*n-1
            if i==3:
                for j in range(n):
                    for k in (0,2):
                        for dz in (0,1):yield P("3023b",GLASS,x+j*3,z+dz,y+k)
                    if j<n-1:yield P("3004",WOOD,x+j*3+2,z,y,1)
                    for dz in (0,1):yield P("3023b",WOOD,x+j*3,z+dz,y+1)
            elif 2<=i<=4:yield from glazed(x,z,y,n)
            else:yield from strip(x,z,y,width,WOOD if i in (1,5) else WALL)
            left=x+width
        yield from strip(left,z,y,w-left,WALL,offset=i%2)

def rail(x,z,length,y=4):
    for a in (x,x+length-1):
        for j in (0,3):yield P("3004",WOOD,a,z,y+j,1)
    yield from strip(x,z,y+6,length,WOOD,False,plate)
    for k in (0,1):yield from strip(x,z+k,y+7,length,TRIM,False,tile)

def porch(w,d,p):
    for x in (-8,6):
        for z in (d,d+p-2):
            for y in range(4,28,3):yield P("3003",WOOD,x,z,y)
            yield P("3002",WOOD,x if x<0 else x-1,z,28)
            yield P("3001",WOOD,x if x<0 else x-2,z,31)
    for x in range(-w,w):
        blocked=-8<=x<-6 or 6<=x<8
        if blocked:yield from strip(x,d+2,4,p-4,TRIM,True,tile)
        elif -6<=x<6:yield from strip(x,d,4,p,TRIM,True,tile)
        else:yield from strip(x,d,4,p-2,TRIM,True,tile)
    for start in (-w,8):
        sizes=lengths(w-8,(6,8,4))
        for length in sizes:
            yield from rail(start,d+p-2,length)
            start+=length
    # Two headers carry the transverse joists. Longest clear gap is twelve studs.
    for z in (d,d+p-2):yield P("4282",WOOD,-8,z,34)
    for x in range(-8,8,2):yield from strip(x,d,35,p,WOOD,True,plate)
    for z in range(d,d+p,2):
        for x in (-8,0):yield P("3034",WOOD,x,z,36)
        for x in (-10,0):yield P("3832",WOOD,x,z,37)

def lean_to(x,d,reverse):
    outer=x if reverse else x+6
    for a in (x,x+6):
        for z in (-d,-2,0,d-2):
            if z>d-2:continue
            for y in range(4,19,3):yield P("3003",WOOD,a,z,y)
    for a in (x,x+6):
        for z in (-d,0):yield P("3832" if d==10 else "3034",WOOD,a,z,19,1)
    for z in range(-d,d,2):
        yield P("3034",WOOD,x,z,20)
        yield P("3298",WOOD,outer if reverse else outer-1,z,21,3 if reverse else 1)
        yield from strip(x+3 if reverse else x,z,21,5)
        yield P("3298",WOOD,x+2 if reverse else x+3,z,24,3 if reverse else 1)
        yield from strip(x+5 if reverse else x,z,24,3)
        for j in (0,1):yield P("2431",WOOD,x+4 if reverse else x,z+j,27)
    yield from rail(x+2,d-2,4)

def plane(x,z,y,width,depth,front):
    """Paired 33 degree slope runs advance two studs per brick course."""
    for i in range((depth-2)//2):
        a=depth-2*i
        row=z+a-3 if front else z-a
        for u in range(x,x+width,2):yield P("3298",WOOD,u,row,y+3*i,2 if front else 0)
        for b in range(0,a-4,2):
            yield from strip(x,z+b if front else z-b-2,y+3*i,width,WOOD,offset=i%2)
        last=z+a-4 if front else z-a+3
        for u in range(x,x+width,2):yield P("3004",WOOD,u,last,y+3*i)

def gable(x,z,y,width,depth,emblem=False,join=None):
    """45 degree eaves around a hollow center with cross walls and an optional horn mount."""
    if width%2 or width<4 or depth%2 or depth<4:raise ValueError("gable dimensions")
    if join is not None and (join not in range(z+2,z+depth,2)):raise ValueError("gable joint")
    if emblem and width<12:raise ValueError("insufficient emblem clearance")
    center=x+width//2
    joint=() if join is None else (join-2,join)
    for i in range(width//2-1):
        a=x+i;b=x+width-i
        level=y+3*i
        for v in range(z,z+depth,2):
            yield P("3039",WOOD,a,v,level,3)
            yield P("3039",WOOD,b-2,v,level,1)
            mid=b-a-4
            if not mid:continue
            u=a+2
            if i==0 and v in joint and mid>=4:
                if v==join-2:
                    for j in range(u,b-2,2):yield P("3001",WOOD,j,v,level,1)
            elif v==z+depth-2 and emblem:
                if mid>2:
                    for j in (u,center+1):yield from strip(j,v,level,mid//2-1)
                if i==0:
                    yield P("3002",WHITE,center-1,v,level,1)
                elif i==2:
                    yield P("3003",TRIM,center-1,v,level)
                    yield P("3069b",WHITE,center-1,v+2,level)
                elif i==1:
                    yield P("3003",WOOD,center-1,v,level)
                    for j,t in ((-1,3),(0,1)):yield P("87087",WHITE,center+j,v+2,level,t)
                    yield P("13564",WHITE,center-4,v+2,level+3,8)
                    yield P("13564",WHITE,center+1,v+2,level+3,9)
                else:yield P("3003",TRIM,center-1,v,level)
            elif mid>=10 and v not in (z,z+depth-2,*joint):
                for j in (u,x+width//2+2):yield from strip(j,v,level,mid//2-2,WOOD)
            else:
                yield from strip(u,v,level,mid,WOOD)
    for a in (x+width//2-1,x+width//2):
        yield from strip(a,z,y+3*(width//2-1),depth,WOOD,True,tile)

def roof(w,d,dormer=True):
    for x in range(-w,w,2):
        for z in (-d,0):yield P("3832" if d==10 else "3034",WOOD,x,z,25,1)
    yield from plane(-w,0,26,2*w,d,False)
    yield from plane(-w,0,26,w-10,d,True)
    yield from plane(16 if dormer else 10,0,26,w-16 if dormer else w-10,d,True)
    # Recessed dormer with its own short gable.
    if dormer:
        for i in range((d-2)//2):
            for z in range(0,d-2,2):
                if z==d-4 and i in (1,2):
                    for x in (10,14):yield P("3003",WOOD,x,z,26+i*3)
                    yield from glazed(12,z,26+i*3,1)
                else:yield P("2456",WOOD,10,z,26+i*3)
        for x in (10,12,14):yield P("3039",WOOD,x,d-2,26,2)
    ridge=26+(d-2)//2*3
    if dormer:yield from gable(10,0,ridge,6,d-2)
    for y in range(26,38,3):
        for z in range(0,d,2):yield from strip(-10,z,y,20,WOOD,offset=(y==29))
    for z in (-2,-1):
        yield from strip(-w,z,ridge,2*w,WOOD,False,tile)
    for z in (0,1):
        yield from strip(-w,z,ridge,w-10,WOOD,False,tile)
        yield from strip(16 if dormer else 10,z,ridge,w-16 if dormer else w-10,WOOD,False,tile)

def compose(width=40,depth=20,porch_depth=8,windows=((-15,1),(-2,0),(8,3)),dormer=True,emblem=True):
    if width not in (40,44,48) or depth not in (16,20) or porch_depth!=8:raise ValueError("unsupported shell dimensions")
    w=width//2;d=depth//2
    if type(dormer)!=bool or type(emblem)!=bool:raise ValueError("roof options")
    edge=-w
    for x,n in windows:
        if type(x)!=int or type(n)!=int or not 0<=n<=4 or x<edge+1:raise ValueError("overlapping facade")
        edge=x+(3*n-1 if n else 4)
    if edge>=w or [x for x,n in windows if not n]!=[-2]:raise ValueError("facade bounds or entrance")
    parts=defaultdict(list)
    for label,items in [
        ("Foundation",platform(w,d,8,porch_depth)),("Timber wall",wall(w,d,windows)),
        ("Porch",porch(w,d,porch_depth)),("Left cover",lean_to(-w-8,d,True)),
        ("Right cover",lean_to(w,d,False)),("Main roof",roof(w,d,dormer)),
        ("Entry gable",gable(-10,0,38,20,d+porch_depth,emblem,d))]:
        for p in items:
            name={4:"Door handle",8:"Horn pair",9:"Horn pair"}.get(p.turn,label)
            parts[p.level,name].append(p)
    steps=[];names=[]
    for (y,name),ps in sorted(parts.items()):
        for i in range(0,len(ps),16):
            steps.append(ps[i:i+16]);names.append(name)
    return steps,names
