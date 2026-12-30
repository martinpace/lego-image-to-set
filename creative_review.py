"""Local creative review. The portable edition leaves out both source photographs."""
from base64 import b64encode
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from creative_check import OUT, records, shortlist, require, digest
from unified import decision, key

LABELS=[
 ("Coastal","Original clear cabin and broad orange nose"),
 ("Slipstream","Swept lights, lower roof and rearward intakes"),
 ("Club","Tapered nose, swept lights and contrasting trim"),
 ("Homestead","Original dark tan posts and low lantern"),
 ("Lamplight","Lighter porch posts and a lantern raised one brick"),
 ("Open yard","Wider spacing between horse and barrels, lighter posts")]
FILES="model.ldr hero.png projection.png parts.csv supply.csv score.json audit.json".split()

def review(rows,record):
    if record is None:return decision(None,None)
    require(any(r["sha"]==record.get("revision") for r in rows),"unlisted revision")
    return decision(record["revision"],record)

def panel(group,rows,labels,local):
    car=group=="coupe"
    photo=""
    if local:
        name,mime=("sportscar_example.webp","webp") if car else ("rdr2_house.jpg","jpeg")
        data=(Path.home()/"Downloads"/name).read_bytes()
        require(all(digest(data)==r["reference"] for r in rows),"reference drift")
        photo='<img alt="Owner reference" src="data:image/'+mime+';base64,'+b64encode(data).decode()+'">'
    cards=""
    for i,(r,(title,detail)) in enumerate(zip(rows,labels)):
        sha=r["sha"]
        root=sha[:16]
        a=json.loads((OUT/root/"audit.json").read_bytes())
        v=r["views"][0]
        metrics="".join(f'<dt>{k}</dt><dd>{x:.3f}</dd>' for k,x in v["losses"].items())
        tests=" / ".join(f'{s["loss"]:.4f}' for s in r["views"])
        role=["Phase 8","Lowest eligible mean","Alternative"][i]
        cards+=f"""<article><button data-id="{sha}" aria-pressed="{str(i==1).lower()}" onclick="pick(this)">
        <small>{role} · {r['pieces']:,} pcs</small><img src="{root}/hero.png" alt="{title} CAD">
        <strong>{title}</strong>{detail}</button><h3>{r['mean']:.4f} mean loss</h3>{tests}
        <dl>{metrics}</dl>{a['supply']['priced']} pieces with price evidence<br>{len(a['access'])} access flags
        <p><a href="{root}/model.ldr">LDraw</a> · <a href="{root}/parts.csv">Parts</a> · <a href="{root}/audit.json">Audit</a> · <a href="{root}/score.json">Scores</a></p></article>"""
    title="01 / Road coupe" if car else "02 / Ranch vignette"
    views="Fitted yaw / −4° / +4°" if car else "Focal length in pixels 1900 / 1500 / 2600"
    control='<label>Reference <input type="range" min="0" max="100" value="60" oninput="this.closest(\'section\').querySelector(\'.cad\').style.opacity=this.value/100"> CAD</label>' if local else "CAD projection only"
    cfg=json.loads(Path(group+"-fidelity.json").read_bytes())
    rects=cfg["landmarks" if car else "targets"]
    frame="0 234.3 600 355" if car else "0 0 1867 934"
    boxes="".join(f'<rect x="{x}" y="{y}" width="{u-x}" height="{v-y}" vector-effect="non-scaling-stroke"><title>{tag}</title></rect>'
                  for tag,(x,y,u,v) in rects.items())
    if car:
        points=" ".join(f"{x},{y}" for x,y in cfg["contour"])
        boxes+=f'<polygon points="{points}" stroke="white" stroke-dasharray="5 3"/>'
    return f"""<section><h2>{title}</h2>{views} · Component losses use the first view.
    <div class="grid">{cards}</div><h3 class="selected">{labels[1][0]}</h3>{control}
    <label><input type="checkbox" onchange="this.closest('section').querySelector('svg').style.display=this.checked?'block':'none'"> Show reference guides</label>
    <div class="stage {group}">{photo}<img class="cad" style="opacity:{.6 if local else 1}" alt="Projected geometry" src="{rows[1]['sha'][:16]}/projection.png">
    <svg style="position:absolute;display:none;width:100%" viewBox="{frame}" fill="none" stroke="#16eddb" stroke-width="2">{boxes}</svg></div>
    <details><summary>Record a preference for the displayed model</summary>
    <p>Local download only. This records creative feedback and grants no production or purchasing authority.</p>
    <select aria-label="Preference"><option>revise</option><option>advance</option></select>
    <input type="text" placeholder="Reason for choice" aria-label="Reason"><button onclick="save(this)">Save JSON</button></details></section>"""

HEAD="""<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Form studies · 09</title><style>
body{margin:auto;padding:4vw;max-width:1150px;background:#f2efe9;color:#192d35;font:16px/1.5 system-ui}
h1,h2{font:normal clamp(34px,5vw,66px) Georgia;margin:20px 0}h2{font-size:36px}
section{border-top:2px solid;margin-top:44px}.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:15px;margin:20px 0}
article{background:white;padding:16px;border-radius:12px}button,select,input{font:inherit;padding:8px}button{cursor:pointer;background:white;border:2px solid #ddd;border-radius:8px}
article button{width:100%;text-align:left;min-height:310px}button[aria-pressed=true]{border-color:#d1521c;background:#fff5eb}
small,a{color:#9c370e}small{letter-spacing:1px;text-transform:uppercase;font-weight:bold}strong{display:block;font-size:24px}
article img{width:100%;height:175px;object-fit:contain}dl{display:grid;grid-template-columns:auto auto}dd{text-align:right}
.stage{position:relative;overflow:hidden;background:#d7dad8;margin:12px 0;aspect-ratio:1867/934}
.stage img{position:absolute;width:100%;top:0}.coupe{aspect-ratio:600/355}.coupe img{top:-66%}
@media(max-width:780px){.grid{grid-template-columns:1fr}}
</style><small>09 &nbsp; / &nbsp; Creative review &nbsp; · &nbsp; Concepts only</small><h1>Form studies</h1>
Choose a card to inspect its projection. Lower loss means closer agreement within each family. The initial highlights are recommendations only.
<p>Static meshes screened · Historical color evidence · Partial pricing · Physical fit and assembly unverified</p>
<a href="search.json">First pass</a> / <a href="refined.json">Refinements</a>
<script>
function pick(b){
 let s=b.closest('section')
 s.querySelectorAll('[data-id]').forEach(x=>x.setAttribute('aria-pressed',x===b))
 s.querySelector('.cad').src=b.dataset.id.slice(0,16)+'/projection.png'
 s.querySelector('.selected').textContent=b.querySelector('strong').textContent
 s.querySelector('[type=text]').value=''
 s.querySelector('select').selectedIndex=0
}
function save(b){
 let s=b.closest('section'),revision=s.querySelector('[aria-pressed=true]').dataset.id,
 evidence=s.querySelector('[type=text]').value.trim(),choice=s.querySelector('select').value
 if(!evidence)return alert('Add a reason first.')
 let a=document.createElement('a')
 a.href='data:application/json;charset=utf-8,'+encodeURIComponent(JSON.stringify({revision,choice,evidence}))
 a.download=revision.slice(0,16)+'-review.json'
 a.click()
}
</script>"""

def publish(policy=None):
    rows=shortlist(records())
    files=["search.json","refined.json"]
    for r in rows:
        root=r["sha"][:16]+"/"
        audit=json.loads((OUT/root/"audit.json").read_bytes())
        require(json.loads((OUT/root/"score.json").read_bytes())==r,"score drift")
        require(r["config"]==key(json.loads(Path(r["family"]+"-fidelity.json").read_bytes())),"annotation drift")
        for name,h in audit["views"].items():
            require(digest((OUT/root/name).read_bytes())==h.lower(),"asset drift")
        require(audit["views"]["model.ldr"].lower()==r["sha"],"revision drift")
        files.extend(root+f for f in FILES)
    if policy:
        print(review(rows,json.loads(policy.read_bytes())))
        return
    def page(local):
        return HEAD+panel("coupe",rows[:3],LABELS[:3],local)+panel("ranch",rows[3:],LABELS[3:],local)
    (OUT/"index.html").write_text(page(True),encoding="utf8")
    with ZipFile(OUT/"phase9.zip","w",ZIP_DEFLATED) as archive:
        archive.writestr("index.html",page(False))
        for f in files:archive.write(OUT/f,f)

if __name__=="__main__":
    publish()
