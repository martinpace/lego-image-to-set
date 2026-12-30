"""Package verified scenario renders with the full local search."""
from collections import Counter, defaultdict
import csv
from html import escape
import json
from pathlib import Path
import sys
from zipfile import ZipFile, ZIP_DEFLATED
from assembly import inventory
from scene import digest, require


def package(root):
    doc=json.loads((root/"study.json").read_bytes())
    rows={r["id"]:r for r in doc["candidates"]}
    recorded=defaultdict(Counter)
    with (root/"inventory.csv").open() as f:
        for r in csv.DictReader(f):
            recorded[r["candidate"]][r["file"],int(r["color"])]+=int(r["quantity"])
    files=["compare.html","review.html","study.json","inventory.csv"]
    for k,r in rows.items():
        model=(root/(k+".ldr")).read_bytes()
        require(digest(model)==r["sha256"] and inventory(model.decode().splitlines())==recorded[k]
                and recorded[k].total()==r["pieces"],"model or inventory drift")
        files.append(k+".ldr")
    gallery=[]
    for name,k in [("Original","40-20-FFF")]+[(k,v["selected"]) for k,v in doc["scenarios"].items()]:
        if not k:
            continue
        r=rows[k]
        with (root/(k+".csv")).open(encoding="utf-8-sig") as f:
            cad=Counter()
            for p in csv.DictReader(f):
                cad[p["Part ID"],int(p["Color Code"])]+=int(p["Quantity"])
        require(cad==recorded[k],"LeoCAD mismatch")
        files.extend([k+".csv",k+".png"])
        gallery.append(f"""<article><h2>{escape(name)} · {k}</h2>
        <b>{r['pieces']:,} pieces · {r['width']} × {r['depth']} studs</b>
        <a href="{k}.png"><img src="{k}.png" alt="LeoCAD render"></a>
        <a href="{k}.ldr">Open CAD</a> · Scale error {r['scale_loss']:.1%}
        <p>{' · '.join(escape(n)+' '+str(v) for n,v in r['allocations'].items())}</p>
        <p>{r['priced']} priced pieces · ${r['subtotal']/100:.2f} partial subtotal · {len(r['gaps'])} missing lines</p></article>""")
    page="""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Ranch comparison</title><style>body{font:16px/1.5 system-ui;background:#efece1;color:#233c36;max-width:1260px;margin:auto;padding:2vw}
main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,470px),1fr));gap:16px}
article{padding:20px;background:#fff;border-radius:8px}img{display:block;width:100%}a{color:#24614d}h1,h2{font-family:Georgia}</style>
<h1>Ranch vignette · display options</h1>
<a href="review.html">All candidates and constraints</a> · <a href="inventory.csv">Itemized inventories</a>
<p>Experimental scenarios. The first number gives wall width, the second gives shell depth. F retains ground details and L removes them for the barrels, equipment and horse respectively.
Each image is framed independently. Use stud dimensions to compare sizes.</p>
<p>The scale score compares five dimensions. It cannot measure overall likeness. Historical subtotals exclude unpriced lines. No complete dollar estimate or physical verification.</p><main>"""
    (root/"compare.html").write_text(page+"".join(gallery)+"</main>",encoding="utf8")
    with ZipFile(root/"study.zip","w",ZIP_DEFLATED) as z:
        for name in dict.fromkeys(files):
            z.write(root/name,name)
    with ZipFile(root/"study.zip") as z:
        require(z.testzip() is None,"archive failed")
        print(len(z.namelist()),"files checked")


if __name__=="__main__":
    package(Path(sys.argv[1]))
