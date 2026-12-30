"""Checks specific to removable modules and nominal cylindrical bearings."""
from math import hypot,cos,pi
from zipfile import ZipFile,ZIP_DEFLATED
import json
from scene import require,digest
from motion_report import read

def bearing_band(points):
    # 3700.dat uses a radius-six 4-4cyli with 16 facets. LeoCAD OBJ
    # position rounding and the hit solver require a small reporting tolerance.
    inner=6*cos(pi/16)
    radii=[]
    for r in points:
        a=int(r["group_a"])
        if a<10:continue
        radius=hypot(float(r["y"])+22,float(r["z"])-300-80*((a-12)//3))
        require(inner-.01<=radius<=6.01,"outside facet band")
        radii.append(radius)
    return dict(samples=len(radii),range_ldu=[min(radii),max(radii)],
                facet_depth_mm=(6-inner)*.4,nominal_radial_margin_mm=0)

def rows(path):
    return [s for s in path.read_text().splitlines() if s.startswith("1 ")]

def publish(out,doc,hashes,report,points):
    for name in ("roof.ldr","cabin.ldr","open-pairs.csv","matched.png","roof.png"):
        require(digest((out/name).read_bytes())==hashes[name].lower(),"changed "+name)
    cabin=rows(out/"cabin.ldr")
    n=len(cabin)-4
    require(cabin[:n]+rows(out/"roof.ldr")==rows(out/"model.ldr"),"module mismatch")
    hits=[(int(r["group_a"])-n,int(r["group_b"])-n,int(r["crossings"]))
          for r in read(out/"open-pairs.csv") if int(r["crossings"])]
    require(all((a,b) in [(1,0),(3,2)] for a,b,_ in hits),"seat or cabin contact")
    sweep=[int(r["crossings"]) for r in read(out.parent/"seat/mesh-pairs.csv")]
    require(len(sweep)==10 and sweep[2]==0,"seat probe")
    best=doc["choices"][0]
    margin=min(w["clearance"] for w in best["wheels"])-max(s["end_play"] for s in best["stops"])
    require(margin>0,"wheel float risk")
    report.update(bearing= bearing_band(points),seat_probe=sweep,figure_internal=hits,
                  seat_crossings=0,roof_parts=report["cad_pieces"]-n,
                  tire_margin_mm=margin*.4)
    (out/"audit.json").write_text(json.dumps(report,indent=2))
    page="""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>APC • Service roof</title><style>
body{background:#eeeae1;color:#242d2c;max-width:1100px;margin:4% auto;padding:16px;font:17px/1.5 system-ui}
h1,h2{font-family:Georgia;margin:.5em 0}small{letter-spacing:3px}a{color:#753d21;margin-right:18px}
img{width:100%;display:block;background:#faf9f6}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(350px,100%),1fr));gap:18px}
article{background:white;padding:16px}b{color:#874121}</style>
<small>NORTHERN FACTION &nbsp; / &nbsp; VEHICLE 02</small><h1>Armored personnel carrier</h1>
<a href=model.ldr>LeoCAD model</a><a href=inventory.csv>Inventory</a><a href=audit.json>Mesh checks</a><a href=study.json>Dimensions</a>
<p>{pieces} pieces · {variants} variants · 18-stud wheelbase · Fixed roof station</p>
<img src=matched.png alt="APC in front three-quarter view">
<h2>Same camera, two revisions</h2><section>
<article><img src=before.png alt="First version">01 / Continuous fenders and a fixed deck</article>
<article><img src=hero.png alt="Second version">02 / Rounded fender ends, side-mounted panels and recessed black visor</article>
<article><img src=cabin.png alt="Open cabin">Seat 4079 stays on the floor. Insert the figure vertically. The four figure assemblies are for fit review only. Internal hip and headgear contacts remain.</article>
<article><img src=roof.png alt="Detached roof">Lift evenly at both ends. Four exposed studs hold the removable roof. Check that the small plates stay on the rails.</article>
<article><img src=side.png alt="Wheel stations">Outer bushes capture the hubs. Bearing contacts remain within the faceted bore envelope. Free rolling is unverified.</article>
<article><img src=rear.png alt="Inferred rear">Rear and opposite side inferred. Inspect the cylinder mounts and unsupported ledges before handling.</article></section>
<p>Digital study only. No physical or supply verification. Model includes the roof. Do not add the separate inspection files to the inventory.</p>"""
    (out/"review.html").write_text(page.replace("{pieces}",str(report["cad_pieces"])).replace("{variants}",str(report["variants"])),encoding="utf8")
    (out/"before.png").write_bytes((out.parent/"b588380abcb8d304/hero.png").read_bytes())
    with ZipFile(out/"study.zip","w",ZIP_DEFLATED) as archive:
        for name in "model.ldr inventory.csv review.html matched.png before.png hero.png cabin.png roof.png side.png rear.png audit.json study.json cabin.ldr roof.ldr".split():
            archive.write(out/name,name)
        archive.write("APC_V2.md","README.md")
    with ZipFile(out/"study.zip") as archive:require(archive.testzip() is None,"archive")
    print(report)
