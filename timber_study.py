"""Convert a review elevation to a bounded timber construction study."""
import csv,json
from pathlib import Path
from architecture import construct,fields,check
from design_search import digest,canonical,write
from audit_v3 import catalog,read
from engineering import parse,encode,export
from spans import analyze

history=Path("timber-history.csv")

def adapt(intent,width,depth):
    """Resolve feature ordering, scale and decoration from normalized silhouettes."""
    components=intent["volumes"]["main"]
    check(components["kind"]=="elevation","projected elevation required")
    nodes=components["components"]
    def of(kind):return [v for v in nodes.values() if v["kind"]==kind]
    def limits(n):
        xs,ys=zip(*n["profile"])
        return min(xs),min(ys),max(xs),max(ys)
    def one(kind):
        group=of(kind)
        check(len(group)==1,"expected one "+kind)
        return limits(group[0])
    wall=one("wall")
    gable=one("open gable")
    door=one("door")
    check(abs((door[0]+door[2])/2-.5)<.065,"off-axis entrance")
    check(abs((gable[0]+gable[2])/2-.5)<.1,"off-axis gable")
    check(len(of("side canopy"))==2 and of("steps") and of("deck"),"porch layout")
    check(.38<(gable[2]-gable[0])<.62 and .16<wall[3]-wall[1]<.32,"unsupported proportions")
    windows=[[-2,0]]
    for c in of("window")+of("window bank"):
        if nodes[c["parent"]]["kind"]!="wall":continue
        left,bottom,right,top=limits(c)
        count=c.get("count",1)
        x=round((left-.5)*width)
        check(abs((right-left)*width-(3*count-1))<=3,"unsupported pane pitch")
        windows.append([x,count])
    dormers=of("dormer")
    check(len(dormers)<=1 and (not dormers or limits(dormers[0])[0]>.5),"only one right dormer supported")
    node=dict(kind="timber",width=width,depth=depth,porch_depth=8,windows=sorted(windows),
              dormer=bool(dormers),emblem=bool(of("horned skull")))
    return dict(version=1,reference=dict(intent["reference"],intent_sha256=digest(canonical(intent))),
                volumes=dict(main=node),choices=[],requirements={})

def build(source,policy):
    intent=json.loads(source.read_text(encoding="utf-8-sig"))
    opts=json.loads(policy.read_text(encoding="utf-8-sig"))
    fields(opts,"width","depths","preferred_depth","max_bridge","max_pieces")
    check(type(opts["width"])==int and all(type(d)==int for d in opts["depths"]),"stud dimensions")
    check(opts["preferred_depth"] in opts["depths"],"missing preferred depth")
    results=[]
    table=catalog()
    for depth in opts["depths"]:
        brief=adapt(intent,opts["width"],depth)
        steps,labels=construct(brief["volumes"])
        data=encode("Timber ranch / "+str(opts["width"]),steps)
        check(parse(data)==steps,"timber round trip")
        folder=Path("build/supports")/digest(data)[:16]
        checks=export(data,folder,table.values(),"barracks-us-20261228.csv",read(history))
        check(not checks["without_family_evidence"],str(checks["without_family_evidence"]))
        (folder/"model.ldr").write_bytes(data)
        write(folder/"construction.json",brief)
        with (folder/"modules.csv").open("w",newline="") as f:
            writer=csv.writer(f)
            writer.writerow(["step","component","height_plates","pieces"])
            for i,(g,label) in enumerate(zip(steps,labels,strict=True),1):
                writer.writerow([i,label,g[0].level,len(g)])
        span=analyze(steps)
        feasible=span["max_bridge"]<=opts["max_bridge"] and checks["pieces"]<=opts["max_pieces"]
        results.append(dict(study=folder.name,width=opts["width"],depth=depth,pieces=checks["pieces"],
             steps=len(steps),connected=checks["components"].index(1)+1,partial=span["partial_count"],
             bridge=span["max_bridge"],feasible=feasible))
    viable=[r for r in results if r["feasible"]]
    selected=min(viable,key=lambda r:(abs(r["depth"]-opts["preferred_depth"]),r["pieces"])) if viable else None
    dest=Path("build/timber")/digest(canonical([intent,opts,results]))[:16]
    dest.mkdir(parents=True,exist_ok=True)
    write(dest/"decision.json",dict(options=opts,candidates=results,selected=selected,
          status="study pending review" if selected else "infeasible"))
    print(dest,results)
    return dest
