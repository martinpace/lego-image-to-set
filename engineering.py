"""Flat LDraw subset. Coordinates are studs from viewer left and rear, plates upward."""
from collections import Counter, defaultdict
from dataclasses import dataclass
import csv, hashlib, json
from pathlib import Path

# Local X by local Z, height in plates. 3298 origin is the center of its high row.
catalog={}
for height,group in [(3,"3001:4:2 3002:3:2 3003:2:2 3004:2:1 2877:2:1 3006:10:2 3007:8:2 2456:6:2 3010:4:1 3009:6:1 3298:2:3 3039:2:2"),
                     (1,"3028:12:6 3032:6:4 3031:4:4 3020:4:2 3022:2:2 3832:10:2 2445:12:2 3795:6:2 3710:4:1 3068b:2:2 2431:4:1 6636:6:1 3035:8:4 3036:8:6 3034:8:2 2412b:2:1 4162:8:1 3069b:2:1 3460:8:1")]:
    for item in group.split():
        name,w,d=item.split(":")
        catalog[name]=(int(w),int(d),height)
catalog.update({"87087":(1,1,3),"13564":(3,1,1),"3023b":(2,1,1),"4282":(16,2,1),"3065":(2,1,3),"85080":(2,2,3),"15068":(2,2,2),"60481a":(1,2,6),"11211":(2,1,3),"30414":(4,1,3),"99781":(2,1,1),
                "92280":(2,1,1),"44861":(2,1,1),"30374":(1,4,1),"99563":(2,1,1)})
clip_parts={"92280","44861"}
tiles={"15068","3068b","2431","6636","4162","2412b","3069b","99563"}
face_tiles={"2412b","3069b","99563"}
anchors={"11211","30414","99781"}
FACE,BRACKET,BAR=4,5,6
BAR_X=7
HORN_L,HORN_R=8,9
rotations=[(1,0,0,1),(0,1,-1,0),(-1,0,0,-1),(0,-1,1,0)]

@dataclass(frozen=True)
class Placement:
    part:str
    color:int
    x:int
    z:int
    level:int
    turn:int=0

    @property
    def size(self):
        w,d,h=catalog[self.part]
        return (d,w,h) if self.turn in (1,3,BAR_X) else (w,d,h)

    def clip_cell(self):
        return self.x+int(self.turn==2),self.z+int(self.turn==3)

    @property
    def key(self):
        return self.part+".dat",self.color

    def line(self):
        w,d,h=self.size
        if self.turn in (FACE,BRACKET) and self.part in face_tiles:
            # +Z facing. Anchor row and anchor top in plates. Tile back is 8 LDU behind origin.
            offset=4 if self.turn==BRACKET else 0
            return (f"1 {self.color} {-20*self.x-20} {-8*self.level+10} "
                    f"{20*(self.z+1)+8+offset} 1 0 0 0 0 1 0 -1 0 {self.part}.dat")
        if self.turn==BAR_X and self.part=="30374":
            return (f"1 {self.color} {-20*self.x} {-8*self.level-6} "
                    f"{20*self.z+10} 0 -1 0 0 0 -1 1 0 0 30374.dat")
        if self.turn==BAR and self.part=="30374":
            return (f"1 {self.color} {-20*self.x-10} {-8*self.level-6} "
                    f"{20*self.z} 1 0 0 0 0 -1 0 1 0 30374.dat")
        if self.part=="13564" and self.turn in (HORN_L,HORN_R):
            # x denotes the outermost reserved cell for left, innermost for right.
            sign=1 if self.turn==HORN_R else -1
            edge=self.x if sign==1 else self.x+3
            return (f"1 {self.color} {-20*edge-4*sign} {-8*self.level+10} "
                    f"{20*self.z+10} {sign} 0 0 0 0 1 0 {-sign} 0 13564.dat")
        a,b,g,k=rotations[self.turn]
        delta={"3298":20,"3039":10,"60481a":10,"85080":10}.get(self.part,0)
        offset=-10 if self.part=="85080" else 0
        if self.part=="15068":h=0  # Base origin
        return (f"1 {self.color} {-20*self.x-10*w+b*delta+a*offset} {-8*(self.level+h)} "
                f"{20*self.z+10*d+k*delta+g*offset} {a} 0 {b} 0 1 0 {g} 0 {k} {self.part}.dat")

    def cells(self):
        w,d,_=self.size
        return {(x,z) for x in range(self.x,self.x+w) for z in range(self.z,self.z+d)}

    def studs(self):
        if self.turn>=FACE:return set()
        if self.part in clip_parts:return self.cells()-{self.clip_cell()}
        if self.part in tiles:return set()
        if self.part=="85080":
            return {(x,z) for x,z in self.cells() if (x-self.x+z-self.z+self.turn)%2}
        if self.part not in ("3298","3039","60481a"):return self.cells()
        return self.high_row()

    def bearing_cells(self):
        if self.part=="85080":return self.studs()
        if self.part=="15068":return self.high_row()
        return self.cells()

    def high_row(self):
        w,d,_=self.size
        return {(x,z) for x,z in self.cells() if
                (z-self.z==d-1,x-self.x==0,z-self.z==0,x-self.x==w-1)[self.turn]}

def encode(title,steps):
    lines=["0 "+title,"0 Name: model.ldr","0 Author: lego-image-to-set"]
    for i,step in enumerate(steps):
        if i:lines.append("0 STEP")
        lines.extend(p.line() for p in step)
    return ("\r\n".join(lines)+"\r\n").encode("ascii")

def parse(data):
    steps=[[]]
    for s in data.decode("ascii").splitlines():
        f=s.split()
        if not f:continue
        if f[0]=="0":
            if f[1:]==["STEP"]:steps.append([])
            elif f[1:2] in (["FILE"],["NOFILE"],["BFC"],["!COLOUR"],["ROTSTEP"]):
                raise ValueError("unsupported meta")
            continue
        if len(f)!=15 or f[0]!="1" or not f[-1].endswith(".dat"):raise ValueError("record")
        part=f[-1][:-4]
        if part not in catalog:raise ValueError("unsupported part "+part)
        color,x,y,z,a,p,b,q,r,s1,g,t,k=map(int,f[1:14])
        if color in (16,24) or color<0:raise ValueError("color")
        matrix=(a,p,b,q,r,s1,g,t,k)
        if part=="13564" and matrix in [(u,0,0,0,0,1,0,-u,0) for u in (-1,1)]:
            turn=HORN_R if a==1 else HORN_L
        elif matrix==(1,0,0,0,0,1,0,-1,0) and part in face_tiles:
            turn=BRACKET if z%20==12 else FACE
        elif matrix==(1,0,0,0,0,-1,0,1,0) and part=="30374":turn=BAR
        elif matrix==(0,-1,0,0,0,-1,1,0,0) and part=="30374":turn=BAR_X
        else:
            if (p,q,r,s1,t)!=(0,0,1,0,0) or part in ("30374","13564"):raise ValueError("pose")
            turn=rotations.index((a,b,g,k))
            if part in anchors and turn!=2:raise ValueError("unsupported facing")
        zero=Placement(part,color,0,0,0,turn)
        dx,dy,dz=map(int,zero.line().split()[2:5])
        if (dx-x)%20 or (dz-z)%20 or (dy-y)%8:raise ValueError("off grid")
        steps[-1].append(Placement(part,color,(dx-x)//20,(z-dz)//20,(dy-y)//8,turn))
    if not all(steps):raise ValueError("empty step")
    floor=min(p.level for step in steps for p in step if p.turn<FACE)
    return [[Placement(p.part,p.color,p.x,p.z,p.level-floor,p.turn) for p in step] for step in steps]

def validate(steps):
    occupied=set()
    tops={}
    highest={}
    edges=[]
    warnings=[]
    components=[]
    parents=[]
    sockets={}
    clips={}
    reserved=set()
    fittings={}
    special=[]
    def root(i):
        while parents[i]!=i:i=parents[i]
        return i
    for n,step in enumerate(steps,1):
        for p in step:
            i=len(parents)
            parents.append(i)
            w,d,h=p.size
            cells=p.cells()
            if p.part=="87087":
                if p.turn not in (1,3):raise ValueError("horn socket facing")
                side=1 if p.turn==1 else -1
                edge=p.x+side
                if highest.get((edge,p.z),0)>p.level:raise ValueError("blocked socket")
                sockets[edge,p.z,p.level+3,HORN_R if side==1 else HORN_L]=i
            if p.turn in (HORN_L,HORN_R):
                direction=1 if p.turn==HORN_R else -1
                x=p.x if direction==1 else p.x+2
                key=x,p.z,p.level,p.turn
                if p.part!="13564" or key not in sockets:raise ValueError("missing horn socket")
                if any(z==p.z and (u-x)*direction>=0 and top>p.level-3
                       for (u,z),top in (*highest.items(),*fittings.items())):raise ValueError("blocked horn insertion")
                j=sockets.pop(key)
                parents[root(i)]=root(j)
                edges.append([i+1,j+1,1])
                special.append(dict(step=n,index=i+1,part=p.part,anchors=[j+1]))
                for c in cells:
                    reserved.update((c,y) for y in range(p.level-3,p.level+1))
                    fittings[c]=p.level+1
                continue
            if p.turn>=FACE:
                if (p.turn in (BAR,BAR_X) and p.part!="30374") or (p.turn in (FACE,BRACKET) and p.part not in face_tiles) or p.turn>BAR_X:
                    raise ValueError("unsupported fitting")
                if p.turn in (BAR,BAR_X):
                    keys=[(x,z,p.level,p.turn) for x,z in sorted(cells) if (x,z,p.level,p.turn) in clips]
                    axis=int(p.turn==BAR)
                    if len(keys)!=2 or keys[1][axis]-keys[0][axis]!=3:raise ValueError("clip spacing")
                    if any(highest.get(c,0)>p.level or fittings.get(c,0)>p.level for c in cells):
                        raise ValueError("blocked bar")
                    suppliers=Counter(clips.pop(key) for key in keys)
                    reserved.update((c,p.level+j) for c in cells for j in (0,1))
                else:
                    keys=[(x,z,p.level,p.turn) for x,z in cells]
                    if not all(key in sockets for key in keys):raise ValueError("missing side studs")
                    if any(z>p.z and p.x<=x<p.x+w and top*8+4>8*p.level-20
                           for (x,z),top in highest.items()):raise ValueError("blocked face insertion")
                    suppliers=Counter(sockets.pop(key) for key in keys)
                    clearance={((x,z+1),p.level-j) for x,z in cells for j in (1,2,3)}
                    if clearance & reserved:raise ValueError("face collision")
                    reserved.update(clearance)
                for c,y in reserved:
                    fittings[c]=max(y+1,fittings.get(c,0))
                for j,count in suppliers.items():
                    parents[root(i)]=root(j)
                    edges.append([i+1,j+1,count])
                special.append(dict(step=n,index=i+1,part=p.part,anchors=[j+1 for j in suppliers]))
                continue
            body={(c,y) for c in cells for y in range(p.level,p.level+h)}
            if body & (occupied|reserved):raise ValueError(f"collision step {n}: {p}")
            if any(fittings.get(c,0)>p.level for c in cells):
                raise ValueError("blocked vertical attachment path")
            if p.part in anchors:
                kind=BRACKET if p.part=="99781" else FACE
                for x,z in cells:
                    if max(highest.get((x,z+1),0),fittings.get((x,z+1),0))*8+4>8*(p.level+h)-20:
                        raise ValueError("blocked side mount")
                    sockets[x,z,p.level+h,kind]=i
            if p.part in clip_parts:
                clips[*p.clip_cell(),p.level+h,BAR_X if p.turn%2 else BAR]=i
            if any(highest.get(c,0)>p.level for c in cells):raise ValueError("blocked vertical path")
            bearing=p.bearing_cells()
            contact={c:tops[c,p.level] for c in bearing if (c,p.level) in tops}
            if p.level and len(contact)<(1 if p.part=="87087" else 2):raise ValueError(f"insufficient support step {n}: {p}")
            if contact:
                for axis,mid in enumerate(sum(c[a] for c in bearing)/len(bearing) for a in (0,1)):
                    vals=[c[axis] for c in contact]
                    if not min(vals)<=mid<=max(vals):raise ValueError(f"bearing step {n}: {p}")
                if len(contact)<len(bearing):
                    warnings.append(dict(step=n,index=i+1,part=p.part,contacts=len(contact),area=len(bearing)))
                for j,count in Counter(contact.values()).items():
                    parents[root(i)]=root(j)
                    edges.append([i+1,j+1,count])
            occupied.update(body)
            for c in cells:highest[c]=p.level+h
            for c in p.studs():tops[c,p.level+h]=i
        components.append(len({root(i) for i in range(len(parents))}))
    if sockets or clips:raise ValueError("unfinished fittings")
    if components[-1]!=1:raise ValueError("disconnected model")
    return dict(pieces=len(parents),steps=len(steps),components=components,
                partial_support=warnings,contacts=edges,attachments=special,physical="untested")

def inventory(steps):
    return Counter(p.key for step in steps for p in step)

def estimate(counts,mapped):
    """Return a complete historical estimate or no draft, never a partial list."""
    if counts.keys()-mapped.keys():return None
    items=Counter()
    rates={}
    for k,q in sorted(counts.items()):
        r=mapped[k]
        if r.get("state","pick")!="pick":return None
        eid,rate=r["element"],int(r["cents"])
        if not eid.isdecimal() or rate<=0 or q<=0 or rates.setdefault(eid,rate)!=rate:
            raise ValueError("conflicting element or price")
        items[eid]+=q
    if len(items)>200:raise ValueError("split required")
    return dict(subtotal_cents=sum(rates[e]*q for e,q in items.items()),
                lines=[dict(elementId=e,quantity=q) for e,q in items.items()])

def export(data,folder,prices=(),snapshot=None,history=()):
    steps=parse(data)
    result=validate(steps)
    result["sha256"]=hashlib.sha256(data).hexdigest()
    folder=Path(folder)
    folder.mkdir(parents=True,exist_ok=True)
    from spans import analyze
    spans=analyze(steps)
    spans["sha256"]=result["sha256"]
    (folder/"spans.json").write_text(json.dumps(spans,indent=2))
    def write(name,rows):
        with (folder/name).open("w",newline="") as f:csv.writer(f).writerows(rows)
    counts=inventory(steps)
    write("inventory.csv",[["ldraw_file","ldraw_color","quantity"]]+[[*k,v] for k,v in sorted(counts.items())])
    write("steps.csv",[["step","ldraw_file","ldraw_color","quantity"]]+
          [[n,*k,v] for n,s in enumerate(steps,1) for k,v in sorted(inventory([s]).items())])
    mapped={}
    for row in prices:
        key=row["ldraw"]+".dat",int(row["code"])
        if key in mapped:raise ValueError("ambiguous catalog")
        mapped[key]=row
    evidence={(r["file"],int(r["color"])):r for r in history}
    rows=[["ldraw_file","ldraw_color","quantity","candidate_element","unit_cents","status","catalog_date","catalog_source"]]
    for key,q in sorted(counts.items()):
        r=mapped.get(key)
        ev=evidence.get(key,{})
        rows.append([*key,q,r["element"] if r else "",r["cents"] if r else "",
                     r.get("state","historical only") if r else "unmapped",ev.get("observed",""),ev.get("source","")])
    result["without_family_evidence"]=[list(k) for k in counts if k not in evidence and k not in mapped]
    write("procurement-review.csv",rows)
    result["unmapped"]=sum(k not in mapped for k in counts)
    result["snapshot"]=snapshot
    result["historical_estimate"]=estimate(counts,mapped)
    result["variants"]=len(counts)
    result["order_ready"]=False
    (folder/"validation.json").write_text(json.dumps(result,indent=2))
    return result
