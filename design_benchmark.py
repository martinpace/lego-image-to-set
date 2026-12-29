"""Run saved design briefs, optional fresh screenshot calibration, and CAD reconciliation."""
import argparse,json
from pathlib import Path
from design_search import study,write,check,eng

root=Path("build/design-review")
snapshot=Path("barracks-us-20261228.csv")
briefs={"barracks":dict(budget_cents=9000,width_studs=28),
        "refinery":dict(pieces=570,depth_studs=32),"depot":None}

def generate(images=None):
    root.mkdir(exist_ok=True,parents=True)
    index={}
    for name,change in briefs.items():
        brief=Path("design-"+name+".json")
        spec=json.loads(brief.read_text())
        if images and change:
            from reference import build_reference
            view=Path("brenodi-view.json" if name=="barracks" else "refinery-view.json")
            folder=build_reference(images/("empiresmod_brenodi_"+name+".jpg"),view,snapshot)
            fresh=json.loads((folder/"intent.json").read_text())
            check(all(spec[k]==fresh[k] for k in ("volumes","reference")),"reference drift")
        baseline=study(brief,snapshot)
        index[name]=baseline.name
        if images and change:
            check(eng.parse((folder/"model.ldr").read_bytes())==eng.parse((baseline/"model.ldr").read_bytes()),"baseline mismatch")
        if change:
            spec["requirements"].update(change)
            revision=root/(name+"-limited.json")
            write(revision,spec)
            candidate=study(revision,snapshot,prior=baseline)
            index[name+"-limited"]=candidate.name
    write(root/"index.json",index)

if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("--images",type=Path)
    args=cli.parse_args()
    generate(args.images)
