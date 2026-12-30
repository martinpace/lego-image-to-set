"""Verify LeoCAD output and package a local, non-orderable timber study."""
import csv,json,shutil,zipfile,sys
from pathlib import Path
from audit_v3 import audit,require,read,catalog
from design_search import digest,write
from architecture import construct
from engineering import parse,inventory
from timber_study import history

def verify(folder):
    table=catalog()
    for r in read(history):
        table.setdefault((r["file"],int(r["color"])),dict(design=r["file"].split(".")[0].rstrip("b"),
            element="",state="historical-only",cents="",source=r["source"]))
    result=audit(folder,table,folder,folder)
    hashes=json.loads((folder/"renders.json").read_text())
    for file in ["front.png","plan.png","reverse.png","hero.png"]:
        require(hashes[file].lower()==digest((folder/file).read_bytes()),"stale "+file)
    design=json.loads((folder/"construction.json").read_text())
    groups,labels=construct(design["volumes"])
    require(groups==parse((folder/"model.ldr").read_bytes()),"stale design")
    for i,(g,label,row) in enumerate(zip(groups,labels,read(folder/"modules.csv"),strict=True),1):
        require((label,len(g),i)==(row["component"],int(row["pieces"]),int(row["step"])),"step mismatch")
    require(sum(inventory(groups).values())==result["pieces"],"quantity mismatch")
    require(len(result["horn_clearances"])==2 and result["strict_crossings"]==0,"ornament fit")
    write(folder/"audit.json",result)
    return result

def package(root):
    decision=json.loads((root/"decision.json").read_text())
    require(decision["selected"] is not None,"infeasible study")
    files=["decision.json","review.html","README.md","timber-history.csv"]
    shutil.copyfile("RANCH.md",root/"README.md")
    shutil.copyfile(history,root/history.name)
    cards=[]
    photo=None
    for c in sorted(decision["candidates"],key=lambda r:r!=decision["selected"]):
        source=Path("build/supports")/c["study"]
        r=verify(source)
        require(all(c[key]==r[key] for key in ("pieces","steps")),"stale comparison")
        d=str(c["depth"])
        dest=root/d
        dest.mkdir(exist_ok=True)
        names="model.ldr construction.json hero.png front.png reverse.png plan.png audit.json inventory.csv modules.csv steps.csv validation.json spans.json candidate-interfaces.csv candidate-costs.csv parts.csv".split()
        if c==decision["selected"]:
            name="studio-1920.png"
            hashes=json.loads((source/"renders.json").read_text())
            require(digest((source/name).read_bytes())==hashes[name].lower(),"stale render")
            names.append(name)
            photo=d+"/"+name
        for name in names:
            shutil.copyfile(source/name,dest/name)
            files.append(d+"/"+name)
        links=" ".join(f'<a href="{d}/{file}">{label}</a>' for file,label in [
            ("model.ldr","Model"),("front.png","Front"),("plan.png","Plan"),("reverse.png","Rear"),
            ("inventory.csv","Inventory"),("modules.csv","Steps"),("audit.json","Checks")])
        cards.append(f"""<article><small>{'Preferred study' if c==decision['selected'] else 'Shorter study'}</small>
        <h2>40 × {d} studs</h2><strong>{r['pieces']:,} pieces · {r['steps']} steps</strong>
        <a href="{d}/hero.png"><img alt="CAD view of {d}-stud shell" src="{d}/hero.png"></a>
        <p>{r['partial_bearings']} partial bearings · {c['bridge']}-stud maximum bridge · {r['rows']} part/color combinations</p>
        <nav>{links}</nav></article>""")
    page="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
    <title>Timber ranch | Construction review</title><style>
    body{background:#f1ece3;color:#332824;font:16px/1.55 system-ui;margin:0}
    main{max-width:1050px;margin:auto;padding:4vw}small{color:#855130;font-weight:bold;text-transform:uppercase;letter-spacing:.15em}
    h1,h2{font:normal 46px Georgia,serif;margin:10px 0}h2{font-size:32px}
    img{width:100%;display:block;margin:18px auto}article img{background:#f5f3ed}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(375px,100%),1fr));gap:20px}
    article{background:white;padding:24px}a{color:#743e1e;font-weight:600}nav{display:flex;flex-wrap:wrap;gap:12px}
    </style><main><small>Construction study / 01</small><h1>Timber ranch</h1>
    <p>One 40-stud facade, two depth assumptions. Both have paired side canopies, an eight-stud porch, a stepped approach and a projecting gable. The overall width including canopies is 56 studs.</p>"""
    page+=f'<a href="{photo}"><img src="{photo}" alt="Studio render from validated geometry"></a>'
    page+='<section>'+''.join(cards)+'''</section><h2>Build review</h2>
    <p>The longer shell allows a fourth main roof course. The shorter option saves 194 parts. Both passed digital interface, mesh and path checks. Test the long porch beams, horn grip and roof weight physically before release.</p>
    <p>Inventory is for review only. Unpriced rows are unknown. No order was submitted. <a href="README.md">Engineering notes</a></p></main></html>'''
    (root/"review.html").write_text(page,encoding="utf8")
    archive=root/"ranch-40.zip"
    with zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED) as z:
        for name in files:z.write(root/name,name)
    with zipfile.ZipFile(archive) as z:require(z.testzip() is None and len(z.namelist())==len(files),"archive")
    print(archive)

if __name__=="__main__":package(Path(sys.argv[1]))
