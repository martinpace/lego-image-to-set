"""Ranch adapter for scene-level scale and inventory optimization."""
import csv
import json
from itertools import product
from pathlib import Path
from html import escape

from assembly import PLATES, assemble_module, geometry, inventory, place
from engineering import encode, parse, validate
from resources import account, compare, frontier, prices, scale_errors
from scene import digest, require
from spans import analyze
from timber_study import adapt, construct


def measures(intent,scene,w,d,foreground):
    nodes = intent["volumes"]["main"]["components"].values()
    def feature(kind,axis,actual):
        node, = [n for n in nodes if n["kind"]==kind]
        coords = [p[axis] for p in node["profile"]]
        goal = w*(max(coords)-min(coords))
        return actual,goal,goal
    def projected(key,actual,near,far):
        _,top,_,bottom = scene["subjects"][key]["box"]
        size = (bottom-top)*w/(scene["basis"][1]-scene["basis"][0])
        require(0<near<=far,"perspective range")
        return actual,size/far,size/near
    return dict(door=feature("door",1,18*.4),gable=feature("open gable",0,20),
                roof=feature("roof plane",1,(d//2-2)*.6),
                wheel=projected("wheel",4.2,1,1),horse=projected("horse",7.146,*foreground))


def layouts(steps,plan,w,d,animal,bounds,lean):
    half = w//2+8
    rear = d//2
    front = rear+19
    limits = [-half,-rear,half,front]
    blocked = [[-8,rear,8,front]]
    for line in steps:
        if line.startswith("1 "):
            lo,hi = bounds(line)
            blocked.append([-hi[0]/20,lo[2]/20,-lo[0]/20,hi[2]/20])
    require(all(a>=-half and b>=-rear and c<=half and e<=front for a,b,c,e in blocked),"host bounds")
    options = []
    for m in plan["modules"]:
        x,z = m["target"]
        target = [round(x*w/40),z+rear-10]
        box = place(PLATES[m["plate"]],target,limits,blocked)
        blocked.append(box)
        excluded = set(lean[m["name"]])
        require(excluded <= {"stone","leaves"},"cannot remove a required subject")
        reduced = [p for p in m["content"] if p[0] not in excluded]
        variants = []
        for content in (m["content"],reduced):
            rows,_ = assemble_module(dict(m,content=content),box,animal,bounds)
            variants.append((m["name"],box,rows))
        options.append(variants)
    return limits,options


def build(source,view,policy,snapshot,supplement,prior):
    from special_mesh import Library
    files = [source,view,policy,snapshot,supplement,prior]
    inputs = [digest(p.read_bytes()) for p in files]
    intent,scene,opts,plan = [json.loads(p.read_bytes()) for p in (source,view,policy,prior)]
    require(inputs[1]==plan["scene"] and inputs[4]==plan["animal"] and
            scene["model"]["sha256"]==plan["model"] and
            intent["reference"]["image_sha256"]==scene["image_sha256"],"revision mismatch")
    scope, = [s for s in scene["scopes"] if s["name"]==plan["scope"]]
    subjects = [scene["model"]["subject"]]+[k for m in plan["modules"] for k in m["subjects"]]
    require(sorted(subjects)==sorted(scope["included"]) and scene["basis"][2]==40,"scope or scale")
    require(opts["detail_penalty"]>=0 and len({m["name"] for m in plan["modules"]})==len(plan["modules"]),"policy")
    library = Path("C:/Program Files/LeoCAD/library.bin")
    lib = Library(library)
    inputs.extend(digest(p.read_bytes()) for p in (library,Path(__file__),Path("resources.py"),Path("assembly.py")))
    bounds = geometry(lib)
    table = prices(snapshot)
    rows, rejected, models = [],[],{}
    for w,d in product(opts["widths"],opts["depths"]):
        try:
            steps,_ = construct(adapt(intent,w,d)["volumes"])
            data = encode("Timber ranch / "+str(w),steps)
            require(parse(data)==steps,"host round trip")
            if (w,d)==(40,20):
                require(digest(data)==plan["model"],"baseline drift")
            checks = validate(steps)
            span = analyze(steps)
            require(span["max_bridge"]<=opts["bridge"],"unsupported span")
            host = data.decode().splitlines()
            limits,groups = layouts(host,plan,w,d,supplement.read_text(),bounds,opts["lean"])
        except ValueError as error:
            rejected.append([w,d,str(error)])
            continue
        dims = measures(intent,scene,w,d,opts["foreground"])
        errors,fit = scale_errors(dims,opts["weights"])
        for mask in product((0,1),repeat=len(groups)):
            lines = host.copy()
            allocation = {"House":checks["pieces"]}
            boxes = {}
            for group,flag in zip(groups,mask):
                name,box,parts = group[flag]
                allocation[name] = len(parts)
                boxes[name] = box
                lines.extend(["0 STEP",*parts])
            payload = ("\n".join(lines)+"\n").encode()
            cost = account(inventory(lines),table)
            require(sum(allocation.values())==cost["pieces"],"resource mismatch")
            key = f"{w}-{d}-"+''.join("L" if flag else "F" for flag in mask)
            models[key] = payload
            rows.append(dict(id=key,wall=w,shell=d,width=limits[2]-limits[0],depth=limits[3]-limits[1],
                             allocations=allocation,placements=boxes,measures=dims,errors=errors,scale_loss=fit,
                             loss=fit+opts["detail_penalty"]*sum(mask)/len(mask),sha256=digest(payload),
                             bridge=span["max_bridge"],partial=span["partial_count"],**cost))
    lib.zip.close()
    decisions = compare(rows,opts["scenarios"]) if rows else {}
    sensitivity = {}
    for factor in (1.25,1.5,1.8,2.0):
        def adjusted(r):
            dims = measures(intent,scene,r["wall"],r["shell"],[factor,factor])
            return scale_errors(dims,opts["weights"])[1]+(r["loss"]-r["scale_loss"])
        if rows:
            sensitivity[str(factor)] = min(rows,key=lambda r:(adjusted(r),r["pieces"]))["id"]
    report = dict(inputs=inputs,snapshot=snapshot.name,policy=opts,candidates=rows,rejected=rejected,
                  horse_magnification=sensitivity,
                  scenarios=decisions,frontier=frontier(rows))
    raw = json.dumps(report,indent=2).encode()
    out = Path("build/resources")/digest(raw)[:16]
    out.mkdir(parents=True,exist_ok=True)
    (out/"study.json").write_bytes(raw)
    for key,payload in models.items():
        (out/(key+".ldr")).write_bytes(payload)
    with (out/"inventory.csv").open("w",newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["candidate","file","color","quantity","snapshot cents","state"])
        for key,payload in models.items():
            for pair,q in sorted(inventory(payload.decode().splitlines()).items()):
                writer.writerow([key,*pair,q,*table.get(pair,(None,None))])
    review(out,report)
    print(out,len(rows),rejected,{k:v["selected"] for k,v in decisions.items()})
    return out


def review(out,report):
    page = """<!doctype html><meta charset=utf-8><title>Ranch resource study</title>
<style>body{font:16px/1.5 system-ui;max-width:1160px;margin:3em auto;background:#faf6ed;color:#203932}
h1,h2{font-family:Georgia}table{width:100%;border-collapse:collapse}td,th{padding:8px;text-align:right}
tr:nth-child(even){background:#eee9de}th{position:sticky;top:0;background:#24463e;color:white}a{color:#096355}
section{display:flex;flex-wrap:wrap;gap:10px}article{padding:14px;background:white;flex:1}</style>
<h1>Ranch vignette · scale and resources</h1><section>"""
    for name,s in report["scenarios"].items():
        key = s["selected"]
        result = f'<a href="{key}.ldr">{key}</a>' if key else escape(str(s["counts"]))
        page += f'<article>{escape(name)}<br><b>{result}</b><br>{escape(str(s["limits"]))}</article>'
    page += "</section><p>Best option at fixed horse magnification · "+escape(str(report["horse_magnification"]))+"</p>"
    page += """<p>Study scenarios only. Codes give wall width, shell depth and detail for casks, equipment and horse in order.
F retains all ground detail. L removes leaves and stones. ★ marks a nondominated option. Lower loss is better.</p>
<p>Historical subtotal covers priced pieces only. No live stock check. <a href="inventory.csv">Inventories</a> ·
<a href="study.json">Measurements, constraints and exclusions</a></p>
<table><tr><th>CAD</th><th>Studs</th><th>Pieces</th><th>Variants</th><th>Scale error</th><th>Loss</th><th>Priced pieces</th><th>Subtotal</th><th>Missing lines</th></tr>"""
    for r in sorted(report["candidates"],key=lambda row:(row["loss"],row["pieces"])):
        k = r["id"]
        page += f"""<tr><td>{'★' if k in report['frontier'] else ''} <a href="{k}.ldr">{k}</a></td>
<td>{r['width']} × {r['depth']}</td><td>{r['pieces']}</td><td>{r['variants']}</td>
<td>{r['scale_loss']:.2%}</td><td>{r['loss']:.3f}</td><td>{r['priced']}</td>
<td>${r['subtotal']/100:.2f}</td><td>{len(r['gaps'])}</td></tr>"""
    (out/"review.html").write_text(page+"</table>"+escape(str(report["rejected"])),encoding="utf8")
