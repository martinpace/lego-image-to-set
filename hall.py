"""Composable straight industrial hall. +Z is the entrance."""
from dataclasses import dataclass
from functools import lru_cache
from engineering import Placement as P,encode,validate

@dataclass(frozen=True)
class Hall:
    width:int
    courses:int
    bays:int
    braces:int
    opening:int

    def __post_init__(self):
        if any(type(n)!=int for n in vars(self).values()):raise ValueError("integer dimensions")
        if self.width not in (12,16,20) or self.courses not in (4,6,8):raise ValueError("unsupported scale")
        if not 1<=self.bays<=8 or not 0<=self.braces<=min(self.depth//2,10):raise ValueError("bay count or brace pitch")
        if self.opening not in (0,4,6,8) or self.opening>self.width-4:raise ValueError("portal width")

    @property
    def depth(self):return self.bays*6+2

    @property
    def ribs(self):
        if self.braces==1:return [self.depth-2]
        return [2*round(i*(self.depth//2-1)/(self.braces-1)) for i in range(self.braces)]

@lru_cache(None)
def lengths(total,allowed,avoid=()):
    if not total:return ()
    for n in allowed:
        if n<=total and total-n not in avoid:
            tail=lengths(total-n,allowed,avoid)
            if tail is not None:return (n,)+tail
    return None

def line(x,z,y,n,vertical=False,plate=False,avoid=(),color=72):
    parts={12:"2445",10:"3832",8:"3034",6:"3795",4:"3020"} if plate else {
        8:"3007",6:"2456",4:"3001",3:"3002",2:"3003",1:"3004"}
    sizes=lengths(n,tuple(parts),avoid)
    if not sizes:raise ValueError("cannot tile line")
    for size in sizes:
        yield P(parts[size],color,x,z,y,int(vertical)^(size==1))
        if vertical:z+=size
        else:x+=size

def foundation(h):
    w,d=h.width,h.depth
    for z in range(0,d,2):
        a=h.courses+2 if z in h.ribs else 0
        yield from line(-a,z,0,w+2*a,plate=True,avoid=(a,a+w) if a else ())
    if h.opening:
        for x in range((w-h.opening)//2,(w+h.opening)//2,2):
            yield P("3020",72,x,d,0,1)

def lock(h):
    w,d=h.width,h.depth
    for x in range(0,w,2):
        extra=4 if (w-h.opening)//2<=x<(w+h.opening)//2 else 0
        # Do not leave a seam at the edge of the stair extension.
        yield from line(x,0,1,d+extra,True,True,(4,) if extra else ())
    for z in h.ribs:
        for x in (-h.courses-2,w):
            yield from line(x,z,1,h.courses+2,plate=True)

def tied(h,i,z):
    return i%2 and i<h.courses-1 and z in h.ribs and z!=h.depth-4

def shell(h,i):
    w,d=h.width,h.depth
    y=2+i*3
    # Reverse the running bond every other course.
    for x in (0,w-2,w//2-1):
        span=d-6
        if x!=w//2-1 and i%2 and i<h.courses-1:
            start=2
            for z in sorted(set(h.ribs)|{d-4}):
                if z==d-4 or (2<=z<d-4 and tied(h,i,z)):
                    if z>start:yield from line(x,start,y,z-start,True)
                    start=z+2
        elif i%2 and span>4:
            yield P("3001",72,x,2,y,1)
            yield from line(x,6,y,span-4,True)
        else:yield from line(x,2,y,span,True)
    inset=2 if tied(h,i,0) else 0
    yield from line(inset,0,y,w-2*inset)
    yield from line(0,d-4,y,w,color=0 if h.opening else 72)

def facade(h,i):
    w,d,g=h.width,h.depth,h.opening
    y=2+i*3
    inset=2 if tied(h,i,d-2) else 0
    if not g:
        yield from line(inset,d-2,y,w-2*inset)
        return
    side=(w-g)//2
    if i==h.courses-1:
        yield from line(0,d-2,y,side-1)
        yield P({4:"2456",6:"3007",8:"3006"}[g],0 if g==8 else 72,side-1,d-2,y)
        yield from line(w-side+1,d-2,y,side-1)
    else:
        for x in (inset,w-side):
            for j in range(x,x+side-inset-1,2):
                yield P("3004",379,j,d-2,y)
                yield P("2877",71 if i==0 else 72,j,d-1,y)
            if side%2:yield P("3004",72,x+side-inset-1,d-2,y,1)

def brace(h,i,z,right):
    n=h.courses-1-i
    y=2+i*3
    yield P("3039",71,h.width+n if right else -n-2,z,y,1 if right else 3)
    extension=2 if tied(h,i,z) else 0
    if n:yield from line(h.width-extension if right else -n,z,y,n+extension)

def stair(h,k):
    if k==2:
        yield from line((h.width-h.opening)//2,h.depth-2,4,h.opening,plate=True)
    else:
        for x in range((h.width-h.opening)//2,(h.width+h.opening)//2,2):
            yield P("3795" if k==0 else "3020",72,x,h.depth-2,2+k,1)

def roof(h):
    half=h.width//2
    for z in range(0,h.depth,2):
        for x in (0,half):
            yield P({6:"3795",8:"3034",10:"3832"}[half],72,x,z,2+h.courses*3)

def bay(h,z):
    y=3+h.courses*3
    for x in (0,h.width-2):
        yield P("3020",72,x,z,y,1)
        for dz in (0,2):yield P("99563",379,x,z+dz,y+1)
    for x in range(2,h.width-2,2):
        for j in range(4):yield P("3069b",43,x,z+j,y)

def compose(h):
    groups=[]
    names=[]
    def add(name,items):
        group=list(items)
        if group:
            groups.append(group)
            names.append(name)
    add("Foundation",foundation(h))
    add("Cross ties",lock(h))
    if h.opening:
        for k in range(3):add("Stair "+str(k+1),stair(h,k))
    for i in range(h.courses):
        add("Shell "+str(i+1),shell(h,i))
        add("Front "+str(i+1),facade(h,i))
        for right in (False,True):
            add(("Right" if right else "Left")+" ribs "+str(i+1),
                (p for z in h.ribs for p in brace(h,i,z,right)))
    add("Roof deck",roof(h))
    y=3+h.courses*3
    for z in range(0,h.depth,6):
        add("Frame "+str(z//6+1),line(0,z,y,h.width,plate=True,avoid=(h.width//2,)))
        add("Cap "+str(z//6+1),(P("99563",379,x,z,y+1) for x in range(0,h.width,2)))
        if z+2<h.depth:
            pieces=list(bay(h,z+2))
            add("Glazing "+str(z//6+1),(p for p in pieces if p.level==y))
            add("Edge trim "+str(z//6+1),(p for p in pieces if p.level==y+1))
    validate(groups)
    return encode("Industrial hall / reference study",groups),names
