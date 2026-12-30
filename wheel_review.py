"""Offline comparison of optimized vehicle revisions."""
import csv,json
from pathlib import Path
from math import hypot,cos,pi
from zipfile import ZipFile,ZIP_DEFLATED
from wheel_systems import catalog
from assembly import inventory
from scene import digest,require
from review_v2 import rows
from independent_probe import sweep
from motion_report import read

def supply(parts,file):
    offers=catalog()
    qty=cost=history=0
    with file.open("w",newline="") as f:
        w=csv.writer(f)
        w.writerow(["file","color","qty","evidence","snapshot_element","snapshot_cents_each","source"])
        for key,n in sorted(parts.items()):
            entry=offers.get(key,("unknown","","",""))
            w.writerow([*key,n,*entry])
            if entry[0]=="snapshot":
                qty+=n
                cost+=n*entry[2]
            elif entry[0]=="history":history+=n
    return dict(priced=qty,history_only=history,unknown=parts.total()-qty-history,partial_cents=cost)

def motion(out):
    p=out.parent/"independent"
    require((p/"pairs.ldr").read_bytes()==sweep(out),"fixture drift")
    counts=[0]*18
    for r in read(p/"mesh-pairs.csv"):
        a,b,k=map(int,[r["group_a"],r["group_b"],r["crossings"]])
        if k:
            require(a%5==2 and b%5 in (0,1) and a//5==b//5,"unexpected contact")
            counts[a//5]+=k
    points=read(p/"mesh-points.csv")
    require(len(points)==sum(counts)>0,"incomplete motion evidence")
    for r in points:
        i=int(r["group_a"])//5
        radius=hypot(float(r["y"])+22,float(r["z"])-100-80*i)
        require(6*cos(pi/16)-.01<=radius<=6.01,"outside facet band")
    return counts

def review(out,doc,hashes,parts):
    for name in ("roof.ldr","cabin.ldr","open-pairs.csv","matched.png","gear.png","roof.png"):
        require(digest((out/name).read_bytes())==hashes[name].lower(),"changed "+name)
    cabin=rows(out/"cabin.ldr")
    n=len(cabin)-4
    model=rows(out/"model.ldr")
    require(cabin[:n]+rows(out/"roof.ldr")==model,"roof mismatch")
    require(set(rows(out/"gear.ldr"))<=set(model),"gear drift")
    hits=[(int(r["group_a"])-n,int(r["group_b"])-n,int(r["crossings"]))
          for r in read(out/"open-pairs.csv") if int(r["crossings"])]
    require(all((a,b) in [(1,0),(3,2)] for a,b,_ in hits),"seat or cabin contact")
    best=doc["choices"][0]
    margin=min(w["clearance"] for w in best["wheels"])-max(s["end_play"] for s in best["stops"])
    require(margin>0,"wheel float risk")
    independent=doc["selected_mount"]["independent"]
    prior=json.loads((out.parent/"c35ebf5a034d0ec2/audit.json").read_bytes())
    counts=motion(out) if independent else list(prior["rotation_crossings"].values())
    report=dict(model=best["sha256"],pieces=parts.total(),variants=len(parts),static_crossings=0,
                figure_internal=hits,seat_crossings=0,tire_margin_mm=round(margin*.4,3),
                rotation_counts=counts,flagged_angles=sum(bool(i) for i in counts),
                rotation="unresolved",supply=supply(parts,out/"supply.csv"))
    (out/"audit.json").write_text(json.dumps(report,indent=2))
    print(report)
    return report

def publish():
    from vehicle_review import verify
    root=Path("build/vehicle")
    base=root/"c35ebf5a034d0ec2"
    out=root/"systems"
    out.mkdir(exist_ok=True)
    baseline=inventory(rows(base/"model.ldr"))
    require(digest((base/"model.ldr").read_bytes()).startswith(base.name),"baseline")
    print(supply(baseline,out/"baseline.csv"))
    cards=""
    with ZipFile(out/"systems.zip","w",ZIP_DEFLATED) as z:
        for label,id,title in [("independent","665a37396bc928eb","Independent wheels"),("shared","9b67ad4fc5570b25","Through axles")]:
            folder=root/id
            r=verify(folder)
            s=r["supply"]
            for file in "model.ldr gear.ldr gear.png cabin.png matched.png rear.png side.png inventory.csv audit.json study.json supply.csv".split():
                z.write(folder/file,label+"/"+file)
            cards+=f"""<article><h2>{title}</h2><b>{r['pieces']} pieces · {r['variants']} variants</b>
            <img src="{label}/matched.png" alt="Front quarter"><img src="{label}/gear.png" alt="Wheel assembly">
            <p>{s['priced']} priced · {s['history_only']} history only · {s['unknown']} unknown</p>
            <a href="{label}/model.ldr">Model</a> · <a href="{label}/supply.csv">Supply</a> · <a href="{label}/audit.json">Checks</a> · <a href="{label}/cabin.png">Cabin</a></article>"""
        page="""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>APC | Mechanical comparison</title><style>body{max-width:1180px;margin:auto;padding:3%;background:#efece4;color:#202e31;font:17px/1.5 system-ui}h1,h2{font-family:Georgia}small{letter-spacing:3px}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(360px,100%),1fr));gap:16px}article{background:#fff;padding:20px}img{width:100%}a{color:#834124}</style>
<small>NORTHERN FACTION / MECHANICAL STUDY</small><h1>One hull, two wheel systems</h1>
<p>Choose independent wheels for separate rotation or through axles for minimum assembly count. Both keep the 18-stud wheelbase, lift-off roof and seated cabin. The gear files are inspection views already included in each model.</p>
<section>"""+cards+"""</section><h2>Design limits</h2>Both clear the static mesh test. Each bearing fixture still flags 14 of 18 angles. Rolling and retention remain untested physically. The seated fit figure is excluded. US pricing covers only part of each inventory. Read WHEELS.md for the detailed comparison."""
        (out/"review.html").write_text(page.replace('src="independent/','src="../665a37396bc928eb/').replace('href="independent/','href="../665a37396bc928eb/').replace('src="shared/','src="../9b67ad4fc5570b25/').replace('href="shared/','href="../9b67ad4fc5570b25/'),encoding="utf8")
        z.writestr("review.html",page)
        z.write(out/"baseline.csv","baseline.csv")
        z.write("WHEELS.md")
    with ZipFile(out/"systems.zip") as z:require(z.testzip() is None,"archive")
if __name__=="__main__":publish()
