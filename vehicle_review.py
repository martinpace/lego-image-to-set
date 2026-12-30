"""Reconcile the vehicle CAD export, axle probes and reference-free archive."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from collections import Counter
import json,sys
from scene import digest,require
from motion_report import read,band
from assembly import inventory


def verify(out):
    doc=json.loads((out/"study.json").read_bytes())
    hashes=json.loads((out/"exports.json").read_bytes())
    for f in ("hero.png","rear.png","side.png","cabin.png","model.obj","model.ldr","mesh-bounds.csv",
              "mesh-points.csv","mesh-pairs.csv","parts.csv"):
        require(digest((out/f).read_bytes())==hashes[f].lower(),"changed "+f)
    for row in (doc["choices"] if doc.get("revision")!=4 else []):
        require(digest((out/f"carrier-{row['length']}.ldr").read_bytes())==row["sha256"],"candidate drift")
    best=doc["choices"][0]
    require(best["sha256"]==hashes["model.ldr"].lower(),"wrong CAD revision")
    parts=inventory((out/"model.ldr").read_text().splitlines())
    cad=Counter()
    for r in read(out/"parts.csv"):
        cad[r["Part ID"],int(r["Color Code"])]+=int(r["Quantity"])
    require(cad==parts==Counter({(r["file"],int(r["color"])):int(r["quantity"]) for r in read(out/"inventory.csv")}),
            "inventory mismatch")
    require(parts.total()==best["pieces"]==len(read(out/"mesh-bounds.csv")),"part count")
    require(not any(int(r["crossings"]) for r in read(out/"mesh-pairs.csv")),"static crossing")
    if doc.get("revision")==4:
        from coupe_review import review
        return review(out,doc,hashes,parts)
    if doc.get("revision")==3:
        from wheel_review import review
        return review(out,doc,hashes,parts)
    probes=out.parent/"probes"
    data=read(probes/"mesh-pairs.csv")
    pairs={(int(r["group_a"]),int(r["group_b"])):int(r["crossings"]) for r in data}
    rims=[pairs[2*i+1,2*i] for i in range(5)]
    angles={5*i:pairs[12+i*3,10+i*3]+pairs[12+i*3,11+i*3] for i in range(18)}
    flags=Counter()
    for r in read(probes/"mesh-points.csv"):
        a,b=int(r["group_a"]),int(r["group_b"])
        if a<10:continue
        point=[float(r[k]) for k in "xyz"]
        require(band(point,[-70 if b%3==1 else 70,-22,300+80*((a-12)//3)],0,6,(-10,10)),
                "outside bearing contact")
        flags[5*((a-12)//3)]+=1
    require(flags==Counter(angles),"bearing diagnostic mismatch")
    report=dict(model=best["sha256"],static_crossings=0,cad_pieces=cad.total(),variants=len(cad),
                rotation_crossings=angles,flagged_angles=len(flags),wheel_pair_crossings=rims,
                rotation="unresolved at bearing surfaces",physical="untested",pricing=None)
    if doc.get("revision")==2:
        from review_v2 import publish
        publish(out,doc,hashes,report,read(probes/"mesh-points.csv"))
        return
    (out/"audit.json").write_text(json.dumps(report,indent=2))
    page="""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Northern Faction • APC study</title>
<style>body{font:16px/1.5 system-ui;color:#222d2b;background:#ebe8df;max-width:1160px;margin:auto;padding:3vw}
small{letter-spacing:3px}h1,h2{font-family:Georgia;margin:8px 0}
section{display:flex;gap:16px;flex-wrap:wrap}article{padding:16px;background:white;flex:1;min-width:min(300px,90%)}
img{width:100%;display:block}a{color:#81421c}nav{display:flex;gap:18px;flex-wrap:wrap}b{font-size:20px}</style>
<small>EMPIRES MOD &nbsp; / &nbsp; VEHICLE STUDY 01</small><h1>Northern Faction APC</h1>
<nav><a href="model.ldr">Selected model</a><a href="inventory.csv">Parts</a><a href="audit.json">Checks</a>
<a href="study.json">Scale and fit</a></nav>
<a href="hero.png"><img src="hero.png" alt="Carrier front quarter"></a><section>"""
    for row in doc["choices"]:
        n=row["length"]
        page+=f"""<article><b>{row['wheelbase']}-stud wheelbase</b><br>{row['pieces']} pieces · {row['variants']} variants
<br>Proportion error {row['error']:.3f}<br><a href="carrier-{n}.ldr">Open {n}-stud chassis</a></article>"""
    page+="""</section><p>Ordered by wheel spacing relative to tire diameter under an assumed perspective correction. Only the first model has an independent CAD export and static mesh check.</p>
<section><article><h2>Running gear</h2><img src="side.png" alt="Side view">Straight axles, paired bearings and inboard stops.
The tread clears the body. Bearing surfaces still flag during rotation. Free rolling is unverified.</article>
<article><h2>Cabin clearance</h2><img src="cabin.png" alt="Seated gauge in open cabin">Fit gauge only, excluded from inventory. Insert from above before closing the roof. No seat attachment or passenger capacity is claimed.</article></section>
<h2>Inferred rear</h2><a href="rear.png"><img src="rear.png" alt="Rear view"></a>
The roof station is fixed. Rear geometry and far-side equipment are design assumptions. Unpriced digital study.</html>"""
    (out/"review.html").write_text(page,encoding="utf8")
    with ZipFile(out/"study.zip","w",ZIP_DEFLATED) as z:
        for f in ["model.ldr","review.html","inventory.csv","hero.png","rear.png","side.png",
                  "cabin.png","parts.csv","audit.json","study.json","mesh-pairs.csv","observations.json"]:
            z.write(out/f,f)
        for row in doc["choices"]:
            f=f"carrier-{row['length']}.ldr"
            z.write(out/f,f)
        z.write("VEHICLE.md","README.md")
    with ZipFile(out/"study.zip") as z:
        require(z.testzip() is None,"archive failed")
    print(report)


if __name__=="__main__":
    verify(Path(sys.argv[1]))
