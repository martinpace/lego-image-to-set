"""Select a platform from assisted wheel evidence and compile modular utility bodywork."""
import json,math
from pathlib import Path
from PIL import Image
import numpy as np
from scene import compile_scene,require,digest
from unified import key
from vehicle import Hull,running_gear,recognize,Pose,rotation,X
from vehicle_scene import Road
from proportions import layouts,minimum_cab
from vehicle_study import retention,bounds_fn,Library

# Station ranges in studs, wheel diameter and compatible architecture.
PLATFORMS={"convertible":(range(16,29,2),4.618,"open"),"gt":((16,18),4.618,"roofed"),
           "carrier":((14,16,18),8,"low"),"utility":(range(14,31,2),8,"tall")}

def rank(ratio,projection,architecture):
    trials=[]
    for family,(spans,diameter,form) in PLATFORMS.items():
        for span in spans:
            mismatch=abs(span/diameter-ratio/projection)
            trials.append(dict(family=family,span=span,error=mismatch,compatible=form==architecture))
    return sorted(trials,key=lambda r:(not r["compatible"],r["error"]))

def architecture(labels):
    votes={
        "tall":len(labels & {"utility truck","side windows","split windshield","roof module","short hood","pickup","cargo bed","crew cab"}),
        "low":len(labels & {"carrier","vision slit","roof station"}),
        "roofed":len(labels & {"gt","racecar","rear wing","enclosed cockpit"}),
        "open":len(labels & {"convertible","open cockpit"})}
    top=max(votes.values())
    require(top and list(votes.values()).count(top)==1,"ambiguous architecture")
    return max(votes,key=votes.get)

def infer(doc):
    """Select a family before its own dimensional and observation checks."""
    path=doc["observations"]
    require(Path(path).name==path,"local observations")
    cfg=json.loads(Path(path).read_bytes())
    labels={s["kind"] for s in cfg.get("subjects",[])}
    labels.update(s[1] for s in cfg.get("roles",[]))
    if "roles" in cfg:
        labels.update(o["style"] for o in doc["objects"] if o["kind"]=="vehicle")
        if any(label.lower().endswith(" convertible") for label in labels):
            labels.add("convertible")
    form=architecture(labels)
    family=next(k for k,v in PLATFORMS.items() if v[2]==form)
    require(family!="carrier","carrier requires the legacy vehicle pipeline")
    return doc|{"vehicle":doc["vehicle"]|{"body":family}}

def interpret(doc):
    for f in ("observations","reference"):require(Path(doc[f]).name==doc[f],"local input")
    photo=Path.home()/"Downloads"/doc["reference"]
    scene=compile_scene(json.loads(Path(doc["observations"]).read_bytes()),photo.read_bytes())
    wheels=[s["box"] for s in scene["subjects"].values() if s["kind"]=="wheel"]
    require(len(wheels)==2,"near wheels")
    projection=float(np.mean([(u-x)/(v-y) for x,y,u,v in wheels]))
    require(.45<=projection<=1,"wheel aspect outside utility range")
    ev=recognize(scene,image=np.asarray(Image.open(photo).convert("L")),projection=projection)
    labels={item["kind"] for item in scene["subjects"].values()}
    # A midpoint scale is uncertain when wheel sizes differ. Compare two
    # estimates and reject a spread larger than one axle spacing increment.
    a,b=[f["diameter"] for f in ev["wheel_fits"]]
    ratio=ev["screen_ratio"]
    estimates=[8*ratio/projection,8*ratio/projection*(a+b)/(2*math.sqrt(a*b))]
    require(estimates[1]-estimates[0]<=2,"uncertain axle spacing")
    trials=rank(sum(estimates)*projection/16,projection,architecture(labels))
    require(trials[0]["family"]=="utility","incompatible utility architecture")
    require(trials[0]["error"]<.25,"no suitable wheelbase")
    return scene,dict(span_estimates=estimates,projection=projection,wheels=ev["wheel_fits"],front=ev["front"],
                      screen_ratio=ev["screen_ratio"],trials=trials,wheelbase=trials[0]["span"],observed=sorted(labels))

def resolve(settings,labels):
    """Explicit overrides take precedence over annotated component kinds."""
    options=dict(windows=3 if "side windows" in labels else 0,
                 lamps=3 if "three roof lamps" in labels else 0,
                 grille="grille and bumper" in labels,bumper="grille and bumper" in labels,
                 roof_module="roof module" in labels,antennas=2 if "antennas" in labels else 0,
                 split="split windshield" in labels,mirrors="mirrors" in labels,doors="doors" in labels,
                 hood=8 if "short hood" in labels else 10)
    if "cargo bed" in labels or "bed" in settings:
        options.update(bed=8 if "cargo bed" in labels else 0,
                       rows=2 if "crew cab" in labels else 1,
                       boards="running board" in labels,arches=True)
    return options|settings

def segments(length,limit=8):
    while length:
        size=min(length,limit)
        yield size
        length-=size

P={2:"3022",4:"3020",6:"3795",8:"3034"}
B={2:"3003",4:"3001",6:"2456",8:"3007"}
W={1:"3005",2:"3004",3:"3622",4:"3010",6:"3009",8:"3008"}

class Assembly:
    def __init__(self,v,n):
        self.v=v
        self.n=n
        self.c=v["paint"]
        self.w=v["width"]//2
        self.deck=v["clearance"]
        self.start=v["hood"]
        self.end=n-v.get("bed",0)
        self.axles=(v.get("front_overhang",5),n-v.get("rear_overhang",5))
        self.calls=[]
        self.module="frame"
    def a(self,p,c,x,z,y,t=0):
        self.calls.append((self.module,(p,c,x,z,y,t)))
    def across(self,width,z,y,color,stock=P,reverse=False):
        x=-width//2
        lengths=list(segments(width))
        for size in lengths[::-1] if reverse else lengths:
            self.a(stock[size],color,x,z,y)
            x+=size
    def rails(self,x,z,d,y,c):
        for size in segments(d):
            self.a(P[size],c,x,z,y,1)
            z+=size
    def frame(self):
        n,c,a=self.n,self.c,self.a
        for z in range(0,n,2):
            a("3034",0,-4,z,0)
            if z+1 in self.axles:
                for x in (-4,3):a("3700",72,x,z,1,1)
            else:a("3007",0,-4,z,1)
        for x in (-4,-2,0,2):
            offset=4 if x in (-2,2) else 0
            if offset:a("3020",72,x,0,4,1)
            self.rails(x,offset,n-offset,4,72)
        for y in range(5,self.deck,3):
            for z in range(0,n,2):
                if self.axles[0]+5<=z<self.axles[1]-5:
                    if y==5 and self.v.get("boards"):
                        self.module="steps"
                        for level in range(3):
                            if self.w==8 and level!=1:
                                for x in (-9,-3,3):self.a("3795",0,x,z,y+level)
                            else:self.across(2*self.w+2,z,y+level,0,reverse=level==1)
                        self.module="frame"
                        continue
                    self.across(self.w*2,z,y,c if y>5 else 72,B,y==8)
                elif z in (0,n-2) or y==self.deck-3:
                    nose=0 if self.v.get("bed") else c
                    a("3007",nose if z in (0,n-2) else 72,-4,z,y)
                else:
                    for x in (-4,2):a("3003",72,x,z,y)
        for z in range(0,n,2):
            if self.v["bumper"] and z in (0,n-2):
                start=-2 if not z else z
                length=self.w*2-8
                a("3035",c,-self.w,start,self.deck)
                a({4:"3031",6:"3032",8:"3035"}[length],c,8-self.w,start,self.deck)
                trim=0 if self.v.get("bed") else c
                if not z:trim=self.v.get("bumper_color",trim)
                self.across(self.w*2,-2 if not z else n,self.deck+1,trim,B,True)
                if z:self.across(self.w*2,n,self.deck+4,c)
            else:self.across(self.w*2,z,self.deck,c,reverse=(z%4==0))
    def lower(self):
        a,c,w,n=self.a,self.c,self.w,self.n
        self.module="body"
        for y in (self.deck+1,self.deck+4):
            for x in (-w,w-2):
                for z in range(2,n-2,2):
                    mirror=self.v["mirrors"] and z==self.start+2 and y==self.deck+4
                    handles=[self.start+6,self.start+10][:self.v.get("rows",2)]
                    handle=self.v["doors"] and z in handles and y==self.deck+1
                    if mirror or handle:
                        a("11211",c,x if x<0 else x+1,z,y,1 if x<0 else 3)
                        a("3004",c,x+1 if x<0 else x,z,y,1)
                    else:
                        arch=self.v.get("arches") and y==self.deck+1 and any(abs(z+1-station)<=4 for station in self.axles)
                        a("3003",0 if arch else c,x,z,y)
            if self.v.get("bed") and y==self.deck+4:
                for x in (-w,w-2):a("3003",4,x,n-2,y)
                self.across(w*2-4,n-2,y,c,B,True)
            else:self.across(w*2,n-2,y,c,B,y==self.deck+4)
            for x in range(-w,w,2):
                lamp=abs(x+1)==w-1 and y==self.deck+4
                grille=(abs(x+1)<w-1 if self.v.get("bed") else abs(x+1)<=3) and self.v["grille"]
                a("11211" if lamp else "2877" if grille else "3004",0 if grille else c,x,0,y)
                a("3004",c,x,1,y)
            self.across(2*w-4,self.start-2,y,c,B)
            if self.end<n:self.across(2*w-4,self.end-2,y,c,B)
        self.module="hood"
        for x in range(-w,w,2):
            self.rails(x,0,self.start,self.deck+7,c)
            for z in range(0,self.start,2):a("3068b",c,x,z,self.deck+8)
        for z in range(self.start,self.end,2):self.across(2*w,z,self.deck+7,c,reverse=z%4==0)
        if self.end<n:
            self.module="bed"
            for z in range(self.end,n-2,2):
                for x in range(-w+2,w-2,2):a("3068b",72,x,z,self.deck+1)
                for x in (-w,w-2):a("3068b",0,x,z,self.deck+7)
            for x in range(-w,w,2):a("3068b",0,x,n-2,self.deck+7)
    def cabin(self):
        a,c,w,n=self.a,self.c,self.w,self.end
        h=self.v["cab_height"]
        s=self.start
        top=self.deck+8
        self.module="cab"
        for i in range(h):
            y=top+3*i
            for x in range(-w,w,2):
                opaque=abs(x+1)==w-1 or (self.v["split"] and abs(x+1)<=1 and x<0)
                a("3039",c if opaque else 40,x,s+i,y)
                for j in range(s+i+2,s+h+1):a("3004",c,x,j,y)
            for x in (-w,w-1):
                z=s+h+1
                count=self.v["windows"]
                space=n-1-z
                require(space>=count*3+1,"window run")
                for j in range(count):
                    a("3005",c,x,z,y)
                    z+=1
                    size=4 if n-1-z>=4+3*(count-j-1) else 2
                    for u in range(z,z+size,2):a("3065",40,x,u,y,1)
                    z+=size
                while z<n-1:
                    a("3005",c,x,z,y)
                    z+=1
            x=-w
            for d in segments(2*w):
                a(W[d],c,x,n-1,y)
                x+=d
        self.module="roof"
        start=s+h
        for z in range(start,n-1,2):
            self.across(2*w,z,top+3*h,c,reverse=z%4==0)
        if (n-start)%2:
            for x in range(-w,w,2):a("3023b",c,x,n-1,top+3*h)
        for x in range(-w,w,2):
            self.rails(x,start+(n-start)%2,n-start-(n-start)%2,top+3*h+1,c)
            if (n-start)%2:a("3023b",c,x,start,top+3*h+1)
        return top+3*h+2
    def extras(self,y):
        a,c=self.a,self.c
        self.module="equipment"
        s=self.start+self.v["cab_height"]
        if self.v["roof_module"]:
            for x in (-4,0):a("3031",c,x,s+3,y)
            for j in (0,3):
                for x in range(-4,4,2):
                    a("2877" if j and x in (-2,0) else "3004",72 if j and x in (-2,0) else c,x,s+3,y+1+j)
                    a("3004",c,x,s+4,y+1+j)
                a("3007",c,-4,s+5,y+1+j)
            a("3035",c,-4,s+3,y+7)
            for x in range(-4,4,2):
                for z in (s+3,s+5):a("3068b",c,x,z,y+8)
        for x in (-3,-1,1)[:self.v["lamps"]]:
            a("11211",c,x,s+1,y)
            a("3069b",c,x,s+1,y+3)
        for x in (-5,4)[:self.v["antennas"]]:
            a("3062b",c,x,self.end-3,y)
            a("3957a",0 if self.end<self.n else c,x,self.end-3,y+3)
    def compile(self):
        self.frame()
        self.lower()
        self.extras(self.cabin())
        h=Hull()
        tags=[]
        for tag,args in sorted(self.calls,key=lambda t:t[1][4]):
            h.add(*args)
            tags.append(tag)
        return h,tags

def generate(doc):
    scene,r=interpret(doc)
    v=resolve(doc["vehicle"],r["observed"])
    fields=set("body paint width hood cab_height clearance windows roof_module lamps antennas split bumper grille mirrors doors".split())
    if "bed" in v:fields.update(("bed","rows","boards","arches"))
    require(set(v)==fields,"unknown or missing module")
    require(doc["scale"]=="minifigure" and len(doc["objects"])==1 and not doc["relations"],"vehicle only")
    obj=doc["objects"][0]
    require(obj["style"] in ("utility truck","pickup") and set(obj)=={"id","kind","style","face"},"vehicle requirements")
    require(v["width"] in (12,14,16) and v["cab_height"] in (2,3,4) and v["hood"] in (6,8,10)
            and v["clearance"] in (14,17) and v["windows"] in range(5),"dimensions")
    require(v["lamps"] in range(4) and v["antennas"] in range(3) and all(type(v[k])==bool for k in ("split","bumper","grille","roof_module","mirrors","doors")),"equipment")
    require(obj["face"]==r["front"] and obj["id"] in scene["subjects"],"direction or anchor")
    require(not any(x["kind"] in ("person","adult","child") for x in scene["subjects"].values()),"unsupported subjects")
    fit=layouts(scene,r,doc["vehicle"],v) if "bed" in v else None
    if fit:
        if any(s["kind"]=="grille and bumper" and "silver bumper" in s["evidence"].lower()
               for s in scene["subjects"].values()):
            v["bumper_color"]=71
        for option in fit["candidates"]:
            trial=v|dict(hood=option["hood"],bed=option["bed"],windows=fit["windows"],
                         front_overhang=option["front"],rear_overhang=option["rear"])
            try:
                hull,_=Assembly(trial,option["total"]).compile()
                hull.audit()
            except ValueError as exc:
                option["failure"]=str(exc)
                continue
            v,n=trial,option["total"]
            fit["selected"]=option
            r.update(optimization=fit,wheelbase=option["span"])
            break
        else:raise ValueError("no supported body layout")
    else:n=r["wheelbase"]+10
    require(v["hood"]+v["cab_height"]+8<n,"roof clearance")
    features={"off-road tires"}
    if v["mirrors"]:features.add("mirrors")
    if v["doors"]:features.add("door handles")
    for name,on in [("tall cabin",v["cab_height"]>=3),("short hood",v["hood"]<=8),
        ("three side windows",v["windows"]==3),("split windshield",v["split"]),
        ("grille and bumper",v["grille"] and v["bumper"]),("roof module",v["roof_module"]),
        ("three roof lamps",v["lamps"]==3),("antennas",v["antennas"]>0)]:
        if on:features.add(name)
    if "bed" in v:
        require(v["bed"] in range(0,17,2) and v["bed"]!=2 and v["rows"] in (1,2)
                and type(v["boards"])==type(v["arches"])==bool,"body configuration")
        end=n-v["bed"]
        require(end>=v["hood"]+minimum_cab(v),"cab run")
        if v["rows"]==1 and v["windows"]==1 and v["doors"]:features.add("single cab")
        if v["bed"]>end-v["hood"]:features.add("long bed")
        if v["bed"]:features.add("cargo bed")
        if v["rows"]==2 and v["windows"]==2 and v["doors"]:features.add("crew cab")
        if v["boards"]:features.add("running board")
        if v["arches"]:features.add("arch trim")
        r["stations"]=[0,v["hood"],end,n]
    require(set(doc["required"])<=features,"unmet truck requirements")
    assembly=Assembly(v,n)
    h,tags=assembly.compile()
    gear,axes=running_gear(h,assembly.axles)
    lib=Library("C:/Program Files/LeoCAD/library.bin")
    try:stops=retention(gear,bounds_fn(lib))
    finally:lib.zip.close()
    m=Road(scene)
    m.side=-1 if r["front"]=="right" else 1
    m.cast=[]
    elevation=math.atan2(abs(r["wheels"][0]["center"][1]-r["wheels"][1]["center"][1]),abs(r["wheels"][0]["center"][0]-r["wheels"][1]["center"][0]))
    yaw=math.asin(r["projection"])
    distance=max(1250,n*47)
    cam=[round(m.side*distance*math.sin(yaw)),round(-155-distance*math.sin(elevation)),round(n*10-distance*math.cos(yaw)),0,-155,n*10]
    m.header="0 Vignette Utility "+" ".join(map(str,cam))
    r.update(camera=cam,structure=h.audit(),axes=axes,stops=stops,poses={},length=n,
             modules=v,features=sorted(features),brief=key(doc))
    labels={"frame":"Overlap the rails. Keep both transverse bearing holes clear.",
        "steps":"Bridge the chassis with black plates. Leave one stud exposed on each side.",
        "bed":"Tile the cargo floor first. Cap the side rails and rear sill in black.",
        "body":"Build the side sills and tie them to the front and rear crossmembers.",
        "hood":"Seat the hood panels over the supports. Keep the front edge even.",
        "cab":"Align the glass and pillars. Keep the windshield slope facing forward.",
        "roof":"Bridge the walls. Support both ends while tying the roof seams.",
        "equipment":"Install the equipment above the roof. Support the aerials at their bases."}
    current=None
    lights=[]
    sides=[]
    for p,tag,call in zip(h.parts,tags,h.calls):
        if (tag,call[4])!=current:
            current=tag,call[4]
            m.group(tag,labels[tag])
        m.put(p)
        if p.file=="11211.dat":
            if call[5]:
                mirror=call[4]==v["clearance"]+4
                face=tuple((p.R@rotation(X,90)).flat)
                sides.append(Pose("3004.dat" if mirror else "3069b.dat",0 if v.get("bed") else v["paint"] if mirror else 72,
                                  tuple(p.point((0,10,-34 if mirror else -18))),face))
                continue
            offset=-10 if p.origin[0]>0 else 10
            if tag=="equipment":offset=10
            for dx in (offset,-offset) if v.get("bed") and tag=="body" else (offset,):
                lights.append(Pose("98138.dat",15,tuple(p.point((dx,10,-18))),tuple(rotation(X,90).flat)))
    m.group("lights","Press each lens onto the front-facing studs." if v.get("bed") else "Press each round lens onto the front-facing stud.")
    for p in lights:m.put(p)
    if sides:
        m.group("trim","Press the side details inward onto the exposed pairs of studs.")
        for p in sides:m.put(p)
    for k in (0,9):
        for j in (0,1,3,5,7):
            m.group("running gear","Center the shaft in both bearings." if j==0 else "Slide on the full bush, then the half bush." if j in (1,5) else "Fit tire and rim together before sliding onto the axle.")
            for p in gear[k+j:k+j+(1 if not j else 2)]:m.put(p)
    require(len(m.tags)<=doc["budget"],"piece budget")
    r.update(model=digest(m.data()),pieces=len(m.tags))
    return m,r
