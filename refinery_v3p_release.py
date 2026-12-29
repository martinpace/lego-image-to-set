"""Offline checks, illustrated manual and release bundle for the third refinery."""
import hashlib,json,csv,zipfile,shutil,re
from pathlib import Path
from refinery_v3p import out,design,build
from audit_v3 import audit,catalog,require
from engineering import inventory,parse
import guide

target=Path("output/refinery-v3p")
from refinery_v3_release import caption as prior
from refinery_v3p import extra
def caption(n,name,g):
    y=g[0].level
    if name=="Footings":
        return "Keep the long wing toward you. Leave the six pod bays clear. The base locks at step 10."
    if name=="Core posts":return "Stack the four corner posts. Leave the central shaft empty."
    if name=="Crossbeams":return "Bridge the posts in pairs. Apply pressure at the ends only."
    if name=="Pier":return "Level the pipe supports. Leave the gap to the housing open."
    if name.startswith("Pod"):
        return {0:"Build separately on a flat surface. Align eight loose stacks on a 6 x 6 grid as shown.",
                3:"Keep the middle 2 x 2 opening clear. Follow the curves below.",
                6:"Lay the blue side panels between the four rounded columns.",
                9:"Continue the corner curves. Face any side studs toward you.",
                12:"Bridge the center with the blue brick. Support both ends while pressing.",
                15:"Tie all eight stacks with three plates. Press over the columns and check alignment.",
                16:"Seat the center plate and roll the shoulders outward. Amber marks the high edges.",
                17:"Frame the vent grilles. Keep this module upright for docking."}[y]
    if name.startswith("Dock"):
        return "Lower the finished pod into the marked bay. Bridge to the pier with both plates." if y==16 else "Fit both pairs of clips and trim. Support each plate as you press."
    if name=="Face trim" and y==12:return "Hold the loose front panel and press the silver trim onto its side studs."
    if name=="Stack":return "Align the outer ribs with the course below. Press any internal beams at their ends."
    return prior(n,name,g)

def main():
    build()
    steps,names=design()
    table=catalog()
    with extra.open() as f:
        table.update({(r["ldraw"]+".dat",int(r["code"])):r for r in csv.DictReader(f)})
    r=audit(out,table,out,out)
    hashes=json.loads((out/"renders.json").read_text())
    stages=json.loads((out/"step-hashes.json").read_text())
    require(stages["model.ldr"].lower()==hashes["model.ldr"].lower(),"stale stages")
    hashes.update(stages)
    for f in ("reverse.png","plan.png","studio-1920.png"):
        require(hashlib.sha256((out/f).read_bytes()).hexdigest()==hashes[f].lower(),"view mismatch")
    (out/"renders.json").write_text(json.dumps(hashes,indent=2))
    (out/"captions.json").write_text(json.dumps([(name,caption(i,name,g)) for i,((phase,name),g) in enumerate(zip(names,steps,strict=True),1)]))
    (out/"audit.json").write_text(json.dumps(r,indent=2))
    quote=json.loads((out/"validation.json").read_text())["historical_estimate"]
    require(r["listed_units"]==r["pieces"] and r["listed_cents"]==quote["subtotal_cents"],"pricing")
    with (out/"draft.csv").open() as f:
        require(list(csv.DictReader(f))==[dict(elementId=x["elementId"],quantity=str(x["quantity"])) for x in quote["lines"]],"draft")
    from refinery_v3 import design as baseline
    a,b=inventory(baseline()[0]),inventory(steps)
    with (out/"comparison.csv").open("w",newline="") as f:
        w=csv.writer(f)
        w.writerow(["file","color","V3","V3P","unit_cents","saved_cents"])
        for k in sorted(a.keys()|b.keys()):
            cost=int(table[k]["cents"])
            w.writerow([*k,a[k],b[k],cost,cost*(a[k]-b[k])])
    guide.make("refinery-v3p")
    reader=guide.PdfReader(target/"assembly.pdf")
    t="\n".join(p.extract_text() for p in reader.pages[1:3])
    keys=[(p,int(c)) for p,c in re.findall(r"(\w+\.dat) / (\d+)",t)]
    require(dict(zip(keys,map(int,re.findall(r"(?m)^(\d+)x$",t)),strict=True))==inventory(steps),"inventory pages")
    package()

def package():
    files="model.ldr plan.png hero.png reverse.png studio-1920.png inventory.csv parts.csv modules.csv steps.csv candidate-costs.csv procurement-review.csv spans.json validation.json audit.json candidate-interfaces.csv renders.json captions.json".split()
    files+=["pod-%d.ldr"%i for i in range(1,7)]+["installation.ldr","draft.csv","comparison.csv"]
    for f in files:shutil.copyfile(out/f,target/f)
    if not Path("REFINERY-V3P.md").exists():return
    shutil.copyfile("REFINERY-V3P.md",target/"README.md")
    archive=Path("build/refinery-v3p.zip")
    with zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED) as z:
        for f in files+["README.md","assembly.pdf"]:z.write(target/f,f)
    with zipfile.ZipFile(archive) as z:require(z.testzip() is None and len(z.namelist())==len(files)+2,"archive")

if __name__=="__main__":main()
