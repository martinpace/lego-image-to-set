"""Offline project compiler. Only local catalog snapshots are used."""
import argparse,csv,json
from pathlib import Path
import engineering as eng

def build(name,source=None):
    snapshot=Path("pab-us-20261228.csv")
    if source:
        data=Path(source).read_bytes()
        tips=[]
        name="local"
    elif name=="barracks-v3":
        import barracks_v3
        data,tips=barracks_v3.design()
    elif name=="barracks-v2":
        import barracks_v2
        data,tips=barracks_v2.design()
    elif name=="barracks":
        import barracks
        data,tips=barracks.design()
    else:
        import prototype,chest
        data={"tower":prototype.tower,"chest":chest.model}[name]().encode()
        tips=[]
    path=Path("build/pipeline")/name
    with snapshot.open(newline="") as f,open("catalog-history.csv",newline="") as hist:
        result=eng.export(data,path,csv.DictReader(f),snapshot.name,csv.DictReader(hist))
    if tips and len(tips)!=result["steps"]:raise ValueError("captions")
    (path/"model.ldr").write_bytes(data)
    (path/"captions.json").write_text(json.dumps(tips))
    print(name,result["pieces"],result["variants"],result["steps"],result["sha256"])
    return path

if __name__=="__main__":
    arg=argparse.ArgumentParser()
    arg.add_argument("project",choices=("tower","chest","barracks","barracks-v2","barracks-v3","local","image","design","interpret","timber","scene","match","assemble","resources","fidelity","refine","mechanics","vehicle","unified","parts","creative","production","gathering","compose"))
    arg.add_argument("--view",type=Path,help="Calibrated hall or radial architecture JSON")
    arg.add_argument("--source",type=Path)
    arg.add_argument("--supports",type=Path,help="Interior zone and support limits (JSON)")
    arg.add_argument("--snapshot",type=Path,help="Classified element listings for a support study")
    arg.add_argument("--interior",action="store_true",help="Find enclosed bricks and test lower-cost layouts")
    arg.add_argument("--supplement",type=Path,help="Additional non-overlapping classified listings")
    arg.add_argument("--policy",type=Path,help="Interior search limits and locked steps JSON")
    arg.add_argument("--prior",type=Path,help="Parent design study directory")
    a=arg.parse_args()
    if a.project=="compose":
        if not a.source or any((a.view,a.snapshot,a.interior,a.supplement,a.supports,a.prior,a.policy)):
            arg.error("compose requires --source BRIEF.json")
        from composition import publish
        print(publish(a.source))
        raise SystemExit(0)
    if a.project=="gathering":
        if any((a.source,a.view,a.snapshot,a.interior,a.supplement,a.supports,a.prior,a.policy)):
            arg.error("gathering uses the pinned local reference and gathering.json")
        from gathering import publish
        report=publish()
        print(report["chosen"],report["pieces"],report["supply"])
        raise SystemExit(0)
    if a.project=="production":
        if any((a.source,a.view,a.snapshot,a.interior,a.supplement,a.supports,a.prior)):
            arg.error("production accepts optional --policy REVIEW")
        from production import build
        build(a.policy)
        raise SystemExit(0)
    if a.project=="creative":
        if any((a.source,a.view,a.snapshot,a.interior,a.supplement,a.supports,a.prior)):
            arg.error("creative accepts only optional --policy REVIEW")
        from creative_review import publish
        if not a.policy:
            from creative_score import assess,refine
            from creative_check import shortlist,records,check
            assess()
            assess(refine,"refined.json")
            for row in shortlist(records()):
                check(row)
        publish(a.policy)
        raise SystemExit(0)
    if a.project=="parts":
        if not a.source or any((a.view,a.policy,a.snapshot,a.interior,a.supplement,a.supports,a.prior)):
            arg.error("parts requires --source BRIEF")
        from parts_study import build
        build(a.source)
        raise SystemExit
    if a.project=="unified":
        if not a.source or any((a.view,a.snapshot,a.interior,a.supplement,a.supports,a.prior)):
            arg.error("unified requires --source BRIEF [--policy CREATIVE_DECISIONS]")
        from unified import build
        build(a.source,a.policy)
        raise SystemExit
    if a.project=="vehicle":
        if not a.source or not a.view or any((a.policy,a.snapshot,a.interior,a.supplement,a.supports,a.prior)):
            arg.error("vehicle requires --source IMAGE --view OBSERVATIONS")
        from vehicle_study import build
        build(a.source,a.view)
        raise SystemExit
    if a.project=="mechanics":
        if not a.source or any((a.policy,a.snapshot,a.interior,a.supplement,a.supports,a.view)):
            arg.error("mechanics requires --source SCENE.ldr [--prior SCANNED_DIRECTORY]")
        if a.prior:
            from motion_report import study
            study(a.prior,a.source)
        else:
            from mechanisms import build
            build(a.source)
        raise SystemExit
    if a.project=="refine":
        if not all((a.source,a.view,a.prior,a.supplement)) or any((a.policy,a.snapshot,a.interior,a.supports)):
            arg.error("refine requires --source IMAGE --view PLAN --prior FIDELITY --supplement ANIMAL")
        from run_refinement import build
        build(a.source,a.prior,a.view,a.supplement)
        raise SystemExit
    if a.project=="fidelity":
        if not all((a.source,a.view,a.prior)) or any((a.policy,a.snapshot,a.interior,a.supplement,a.supports)):
            arg.error("fidelity requires --source IMAGE --view CONFIG --prior STUDY")
        from fidelity_study import build
        build(a.source,a.view,a.prior)
        raise SystemExit
    if a.project=="resources":
        if not all((a.source,a.view,a.policy,a.snapshot,a.supplement,a.prior)) or a.interior or a.supports:
            arg.error("resources requires --source INTENT --view SCENE --policy POLICY --snapshot PRICES --supplement HORSE --prior PLAN")
        from scale_study import build
        build(a.source,a.view,a.policy,a.snapshot,a.supplement,a.prior)
        raise SystemExit
    if a.project=="assemble":
        if not all((a.view,a.source,a.prior)) or any((a.policy,a.snapshot,a.interior,a.supports)):
            arg.error("assemble requires --view PLAN --source SCENE --prior HOST [--supplement ANIMAL]")
        from assembly import build
        build(a.view,a.source,a.prior,a.supplement)
        raise SystemExit
    if a.project=="match":
        if not a.view or any((a.policy,a.snapshot,a.interior,a.supplement,a.supports,a.prior)):
            arg.error("match requires --view BRIEF.json [--source SCENE.json]")
        from matching import build
        build(a.view,a.source)
        raise SystemExit
    if a.project=="scene":
        if not a.source or not a.view or any((a.policy,a.snapshot,a.interior,a.supplement,a.supports)):
            arg.error("scene requires --source IMAGE --view SCENE.json [--prior MODEL.ldr]")
        from scene import build
        build(a.source,a.view,a.prior)
        raise SystemExit
    if a.project=="timber":
        if not a.source or not a.policy or any((a.view,a.prior,a.snapshot,a.interior,a.supplement,a.supports)):
            arg.error("timber requires --source INTENT.json --policy POLICY.json")
        from timber_study import build
        build(a.source,a.policy)
        raise SystemExit
    if a.project=="interpret":
        if not a.source or not a.view or any((a.prior,a.snapshot,a.interior,a.policy,a.supplement,a.supports)):
            arg.error("interpret requires --source IMAGE --view OBSERVATIONS.json")
        from interpretation import interpret
        interpret(a.source,a.view)
        raise SystemExit
    if a.project=="design":
        if not a.source or not a.snapshot or any((a.interior,a.policy,a.supplement,a.supports,a.view)):
            arg.error("design requires --source BRIEF.json --snapshot CSV and optionally --prior DIRECTORY")
        from design_search import study
        study(a.source,a.snapshot,a.prior)
        raise SystemExit
    if a.prior:arg.error("--prior requires design")
    if a.interior:
        if a.project!="local" or not a.source or not a.snapshot or a.view or a.supports:
            arg.error("use local --interior --source FILE --snapshot CSV")
        from interiors import study
        study(a.source,a.snapshot,a.supplement,a.policy)
        raise SystemExit
    if a.policy or a.supplement:arg.error("--policy and --supplement require --interior")
    if a.project=="image":
        if not (a.source and a.view and a.snapshot) or a.supports:
            arg.error("image requires --source IMAGE --view JSON --snapshot CSV")
        from reference import build_reference
        build_reference(a.source,a.view,a.snapshot)
        raise SystemExit
    if a.view:arg.error("--view requires image")
    if (a.project=="local")!=bool(a.source):arg.error("Use local --source FILE for a flat LDraw file")
    if bool(a.supports)!=bool(a.snapshot):arg.error("Use --supports and --snapshot together")
    if a.supports:
        from supports import study
        model=a.source or build(a.project)/"model.ldr"
        study(model,a.snapshot,a.supports)
    else:
        build(a.project,a.source)
