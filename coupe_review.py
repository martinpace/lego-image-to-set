"""Inspect occupied and empty variants against one exported coupe."""
from pathlib import Path
import json,sys,base64
from math import hypot,cos,pi
from collections import Counter
from zipfile import ZipFile,ZIP_DEFLATED
from motion_report import read
from scene import require,digest
from review_v2 import rows
from wheel_review import supply
from road_probe import fixture

def review(out,doc,hashes,parts):
    for name in ("gear.ldr","gear.png","matched.png","fit.ldr","fit-pairs.csv","cabin.ldr",
                 "roof.ldr","roof.png","open-pairs.csv"):
        require(digest((out/name).read_bytes())==hashes[name].lower(),"changed "+name)
    model=rows(out/"model.ldr")
    cabin=rows(out/"cabin.ldr")
    roof=rows(out/"roof.ldr")
    n=len(cabin)-8
    require(cabin[:n]+roof==model and cabin+roof==rows(out/"fit.ldr"),"revision mismatch")
    require(not (Counter(rows(out/"gear.ldr"))-Counter(model)),"wheel drift")
    result={}
    for check in ("open","fit"):
        hits=[(int(r["group_a"])-n,int(r["group_b"])-n,int(r["crossings"]))
              for r in read(out/(check+"-pairs.csv")) if int(r["crossings"])]
        require(all((a,b) in [(1,0),(3,2),(5,4),(7,6)] for a,b,_ in hits),"unexpected fit contact")
        result[check]=hits
    probe=out.parent/"road"
    require((probe/"pairs.ldr").read_bytes()==fixture(),"motion fixture drift")
    points=read(probe/"mesh-points.csv")
    require(len(points)==sum(doc["shaft_hits"])>0,"motion count")
    for r in points:
        i=(int(r["group_a"])-10)//3
        rad=hypot(float(r["y"])+22,float(r["z"])-80*i)
        require(6*cos(pi/16)-.01<rad<6.01,"outside bearing band")
    best=doc["choices"][0]
    report=dict(model=best["sha256"],cad_pieces=parts.total(),variants=len(parts),static_crossings=0,
                figure_internal=result,occupant_to_car=0,rotation_flags=sum(bool(i) for i in doc["shaft_hits"]),
                sweep_margin_mm=.4*min(best["clearance_ldu"]),supply=supply(parts,out/"supply.csv"))
    (out/"audit.json").write_text(json.dumps(report,indent=2))
    print(report)
    return report

def publish(out,source):
    from vehicle_review import verify
    r=verify(out)
    evidence=json.loads((out/"study.json").read_bytes())
    photo=source.read_bytes()
    require(digest(photo)==evidence["reference"]["image_sha256"],"reference mismatch")
    page="""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Coastal coupe | Fit review</title><style>
body{max-width:1160px;margin:auto;padding:4%;background:#edece6;color:#15252b;font:17px/1.5 system-ui}
small{letter-spacing:3px;color:#a63908}h1,h2{font-family:Georgia;margin:.3em 0}h1{font-size:clamp(32px,5vw,68px)}
nav{display:flex;gap:20px;flex-wrap:wrap}a{color:#9f3c14}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(360px,100%),1fr));gap:16px;margin:20px 0}
article{background:white;padding:20px}img{display:block;width:100%}summary{cursor:pointer}
.hero{background:#fafaf7;margin:24px 0}svg{width:100%;max-height:65vh}rect,ellipse{fill:none;stroke:#56efdf;stroke-width:2}
</style><small>PHOTO STUDY &nbsp; / &nbsp; ROAD CAR 01</small><h1>Coastal coupe</h1>
<nav><a href=model.ldr>LeoCAD model</a><a href=inventory.csv>Inventory</a><a href=supply.csv>Supply evidence</a><a href=audit.json>Audit</a><a href=study.json>Scale study</a></nav>
<p>371 parts · 43 variants · 16-stud wheelbase · 14 × 30 studs before mirrors</p>
<img class=hero src=matched.png alt="Orange coupe from front quarter">
<!--private-->
<section><article><h2>Body profile</h2><img src=side.png alt="Side">
The wheel spacing estimate assumes a projection factor of 0.54. The roofline and arches are more angular than the photograph.</article>
<article><h2>Rear interpretation</h2><img src=rear.png alt="Rear">
The hidden tail, lamps and deck are inferred. The black cap bridges the curved windscreen and the rear bulkhead.</article>
<article><h2>Two-seat check</h2><img src=cabin.png alt="Occupied cabin">
Insert both occupants before glazing. The example figures clear the closed body. Their internal hip and headgear contacts remain unresolved. The inventory excludes both.</article>
<article><h2>Running gear</h2><img src=gear.png alt="Axles">
The 12-stud shafts engage 18.5 LDU of each hub. Outer retention relies on friction. Free rolling remains unverified.</article></section>
<p>Static digital review only. Supply evidence is incomplete. Inspection files repeat parts already in the main model.</p>"""
    overlays=""
    for obj in evidence["reference"]["subjects"].values():
        if obj["kind"]=="wheel":continue
        x,y,u,v=obj["box"]
        overlays+=f'<rect x="{x}" y="{y}" width="{u-x}" height="{v-y}"><title>{obj["kind"]}</title></rect>'
    for wheel,tag in zip(evidence["wheel_fits"],["front","rear"]):
        x,y=wheel["center"]
        a,b,c,d=evidence["reference"]["subjects"][tag]["box"]
        ry=wheel["diameter"]/2
        overlays+=f'<ellipse cx="{x}" cy="{y}" rx="{ry*(c-a)/(d-b)}" ry="{ry}"/>'
    private=f"""<details><summary>Local photograph and assisted landmarks</summary>
    <svg viewBox="0 0 600 973"><image href="data:image/webp;base64,{base64.b64encode(photo).decode()}" width="600" height="973"/>{overlays}</svg></details>"""
    (out/"review.html").write_text(page.replace("<!--private-->",private),encoding="utf8")
    with ZipFile(out/"coupe.zip","w",ZIP_DEFLATED) as z:
        z.writestr("review.html",page)
        for file in "model.ldr inventory.csv supply.csv audit.json study.json matched.png hero.png side.png rear.png cabin.png gear.png fit.ldr cabin.ldr gear.ldr roof.ldr roof.png".split():
            z.write(out/file,file)
        z.write("COUPE.md","README.md")
    with ZipFile(out/"coupe.zip") as z:require(z.testzip() is None,"archive")

if __name__=="__main__":publish(Path(sys.argv[1]),Path(sys.argv[2]))
