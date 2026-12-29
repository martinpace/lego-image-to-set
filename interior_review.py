"""Check interior candidates against independently exported CAD views and mesh."""
import argparse, hashlib, json, zipfile
from pathlib import Path
from PIL import Image, ImageChops
from audit_v3 import audit,require,read
from interiors import classify,eng,offers,limits,analyze

def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()

def drawings(before,after):
    """Draw local plans in the original front-facing frame, one pair per changed step."""
    html=['''<!doctype html><html lang="en"><meta charset="utf-8">
<title>Interior changes</title><style>
body{max-width:960px;margin:40px auto;padding:0 24px;background:#f3f6f8;color:#14354a;font:16px system-ui}
section{background:white;border-top:3px solid #227f86;padding:18px;margin:18px 0}
h1,h2{margin:0 0 8px}figure{display:inline-block;width:47%;margin:1%}
svg{width:100%;max-height:275px}figcaption{font-weight:bold;margin-bottom:12px}
</style><h1>Interior changes</h1><p>Front at bottom. Each square is one stud.
Orange shows original bricks affected by this step. Teal shows replacements.
Pale gray marks unchanged parts on the same course. Coordinates use the source model grid.</p>''']
    for i,(a,b) in enumerate(zip(before,after,strict=True),1):
        if a==b:continue
        delta=set(a)^set(b)
        for y in sorted({p.level for p in delta}):
            focus=set().union(*(p.cells() for p in delta if p.level==y))
            xs,zs=zip(*focus)
            x0,z0=min(xs)-2,min(zs)-2
            w,h=max(xs)-x0+3,max(zs)-z0+3
            html.append(f"<section><h2>Step {i} &nbsp; / &nbsp; Base height {y} plates</h2>Top left stud at x = {x0}, z = {z0}<br>")
            for title,steps,color in (("Before",before,"#d77833"),("After",after,"#127678")):
                html.append(f'<figure><figcaption>{title}</figcaption><svg viewBox="0 0 {w*24} {h*24}">')
                for x in range(w):
                    for z in range(h):
                        html.append(f'<rect x="{x*24}" y="{z*24}" width="23" height="23" fill="#edf3f6"/>')
                for group in steps:
                    for p in group:
                        if p.level!=y or p.turn>=4:continue
                        x,z=(p.x-x0)*24,(p.z-z0)*24
                        u,v,_=p.size
                        fill=color if p in delta else "#bfcdd4"
                        html.append(f'<rect x="{x+1}" y="{z+1}" width="{u*24-2}" height="{v*24-2}" fill="{fill}"/>')
                        if p in delta:
                            html.append(f'<text x="{x+u*12}" y="{z+v*12+5}" text-anchor="middle" font-size="13" fill="white">{p.part}</text>')
                html.append("</svg></figure>")
            html.append("</section>")
    return "".join(html)+"</html>"

def verify(folder,source):
    study=json.loads((folder/"study.json").read_text())
    for d,key in [(source,"source_sha256"),(folder,"candidate_sha256")]:
        require(digest(d/"model.ldr")==study[key],"model identity")
    before,after=[eng.parse((d/"model.ldr").read_bytes()) for d in (source,folder)]
    for i,(original,trial) in enumerate(zip(before,after,strict=True),1):
        if i in study["policy"].get("locked",[]):require(original==trial,"locked step")
    require(classify(before)[1]==classify(after)[1],"opaque exterior")
    rows=[]
    for filename,pin in study["catalogs"].items():
        path=Path(filename)
        require(path.name==filename and digest(path)==pin,"snapshot identity")
        rows.extend(read(path))
    table=offers(rows)
    result=audit(folder,table,folder,folder)
    require(result["listed_cents"]==study["candidate_cents"],"catalog cost")
    require(list(limits(analyze(after)))==study["after"],"span identity")
    result["views"]={}
    files=[]
    hashes=[json.loads((d/"renders.json").read_text()) for d in (source,folder)]
    for d,r in zip((source,folder),hashes):
        require(digest(d/"model.ldr")==r["model.ldr"].lower(),"render identity")
    for name in ("hero.png","reverse.png","plan.png"):
        if name not in hashes[0]:continue
        for d,r in zip((source,folder),hashes):
            require(digest(d/name)==r[name].lower(),"image identity")
        a,b=[Image.open(d/name).convert("RGBA") for d in (source,folder)]
        require(a.size==b.size and a.getchannel("A").tobytes()==b.getchannel("A").tobytes(),"silhouette mismatch")
        diff=ImageChops.difference(a,b)
        changed=sum(any(x) for x in zip(*(band.tobytes() for band in diff.split())))
        count=a.width*a.height
        require(changed<=count*.001,"more than 0.1% pixels differ")
        result["views"][name]=dict(pixels=count,changed=changed,alpha_changes=0)
        files.append(name)
    require(bool(files),"missing reference views")
    if source.name=="refinery-v3p":
        from refinery_v3p import design,modular
        baseline,names=design()
        require(baseline==before,"module baseline")
        installed=modular(after,names)
        for k,g in modular(before,names).items():
            if k!="installation.ldr":require(installed[k]==g,"separator edit")
        result["installation_steps"]=len(installed["installation.ldr"])
        (folder/"installation.ldr").write_bytes(eng.encode("Interior study / installation",installed["installation.ldr"]))
        files.append("installation.ldr")
    (folder/"audit.json").write_text(json.dumps(result,indent=2))
    (folder/"changes.html").write_text(drawings(before,after),encoding="utf-8")
    files+="audit.json changes.html candidate-costs.csv candidate-interfaces.csv model.ldr inventory.csv steps.csv parts.csv validation.json spans.json visibility.csv study.json renders.json".split()
    archive=folder/"interior-study.zip"
    with zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED) as z:
        for name in files:z.write(folder/name,name)
        z.write("INTERIORS.md","README.md")
    with zipfile.ZipFile(archive) as z:require(z.testzip() is None,"archive")
    print(archive,result["views"])

if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("folder",type=Path)
    cli.add_argument("source",type=Path)
    verify(**vars(cli.parse_args()))
