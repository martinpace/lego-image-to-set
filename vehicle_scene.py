"""Side-profile open vehicles and exterior display poses. Chassis axes are X lateral and Z rearward."""
from pathlib import Path
import json,math
import numpy as np
from PIL import Image
from vehicle import Hull,wheel_fit,rotation,Pose
from coupe import roadgear,Library,bounds_fn
from scene import compile_scene,require,digest
from unified import key
from gathering import Layout

def profile(doc):
    for field in ("reference","observations"):
        require(Path(doc[field]).name==doc[field],"local filename")
    cfg=json.loads(Path(doc["observations"]).read_bytes())
    src=Path.home()/"Downloads"/doc["reference"]
    data=src.read_bytes()
    require(digest(data)==cfg["image_sha256"],"photo drift")
    rgb=np.asarray(Image.open(src).convert("RGB"))
    height,width=rgb.shape[:2]
    require(cfg["frame"]==[width,height],"frame")
    settings=doc["vehicle"]
    fits=[]
    for k in ("rear","front"):
        x,y,u,v=settings[k]
        require(0<=x<u<=width and 0<=y<v<=height,"wheel bounds")
        fits.append(wheel_fit(rgb,[x,y,u,v]))
    dx,dy=np.subtract(fits[1]["center"],fits[0]["center"])
    diameter=sum(f["diameter"] for f in fits)/2
    projection=settings["projection"]
    gt=settings.get("body")=="gt"
    if settings.get("view","side")=="oblique":
        if projection=="auto":
            # First-order foreshortening estimate for nearly circular wheels on level ground.
            projection=float(np.mean([(u-x)/(v-y) for x,y,u,v in (settings["rear"],settings["front"])]))
        require(gt and .25<=projection<1 and dy>0 and abs(dx)>diameter*.4,"front three-quarter geometry")
        require(1<=fits[1]["diameter"]/fits[0]["diameter"]<=2,"wheel depth order")
        diameter=math.sqrt(fits[0]["diameter"]*fits[1]["diameter"])
    else:
        require(settings.get("view","side")=="side" and .8<=projection<=1 and abs(dy)<diameter*.5 and abs(dx)>diameter,"side profile required")
    ratio=math.hypot(dx,dy)/diameter/projection
    wb=min((16,18) if gt else range(16,29,2),key=lambda w:abs(w/4.618-ratio))
    require(abs(wb/4.618-ratio)<.35,"wheelbase outside platform")
    n=wb+(14 if gt else 10)
    cars=[o for o in doc["objects"] if o["kind"]=="vehicle"]
    require(len(cars)==1 and cars[0]["face"]==("right" if dx>0 else "left"),"vehicle direction")
    car=cars[0]["id"]
    items=[]
    for name,kind,box,relation,look in cfg["roles"]:
        items.append(dict(id=name,kind=kind,box=box,relation=relation,look=look,
            head=doc.get("faces",{}).get(name,"3626cp01"),strategy="side display",first=0,
            importance=5,confidence="medium",pieces=None,evidence="Assisted observation",
            plan=[0,0,n,14] if name==car else None))
    a,b=sorted(round(f["center"][0]) for f in fits)
    scene=compile_scene(dict(version=1,frame=cfg["frame"],image_sha256=digest(data),subjects=items,
            scopes=["Roadside"],basis=[a,b,wb],review="Wheel scale from annotated centers"),data)
    return scene,dict(length=n,front=cars[0]["face"],car=car,wheels=fits,ratio=ratio,wheelbase=wb,projection=projection)

def chassis(n,c):
    h=Hull()
    a=h.add
    for z in range(0,n,2):
        end=z<8 or z>=n-8
        well=2<=z<8 or n-8<=z<n-2
        if well:a("3795",0,-3,z,0)
        else:
            a("3034",0,-7,z,0)
            a("3795",0,1,z,0)
        if z in (4,n-6):
            for x in (-3,2):a("3700",0,x,z,1,1)
        else:a("2456",0,-3,z,1)
        if not well:
            for x in (-7,3):
                a("3001",c,x,z,1)
                a("3020",71,x,z,4)
                a("3001",c,x,z,5)
                a("3020",c,x,z,8)
        if end:
            a("2456",c,-3,z,5)
            a("3795",c,-3,z,8)
            a("3795",c,-7,z,9)
            a("3034",c,-1,z,9)
        else:
            for x in (-7,5):a("3068b",71,x,z,9)
    # Longitudinal rails tie transverse seams. Alternate the breaks across the width.
    for x in (-3,-1,1):
        z=0
        lengths=[4] if x==-1 else [8]
        while sum(lengths)<n:lengths.append(min(8,n-sum(lengths)))
        for d in lengths:
            a({2:"3022",4:"3020",6:"3795",8:"3034"}[d],0,x,z,4,1)
            z+=d
    for z in range(8,n-8,2):
        for x in (-3,2):a("3004",0,x,z,5,1)

    # Interior seat cushions and two low backrests.
    for z in (8,n-10):
        for x in (-2,0):a("3003",70,x,z,5)
    for z in (12,n-8):
        if z>=n-8:continue
        a("3001",70,-2,z,5)
        a("3001",70,-2,z,8)
    # Smooth decks, light clusters and grille.
    for z in (0,n-8):
        for x in range(-7,7,2):
            for j in range(z,z+8,2):
                if j==6:continue
                col=c
                if j==0:col=47 if abs(x+1)>=4 else 0
                if j==n-2:col=4 if abs(x+1)>=4 else 71
                a("3068b",col,x,j,10)
    for x in range(-7,7,2):
        a("3039",47 if -6<x<5 else 71,x,6,10)
    ordered=Hull()
    for v in sorted(h.calls,key=lambda v:v[4]):ordered.add(*v)
    return ordered

class Road(Layout):
    def data(self):
        title=b"0 Vignette Roadside" if self.side<0 else b"0 Vignette Roadside Left"
        if hasattr(self,"header"):title=self.header.encode()
        return super().data().replace(b"0 Vignette Gathering",title)
    def extra_paths(self):
        return [[self.tags.index(n),4,0,0,1,300] for n in self.cast]
    def put(self,p):
        if len(self.groups[-1][1])==12:self.group(self.tag,self.groups[-1][0])
        self.groups[-1][1].append(p.line())
        self.tags.append(self.tag)

def figure(m,o,z,side,lib):
    name=o["id"]
    item=m.scene["subjects"][name]
    require(item["kind"]=="adult" and o["face"]=="front","adult front pose only")
    legs,shirt,hair,color=item["look"]
    pose=o["pose"]
    require(pose in ("seated","lean","stand"),"unsupported pose")
    seated=pose=="seated"
    angle=-side*8 if pose=="lean" else 0
    tilt=rotation((0,0,1),angle)
    matrix=tuple((tilt@rotation((0,1,0),-90*side)).flat)
    parts=[Pose(f+".dat",c,tuple(tilt@[0,-h,0]),matrix) for f,c,h in [
        ("73200b-f2" if seated else "73200b",legs,0),("76382p00",shirt,32),
        (item["head"],14,56),(str(hair),color,56)]]
    vertices=np.vstack([v for p in parts for _,v in lib.faces(lib.lines(p.file),p.color,np.array(p.origin),p.R)])
    y=( -80 if seated else 24.18)-vertices[:,1].max()
    # Set the inward extremity against the outer side plane at the belt line.
    band=vertices[(vertices[:,1]+y<=0)&(vertices[:,1]+y>=-80)]
    distance=126 if seated else (140 if pose=="lean" else 150)-min(side*band[:,0])
    m.group(name,{"seated":"Rest bent legs on the smooth outer sill. Brace the loose figure.",
        "lean":"Angle the figure toward the side panel. Support by hand. No locking connection.",
        "stand":"Stand the loose figure beside the car."}[pose])
    for p in parts:m.put(p.move((side*distance,y,z)))
    return dict(pose=pose,z=z,angle=angle,hip=[side*distance,y,z],support="loose tile" if seated else "loose display")

def build(doc):
    if doc["vehicle"].get("body")=="auto":
        from synthesis import infer
        m,r=build(infer(doc))
        r["brief"]=key(doc)
        return m,r
    if doc["vehicle"].get("body") in ("truck","utility"):
        from synthesis import generate
        return generate(doc)
    if doc["vehicle"].get("body")=="gt":
        from gt_scene import generate
        return generate(doc)
    require(doc["vehicle"].get("body","convertible")=="convertible","unsupported body")
    for obj in doc["objects"]:
        if obj["kind"]=="vehicle":
            require(obj.get("style") in (None,"blue classic convertible","convertible"),"unsupported vehicle style")
    require(doc["scale"]=="minifigure" and doc["vehicle"]["environment"]=="pavement","unsupported environment or scale")
    scene,r=profile(doc)
    n=r["length"]
    car=r["car"]
    objs=doc["objects"]
    require(len(set(o["id"] for o in objs))==len(objs) and {o["id"] for o in objs}==set(scene["subjects"]),"subject coverage")
    people=[o for o in objs if o["kind"]=="person"]
    require(len(people)==len(objs)-1 and all(o.get("support")==car and "pose" in o for o in people),"vehicle support required")
    side=-1 if r["front"]=="right" else 1
    people.sort(key=lambda o:sum(scene["subjects"][o["id"]]["box"][::2]))
    order=[o["id"] for o in people]
    for a,k,b in doc["relations"]:
        require(k in ("left","right") and (order.index(a)<order.index(b))==(k=="left"),"relation")
    # Quantize to a shared edge with enough space for minifigure arms.
    rear=r["wheels"][0]["center"][0]
    front=r["wheels"][1]["center"][0]
    targets=[100+20*(n-10)*(sum(scene["subjects"][name]["box"][::2])/2-front)/(rear-front) for name in order]
    from functools import lru_cache
    @lru_cache(None)
    def assign(i,start):
        if i==len(order):return 0,()
        choices=[]
        for offset in range(start,n*20-179,4):
            z=offset if side==1 else n*20-offset
            if people[i]["pose"]=="seated" and not 192<=z<=n*20-192:continue
            cost,tail=assign(i+1,offset+64)
            choices.append((cost+(z-targets[i])**2,(z,)+tail))
        return min(choices,default=(float("inf"),()))
    cost,slots=assign(0,180)
    require(math.isfinite(cost),"no exterior pose layout")
    m=Road(scene)
    m.side=side
    m.cast=order
    h=chassis(n,doc["vehicle"]["paint"])
    r["structure"]=h.audit()
    for y,layer in sorted(h.layers.items()):
        m.group(car,"Build level "+str(y)+" from the nose toward the tail. Brace the wheel openings.")
        for p in layer:m.put(p)
    lib=Library("C:/Program Files/LeoCAD/library.bin")
    try:
        gear=roadgear(h,[5,n-5],dict(rim="56145",tire="55978"),bounds_fn(lib),"3708")
        for g in gear:
            for i in (0,1,3,5,7):
                m.group(car,"Slide the shaft through both holes." if not i else "Add two bushes from this side." if i in (1,5) else "Fit the tire to its rim before sliding the wheel inward.")
                for p in g[i:i+(1 if not i else 2)]:m.put(p)
        r["poses"]={o["id"]:figure(m,o,z,side,lib) for o,z in zip(people,slots)}
    finally:lib.zip.close()
    require(len(m.tags)<=doc["budget"],"piece budget")
    r.update(brief=key(doc),pieces=len(m.tags),model=digest(m.data()))
    return m,r
