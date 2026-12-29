"""Compile a design brief into a priced, validated local study."""
import csv,hashlib,json
from pathlib import Path
from architecture import check,variants,construct
from supports import offers
from spans import analyze
import engineering as eng

def digest(b):return hashlib.sha256(b).hexdigest()
def canonical(x):return json.dumps(x,sort_keys=True,separators=(",",":")).encode()
def write(path,data):path.write_text(json.dumps(data,indent=2)+"\n",encoding="utf8")

LIMITS={"pieces":"pieces","subtotal_cents":"budget_cents","width":"width_studs",
        "depth":"depth_studs","height":"height_plates","bridge":"bridge_studs","partial":"partial_bearings"}

def requirements(req):
    check(type(req)==dict and not req.keys()-set(LIMITS.values())-{"min_pieces","exclude_parts","objective"},
          "unknown requirement")
    for key,value in req.items():
        if key=="objective":check(value in ("fidelity","cost","pieces"),"objective")
        elif key=="exclude_parts":check(type(value)==list and all(type(s)==str and s in eng.catalog for s in value),"excluded part")
        else:check(type(value)==int and value>=0,"nonnegative integer required for "+key)
    check(req.get("min_pieces",0)<=req.get("pieces",10**9),"piece interval")

def evaluate(volumes,table):
    groups,labels=construct(volumes)
    validation=eng.validate(groups)
    bom=eng.inventory(groups)
    missing=sorted(k for k in bom if k not in table)
    check(not missing,"unpriced or unavailable "+str(missing))
    quote=eng.estimate(bom,table)
    parts=[p for g in groups for p in g]
    check(all(p.turn in (0,1,2,3,eng.FACE) for p in parts),"unsupported envelope")
    width=max(p.x+p.size[0] for p in parts)-min(p.x for p in parts)
    depth=max(p.z+p.size[1]+int(p.turn==eng.FACE) for p in parts)-min(p.z for p in parts)
    height=max(p.level+p.size[2] for p in parts if p.turn<eng.FACE)
    data=eng.encode("Architectural study",groups)
    check(eng.parse(data)==groups,"model round trip")
    metrics=dict(pieces=len(parts),width=width,depth=depth,height=height,steps=len(groups),
          subtotal_cents=quote["subtotal_cents"],bridge=analyze(groups)["max_bridge"],
          partial=len(validation["partial_support"]),variants=len(bom),model_sha256=digest(data))
    return metrics,data,labels,{p.part for p in parts}

def solve(spec,table):
    req=spec["requirements"]
    requirements(req)
    ranking={"fidelity":("penalty","subtotal_cents","pieces"),"cost":("subtotal_cents","penalty","pieces"),
             "pieces":("pieces","penalty","subtotal_cents")}[req.get("objective","fidelity")]
    results=[];winner=None;best=None
    for volumes,penalty,changed in variants(spec):
        row=dict(index=len(results)+1,penalty=penalty,changed=changed,rejected=[])
        results.append(row)
        try:metrics,data,names,parts=evaluate(volumes,table)
        except ValueError as e:
            row["rejected"].append(str(e))
            continue
        row.update(metrics)
        for metric,key in LIMITS.items():
            if key in req and row[metric]>req[key]:row["rejected"].append(key)
        if row["pieces"]<req.get("min_pieces",0):row["rejected"].append("min_pieces")
        if parts.intersection(req.get("exclude_parts",[])):row["rejected"].append("exclude_parts")
        if row["rejected"]:continue
        score=tuple(row[k] for k in ranking)
        if best is None or score<best:
            winner=(row,volumes,data,names)
            best=score
    return results,winner

def study(path,snapshot,prior=None,root=Path("build/supports")):
    spec=json.loads(path.read_text(encoding="utf-8-sig"))
    with snapshot.open(encoding="utf-8-sig",newline="") as f:table=offers(csv.DictReader(f))
    results,winner=solve(spec,table)
    report=dict(brief_sha256=digest(canonical(spec)),catalog_sha256=digest(snapshot.read_bytes()),
                catalog=snapshot.name,candidates=results,status="infeasible",selected=None,parent=None)
    if prior:
        previous=json.loads((prior/"decision.json").read_text())
        check(digest(canonical(json.loads((prior/"brief.json").read_text())))==previous["brief_sha256"],"stale parent brief")
        check(digest(canonical(previous))[:16]==prior.name,"stale parent decision")
        report["parent"]=prior.name
    if winner:
        row,volumes,data,labels=winner
        report.update(status="study pending creative review",selected=row["index"],resolved=volumes)
    folder=root/digest(canonical(report))[:16]
    folder.mkdir(parents=True,exist_ok=True)
    write(folder/"brief.json",spec)
    write(folder/"decision.json",report)
    if winner:
        r=eng.export(data,folder,table.values(),snapshot.name)
        check(r["historical_estimate"]["subtotal_cents"]==row["subtotal_cents"],"quote mismatch")
        (folder/"model.ldr").write_bytes(data)
        with (folder/"modules.csv").open("w",newline="") as f:
            w=csv.writer(f)
            w.writerow(["step","module","pieces"])
            for i,(label,g) in enumerate(zip(labels,eng.parse(data),strict=True),1):
                w.writerow([i,label,len(g)])
    print(folder,report["status"],winner[0] if winner else "see decision.json")
    return folder
