"""Compile review-only production drafts without changing source geometry."""
import json
from pathlib import Path
from collections import Counter
from unified import stages, placements, inventory, render, digest, require, key, access, decision, read
from parts_engine import mesh,supply_report,evidence

ROOT=Path("build/production")
PINS={"Slipstream":"2c612b63e8bd639688e6a643e3e59890b0d3ea635f1e00f1d0e82743a9a733d0",
      "Lamplight":"9f0bd67baad08b39f5c8dcb28a49753acde855ce937df6f976a531a35fda5ba9"}
CUTS={"3708.dat":[1,2,2,2,2],"3035.dat":[4,3],"3033.dat":[4,1,2,4]}

def plan(data):
    groups=[]
    for g in stages(data):
        first=g[0].split()[-1]
        sizes=CUTS.get(first,[len(g)])
        if first=="3035.dat" and len(g)==16:sizes=[4,1,7,4]
        if first in ("3035.dat","3033.dat") and not any(l.split()[-1] in
             ("2489.dat","4489a.dat","10509p02.dat") for l in g):sizes=[len(g)]
        require(sum(sizes)==len(g),"unexpected module")
        i=0
        for n in sizes:
            groups.append(g[i:i+n])
            i+=n
    guide=data.splitlines()[0]+b"\n"+("0 STEP\n".join("\n".join(g)+"\n" for g in groups)).encode()
    require(placements(guide)==placements(data) and stages(guide)==groups,"sequence drift")
    return guide

def source(name):
    pin=PINS[name]
    data=(Path("build/concepts")/pin[:16]/"model.ldr").read_bytes()
    require(digest(data)==pin,"source drift")
    return data

def motions(data,boxes):
    import math
    lines=placements(data)
    steps=[]
    i=0
    while i<len(lines):
        tokens=lines[i].split()
        file=tokens[-1]
        n=1
        direction=(0,0,1)
        if file in ("3708.dat","50451.dat"):direction=(1,0,0)
        if file=="98138.dat" and abs(float(tokens[10]))==1:direction=(0,-1,0)
        if file in ("3004.dat","3069b.dat") and abs(float(tokens[6]))==1:
            direction=(1 if float(tokens[2])>0 else -1,0,0)
        if file in ("3713.dat","32123.dat","56145.dat","4266.dat"):
            direction=(1 if float(tokens[2])>0 else -1,0,0)
            if file in ("56145.dat","4266.dat"):
                require(lines[i+1].endswith("55978.dat" if file=="56145.dat" else "4267.dat"),"missing tire")
                n=2
        if file in ("4489a.dat","99563.dat"):direction=(0,1,0)
        if file=="13564.dat":direction=(1 if float(tokens[2])>0 else -1,0,0)
        steps.append((i,n,*direction))
        i+=n
    paths=[]
    for i,n,*direction in steps+[(i,1,0,0,1) for i,l in enumerate(lines) if l.endswith(("3708.dat","50451.dat"))]:
        axis=next(k for k,v in enumerate(direction) if v)
        sign=direction[axis]
        def coord(row,high):
            return sign*float(row["xyz"[axis]+str(int(high if sign==1 else not high))])
        reach=max((coord(x,True) for x in boxes[:i]),default=0)
        start=min(coord(x,False) for x in boxes[i:i+n])
        paths.append([i,n,*direction,max(8,math.ceil(reach-start)+8)])
    return paths,len(steps)

def sweep(name):
    import subprocess
    data=source(name)
    boxes,proof=mesh(data,name=="Slipstream")
    out=ROOT/name
    out.mkdir(parents=True,exist_ok=True)
    paths,size=motions(data,boxes)
    (out/"sweep.csv").write_text("".join(",".join(map(str,p))+"\n" for p in paths))
    subprocess.run(["pwsh","-NoProfile","-File","production_paths.ps1","-Key",digest(data),"-Name",name],check=True)
    hits=read(out/"sweep-paths.csv")
    print(name,size,len(hits),[h for h in hits if int(h["move"])<size][:6],flush=True)
    return paths,size,hits,boxes,proof

def note(g,k,car):
    f=g[0].split()
    ids={l.split()[-1] for l in g}
    if car:
        end="Front" if int(f[4])==140 else "Rear"
        side="negative X" if int(f[2])<0 else "positive X"
        if "3708.dat" in ids:return end+" axle","Feed from +X through both holes. Center the shaft. Hold for bearing fit review."
        if "3713.dat" in ids:return end+" / "+side,"Slide both bushes on from this side, inner first. Leave the bearing free."
        if "56145.dat" in ids:return end+" / "+side,"Seat the tire on the rim off the car. Slide the complete wheel inward along the axle."
        if "3700.dat" in ids:return "Bearing blocks","Align both pairs of holes across the chassis before locking them down."
        if "7664.dat" in ids:return "Cabin","Check cabin clearance before closing. Test figures are excluded from the inventory."
        if k==1:return "Chassis","Lay out the loose plates on a flat surface. Keep the nose at the bottom of the plan."
        if k>=37:return "Roof","Keep the roof level. Align the tiles before applying pressure."
    else:
        special={
          1:("Foundation","Lay out the first loose rows on a level surface. Keep the porch toward you."),
          45:("Door hardware","Press the silver detail onto the exposed side studs from the front (+Z)."),
          108:("Gable detail","Fit the horns from opposite sides, each toward the center of the gable."),
          124:("Barrel module","Start a separate base. Center it 15 studs toward +X and 18 toward +Z from the origin."),
          125:("Barrel module","Add ground details around the barrels. Leave this module separate."),
          126:("Lantern module","Start a separate base at X -240, Z 360. Point the wheel pin toward the front."),
          127:("HOLD / hub fit","Stop for hub fit review. A straight push from the front crosses the retaining pin."),
          128:("Lantern post","Stack seven bricks beside the stand. Brace the column as you work."),
          129:("Lantern cap","Seat the lamp between the black rounds and finish with the cone."),
          132:("Horse module","Start a separate base at X -460, Z 440. Check both hoof supports before seating."),
          133:("Horse","Lower onto the two supports. Check the feet and belly clearance before loading."),
          134:("Tack","Place the spacer first. Seat the saddle vertically and check for rocking."),
          135:("Ground detail","Finish the edges. Keep the three scenic bases separate from the main foundation.")}
        if k in special:return special[k]
    level=sorted({-int(l.split()[3]) for l in g})
    return ("Height "+str(level[0])+(" to "+str(level[-1]) if len(level)>1 else "")+" LDU",
            "Align the highlighted pieces with the plan. Support any free ends until tied into the next layer.")

def assemble(name,record=None):
    from unified import checked_frames
    from unified_book import booklet
    import shutil
    import numpy as np
    from connectors import Pose,Port,check,X
    data=source(name)
    car=name=="Slipstream"
    status=decision(digest(data),record)
    require(status!="stale decision","review refers to another model")
    guide=plan(data)
    groups=stages(guide)
    lines=placements(guide)
    folder=render(guide)
    checked_frames(folder)
    paths,size,hits,boxes,proof=sweep(name)
    out=ROOT/name
    for file in ("model.ldr","parts.csv","hero.png"):
        shutil.copyfile(folder/file,out/file)
    parts=inventory(lines)
    supply=supply_report(parts,out/"supply.csv",evidence())
    manifest=Counter()
    for row in read(out/"supply.csv"):
        manifest[row["ldraw"],int(row["color"])]+=int(row["quantity"])
    require(manifest==parts,"supply mismatch")
    legacy=access(groups,boxes)
    turns=read(out/"sweep-turns.csv")
    def pair(i,j):return (lines[int(i)].split()[-1],lines[int(j)].split()[-1])
    require(all(pair(r["rotor"],r["prior"]) in (("3708.dat","3700.dat"),("4489a.dat","4488.dat")) for r in turns),"external rotation conflict")
    controls={int(h["move"]) for h in hits if int(h["move"])>=size}
    require(controls==set(range(size,len(paths))),"blocked control unexpectedly passed")
    active=[h for h in hits if int(h["move"])<size]
    require(all(pair(h["incoming"],h["prior"])==("4489a.dat","4488.dat") for h in active),"unexpected path conflict")
    if not car:
        holder,wheel=[next(Pose.parse(x) for x in lines if x.endswith(f)) for f in ("4488.dat","4489a.dat")]
        joint=check(Port("wheel-pin",(22,5,0),X).world(holder),Port("wheel-hub",(0,0,8),(0,0,-1)).world(wheel))
        require(joint["aligned"],"wheel axis")
    else:
        pos=[Pose.parse(x) for x in lines]
        joint=[]
        for p in pos:
            if p.file!="3708.dat":continue
            bearings=[q for q in pos if q.file=="3700.dat" and q.origin[2]==p.origin[2]]
            require(len(bearings)==2 and all(q.origin[1]+10==p.origin[1] and abs(q.matrix[2])==1 for q in bearings),"bearing axis")
            joint.append([p.origin,[q.origin for q in bearings]])
        require(len(joint)==2,"missing shaft")
    b=np.array([[float(r[a+str(i)]) for i in range(2) for a in "xyz"] for r in boxes])
    ground=float(b[:,2].min())
    steps=[]
    count=0
    recovered=Counter()
    for k,g in enumerate(groups,1):
        rows=[]
        for (file,color),n in sorted(inventory(g).items()):
            rows.append(dict(file=file,color=color,qty=n))
            recovered[file,color]+=n
        require(len(rows)<=10,"parts panel overflow")
        label,instruction=note(g,k,car)
        stop=count+len(g)
        steps.append(dict(step=k,count=len(g),parts=rows,label=label,instruction=instruction,
                    first=count,last=stop-1,placements=g,footprints=b[count:stop,[0,1,3,4]].tolist()))
        count=stop
    require(recovered==parts and count==parts.total(),"step inventory drift")
    # Conservative contact candidates, including temporary loose foundation pieces.
    loose=[]
    links=[]
    for i,row in enumerate(b):
        overlaps=np.minimum(b[:i,3:],row[3:])-np.maximum(b[:i,:3],row[:3])
        near=np.flatnonzero((overlaps>=-.05).all(1)&((overlaps>.05).sum(1)>=2))
        if row[2]>.05 and not len(near):loose.append(i)
        links.append(near.tolist())
    support=dict(no_prior_neighbor=loose,ground_ldu=ground,
                 ground_parts=np.flatnonzero(b[:,2]<=ground+.05).tolist(),possible_contacts=links)
    (out/"support.json").write_text(json.dumps(support))
    (out/"assembly.json").write_text(json.dumps(steps,indent=2))
    deps=dict(source=digest(data),model=digest(guide),family="road" if car else "vignette",direction=dict(id=name),
              frames=digest((folder/"artifacts.json").read_bytes()),
              inputs={f:digest(Path(f).read_bytes()) for f in ("MeshReview.cs","production_paths.ps1","production.py","unified_book.py")},
              outputs={f:digest((out/f).read_bytes()) for f in ("assembly.json","supply.csv","support.json","sweep.csv","sweep-paths.csv","sweep-turns.csv","parts.csv","hero.png")})
    report=dict(dependencies=deps,revision=key(deps),provisional=True,creative=status,release=False,
                pieces=count,variants=len(parts),groups=len(groups),supply=supply,mesh=proof,
                physical="unverified",joint=joint,access_flags=legacy,planned_moves=size,
                blocked_controls=len(controls),insertion_hits=active,rotation_pair_samples=len(turns),
                unsupported_candidates=loose,extent=[*b[:,:2].min(0).tolist(),*b[:,3:5].max(0).tolist()],
                warning="Check axle and bearing fit." if car else "Check wagon wheel and pin fit.")
    booklet(out,folder,steps,report)
    report["pdf"]=digest((out/"assembly.pdf").read_bytes())
    (out/"report.json").write_text(json.dumps(report,indent=2))
    print(name,len(groups),supply,"loose",loose[:10],flush=True)
    return report

def verify(name):
    out=ROOT/name
    report=json.loads((out/"report.json").read_bytes())
    dep=report["dependencies"]
    require(dep["source"]==PINS[name] and key(dep)==report["revision"],"wrong revision")
    require(report["provisional"] and not report["release"],"unapproved release")
    for f,h in dep["inputs"].items():require(digest(Path(f).read_bytes())==h,"workflow drift")
    files={**dep["outputs"],"assembly.pdf":report["pdf"],"model.ldr":dep["model"]}
    for f,h in files.items():require(digest((out/f).read_bytes())==h,"artifact drift "+f)
    guide=(out/"model.ldr").read_bytes()
    require(guide==plan(source(name)),"geometry drift")
    rows=json.loads((out/"assembly.json").read_bytes())
    require([r["placements"] for r in rows]==stages(guide),"step drift")
    require(len(rows)==report["groups"] and len(placements(guide))==report["pieces"],"wrong totals")
    return report,list(files)+["report.json"]

def build(policy=None):
    from zipfile import ZipFile,ZIP_DEFLATED
    record=json.loads(policy.read_bytes()) if policy else None
    if policy:
        require(isinstance(record,dict) and record.get("revision") in PINS.values(),"unknown concept")
        decision(record["revision"],record)
    for name,pin in PINS.items():
        assemble(name,record if record and record["revision"]==pin else None)
    cards=[]
    with ZipFile(ROOT/"phase10.zip","w",ZIP_DEFLATED) as z:
        for name in PINS:
            r,files=verify(name)
            for file in files:z.write(ROOT/name/file,name+"/"+file)
            links=" &nbsp; ".join(f'<a href="{name}/{f}">{label}</a>' for f,label in
                [("assembly.pdf","Instructions"),("model.ldr","CAD"),("supply.csv","Supply"),("assembly.json","Steps"),("report.json","Audit")])
            cards.append(f"""<article><img src="{name}/hero.png" alt="{name} CAD"><h2>{name}</h2>
            {r['pieces']:,} pieces &middot; {r['groups']} groups &middot; {r['variants']} variants
            <p>{r['planned_moves']:,} sampled paths &middot; {len(r['insertion_hits'])} insertion conflicts<br>
            {r['supply']['priced']} pieces with price evidence</p>
            <strong>{r['warning']}</strong><p>{links}</p>Source {PINS[name][:16]} &middot; {r['creative']}</article>""")
        page="""<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
        <title>Assembly review</title><style>body{background:#f4f2eb;color:#153336;margin:5vw auto;width:90%;max-width:1150px;font:16px/1.6 system-ui}
        h1,h2{font:normal 42px Georgia}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(425px,100%),1fr));gap:20px}
        article{background:white;padding:22px;border-radius:12px}img{width:100%}strong,a{color:#a53c11}</style>
        <strong>10 &nbsp; / &nbsp; PROVISIONAL ENGINEERING</strong><h1>Assembly review</h1>
        <p>Both drafts are on hold for rotating interface checks. Physical fit, live US availability and full prices remain unverified.</p>
        <section>"""+"".join(cards)+"</section>"
        (ROOT/"index.html").write_text(page,encoding="utf8")
        z.writestr("index.html",page)
        z.write("PRODUCTION.md")
    with ZipFile(ROOT/"phase10.zip") as z:require(z.testzip() is None,"damaged archive")
