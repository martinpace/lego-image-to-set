"""Exact-variant evidence and conservative rectangular assembly substitution."""
from pathlib import Path
from collections import defaultdict,Counter
from functools import lru_cache
import csv,json
import numpy as np
from connectors import Pose,rotation
from scene import require,digest
from assembly import inventory
from special_mesh import Library

SOURCES=["catalog-history.csv","timber-history.csv","wheel-history.csv","parts-history.csv",
         "special-parts.json","pab-us-20261228.csv","refinery-v3p-us-20261228.csv","barracks-us-20261228.csv"]
RECT={}
for kind,table in {
 "brick":{"3005":(1,1),"3004":(2,1),"3622":(3,1),"3010":(4,1),"3003":(2,2),
          "3002":(3,2),"3001":(4,2),"2456":(6,2),"3007":(8,2),"3006":(10,2)},
 "plate":{"3024":(1,1),"3023b":(2,1),"3710":(4,1),"3022":(2,2),"3020":(4,2),
          "3795":(6,2),"3034":(8,2),"3832":(10,2),"3031":(4,4),"3032":(6,4),
          "3035":(8,4),"3036":(8,6),"41539":(8,8)},
 "tile":{"3070b":(1,1),"3069b":(2,1),"2431":(4,1),"6636":(6,1),"4162":(8,1),"3068b":(2,2)}
}.items():
    for number,(w,d) in table.items():RECT[number+".dat"]=(kind,w,d)

def evidence():
    records=defaultdict(list)
    for filename in SOURCES:
        if filename.endswith(".json"):
            data=json.loads(Path(filename).read_bytes())
            for r in data["items"]:
                if r.get("history"):
                    records[r["file"],r["color"]].append(dict(date=data["observed"],state="history",
                        source=r["history"],port=r["port"],needs=r["needs"]))
            continue
        with open(filename,encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                if "observed" in r:
                    from urllib.parse import urlparse,parse_qs
                    query=parse_qs(urlparse(r["source"]).query)
                    element=query.get("ccName",[""])[0]
                    if not element.isdecimal():element=""
                    if r["file"]=="11477.dat" and r["color"]=="47" and "6508253" in r["source"]:
                        element="6508253"
                    records[r["file"],int(r["color"])].append(dict(date=r["observed"],state="history",source=r["source"],element=element))
                else:
                    records[r["ldraw"]+".dat",int(r["code"])].append(dict(date="2026-12-28",
                        state=r.get("state","pick"),design=r["design"],element=r["element"],
                        cents=int(r["cents"]) if r["cents"] else None,source=filename))
    return dict(records)

def status(entries):
    picks={(e["element"],e["cents"]) for e in entries if e["state"]=="pick"}
    negative=any(e["state"] not in ("history","pick") for e in entries)
    if len(picks)>1 or (negative and picks):return "conflict",None
    if picks:
        element,cents=next(iter(picks))
        require(element.isdecimal() and cents and cents>0,"bad source price")
        return "snapshot",cents
    if negative:return "unavailable in snapshot",None
    return ("history" if entries else "unknown"),None

def footprint(p):
    if p.file not in RECT or not np.allclose(p.R[:,1],[0,1,0]) or not np.allclose(p.R,p.R.round()):return
    kind,w,d=RECT[p.file]
    if abs(p.R[0,2])>.5:w,d=d,w
    x,y,z=p.origin
    if any(v!=int(v) for v in (x,y,z)):return
    return (kind,p.color,int(y)),frozenset((int(x)-10*w+10+20*i,int(z)-10*d+10+20*j) for i in range(w) for j in range(d))

def interfaces(lines):
    cells=Counter()
    fixed=Counter()
    for line in lines:
        f=footprint(Pose.parse(line))
        if f:
            port,points=f
            cells.update((port,point) for point in points)
        else:fixed[line]+=1
    return cells,fixed

def optimize_group(lines,db):
    """A move fuses whole touching pieces, never cuts an existing part."""
    layer=defaultdict(dict)
    footprints={}
    for i,line in enumerate(lines):
        f=footprint(Pose.parse(line))
        if not f:continue
        port,points=f
        footprints[i]=points
        for pt in points:
            require(pt not in layer[port],"overlapping input")
            layer[port][pt]=i
    options=defaultdict(list)
    rejected=Counter()
    for (kind,c,y),grid in layer.items():
        for file,(k,w,d) in RECT.items():
            if k!=kind:continue
            state,price=status(db.get((file,c),[]))
            for W,D in sorted({(w,d),(d,w)}):
                for x,z in sorted(grid):
                    pts={(x+20*i,z+20*j) for i in range(W) for j in range(D)}
                    if not pts<=grid.keys():continue
                    ids=sorted({grid[pt] for pt in pts})
                    if len(ids)<2 or any(not footprints[i]<=pts for i in ids):continue
                    old=[status(db.get((lines[i].split()[-1],c),[])) for i in ids]
                    if state not in ("snapshot","history"):
                        rejected[state]+=1
                        continue
                    if state=="history" and any(s=="snapshot" for s,_ in old):
                        rejected["loses pricing"]+=1
                        continue
                    saving=sum(q for _,q in old)-price if price and all(q for _,q in old) else None
                    if saving is not None and saving<0:
                        rejected["higher snapshot cost"]+=1
                        continue
                    new=Pose(file,c,(x+10*(W-1),y,z+10*(D-1)),tuple(rotation((0,1,0),90 if W!=w else 0).flat)).line()
                    gain=(sum(s not in ("history","snapshot") for s,_ in old),
                          sum(s!="snapshot" for s,_ in old) if price else 0,saving or 0,len(ids)-1)
                    options[ids[0]].append((sum(1<<i for i in ids),gain,dict(indices=ids,
                        before=[lines[i] for i in ids],after=new,kind=kind,state=state,saved_cents=saving)))
    @lru_cache(None)
    def best(mask):
        if not mask:return (0,0,0,0),[]
        bit=mask&-mask
        score,moves=best(mask^bit)
        for used,gain,item in options[bit.bit_length()-1]:
            if used&mask!=used:continue
            sub,chosen=best(mask^used)
            candidate=tuple(a+b for a,b in zip(sub,gain))
            if candidate>score:score,moves=candidate,[item]+chosen
        return score,moves
    _,moves=best((1<<len(lines))-1)
    result=list(lines)
    for move in moves:
        ids=move["indices"]
        # Insert at the last source position to preserve earlier supports.
        for i in ids:result[i]=None
        result[ids[-1]]=move["after"]
    result=[r for r in result if r]
    require(interfaces(lines)==interfaces(result),"port or material drift")
    return result,moves,rejected,sum(map(len,options.values()))

def optimize(data,db):
    from unified import stages
    output=[]
    edits=[]
    rejected=Counter()
    eligible=0
    for i,g in enumerate(stages(data),1):
        new,moves,counts,total=optimize_group(g,db)
        output.append("\n".join(new)+"\n")
        edits.extend(dict(group=i,**m) for m in moves)
        rejected.update(counts)
        eligible+=total
    payload=data.splitlines()[0]+b"\n"+"0 STEP\n".join(output).encode()
    return payload,dict(edits=edits,rejected=rejected,eligible=eligible)

def mesh(data,occupied=False):
    from unified import placements
    from motion_report import read
    import subprocess
    key=digest(data)
    path=Path("build/parts")/key
    path.mkdir(parents=True,exist_ok=True)
    count=len(placements(data))
    if occupied:
        base=Path("build/vehicle/50c086181405474c")
        ref=(base/"fit.ldr").read_bytes()
        require(digest(ref)==json.loads((base/"exports.json").read_bytes())["fit.ldr"].lower(),"fit drift")
        people=[s for s in placements(ref) if s.split()[-1] in ("73200b-f2.dat","76382p00.dat","3626cp01.dat","40233.dat")]
        require(len(people)==8,"two seated fixtures")
        fit=data+("\n".join(people)+"\n").encode()
    seal=path/"exports.json"
    if not seal.exists():
        (path/"model.ldr").write_bytes(data)
        if occupied:(path/"fit.ldr").write_bytes(fit)
        subprocess.run(["pwsh","-NoProfile","-File","parts_mesh.ps1","-Key",key]+(["-Occupied"] if occupied else []),check=True)
    hashes=json.loads(seal.read_bytes())
    for name in (["model","fit"] if occupied else ["model"]):
        for suffix in (".ldr",".obj","-bounds.csv","-pairs.csv"):
            f=name+suffix
            require(digest((path/f).read_bytes())==hashes[f].lower(),"mesh evidence drift")
        require((path/(name+".ldr")).read_bytes()==(data if name=="model" else fit),"wrong mesh")
        require(len(read(path/(name+"-bounds.csv")))==count+(8 if name=="fit" else 0),"mesh count")
    require(not any(int(r["crossings"]) for r in read(path/"model-pairs.csv")),"geometry collision")
    hits=[]
    if occupied:
        for r in read(path/"fit-pairs.csv"):
            a,b=int(r["group_a"])-count,int(r["group_b"])-count
            if int(r["crossings"]):
                require((a,b) in ((1,0),(3,2),(5,4),(7,6)),"occupant interference")
                hits.append([a,b,int(r["crossings"])])
    return read(path/"model-bounds.csv"),dict(export_hashes=hashes,static_crossings=0,figure_internal=hits)

def substitutions(data,db):
    """Optional, explicit visual proposals for a compatible curved lamp and glazing."""
    from unified import stages
    changes=[]
    result=[]
    for step,g in enumerate(stages(data),1):
        new=[]
        for line in g:
            p=Pose.parse(line)
            if db.get((p.file,p.color)):
                new.append(line)
                continue
            options=[]
            if p.file=="7664.dat" and p.color==40:
                options=[Pose(p.file,47,p.origin,p.matrix)]
            if p.file=="15068.dat" and p.color==47 and np.allclose(p.R[:,1],[0,1,0]):
                options=[Pose("11477.dat",p.color,tuple(p.point((x,0,0))),p.matrix) for x in (-10,10)]
                # Each narrow lamp needs its own rear stud on a supporting course.
                anchors=[tuple(part.point((0,0,10))) for part in options]
                studs=set()
                for row in [s for prior in result for s in prior]+new:
                    base=footprint(Pose.parse(row))
                    if base and base[0][0] in ("brick","plate"):
                        studs.update((x,base[0][2],z) for x,z in base[1])
                if not set(anchors)<=studs:
                    options=[]
            if options and all(status(db.get((q.file,q.color),[]))[0] in ("history","snapshot") for q in options):
                additions=[q.line() for q in options]
                new.extend(additions)
                changes.append(dict(group=step,before=line,after=additions,
                    effect="clear instead of smoked glazing" if len(options)==1 else "center seam between lamp halves"))
            else:new.append(line)
        result.append(new)
    return data.splitlines()[0]+b"\n"+"0 STEP\n".join("\n".join(g)+"\n" for g in result).encode(),changes


def supply_report(parts,path,db):
    tally=Counter()
    with path.open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f)
        w.writerow(["ldraw","color","quantity","evidence","design","element","snapshot_cents_each","observed","source","live_US"])
        for (file,c),n in sorted(parts.items()):
            entries=db.get((file,c),[])
            state,cents=status(entries)
            tally[{"snapshot":"priced","history":"history_only"}.get(state,"unknown")]+=n
            tally["partial_cents"]+=(cents or 0)*n
            hit=next((r for r in entries if r["state"]=="pick"),entries[0] if entries else {})
            w.writerow([file,c,n,state,hit.get("design",""),hit.get("element","") if state!="conflict" else "",
                        cents,hit.get("date",""),hit.get("source",""),"unverified"])
    return {k:tally[k] for k in ("priced","history_only","unknown","partial_cents")}

def contact_screen(boxes):
    """Nominal bearing area from boxes. This is not an estimate of mass or clutch."""
    b=np.array([[float(row[a+str(i)]) for i in range(2) for a in "xyz"] for row in boxes])
    ground=b[:,2].min()
    feet=b[b[:,2]<=ground+.05]
    # Coordinates in whole LDU are used only for ground-contact rectangles.
    contact=set()
    for x,y,_,u,v,_ in feet:
        contact.update((a,c) for a in range(round(x),round(u)) for c in range(round(y),round(v)))
    return dict(minimum=b[:,:3].min(0).tolist(),maximum=b[:,3:].max(0).tolist(),
                ground_projection=digest(np.asarray(sorted(contact),dtype="<i4").tobytes()))

def prepare(data,family,mode,db):
    from unified import placements,stages,access,FAMILIES
    from motion_report import read
    require(mode in ("retain","merge","propose"),"strategy")
    folder,_,prefix,_=FAMILIES[family]
    old=read(Path("build")/folder/(prefix+"-bounds.csv"))[:len(placements(data))]
    if mode=="retain":return data,old,dict(strategy=mode,edits=[],visual=[],static="baseline")
    new,log=optimize(data,db)
    visual=[]
    if mode=="propose":
        new,visual=substitutions(new,db)
        require(visual,"no compatible visual proposal")
    require(len(stages(new))==len(stages(data)),"assembly group overflow")
    boxes,proof=mesh(new,family=="road")
    footprint_before,footprint_after=contact_screen(old),contact_screen(boxes)
    require(footprint_before==footprint_after,"envelope or ground contact drift")
    log["envelope"]=footprint_after
    before=access(stages(data),old)
    after=access(stages(new),boxes)
    require(not (Counter(r["step"] for r in after)-Counter(r["step"] for r in before)),"new vertical obstruction")
    if family=="road":
        # Recheck the unchanged axle stations against fresh hull mesh envelopes.
        rows=placements(new)
        static=[r for s,r in zip(rows,boxes) if s.split()[-1] not in ("55978.dat","56145.dat","3708.dat","3713.dat")]
        margins=[]
        for s in rows:
            if not s.endswith("55978.dat"):continue
            x,y,z=Pose.parse(s).origin
            def gap(r):
                def distance(a,v):return max(0,float(r[a+"0"])-v,v-float(r[a+"1"]))
                dx=max(0,distance("x",x)-29)
                dr=max(0,np.hypot(distance("y",z),distance("z",-y))-46.18)
                return float(np.hypot(dx,dr))
            margins.append(min(map(gap,static))*.4)
        require(len(margins)==4 and min(margins)>0,"blocked tire sweep")
        log["sweep_mm"]=min(margins)
    log.update(strategy=mode,visual=visual,mesh=proof,static="fresh CAD",before_access=len(before),
               after_access=len(after),comparable_saving_cents=sum(e["saved_cents"] or 0 for e in log["edits"]))
    return new,boxes,log

def knowledge(keys,db):
    """Local geometry plus conservative, explicitly curated connection families."""
    libpath=Path("C:/Program Files/LeoCAD/library.bin")
    lib=Library(libpath)
    special=json.loads(Path("special-parts.json").read_bytes())
    curated={(row["file"],row["color"]):row for row in special["items"]}
    ports={"3700.dat":"round bore and stud grid","3708.dat":"cross axle","44294.dat":"cross axle",
           "3713.dat":"keyed bush","56145.dat":"cross axle hub, 30 mm rim","55978.dat":"30 mm bead",
           "7664.dat":"windscreen ledge and roof studs","4079.dat":"seat and floor studs",
           "15068.dat":"curved panel, rear pair","11477.dat":"curved panel, rear single"}
    files={}
    variants=[]
    try:
        for file,color in sorted(set(keys)|set(db)|set(curated)):
            if file not in files:
                rows=lib.lines(file)
                points=np.vstack([p for _,p in lib.faces(rows)])
                lo,hi=points.min(0),points.max(0)
                entry=dict(description=" ".join(rows[0][1:]),bounds_ldu=[lo.tolist(),hi.tolist()],
                           connector=ports.get(file,"unclassified"),policy="locked")
                if file in RECT:
                    k,w,d=RECT[file]
                    require(np.allclose(hi,[w*10,24 if k=="brick" else 8,d*10],atol=.1) and
                            np.allclose(lo,[-w*10,0 if k=="tile" else -4,-d*10],atol=.1),"unexpected envelope "+file)
                    entry.update(connector="lower grid only" if k=="tile" else "upper and lower grid",
                                 family=k,stud_extent=[w,d],policy="upright rectangular fusion")
                files[file]=entry
            records=db.get((file,color),[])
            state,price=status(records)
            item=dict(file=file,color=color,state=state,price_cents=price,evidence=records,live_us=None)
            if (file,color) in curated:
                r=curated[file,color]
                item.update(port=r["port"],needs=r["needs"],slot=r["slot"])
            variants.append(item)
    finally:lib.zip.close()
    return dict(library=digest(libpath.read_bytes()),files=files,variants=variants)
