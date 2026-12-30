"""Reconcile the LeoCAD export and package a private CAD review."""
import csv
from collections import Counter
from html import escape
import json
from pathlib import Path
import sys
from zipfile import ZipFile, ZIP_DEFLATED

from assembly import inventory
from scene import digest, require


def package(root):
    report = json.loads((root/"assembly.json").read_bytes())
    model = (root/"model.ldr").read_bytes()
    require(digest(model)==report["sha256"],"changed model")
    parts = inventory(model.decode().splitlines())
    for file,n,c in [("parts.csv","Part ID","Color Code"),("inventory.csv","LDraw","Color")]:
        with (root/file).open(encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
            require(len(rows)==len(parts) and parts==Counter({(r[n],int(r[c])):int(r["Quantity"]) for r in rows}),
                    "changed inventory")
    files = ["review.html","assembly.json","inventory.csv","parts.csv","model.ldr","hero.png","plan.png"]
    cards = []
    assembled = []
    for i,m in enumerate(report["modules"],1):
        stem = f"module-{i}"
        files.extend([stem+".png",stem+".ldr"])
        rows = (root/(stem+".ldr")).read_text().splitlines()[1:]
        require(len(rows)==m["pieces"],"module count")
        assembled.extend(["0 STEP",*rows])
        cards.append(f'<article><img src="{stem}.png" alt=""><h2>{escape(m["name"])}</h2>'
                     f'<a href="{stem}.ldr">{len(rows)} pieces · CAD</a><p>Bounds {m["box"]}</p></article>')
    require(model.decode().splitlines()[-len(assembled):]==assembled,"module revision")
    page = """<!doctype html><meta charset=utf-8><title>Scene assembly</title>
<style>body{font:17px/1.5 system-ui;background:#faf6ed;color:#30382d;max-width:1120px;margin:auto;padding:2vw}
h1,h2{font-family:Georgia}section{display:flex;flex-wrap:wrap;gap:12px}article{flex:1;min-width:220px;background:white;padding:16px}
img{width:100%}a{color:#225d52}nav{display:flex;gap:24px;flex-wrap:wrap}</style>
<h1>Scene assembly study</h1><nav><a href="model.ldr">Full CAD model</a><a href="inventory.csv">Inventory</a>
<a href="assembly.json">Placement audit</a><a href="plan.png">Top view</a></nav>"""
    page += f'<p>{report["pieces"]:,} pieces · {len(parts)} variants · {report["assemblies"]} independent assemblies</p>'
    page += '<img src="hero.png" alt="Combined display"><section>'+"".join(cards)+"</section>"
    page += """<p>Complete the host first. Prepare each ground plate separately, then slide them in from the front in the order shown.
Bounds list left, rear, right and front edges in studs relative to the host origin. Increasing Z faces the viewer.</p>
<p>Display study only. The approach check assumes empty space in front and no extra hand clearance. Move each plate separately.
Internal fits and physical stability need further checks. Inventory uses LDraw identifiers and carries no availability guarantee.</p>"""
    (root/"review.html").write_text(page,encoding="utf8")
    with ZipFile(root/"study.zip","w",ZIP_DEFLATED) as archive:
        for name in files:
            archive.write(root/name,name)
    with ZipFile(root/"study.zip") as archive:
        require(archive.testzip() is None,"bad archive")
    print(len(files),"files verified")


if __name__=="__main__":
    package(Path(sys.argv[1]))
