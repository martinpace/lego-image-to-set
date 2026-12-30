"""Offline reconciliation of two LDraw models, their CAD exports and a dated US snapshot."""
from collections import Counter, defaultdict
from pathlib import Path
import csv, json, hashlib, zipfile
from engineering import parse, inventory, estimate, validate, FACE, BRACKET,HORN_L,HORN_R
from supply_v3 import base, root, prepare, pin, source

colors={15:"White",19:"Brick Yellow",28:"Sand Yellow",70:"Reddish Brown",40:"Transparent Brown",0:"Black",71:"Medium Stone Grey",72:"Dark Stone Grey",43:"Tr. Light Blue",
        379:"Sand Blue",272:"Earth Blue",315:"Silver Metallic"}
materials={15:"White",19:"Tan",28:"Dark_Tan",70:"Reddish_Brown",40:"Trans_Brown",0:"Black",71:"Light_Bluish_Grey",72:"Dark_Bluish_Grey",43:"Trans_Light_Blue",
           379:"Sand_Blue",272:"Dark_Blue",315:"Flat_Silver"}

def require(value,msg):
    if not value:raise ValueError(msg)

def read(path):
    with path.open(newline="",encoding="utf-8-sig") as f:return list(csv.DictReader(f))

def write(name,rows):
    with (root/name).open("w",newline="") as f:csv.writer(f).writerows(rows)

def catalog():
    table={}
    for r in read(source):
        key=r["ldraw"]+".dat",int(r["code"])
        require(key not in table and r["element"].isdigit() and r["design"].isdigit(),"catalog identity")
        require(r["state"] in ("pick","out-of-stock","no-design-result"),"listing status")
        if r["state"]!="no-design-result":require(int(r["cents"])>0,"unit price")
        table[key]=r
    return table

def quote(counts,table):
    return estimate(counts,{k:r for k,r in table.items() if r["state"]=="pick"})

def costs(counts,table,name):
    rows=[["file","color","lego_color","qty","design","element","US_2026-12-28","unit_cents","line_cents","source"]]
    for k,q in sorted(counts.items()):
        r=table[k]
        url="https://www.lego.com/en-us/pick-and-build/pick-a-brick?query="+r["design"]+"&selectedElement="+r["element"]
        if r["state"]=="no-design-result":
            url="https://www.bricklink.com/v2/catalog/catalogitem.page?P=92280&ccName=4598528"
        rows.append([*k,colors[k[1]],q,r["design"],r["element"],r["state"],r["cents"],
                     q*int(r["cents"]) if r["cents"] else "",r.get("source") or url])
    write(name,rows)
    available=[r for r in rows[1:] if r[6]=="pick"]
    return dict(listed_rows=len(available),listed_units=sum(r[3] for r in available),
                listed_cents=sum(r[8] for r in available),quantity_verified=False)

def box(r):
    return tuple(float(r[a+i]) for i in "01" for a in "xyz")

def obstructs(a,b,axis):
    # a approaches from positive infinity on axis, b is already seated.
    return all(a[k]<b[k+3] and (axis==k or a[k+3]>b[k]) for k in range(3))

def audit(d,table,destination=None,mesh_dir=None):
    destination=destination or root
    w=mesh_dir or Path("build/pipeline")/d.name
    data=(d/"model.ldr").read_bytes()
    steps=parse(data)
    check=validate(steps)
    counts=inventory(steps)
    hashes=json.loads((d/"renders.json").read_text())
    for file in ("model.ldr","scene.obj","hero.png","parts.csv"):
        if file=="parts.csv" and file not in hashes:continue
        path=(w if file=="scene.obj" else d)/file
        require(hashlib.sha256(path.read_bytes()).hexdigest()==hashes[file].lower(),"stale "+file)
    require((w/"checked.txt").read_text().strip()==hashes["scene.obj"],"stale scan")
    cad=Counter()
    for r in read(d/"parts.csv"):cad[r["Part ID"],int(r["Color Code"])]+=int(r["Quantity"])
    require(cad==counts,"CAD mismatch")
    require({(r["ldraw_file"],int(r["ldraw_color"])):int(r["quantity"]) for r in read(d/"inventory.csv")}==counts,"inventory mismatch")
    ps=[p for s in steps for p in s]
    bounds=read(w/"mesh-bounds.csv")
    boxes=list(map(box,bounds))
    for i,(p,r) in enumerate(zip(ps,bounds,strict=True)):
        b=boxes[i]
        require(int(r["group"])==i and materials[p.color]==r["material"] and int(r["triangles"])>0,"mesh identity")
        if p.part=="13564":
            # Stem spans 8 LDU inside the side stud. The upturned tip
            # reaches 45.5 LDU past the mouth of the stud.
            ox,oy,oz=map(int,p.line().split()[2:5])
            sign=1 if p.turn==HORN_R else -1
            low,high=sorted((ox+sign*8,ox-sign*45.5))
            require(b==(low,oz-5.25,-oy-5.25,high,oz+5.25,-oy+15),"horn bounds")
            continue
        correction=(4 if p.turn==3 else -4) if p.part=="87087" else 0
        require((b[0]+b[3]-correction)==-20*(2*p.x+p.size[0]) and b[1]==20*p.z+({4:20,5:24,7:6}.get(p.turn,0))
                and b[2]==8*p.level+{4:-20,5:-20,6:2,7:2}.get(p.turn,-12 if p.part=="99781" else 0),"placement mismatch")
    shells=defaultdict(list)
    for r in read(w/"mesh-shells.csv"):shells[int(r["group"])].append(box(r))
    require(set(shells)=={i for i,p in enumerate(ps) if p.part in ("99781","13564")} and
            all(len(v)==(2 if ps[i].part=="99781" else int(bounds[i]["triangles"])) for i,v in shells.items()),"mesh decomposition")
    contacts={(i-1,j-1) for i,j,q in check["contacts"]}
    pairs={(int(r["group_a"]),int(r["group_b"])):int(r["crossings"]) for r in read(w/"mesh-pairs.csv")}
    require(not any(pairs.values()) and contacts<=pairs.keys(),"mesh crossings or missing interfaces")
    extras=[]
    for i,p in enumerate(ps):
        if p.turn in (HORN_L,HORN_R):
            for j in range(i):
                if (i,j) in contacts:continue
                a,b=boxes[i],boxes[j]
                if p.turn==HORN_R:a,b=b,a
                if not obstructs(a,b,0):continue
                for ca in shells[i]:
                    for cb in shells.get(j,[boxes[j]]):
                        require(not (obstructs(cb,ca,0) if p.turn==HORN_R else obstructs(ca,cb,0)),
                                f"blocked sideways insertion {i+1} by {j+1}")
                extras.append([i+1,j+1])
            continue
        axis=1 if p.turn in (FACE,BRACKET) else 2
        for j in range(i):
            if (i,j) in contacts or not obstructs(boxes[i],boxes[j],axis):continue
            require(not any(obstructs(a,b,axis) for a in shells.get(i,[boxes[i]]) for b in shells.get(j,[boxes[j]])),
                    f"obstruction at {i+1} by {j+1}")
            extras.append([i+1,j+1])
    require({(i-1,j-1) for i,j in extras}==pairs.keys()-contacts,"unexpected overlap")
    name="original" if d==base else "candidate"
    write(destination.resolve()/(name+"-interfaces.csv"),[["index_a","index_b","part_a","part_b","crossings","type"]]+
          [[i+1,j+1,ps[i].part,ps[j].part,n,"connection" if (i,j) in contacts else "clearance" if ps[i].part=="13564" else "flush bracket"]
           for (i,j),n in sorted(pairs.items())])
    return dict(sha256=hashes["model.ldr"],obj_sha256=hashes["scene.obj"],pieces=len(ps),rows=len(counts),
                steps=len(steps),connected_from=max([i for i,k in enumerate(check["components"],1) if k!=1]+[0])+1,
                partial_bearings=len(check["partial_support"]),fittings=len(check["attachments"]),
                triangles=sum(int(r["triangles"]) for r in bounds),pair_count=len(ps)*(len(ps)-1)//2,
                mesh_pairs=len(pairs),contact_pairs=len(contacts),strict_crossings=sum(pairs.values()),
                flush_brackets=[pair for pair in extras if ps[pair[0]-1].part!="13564"],
                horn_clearances=[pair for pair in extras if ps[pair[0]-1].part=="13564"],non_mating_path_flags=0,physical="untested",
                **costs(counts,table,destination.resolve()/(name+"-costs.csv")))

def main():
    prepare()
    table=catalog()
    report={name:audit(d,table) for name,d in [("original",base),("candidate",root)]}
    require(report["original"]["sha256"].lower()==pin,"baseline")
    counts=inventory(parse((root/"model.ldr").read_bytes()))
    q=quote(counts,table)
    require(q and q["subtotal_cents"]==report["candidate"]["listed_cents"],"incomplete estimate")
    lines=q["lines"]
    write("draft.csv",[["elementId","quantity"]]+[[r["elementId"],r["quantity"]] for r in lines])
    (root/"draft.json").write_text(json.dumps(lines,indent=2))
    actual=[dict(elementId=r["elementId"],quantity=int(r["quantity"])) for r in read(root/"draft.csv")]
    require(actual==json.loads((root/"draft.json").read_text())==lines and
            sum(r["quantity"] for r in actual)==sum(counts.values()) and
            all((root/f).stat().st_size<5000000 for f in ("draft.csv","draft.json")),"draft mismatch")
    (root/"audit.json").write_text(json.dumps(report,indent=2))
    print(report)
    if Path("BARRACKS-3P.md").exists():
        names="model.ldr hero.png steps.csv inventory.csv validation.json parts.csv renders.json audit.json original-costs.csv candidate-costs.csv original-interfaces.csv candidate-interfaces.csv draft.csv draft.json".split()
        package=root.with_suffix(".zip")
        with zipfile.ZipFile(package,"w",zipfile.ZIP_DEFLATED) as z:
            for name in names:z.write(root/name,name)
            z.write("BARRACKS-3P.md","README.md")
            z.write(source,source.name)
        with zipfile.ZipFile(package) as z:require(z.testzip() is None and len(z.namelist())==16,"archive")

if __name__=="__main__":main()
