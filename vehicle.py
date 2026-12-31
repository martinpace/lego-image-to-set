"""Four-wheel display vehicle. Stud origin on centerline at nose, +Z rear."""
from collections import defaultdict,Counter
from math import hypot
import numpy as np
from connectors import Pose,Port,check,rotation,I,X,Z
from scene import require

D,G,B,R,S=72,71,0,70,308
# file, length along x, depth, height in plates
STOCK={"3001":(4,2,3),"3003":(2,2,3),"3004":(2,1,3),"3007":(8,2,3),
 "2456":(6,2,3),"3010":(4,1,3),"3700":(2,1,3),"2877":(2,1,3),
 "11211":(2,1,3),"3034":(8,2,1),"3035":(8,4,1),"3032":(6,4,1),
 "3036":(8,6,1),"3031":(4,4,1),"3020":(4,2,1),"3022":(2,2,1),
 "3023b":(2,1,1),"3795":(6,2,1),"3710":(4,1,1),"3039":(2,2,3),
 "3298":(2,3,3),"3069b":(2,1,1),"2431":(4,1,1),"4162":(8,1,1),
 "3068b":(2,2,1),"2412b":(2,1,1),"6222":(4,4,3),"60474":(4,4,1)}
STOCK.update({"11477":(1,2,2),"3024":(1,1,1),"3070b":(1,1,1)})
STOCK.update({"50950":(1,3,3),"15068":(2,2,2),"93273":(1,4,2),"3622":(3,1,3),
              "41539":(8,8,1),"4079":(2,2,1)})
STOCK.update({"3005":(1,1,3),"3065":(2,1,3),"3009":(6,1,3),"3008":(8,1,3),
              "3062b":(1,1,3),"3957a":(1,1,1)})
TILES={"3069b","2431","4162","3068b","2412b","11477","3070b","3957a"}


def wheel_fit(image,box):
    """Search local ellipse outlines around an assisted wheel annotation."""
    x,y,r,b=box
    cx,cy=(x+r)/2,(y+b)/2
    rx,ry=(r-x)/2,(b-y)/2
    require(min(rx,ry)>5,"wheel too small")
    angles=np.linspace(0,2*np.pi,96,endpoint=False)
    trials=[]
    for dx in (-.06,0,.06):
        for dy in (-.06,0,.06):
            for scale in (.92,.96,1,1.04,1.08):
                u,v=cx+rx*dx,cy+ry*dy
                def ring(f):
                    xx=np.rint(u+rx*f*np.cos(angles)).astype(int)
                    yy=np.rint(v+ry*f*np.sin(angles)).astype(int)
                    return image[np.clip(yy,0,len(image)-1),np.clip(xx,0,image.shape[1]-1)].astype(float)
                contrast=ring(scale+.05)-ring(scale-.05)
                trials.append(dict(center=[u,v],diameter=2*ry*scale,
                                   contrast=float(np.mean(np.clip(contrast,-35,35)))))
    best=max(trials,key=lambda t:t["contrast"])
    require(best["contrast"]>1,"ambiguous tire boundary")
    return best


def recognize(scene,diameter=8,image=None,*,wheelbases=(14,16,18),overhang=5,projection=.8):
    require(scene["frame"] and scene["subjects"],"empty evidence")
    wheels=sorted((v["box"] for v in scene["subjects"].values() if v["kind"]=="wheel"),key=lambda b:b[3],reverse=True)
    require(len(wheels)==2,"two near-side wheel regions required")
    (a,b,c,d),(e,f,g,h)=wheels
    fits=[wheel_fit(image,w) for w in wheels] if image is not None else []
    if fits:
        dx,dy=np.subtract(fits[1]["center"],fits[0]["center"])
        ratio=hypot(dx,dy)/(sum(t["diameter"] for t in fits)/2)
    else:
        dx,dy=(e+g-a-c)/2,(f+h-b-d)/2
        ratio=hypot(dx,dy)/((d-b+h-f)/2)
    require(1<ratio<3 and dx!=0,"ambiguous wheel stations")
    # Oblique view foreshortens the wheelbase. Try a bounded set of even lengths.
    require(0<projection<=1 and diameter>0 and wheelbases and overhang>=0,"scale assumptions")
    choices=[dict(length=wb+2*overhang,wheelbase=wb,error=abs(wb/diameter-ratio/projection)) for wb in wheelbases]
    return dict(visible=2,inferred=2,wheel_fits=fits,screen_ratio=ratio,front="left" if dx>0 else "right",
                choices=sorted(choices,key=lambda x:x["error"]),
                features=sorted(v["kind"] for v in scene["subjects"].values() if v["first"]==0))


class Hull:
    def __init__(self):
        self.layers=defaultdict(list)
        self.cells={}
        self.studs={}
        self.links=[]
        self.parts=[]
        self.support=[]
        self.bearings=[]
        self.calls=[]

    def add(self,p,c,x,z,y,t=0):
        w,d,h=STOCK[p]
        if t%2:w,d=d,w
        points={(i,j) for i in range(x,x+w) for j in range(z,z+d)}
        index=len(self.parts)
        bearing=set()
        for i,j in points:
            for k in range(y,y+h):
                require((i,j,k) not in self.cells,f"overlap {p} at {i,j,k}")
                self.cells[i,j,k]=index
            if (i,j,y) in self.studs:
                self.links.append((index,self.studs[i,j,y]))
                bearing.add((i,j))
        self.support.append((p,x,z,y,bearing,points))
        studs=points
        delta=0
        if p in ("3039","3298"):
            require(t in (0,2),"slope orientation")
            delta=10*(d-1)
            studs={(i,j) for i,j in points if j==(z if t else z+d-1)}
        if p in TILES or p in ("50950","93273","15068","4079"):studs=set()
        for i,j in studs:self.studs[i,j,y+h]=index
        pose=Pose(p+".dat",c,(20*x+10*w,-8*(y+h),20*z+10*d+(delta if not t else -delta)),
                  tuple(rotation((0,1,0),90*t).flat))
        self.calls.append((p,c,x,z,y,t))
        self.parts.append(pose)
        if p in ("11477","93273","15068"):
            pose=pose.move((0,16,0))
            self.parts[-1]=pose
        self.layers[y].append(pose)
        if p=="3700":self.bearings.append(pose)
        return pose

    def audit(self):
        parents=list(range(len(self.parts)))
        def find(i):
            while i!=parents[i]:i=parents[i]
            return i
        for i,j in self.links:parents[find(i)]=find(j)
        require(len(set(map(find,range(len(parents)))))==1,"disconnected hull")
        loose=[(p,x,z,y) for p,x,z,y,s,_ in self.support if y>0 and not s]
        require(not loose,"unsupported "+str(loose[:4]))
        return dict(hull_parts=len(self.parts),stud_contacts=len(self.links),
                    partial_bearings=sum(bool(s) and s!=pts for _,_,_,_,s,pts in self.support),
                    single_contacts=sum(len(s)==1 for _,_,_,_,s,_ in self.support))


def running_gear(hull,stations):
    parts=[]
    axes=[]
    for station in stations:
        axle=Pose("50451.dat",B,(0,-22,station*20))
        bearings=[p for p in hull.bearings if p.origin[2]==station*20]
        require(len(bearings)==2,"paired bearings")
        for p in bearings:
            port=Port("round-bore",(0,10,0),Z).world(p)
            q=check(port,Port("axle",(p.origin[0],0,0),X).world(axle))
            require(q["aligned"],"bearing alignment")
            axes.append(q)
        parts.append(axle)
        for side in (-1,1):
            orient=tuple(rotation((0,1,0),90*side).flat)
            for p,c,x in [("3713",G,91),("32123",D,106),("4266",B,126),("4267",256,126)]:
                parts.append(Pose(p+".dat",c,(side*x,-22,station*20),orient))
    return parts,axes


def vehicle(length,features,service=False):
    require(length in (24,26,28),"unsupported chassis")
    hull=Hull()
    add=hull.add
    stations=[5,length-5]
    # Lower skin and paired transverse bearing stations.
    for z in range(0,length,2):
        add("3035" if not z else "3034",B,-4,z if z else -2,0)
        if z+1 in stations:
            for x in (-4,3):add("3700",D,x,z,1,1)
        else:
            for x in (-4,2):add("3003",D,x,z,1)
            if z in (0,length-2,8,length-10):add("3001",B,-2,z,1)
    for x in (-8,0):add("3035",D,x,-4,1)
    for x in (-8,-4,0,4):add("3031",B,x,-4,2)
    for x in (-8,0):add("3034",D,x,-4,3)
    for x in (-8,-2,6):add("3020" if x==-2 else "3022",G,x,-2,3)
    for x in (-6,2):add("3020",D,x,-2,3)
    for x in (-6,4):
        add("3298",D,x,-4,4)
        add("3004",D,x,-1,4)
        if service:
            add("3039",D,x,-2,7)

        else:add("3298",D,x,-2,7)
        if service:
            add("11211",D,x,-1,10)

            add("3069b",D,x,-1,13)
        else:add("3039",D,x,-1,10)
        if not service:add("3023b",D,x,0,13)
    for x in (-4,-2,0,2):
        add("3039",D if x in (-4,2) else R,x,-2,4)
        add("2412b",B,x,-1,7)
    for x in (-8,6):add("3039",D,x,-4,4)
    for x in (-4,0):add("3020",D,x,-4,4)
    for x in (-4,-2,0,2):
        if service and x in (-2,0):
            add("3039",B,x,-4,5)
            add("3069b",D,x,-3,8)
        else:add("3068b",B if x in (-2,0) else D,x,-4,5)
    # Cross-lap the lower seams and tie in the side lockers.
    for x in (-4,-2,0,2):
        for z in (0,length-8):add("3034",D,x,z,4,1)
    for z in range(8,length-8,2):
        if z in (8,length-10):add("3034",D,-4,z,4)
        else:
            for x in (-8,0):add("3034",D,x,z,4)
    # Raked central nose and open cabin.
    for i in range(3):
        y=5+3*i
        for x in (-2,0):add("3298",R if i!=1 else D,x,2*i,y)
        for x in (-4,2):
            add("11211" if i==1 and not service else "2877",D,x,0,y)
            for z in range(1,2*i+3,2):add("3003",D,x,z,y)
        for z in range(2*i+3,length-1,2):
            for x in (-4,2):add("3003",R if i==2 else D,x,z,y)
            if z<9 or z>=length-5:add("3001",D,-2,z,y)
        for x in range(-4,4,2):add("2877" if i==1 else "3004",D,x,length-1,y,2)
        for x in (-7,4):
            for z in range(10,length-10,2):
                add("3003",R if i==2 else D,x+(1 if x<0 else 0),z,y)
                face="11211" if service else "2877"
                add(face if i==1 else "3004",D if service or i!=1 else G,x if x<0 else 6,z,y,1 if x<0 else 3)
    # Shoulder decks above the swept tire volumes.
    for z in range(0,length,2):
        if service and z==0:
            for x in (-6,2):add("3020",D,x,z,14)
        else:
            for x in (-8,2):add("3795",D,x,z,14)
        if 6<=z<10 or z>=length-6:add("3020",R,-2,z,14)
    # Upper envelope. Bridge the chassis from above the wheel stations.
    for x in (-8,6):
        for z in range(0,length,2):
            if service and z==0:continue
            if service and z in (2,8,length-10,length-2):
                for u in (x,x+1):add("11477",D,u,z,15,2 if z in (8,length-2) else 0)
                continue
            if service and 10<=z<length-10:
                add("2412b",B,x,z,15)
                add("3069b",D,x,z+1,15)
                continue
            add("3022",G,x,z,15)
            if service:add("3068b",D,x,z,16)
        if service:continue
        for u in (x,x+1):
            for z in range(0,length,8):
                add({8:"4162",4:"2431",2:"3069b"}[min(length-z,8)],D if u==x else G,u,z,16,1)
    for x in (-6,-4,2,4):
        if x in (-6,4):
            add("11211",D,x,0,15)
            add("3004",D,x,1,15)
            add("3003",D,x,2,15)
            add("3298",D,x,1,18)
        else:
            add("3298",D,x,0,15)
            add("3004",D,x,3,15)
        for z in range(4,length-2,2):add("3003",R if z<length-8 else D,x,z,15)
        add("3039",D,x,length-2,15,2)
    for x in (-2,0):
        add("3298" if service else "3039",D,x,4 if service else 6,15)
        add("3003",D,x,8,15)
        for z in range(length-6,length-2,2):add("3003",D,x,z,15)
        add("3039",D,x,length-2,15,2)
    for x in (-6,4):
        add("2877",B,x,4,18)
        add("3004",R,x,5,18)
        for z in range(6,length-8,2):add("3003",R,x,z,18)
        for z in range(4,length-8,2):add("3068b",R,x,z,21)
        if "rear detail" in features:
            add("11211",D,x,length-3,18)
            add("3069b",D,x,length-3,21)
    for x in (-4,2):
        add("3298",D,x,4,18)
        add("3004",R,x,7,18)
        for z in range(8,length-2,2):add("3003",B if service and z==8 else R,x,z,18)
    for x in (-2,0):
        add("3003",B if "vision slit" in features else D,x,8,18)
        for z in range(length-6,length-2,2):add("3003",R,x,z,18)
    if service:
        from carrier import service_roof
        service_roof(hull,length)
        return hull
    # Roof placed last, leaving a four-stud-wide seating well below.
    for z in range(8,length-2,2):add("3034",R,-4,z,21)
    for x in (-4,2):
        add("3022",D,x,6,21)
    for x in range(-4,4,2):add("3068b",D,x,8,22)
    for x in (-4,2):
        for z in range(10,length-2,2):add("3068b",R,x,z,22)
    for z in range(10,length-2,2):
        if "roof station" in features and z in (12,14):continue
        for x in (-2,0):add("3068b",R,x,z,22)
    if "roof station" in features:
        add("6222",D,-2,12,22)
        add("60474",B,-2,12,25)
        add("11211",D,-1,13,26)
        add("3004",D,-1,14,26)
        add("2412b",B,-1,14,29)
        add("3069b",D,-1,13,29)
    return hull
