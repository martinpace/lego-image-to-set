"""Check the rebuilt scene and publish an offline review inside its study folder."""
from collections import Counter
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import json,sys
from assembly import inventory
from motion_report import read,study
from scene import digest,require


def package(root,source):
    doc=study(root,source)
    hashes=json.loads((root/"exports.json").read_bytes())
    for name in ("model.ldr","mount.ldr","mount.csv","model.csv","model.png","mount.png",
                 "model.obj","static-pairs.csv","static-bounds.csv","motion.json"):
        require(digest((root/name).read_bytes())==hashes[name].lower(),"stale "+name)
    for stem in ("mount","model"):
        lines=(root/(stem+".ldr")).read_text().splitlines()
        cad=Counter()
        for row in read(root/(stem+".csv")):
            cad[row["Part ID"],int(row["Color Code"])]+=int(row["Quantity"])
        require(inventory(lines)==cad,"inventory drift")
    original=source.read_text().splitlines()
    require(original[:-7]==lines[:-11] and original[-4:]==lines[-4:],"unexpected scene changes")
    require(cad==inventory(original)+Counter({("3024.dat",19):2,("3070b.dat",19):1,("3023b.dat",70):1}),"unexpected parts")
    boxes=read(root/"static-bounds.csv")
    require(len(boxes)==cad.total(),"wrong mesh count")
    ground=boxes[-11]
    for b in boxes[-10:]:
        for axis in "xy":
            require(float(ground[axis+"0"])<=float(b[axis+"0"])<=float(b[axis+"1"])<=float(ground[axis+"1"]),"overhang")
    require(not any(int(r["crossings"]) for r in read(root/"static-pairs.csv")),"scene collision")
    page="""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Ranch • Mechanical review</title><style>
body{max-width:1100px;margin:auto;padding:3vw;background:#f6f1e6;color:#203a34;font:16px/1.5 system-ui}
h1,h2{font-family:Georgia}section{display:flex;flex-wrap:wrap;gap:12px}img{width:100%}
article{background:white;flex:1;min-width:min(330px,95%);padding:12px}a{color:#185146}
b{display:inline-block;width:11px;height:26px;margin-right:2px;background:#217263}b.band{background:#c18423}b.flag{background:#ab3c38}
summary{cursor:pointer}td,th{padding:4px 12px;text-align:left}</style><h1>Ranch mechanics</h1>"""
    page+=f"""<p>{cad.total():,} pieces · {len(cad)} variants · zero strict crossings in the stationary model.
Physical fit and retention remain untested.</p><section>
<article><img src="mount.png" alt="Horse on pads"><a href="mount.ldr">Horse module</a> · <a href="mount.csv">Inventory</a>
<p>Two tan plates attach to the aligned hoof sockets. The third grounded hoof rests on a tan tile.
A reddish brown 1 × 2 plate lifts the saddle clear of the neck.</p></article>
<article><img src="model.png" alt="Full ranch"><a href="model.ldr">Full ranch</a> · <a href="model.csv">Inventory</a>
<p>The previous scene had 11 footplate and 34 saddle triangle crossings.
The updated module keeps the original ground footprint.</p></article></section>
<h2>Sampled joint motion</h2>
<p><b></b> No crossings &nbsp; <b class=band></b> Contact zone only &nbsp; <b class=flag></b> Other crossings</p>
<p>Each bar is one pose, ordered by angle. Hover for exact counts. Amber samples remain unresolved.
The wheel uses the ranch stand. The hinge, axle and clip are isolated fixtures.</p>"""
    for name in ("wheel","hinge","axle","clip"):
        samples=[s for s in doc["samples"] if s["name"]==name]
        require(all(s["aligned"] for s in samples),"frame mismatch")
        page+=f'<article>{name.title()} · {samples[0]["sample"]}° to {samples[-1]["sample"]}° · {len(samples)} samples<br>'
        for s in samples:
            status="flag" if s["other"] else "band" if s["in_band"] else "clear"
            page+=f'<b class="{status}" title="{s["sample"]}° · {s["crossings"]} crossings"></b>'
        page+="</article>"
    page+="""<details><summary>Horse alternatives and insertion samples</summary>
    <p>Horse codes give support layout (0 original, 1 all studs, 2 studs and tile), spacer count and reversal flag.
    Insertion samples give the lift in LDraw units above the final pose.</p><table><tr><th>Study</th><th>Lift</th><th>Crossings</th></tr>"""
    for s in doc["samples"]:
        if s["name"].startswith(("horse-","place-")):
            page+=f'<tr><td>{s["name"]}</td><td>{s["sample"]}</td><td>{s["crossings"]}</td></tr>'
    page+='</table></details><p><a href="motion.json">Sample data</a> · <a href="mesh-points.csv">Crossing locations</a></p>'
    (root/"review.html").write_text(page,encoding="utf8")
    files="review.html mount.ldr mount.csv mount.png model.ldr model.csv model.png motion.json frames.json mesh-points.csv mesh-pairs.csv static-pairs.csv exports.json scan.json".split()
    with ZipFile(root/"study.zip","w",ZIP_DEFLATED) as archive:
        for name in files:
            archive.write(root/name,name)
        archive.write("MECHANICS.md","README.md")
    with ZipFile(root/"study.zip") as archive:
        require(archive.testzip() is None,"archive failed")
    print(cad.total(),len(cad))


if __name__=="__main__":
    package(Path(sys.argv[1]),Path(sys.argv[2]))
