from concepts import *
from unified import inventory,access,read,Counter,key
from parts_engine import supply_report

def shortlist(rows):
    selected=[]
    for group in ("coupe","ranch"):
        family=[r for r in rows if r["family"]==group]
        original=next(r for r in family if not any(r["style"].values()))
        lead=min((r for r in family if not r["unknown"]),key=lambda r:r["mean"])
        contrast=next(r for r in family if all(r["style"].values()) and not r["checks"].get("parent"))
        selected.extend((original,lead,contrast))
    return selected

def records():
    return sum([json.loads((OUT/f).read_bytes()) for f in ("search.json","refined.json")],[])

def check(r):
    car=r["family"]=="coupe"
    sha=r["sha"]
    out=OUT/sha[:16]
    data=(out/"model.ldr").read_bytes()
    require(digest(data)==sha,"model drift")
    bounds,proof=mesh(data,car)
    if not (out/"views.json").exists():
        subprocess.run(["pwsh","-NoProfile","-File","creative_render.ps1","-Key",sha]+(["-Car"] if car else []),check=True)
    hashes=json.loads((out/"views.json").read_bytes())
    for f in ("hero.png","parts.csv","model.ldr"):
        require(digest((out/f).read_bytes())==hashes[f].lower(),"stale "+f)
    parts=inventory(placements(data))
    cad=Counter()
    for row in read(out/"parts.csv"):cad[row["Part ID"],int(row["Color Code"])]+=int(row["Quantity"])
    require(cad==parts and parts.total()==r["pieces"],"inventory mismatch")
    db=evidence()
    if car:db["50950.dat",0]=[dict(state="history",date="2026-12-30",source="https://www.bricklink.com/catalogItemIn.asp?P=50950&catID=817&colorID=11&in=A&ov=Y&srt=0&srtAsc=A&v=0")]
    audit=dict(mesh=proof,access=access(stages(data),bounds),views=hashes,physical="unverified",
               variants=len(parts),supply=supply_report(parts,out/"supply.csv",db))
    (out/"audit.json").write_text(json.dumps(audit,indent=2))
    print(sha[:16],len(parts),len(audit["access"]),audit["supply"],flush=True)

if __name__=="__main__":
    for row in shortlist(records()):check(row)
