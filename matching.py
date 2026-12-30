"""Offline slot matching. A visual candidate never confers purchase approval."""
from itertools import product
from pathlib import Path
import json
import math
import re
from html import escape

from scene import digest, require


def rank(brief, items):
    slots = brief["slots"]
    require(slots and len({p["id"] for p in items}) == len(items), "empty brief or duplicate candidate")
    require(all(re.fullmatch("[a-z0-9_-]+",p["id"]) for p in items), "candidate ID")
    pools, rejected = {}, []
    for name, slot in slots.items():
        require(all(type(v) is int and v>0 for v in slot["weights"].values()),"weights")
        pools[name] = []
        for part in items:
            if part["slot"] != name:
                continue
            missing = sorted(set(slot["required"]) - set(part["traits"]))
            if missing:
                rejected.append([part["id"],"requires "+", ".join(missing)])
            else:
                pools[name].append(part)
        if not pools[name]:
            rejected.append([name,"no suitable candidate"])
    ranked = []
    for group in product(*pools.values()):
        chosen = dict(zip(slots,group))
        label = "-".join(p["id"] for p in group)
        failures = [p["id"]+" requires "+host+" / "+port for p in group
                    for host,port in p["needs"].items()
                    if host not in chosen or chosen[host]["port"] != port]
        if failures:
            rejected.append([label,", ".join(failures)])
            continue
        missed = []
        score = total = 0
        for name,p in chosen.items():
            for trait,w in slots[name]["weights"].items():
                total += w
                if trait in p["traits"]:
                    score += w
                else:
                    missed.append(name+"."+trait)
        ranked.append(dict(label=label,parts=chosen,score=score,total=total,missed=missed,
                           history_complete=all(p["history"] for p in group),
                           us_stock=None,price=None,fit="unverified"))
    return sorted(ranked,key=lambda r:(-r["score"],r["label"])),rejected


def line(part, color, offset, turn=False):
    require(type(color) is int and len(offset)==3 and all(type(v) is int for v in offset),"pose")
    matrix = "0 0 1 0 1 0 -1 0 0" if turn else "1 0 0 0 1 0 0 0 1"
    return f"1 {color} {' '.join(map(str,offset))} {matrix} {part}"


def bind(brief, source):
    require(digest(source)==brief["scene_sha256"],"scene revision mismatch")
    scene = json.loads(source)
    scope = next((s for s in scene["scopes"] if s["name"]==brief["scope"]),None)
    keys = [slot["subject"] for slot in brief["slots"].values()]
    require(scope and set(keys)<=set(scope["included"]),"subject outside scope")
    return {k:scene["subjects"][k] for k in dict.fromkeys(keys)}


def brick_horse():
    legs = [line("3005.dat",0,[x,y,z]) for y in (-24,-48)
            for x in (-10,10) for z in (-30,30)]
    return legs + [line("2456.dat",0,[0,-72,0],True),
                   line("3003.dat",0,[0,-96,-40]),
                   line("3002.dat",0,[0,-120,-50],True),
                   line("3022.dat",70,[0,-80,0]),
                   line("3004.dat",70,[0,-104,10]),
                   line("3022.dat",0,[0,-80,60])]


def build(view, source=None):
    from special_mesh import Library, preview
    raw = view.read_bytes()
    brief = json.loads(raw)
    data = Path("special-parts.json").read_bytes()
    catalog = json.loads(data)
    require(("scene_sha256" in brief)==bool(source),"scene binding")
    subjects = bind(brief,source.read_bytes()) if source else {}
    ranked, rejected = rank(brief,catalog["items"])
    library = Path("C:/Program Files/LeoCAD/library.bin")
    lib = Library(library)
    for p in catalog["items"]:
        p["description"] = " ".join(lib.lines(p["file"])[0][1:])
    out = Path("build/matches")/digest(raw+data+Path(__file__).read_bytes()+
        Path("special_mesh.py").read_bytes()+library.read_bytes())[:16]
    out.mkdir(parents=True,exist_ok=True)
    cards = []
    for i,row in enumerate(ranked,1):
        parts = row["parts"]
        title = escape(row["label"])
        detail = ""
        if all("offset" in s for s in brief["slots"].values()):
            lines = [line(p["file"],p["color"],brief["slots"][k]["offset"]) for k,p in parts.items()]
            stem = f"option-{i}"
            size = preview(lib,lines,out/(stem+".png"),brief.get("portrait",False))
            row["xyz_studs"] = size
            row["minimum_xz"] = [math.ceil(size[j]) for j in (0,2)]
            plan = next((s["plan"] for s in subjects.values() if s["plan"]),None)
            if plan:
                row["extra_xz"] = [max(0,a-b) for a,b in zip(row["minimum_xz"],plan[2:])]
            (out/(stem+".ldr")).write_text("0 Candidate only\n"+"\n".join(lines)+"\n")
            detail = f'<img src="{stem}.png" alt="{title}"><a href="{stem}.ldr">CAD study</a> · X/Y/Z {size} studs · Extra X/Z {row.get("extra_xz")}'
        listing = "".join(f'<li>{escape(p["description"])} · {escape(p["file"])} / color {p["color"]} · '+
                          ("historical" if p["history"] else "unverified")+"</li>" for p in parts.values())
        cards.append(f'<article><h2>{i}. {title} · {row["score"]}/{row["total"]}</h2>{detail}<ul>{listing}</ul>Unmatched preferences · {escape(", ".join(row["missed"]) or "none")}</article>')
    sketch = None
    if brief.get("comparison") == "brick_horse":
        lines = brick_horse()
        size = preview(lib,lines,out/"compact.png")
        (out/"compact.ldr").write_text("0 Unverified sketch\n"+"\n".join(lines)+"\n")
        sketch = dict(pieces=len(lines),xyz_studs=size,history_complete=False,fit="unverified")
        cards.append(f'<article><h2>Compact study · {len(lines)} parts</h2><img src="compact.png" alt="Brick horse"><a href="compact.ldr">CAD sketch</a> · X/Y/Z {size} studs. Simplified silhouette, no bridle. Exceeds combined allowance. Variant and attachment checks pending.</article>')
    report = dict(brief=brief,subjects=subjects,ranked=ranked,rejected=rejected,comparison=sketch,
                  observed=catalog["observed"],library_sha256=digest(library.read_bytes()))
    (out/"matches.json").write_text(json.dumps(report,indent=2),encoding="utf8")
    page = """<!doctype html><meta charset=utf-8><title>Element study</title>
    <style>body{background:#eeeae0;color:#193932;font:16px/1.5 system-ui;max-width:960px;margin:3em auto}
    article{background:white;margin:1em 0;padding:1.4em}img{display:block;width:100%}h1,h2{font-family:Georgia}</style>
    <h1>Element study</h1>""" + escape(brief["note"]) + """
    <p>Scores measure preferences only. Poses, fit, exact stock and costs remain unverified.
    <a href="matches.json">Evidence and decisions</a></p>""" + "".join(cards) + "<h2>Excluded</h2>"
    (out/"review.html").write_text(page+"".join("<p>"+escape(k+" · "+v)+"</p>" for k,v in rejected),encoding="utf8")
    print(out,len(ranked),"options",len(rejected),"exclusions")
    lib.zip.close()
    return out
