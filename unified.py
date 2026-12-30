"""Local project orchestration. All candidates remain review drafts."""
import json,re,subprocess,shutil
from itertools import zip_longest
from pathlib import Path
from collections import Counter
from scene import digest,require
from assembly import inventory
from motion_report import read
from wheel_review import supply

ROOT=Path("build/unified")
FAMILIES={
 "vignette":("mechanics/485d054a15353674","ranch-scene.json","static","61a661d3fb31a2ce44e22935739a15560b793988f39e33ef4aa59dccf688a203"),
 "road":("vehicle/50c086181405474c","coupe.json","mesh","50c086181405474c5234070d0e0e0de9926949d22c1618bc4d86976cd43425ea")}
def key(obj):
    return digest(json.dumps(obj,sort_keys=True,separators=(",",":")).encode())

def placements(data):
    return [s for s in data.decode().splitlines() if s.startswith("1 ")]

def stages(data):
    result=[]
    for group in data.split(b"0 STEP"):
        parts=placements(group)
        require(parts,"empty group")
        for i in range(0,len(parts),16):result.append(parts[i:i+16])
    return result

def candidate(project,option):
    family=project["family"]
    folder,annotation,prefix,pin=FAMILIES[family]
    root=Path("build")/folder
    meta=json.loads(Path(annotation).read_bytes())
    source=Path.home()/"Downloads"/project["reference"]
    require(digest(source.read_bytes())==meta["image_sha256"],"wrong reference")
    original=(root/"model.ldr").read_bytes()
    require(digest(original)==pin,"benchmark drift")
    exported=json.loads((root/"exports.json").read_bytes())
    for name in ("model.ldr",prefix+"-pairs.csv",prefix+"-bounds.csv"):
        require(digest((root/name).read_bytes())==exported[name].lower(),"stale "+name)
    require(not any(int(r["crossings"]) for r in read(root/(prefix+"-pairs.csv"))),"baseline collision")
    require(len(read(root/(prefix+"-bounds.csv")))==len(placements(original)),"mesh count")
    if family=="vignette":
        require(set(option)=={"id","horse"} and type(option["horse"]) is bool,"horse setting")
        base,mount=original.rsplit(b"0 STEP",1)
        require(len(placements(mount))==11 and b"10509p02.dat" in mount,"horse module")
        data=original if option["horse"] else base
        subjects=["house","props"]+(["horse"] if option["horse"] else [])
        title="Vignette"
    else:
        from coupe import measure,generate,Library,bounds_fn,encode
        require(set(option)=={"id","paint"} and option["paint"] in ("sample","red"),"paint setting")
        lib=Library("C:/Program Files/LeoCAD/library.bin")
        try:
            ev=measure(source,lib)
            if option["paint"]=="red":ev["paint"]=4
            low,roof,_,_=generate(30,ev,bounds_fn(lib))
            data=encode(low+roof)
        finally:lib.zip.close()
        subjects=["body","seats","glazing","wheels"]
        title="Road coupe"
    groups=stages(data)
    guide=("0 "+title+"\n"+"0 STEP\n".join("\n".join(g)+"\n" for g in groups)).encode()
    before,after=placements(original),placements(guide)
    require(len(after)<=len(before) and all(a.split()[2:]==b.split()[2:] for a,b in zip(before,after)),"geometry requires new mesh review")
    if family=="road":
        require(len(before)==len(after) and all(a==b or (option["paint"]=="red" and a.replace("1 25 ","1 4 ",1)==b) for a,b in zip(before,after)),"unexpected paint edit")
    return guide,subjects,dict(baseline=pin,reference=meta["image_sha256"],observations=digest(Path(annotation).read_bytes()),
        mesh=digest((root/(prefix+"-pairs.csv")).read_bytes()),geometry="verified prefix" if len(after)<len(before) else "unchanged placements")

def images(folder):
    return sorted(folder.glob("step*.png"),key=lambda f:int(f.stem[4:]))

def render(guide):
    sha=digest(guide)
    out=ROOT/("views" if guide.startswith(b"0 Vignette") else "roadviews")/sha
    out.mkdir(parents=True,exist_ok=True)
    seal=out/"artifacts.json"
    if seal.exists():
        saved=json.loads(seal.read_bytes())
        for name,value in saved.items():
            require(re.fullmatch(r"(model\.ldr|hero\.png|parts\.csv|step[0-9]+\.png)",name),"unexpected CAD file")
            require(digest((out/name).read_bytes())==value,"CAD artifact drift")
    else:
        (out/"model.ldr").write_bytes(guide)
        subprocess.run(["pwsh","-NoProfile","-File","unified_render.ps1","-Key",sha,"-Cache",out.parent.name],check=True)
    frames=images(out)
    require([int(f.stem[4:]) for f in frames]==list(range(1,len(stages(guide))+1)),"missing step render")
    require((out/"model.ldr").read_bytes()==guide,"revision mismatch")
    cad=Counter()
    for row in read(out/"parts.csv"):cad[row["Part ID"],int(row["Color Code"])]+=int(row["Quantity"])
    require(cad==inventory(placements(guide)),"inventory drift")
    hashes={p.name:digest(p.read_bytes()) for p in frames+[out/x for x in ("model.ldr","hero.png","parts.csv")]}
    if seal.exists():require(hashes==json.loads(seal.read_bytes()),"CAD output mismatch")
    else:seal.write_text(json.dumps(hashes,indent=2))
    return out

def validate(document):
    require(set(document)=={"schema","projects"} and document["schema"]==1 and document["projects"],"project schema")
    def names(records):
        ids=[v["id"] for v in records]
        require(ids and len(ids)==len(set(ids)) and all(re.fullmatch("[a-z][a-z0-9-]{0,39}",i) for i in ids),"unique safe ids")
    names(document["projects"])
    for p in document["projects"]:
        require(set(p)=={"id","family","directions","requirements","reference"} and p["family"] in FAMILIES,"project fields")
        require(re.fullmatch(r"[A-Za-z0-9_-]+\.(jpg|webp)",p["reference"]),"local reference filename")
        names(p["directions"])
        r=p["requirements"]
        require(set(r)=={"required","max_pieces","max_usd"} and isinstance(r["required"],list) and
                all(isinstance(s,str) for s in r["required"]),"requirements")
        for field in ("max_pieces","max_usd"):
            v=r[field]
            require(v is None or (type(v) is int and v>0),"positive whole units")

def evaluate(req,subjects,count,coverage):
    failures=["missing "+s for s in req["required"] if s not in subjects]
    unknown=[]
    if req["max_pieces"] is not None and count>req["max_pieces"]:failures.append("piece limit exceeded")
    if req["max_usd"] is not None:
        if coverage["partial_cents"]>req["max_usd"]*100:failures.append("priced subset exceeds budget")
        else:unknown.append("current total cost unavailable")
    return dict(failures=failures,unknown=unknown,status="outside brief" if failures else "unresolved" if unknown else "within stated scope")

def access(groups,boxes):
    """Flag earlier geometry above an incoming box. Does not prove an insertion path."""
    import numpy as np
    b=np.array([[float(row[a+str(i)]) for i in range(2) for a in "xyz"] for row in boxes])
    require(len(b)==sum(map(len,groups)),"bounds mismatch")
    hits=[]
    start=0
    for step,g in enumerate(groups,1):
        for k in range(start,start+len(g)):
            overlap=np.minimum(b[:k,3:5],b[k,3:5])-np.maximum(b[:k,:2],b[k,:2])
            blockers=np.where((overlap.min(axis=1)>.1)&(b[:k,2]>=b[k,5]-.05))[0]
            if len(blockers):hits.append(dict(step=step,incoming=k+1,above=(blockers+1).tolist()))
        start+=len(g)
    return hits

def compare(old,new):
    a,b=inventory(placements(old)),inventory(placements(new))
    return dict(added=(b-a).total(),removed=(a-b).total(),changed_groups=[
        i+1 for i,(u,v) in enumerate(zip_longest(stages(old),stages(new))) if u!=v])

def decision(revision,record):
    if record is None:return "pending owner review"
    require(set(record)=={"revision","choice","evidence"} and record["choice"] in ("advance","revise") and
            isinstance(record["evidence"],str) and record["evidence"].strip(),"creative review evidence")
    return record["choice"] if revision==record["revision"] else "stale decision"

def checked_frames(folder):
    from PIL import Image
    for f in images(folder)+[folder/"hero.png"]:
        with Image.open(f) as im:
            x,y,u,v=im.getbbox()
            require(x>0 and y>0 and u<im.width and v<im.height,"clipped image "+str(f))

def run(project,option,record=None,parent=None,db=None):
    strategy=option.get("strategy")
    require((db is not None)==bool(strategy),"strategy requires parts workflow")
    guide,subjects,proof=candidate(project,{k:v for k,v in option.items() if k!="strategy"})
    if strategy:
        import parts_engine as engine
        guide,bounds,checks=engine.prepare(guide,project["family"],strategy,db)
        proof.update(construction=key(checks),geometry=checks["static"])
        if strategy!="retain":proof.pop("mesh")
    groups=stages(guide)
    parts=inventory(placements(guide))
    assets=render(guide)
    checked_frames(assets)
    folder,_,prefix,_=FAMILIES[project["family"]]
    if not strategy:bounds=read(Path("build")/folder/(prefix+"-bounds.csv"))[:parts.total()]
    flags=access(groups,bounds)
    sources={n:digest(Path(n).read_bytes()) for n in ("catalog-history.csv","timber-history.csv","wheel-history.csv",
        "pab-us-20261228.csv","barracks-us-20261228.csv","refinery-v3p-us-20261228.csv")}
    if strategy:
        sources.update({f:digest(Path(f).read_bytes()) for f in engine.SOURCES+["parts_engine.py","parts_mesh.ps1"]})
    dependencies=dict(proof=proof,model=digest(guide),id=project["id"],family=project["family"],
        requirements=project["requirements"],direction=option,views=digest((assets/"artifacts.json").read_bytes()),
        sources=sources,workflow=key([digest(Path(f).read_bytes()) for f in ("unified.py","unified_book.py","wheel_review.py","wheel_systems.py","unified_render.ps1")]))
    rev=key(dependencies)
    out=ROOT/"revisions"/rev
    if (out/"manifest.json").exists():
        report=verify(out)
        require(report["dependencies"]==dependencies,"stale inputs")
        return dict(project=project["id"],direction=option["id"],revision=rev,decision=decision(rev,record),
                    delta=compare(parent,guide) if parent else None,report=report),guide
    out.mkdir(parents=True,exist_ok=True)
    for f in ("model.ldr","hero.png","parts.csv"):shutil.copyfile(assets/f,out/f)
    coverage=engine.supply_report(parts,out/"supply.csv",db) if strategy else supply(parts,out/"supply.csv")
    check=evaluate(project["requirements"],subjects,parts.total(),coverage)
    steps=[dict(step=i+1,count=len(g),parts=[dict(file=f,color=c,qty=q) for (f,c),q in sorted(inventory(g).items())])
           for i,g in enumerate(groups)]
    require(sum((inventory(g) for g in groups),Counter())==parts,"group reconciliation")
    report=dict(revision=rev,dependencies=dependencies,subjects=subjects,requirements=check,pieces=parts.total(),
        variants=len(parts),groups=len(groups),supply=coverage,access_flags=flags,
        assembly="review only",static_crossings=0,physical="untested",release="blocked",
        limits=["assembly order and strength need review","live sourcing incomplete"]+
        (["rolling unverified","figure checks are separate"] if project["family"]=="road" else ["loose scenic modules"]))
    if strategy:report["construction"]=checks
    for name,obj in (("assembly",steps),("report",report)):
        (out/(name+".json")).write_text(json.dumps(obj,indent=2))
    from unified_book import booklet
    booklet(out,assets,steps,report)
    files=["model.ldr","hero.png","parts.csv","supply.csv","assembly.json","report.json","assembly.pdf"]
    manifest={f:digest((out/f).read_bytes()) for f in files}
    (out/"manifest.json").write_text(json.dumps(manifest,indent=2))
    return dict(project=project["id"],direction=option["id"],revision=rev,decision=decision(rev,record),
                delta=compare(parent,guide) if parent else None,report=report),guide

def verify(out):
    manifest=json.loads((out/"manifest.json").read_bytes())
    require(set(manifest)=={"model.ldr","hero.png","parts.csv","supply.csv","assembly.json","report.json","assembly.pdf"},"missing deliverable")
    for f,h in manifest.items():require(digest((out/f).read_bytes())==h,"changed "+f)
    r=json.loads((out/"report.json").read_bytes())
    require(key(r["dependencies"])==r["revision"]==out.name and
        r["dependencies"]["model"]==manifest["model.ldr"],"wrong revision")
    return r

def dashboard(items):
    from html import escape
    page="""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Design review / Phase 7</title><style>
body{max-width:1200px;margin:4% auto;padding:0 20px;background:#f4f1e9;color:#173237;font:16px/1.5 system-ui}
h1,h2{font-family:Georgia;margin:10px 0}h1{font-size:clamp(38px,6vw,72px);line-height:1.1}
small{letter-spacing:2px;color:#a43819;font-weight:bold}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,460px),1fr));gap:20px}
article{background:white;padding:22px;border-top:4px solid #173237}img{width:100%;display:block}
a{color:#94391f}nav{display:flex;flex-wrap:wrap;gap:14px}header{max-width:820px;margin-bottom:32px}
strong{font-size:22px}footer{margin:24px 0}code{font-size:13px}p{margin:12px 0}
</style><header><small>LEGO IMAGE TO SET &nbsp; / &nbsp; PHASE 07</small><h1>Design review</h1>
<p>Compare each reference design with a controlled revision. These are engineering drafts. The assembly groups need a sequence review, and the supply records do not establish current availability.</p></header><main>"""
    for item in items:
        r=item["report"]
        path="revisions/"+r["revision"]+"/"
        s=r["supply"]
        state=r["requirements"]
        label=item["project"].title()+" / "+item["direction"].title()
        note="Reference direction"
        if item["delta"]:
            d=item["delta"]
            note=f'Compared with the first direction, {d["removed"]} units removed and {d["added"]} added across {len(d["changed_groups"])} edited groups.'
        if item["direction"]=="red":note+=" Paint changes only."
        links="".join(f'<a href="{path}{f}">{title}</a>' for f,title in [
            ("assembly.pdf","Assembly PDF"),("model.ldr","Model"),("parts.csv","Parts"),("supply.csv","Supply"),("report.json","Checks"),("manifest.json","Hashes")])
        detail=escape(", ".join(state["failures"]+state["unknown"]))
        page+=f"""<article><small>{state['status'].upper()} &nbsp; / &nbsp; {item['decision'].upper()}</small>
        <h2>{label}</h2><code>{r['revision'][:16]}</code> {detail}
        <a href="{path}hero.png"><img src="{path}hero.png" alt="{label}"></a>
        <strong>{r['pieces']:,} pieces</strong> &nbsp; {r['variants']} variants &nbsp; {r['groups']} groups
        <p>{note}</p><p>{s['priced']} priced in local snapshots · {s['history_only']} history only · {s['unknown']} unmatched</p>
        <p>{len(r['access_flags'])} possible top-down obstructions. Static checks inherited from matching geometry.</p><nav>{links}</nav></article>"""
    return page+'</main><footer>Drafts only. No procurement authorization or physical validation. <a href="portfolio.json">Portfolio record</a></footer></html>'

def build(brief,decisions=None):
    from zipfile import ZipFile,ZIP_DEFLATED
    document=json.loads(brief.read_bytes())
    validate(document)
    records=json.loads(decisions.read_bytes()) if decisions else {}
    require(isinstance(records,dict) and set(records)<=set(p["id"] for p in document["projects"]),"unknown decision")
    items=[]
    for project in document["projects"]:
        first=None
        for option in project["directions"]:
            row,data=run(project,option,records.get(project["id"]),first)
            if first is None:first=data
            verify(ROOT/"revisions"/row["revision"])
            items.append(row)
            print(row["project"],row["direction"],row["revision"],row["report"]["pieces"],row["delta"])
    portfolio=dict(brief=document,directions=items,release="blocked",
                   decision_digest=key(records),shortlist=[row["revision"] for row in items
                   if row["decision"]=="advance" and row["report"]["requirements"]["status"]=="within stated scope"])
    # The portfolio is refreshed only after all candidates and checks succeeded.
    (ROOT/"portfolio.json").write_text(json.dumps(portfolio,indent=2))
    (ROOT/"index.html").write_text(dashboard(items),encoding="utf8")
    with ZipFile(ROOT/"phase7.zip","w",ZIP_DEFLATED) as z:
        for f in ("index.html","portfolio.json"):z.write(ROOT/f,f)
        for row in items:
            d=ROOT/"revisions"/row["revision"]
            for name in [*json.loads((d/"manifest.json").read_bytes()),"manifest.json"]:
                z.write(d/name,(d/name).relative_to(ROOT))
    with ZipFile(ROOT/"phase7.zip") as z:require(z.testzip() is None,"portfolio archive")
    print(ROOT/"index.html")
