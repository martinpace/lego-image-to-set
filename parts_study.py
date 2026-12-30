"""Phase 8 deliverables. Originals are always retained for comparison."""
from pathlib import Path
import json
from zipfile import ZipFile, ZIP_DEFLATED
from parts_engine import evidence,knowledge,optimize
from unified import ROOT,run,verify,validate,inventory,placements,digest,require,stages,key
from html import escape

OUT=Path("build/parts")

def controls(db):
    result={}
    for name,path in {"barracks":"output/barracks-3ps","refinery":"output/refinery-v3p",
                      "APC":"build/vehicle/665a37396bc928eb"}.items():
        f=Path(path)/"model.ldr"
        raw=f.read_bytes()
        # Dry run only. No substitution crosses a step or module boundary.
        proposal,report=optimize(raw,db)
        result[name]=dict(input_sha=digest(raw),pieces=len(placements(raw)),groups=len(stages(raw)),
                          candidate_merges=len(report["edits"]),proposal_pieces=len(placements(proposal)),
                          published=False)
        require(raw==f.read_bytes(),"control drift")
    return result

def build(brief):
    doc=json.loads(brief.read_bytes())
    validate(doc)
    db=evidence()
    items=[]
    keys=set()
    for project in doc["projects"]:
        first=None
        for option in project["directions"]:
            row,data=run(project,option,parent=first,db=db)
            if first is None:first=data
            out=ROOT/"revisions"/row["revision"]
            r=verify(out)
            keys.update(inventory(placements(data)))
            print(row["project"],row["direction"],row["revision"],r["pieces"],r["variants"],r["supply"],len(r["access_flags"]))
            items.append(row)
    catalog=knowledge(keys,db)
    regression=controls(db)
    info=dict(brief=doc,controls=regression,library=catalog["library"],catalog=key(catalog),
              files=len(catalog["files"]),variants=len(catalog["variants"]),items=items)
    (OUT/"catalog.json").write_text(json.dumps(catalog,indent=2))
    (OUT/"study.json").write_text(json.dumps(info,indent=2))
    print(info["files"],info["variants"],regression)
    publish(info)

def publish(info):
    from parts_gallery import gallery
    page=gallery(info)
    (OUT/"index.html").write_text(page,encoding="utf8")
    with ZipFile(OUT/"phase8.zip","w",ZIP_DEFLATED) as z:
        z.writestr("index.html",page.replace("../unified/revisions/","revisions/"))
        for f in ("catalog.json","study.json"):z.write(OUT/f,f)
        for item in info["items"]:
            d=ROOT/"revisions"/item["revision"]
            for f in [*json.loads((d/"manifest.json").read_bytes()),"manifest.json"]:
                z.write(d/f,(d/f).relative_to(ROOT))
    with ZipFile(OUT/"phase8.zip") as z:require(z.testzip() is None,"archive integrity")
