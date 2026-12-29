"""Reconcile design benchmark exports and create a local comparison."""
import json,zipfile,shutil,html
from pathlib import Path
from design_benchmark import root,snapshot
from design_search import canonical,digest,check,write
from audit_v3 import audit,catalog

descriptions={
 "barracks":("Barracks","Five glazed roof bays, five rib pairs and an eight-stud opening."),
 "barracks-limited":("Barracks · compact","Limit the build to $90 and 28 studs wide. Four wall courses replace six. The fixed stairs leave less entrance clearance."),
 "refinery":("Refinery","Four wings, six pods and a five-course shaft with raised fins."),
 "refinery-limited":("Refinery · short wing","Limit the build to 570 pieces and 32 studs deep. Shorten the front wing by two studs and tie the ramp back into the base."),
 "depot":("Split-height depot","Synthetic control. Two halls share a foundation. Seven plates cross the seam between the main shed and the lower annex.")}
page="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Architectural design review</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#eaf0f1;color:#152e40;font:16px/1.48 system-ui}main{max-width:1160px;margin:auto;padding:4vw 3vw}
h1{font-size:clamp(28px,4vw,54px);line-height:1.1;letter-spacing:-.04em;margin:12px 0}
small,b,a{color:#00685f}small{font-weight:750;letter-spacing:.1em}header{max-width:830px;margin-bottom:30px}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(410px,100%),1fr));gap:20px}
article{background:white;border-radius:12px;padding:22px;min-width:0}article:last-child{grid-column:1/-1}
img{width:100%;height:300px;object-fit:contain;background:#f5f8f9}
h2{margin:4px 0;font-size:23px}p{margin:10px 0 16px}article p{min-height:72px}
nav{display:flex;gap:14px;flex-wrap:wrap;margin:12px 0}a{font-weight:600}
table{font-size:13px;border-collapse:collapse;width:100%}td,th{text-align:left;border-bottom:1px solid #dde5eb;padding:6px}
summary{cursor:pointer}details{overflow:auto;margin-top:15px}footer{margin-top:20px}
</style><main><header><small>DESIGN REVIEW &nbsp; / &nbsp; 01 &nbsp; · &nbsp; DIGITAL STUDIES</small>
<h1>Designing to a brief</h1><p>Compare each calibrated reference with the best fit under tighter limits. Open a search table to see why alternatives were accepted or rejected. Dimensions use studs for the footprint and plates for height.</p></header><section>"""

def pack():
    index=json.loads((root/"index.json").read_text())
    table=catalog()
    files=["index.json","review.html","FRAMEWORK.md"]
    cards=[]
    for name,(title,note) in descriptions.items():
        src=Path("build/supports")/index[name]
        dest=root/name
        dest.mkdir(exist_ok=True)
        report=json.loads((src/"decision.json").read_text())
        check(digest(canonical(report))[:16]==src.name,"decision digest")
        check(report["catalog_sha256"]==digest(snapshot.read_bytes()),"catalog mismatch")
        check(report["brief_sha256"]==digest(canonical(json.loads((src/"brief.json").read_text()))),"brief mismatch")
        chosen=report["candidates"][report["selected"]-1]
        check(chosen["model_sha256"]==digest((src/"model.ldr").read_bytes()),"model mismatch")
        result=audit(src,table,src,src)
        check(result["listed_cents"]==chosen["subtotal_cents"] and result["listed_units"]==chosen["pieces"],"pricing mismatch")
        hashes=json.loads((src/"renders.json").read_text())
        for view in ("hero.png","plan.png","reverse.png"):
            check(digest((src/view).read_bytes())==hashes[view].lower(),"stale view")
        write(src/"audit.json",result)
        for f in "brief.json decision.json model.ldr modules.csv inventory.csv steps.csv spans.json validation.json audit.json candidate-costs.csv candidate-interfaces.csv hero.png plan.png reverse.png".split():
            shutil.copyfile(src/f,dest/f)
            files.append(name+"/"+f)
        rows=""
        for r in report["candidates"]:
            why="Selected" if r==chosen else ", ".join(r["rejected"]) or "Feasible"
            change=", ".join(f"{k.removeprefix('main.')} = {v}" for k,v in r["changed"].items()) or "Original"
            price='$%.2f'%(r['subtotal_cents']/100) if 'subtotal_cents' in r else '—'
            rows+=f'<tr><td>{html.escape(change)}</td><td>{r.get("pieces","—")}</td><td>{price}</td><td>{html.escape(why)}</td></tr>'
        links="".join(f'<a href="{name}/{f}">{label}</a>' for f,label in (
            ("model.ldr","Model"),("plan.png","Plan"),("reverse.png","Reverse"),("brief.json","Brief"),("audit.json","Audit"),("candidate-costs.csv","Parts")))
        cards.append(f'''<article><small>{chosen["pieces"]} PIECES &nbsp; · &nbsp; ${chosen["subtotal_cents"]/100:.2f} &nbsp; · &nbsp; {chosen["steps"]} STEPS</small>
<h2>{title}</h2><p>{note}</p><a href="{name}/hero.png"><img src="{name}/hero.png" alt="{title} CAD view"></a>
<b>{chosen["width"]} × {chosen["depth"]} studs · {chosen["height"]} plates</b>
<div>{chosen["partial"]} partial bearings · Longest bridge {chosen["bridge"]} studs</div>
<nav>{links}</nav><details><summary>Compare {len(report["candidates"])} alternatives including the original</summary>
<table><tr><th>Changes</th><th>Parts</th><th>USD</th><th>Result</th></tr>{rows}</table></details></article>''')
        print(name,result["mesh_pairs"],result["strict_crossings"],result["non_mating_path_flags"])
    (root/"review.html").write_text(page+"".join(cards)+"""</section><footer>Pending creative review. US catalog snapshot, December 28, 2026. Prices exclude fees, tax and shipping. Stock quantities and physical performance are unverified. The depot is a design exercise without a source photo.</footer></main></html>""",encoding="utf8")
    shutil.copyfile("FRAMEWORK.md",root/"FRAMEWORK.md")
    with zipfile.ZipFile(root.with_suffix(".zip"),"w",zipfile.ZIP_DEFLATED) as z:
        for f in files:z.write(root/f,f)
    with zipfile.ZipFile(root.with_suffix(".zip")) as z:check(z.testzip() is None and len(z.namelist())==len(files),"archive")

if __name__=="__main__":pack()
