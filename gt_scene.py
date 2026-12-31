"""Modular closed GT on the checked coupe undercarriage."""
import math
import numpy as np
from vehicle_scene import profile,Road
from vehicle import Hull,Pose,rotation
from coupe import shell,Library,bounds_fn,roadgear
from scene import require,digest
from unified import key

def body(n,v):
    base=shell(n,v["paint"],taper=True,lamps=True,carbon=True,fastback=True)
    h=Hull()
    stripe=v["trim"]
    for p,c,x,z,y,t in base.calls:
        if v["wing"] and p=="93273" and z==n-4 and -4<=x<4:continue
        if v.get("number") and p=="93273" and z==6 and -2<=x<2:continue
        if p=="50950" and z==4 and abs(x+.5)>5:c=stripe
        if p=="50950" and z==0 and abs(x+.5)>2:c=stripe
        if p=="11477" and z<=2 and c==v["paint"]:c=stripe
        if p=="93273" and z==6 and abs(x+.5)>=2:c=stripe
        if p=="3010" and abs(x)>=6:c=stripe
        if z in (10,11) and p=="3622" and y==7:c=stripe
        if p=="3622" and y==1:c=stripe
        if p=="15068" and c==0 and abs(x)>=6:c=v["panel"]
        if p=="2431" and y==17 and x in (-4,3):c=v["paint"]
        h.add(p,c,x,z,y,t)
    if v.get("number"):
        h.add("3020",v["panel"],-2,6,10)
        for x in range(-2,2):
            for z in (6,7):h.add("3070b",v["panel"],x,z,11,2)
    if v["wing"]:
        for x in (-4,2):
            for y in (8,11,14):h.add("3003",stripe,x,n-3,y)
        for x in (-8,0):h.add("3034",stripe,x,n-3,17)
        h.add("3034",stripe,-4,n-3,18)
        for x in (-8,4):h.add("3020",stripe,x,n-3,18)
        for x in (-8,7):h.add("3004",v["panel"],x,n-3,19,1)
        for x in (-7,-3,1):
            for z in (n-3,n-2):h.add("2431",stripe,x,z,19)
        h.add("3068b",stripe,5,n-3,19)
    return h

class Grid(Road):
    def data(self):
        return self.header.encode()+b"\n"+super().data().split(b"\n",1)[1]
    def extra_paths(self):
        return [[self.tags.index(n),self.tags.count(n),0,0,1,400] for n in self.cast]

def person(m,o,base,yaw,lib):
    name=o["id"]
    item=m.scene["subjects"][name]
    legs,shirt,hair,color=item["look"]
    require(item["kind"]=="adult" and o["pose"]=="stand" and o["face"]=="front","driver pose")
    angles=o["arms"]
    require(len(angles)==2 and all(-45<=v<=60 for v in angles),"arm limits")
    mat=rotation((0,1,0),yaw)
    def add(file,c,delta,R=np.eye(3)):
        m.put(Pose(file+".dat",c,tuple(base+mat@delta),tuple((mat@R).flat)))
    m.group(name,"Preassemble the driver. Set shoulder angles "+str(angles)+" degrees. Stand loose on the tiles.")
    add("73200b",legs,[0,-40,0])
    add("973",shirt,[0,-72,0])
    rows=[r for r in lib.lines("76382p00.dat") if r[0]=="1"]
    for i,angle in enumerate(angles):
        arm,hand=rows[i+1],rows[i+3]
        pivot=np.array(arm[2:5],float)
        joint=rotation((0,0,1),(1 if i==0 else -1)*math.degrees(math.atan2(.17,.985)))
        turn=rotation(joint[:,0],angle)
        add(arm[-1][:-4],o.get("sleeves",shirt),pivot-[0,72,0],turn@joint)
        add("3820",14,pivot+turn@(np.array(hand[2:5],float)-pivot)-[0,72,0],turn@joint@rotation((1,0,0),45))
    add(item["head"],14,[0,-96,0])
    add(str(hair),color,[0,-96,0])

def platform(m,x,z,levels):
    m.group("stand","Stack the display blocks with alternating seams. Keep separate from the chassis.")
    for i in range(levels):
        for s in (-1,1):
            m.put(Pose("3001.dat",72,(x+(20*s if i%2 else 0),24.18-24*(i+1),z+(0 if i%2 else 20*s)),
                       tuple(rotation((0,1,0),90*(i%2)).flat)))
    y=24.18-24*levels-8
    for a in (-20,20):
        for b in (-20,20):m.put(Pose("3068b.dat",72,(x+a,y,z+b)))
    return np.array([x,y,z])

def generate(doc):
    v=doc["vehicle"]
    require(set(v)<={"front","rear","body","view","wing","environment","projection","number","panel","paint","trim","riser"},"unhandled vehicle option")
    require(not set(doc["required"]).intersection(doc["deferred"]),"conflicting requirements")
    require(doc["scale"]=="minifigure" and v["environment"]=="pavement","scene scale")
    require(type(v["wing"])==bool and v["paint"]!=v["trim"] and v["trim"]==0,"body options")
    number=v.get("number")
    require(number is None or (len(number)==2 and number.isascii() and number.isdigit()),"two printed digits")
    scene,r=profile(doc)
    car=r["car"]
    objs=doc["objects"]
    require(len(objs)==len(scene["subjects"]) and {o["id"] for o in objs}==set(scene["subjects"]),"coverage")
    vehicle=next(o for o in objs if o["id"]==car)
    require(vehicle["style"]=="gt" and set(vehicle)=={"id","kind","style","face"},"style")
    drivers=sorted([o for o in objs if o["id"]!=car],key=lambda o:scene["subjects"][o["id"]]["box"][0])
    require(len(drivers)<=3 and all(o["kind"]=="person" and o["support"]==car and o["side"] in ("far","near") for o in drivers),"driver placement")
    require(all(set(o)<={"id","kind","face","pose","side","support","arms","sleeves"} for o in drivers),"unhandled driver option")
    require(len({o["side"] for o in drivers})<=1,"mixed-side order not validated")
    m=Grid(scene)
    m.cast=[o["id"] for o in drivers]
    for a,k,b in doc["relations"]:require(k=="left" and m.cast.index(a)<m.cast.index(b),"order")
    n=r["length"]
    m.side=-1 if r["front"]=="right" else 1
    fits=r["wheels"]
    dx,dy=np.subtract(fits[1]["center"],fits[0]["center"])
    horizontal=abs(dx)/math.hypot(dx,dy)*r["projection"]
    elev=math.asin(min(.95,dy*r["projection"]/math.hypot(dx,dy)/math.sqrt(1-horizontal**2)))
    dist=1120
    # Shift the sight line from the visible tire plane to the centerline.
    az=math.asin(horizontal)+math.atan2(129,dist*math.cos(elev))
    cam=[round(m.side*dist*math.sin(az)*math.cos(elev)),round(-70-dist*math.sin(elev)),round(10*n-dist*math.cos(az)*math.cos(elev)),-m.side*36,-70,n*10]
    m.header="0 Vignette GT "+" ".join(map(str,cam))
    h=body(n,v)
    r["structure"]=h.audit()
    lib=Library("C:/Program Files/LeoCAD/library.bin")
    try:
        gear=roadgear(h,[7,n-7],dict(rim="56145",tire="55978"),bounds_fn(lib),"3708")
        for y,layer in sorted(h.layers.items()):
            if y==16:
                m.group(car,"Fit the tinted windscreen before closing the roof.")
                m.put(Pose("7664.dat",40,(0,-128,260)))
            m.group(car,"Build course "+str(y)+". Support the overhangs until the next layer locks them.")
            for p in layer:
                if p.file=="3070b.dat" and p.origin[2]==130 and abs(p.origin[0])==10:
                    digit=number[int(p.origin[0]>0)]
                    file="3070bpv"+digit+".dat"
                    lib.lines(file)
                    p=Pose(file,p.color,p.origin)
                m.put(p)
        for g in gear:
            for i in (0,1,3,5,7):
                m.group(car,"Center the shaft through both bearings." if not i else "Slide on the two bushes." if i in (1,5) else "Fit tire to rim and seat the wheel.")
                for p in g[i:i+(1 if not i else 2)]:m.put(p)
        r["poses"]={}
        for i,o in enumerate(drivers):
            side=m.side*(-1 if o["side"]=="far" else 1)
            z=280+(i-(len(drivers)-1)/2)*96*m.side
            x=side*202
            require(type(v["riser"])==int and 0<=v["riser"]<=7,"display height")
            base=platform(m,x,z,v["riser"]) if v["riser"] else np.array([x,24.18,z])
            person(m,o,base,-m.side*22,lib)
            r["poses"][o["id"]]=dict(base=base.tolist(),side=o["side"],arms=o["arms"])
    finally:lib.zip.close()
    features={"closed","contrast"}
    if drivers:features.add("standing")
    if number:features.add("number")
    if v["wing"]:features.add("wing")
    if drivers and all(o["side"]=="far" for o in drivers):features.add("far")
    require(set(doc["required"])<=features,"missing required feature")
    require(len(m.tags)<=doc["budget"],"piece budget")
    r.update(brief=key(doc),model=digest(m.data()),pieces=len(m.tags),camera=cam,features=sorted(features),deferred=doc["deferred"])
    return m,r
