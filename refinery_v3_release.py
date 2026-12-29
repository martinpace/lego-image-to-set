"""Offline checks, illustrated manual and release bundle for the third refinery."""
import hashlib,json,csv,zipfile,shutil,re
from pathlib import Path
from refinery_v3 import out,design,build
from audit_v3 import audit,catalog,require
from engineering import inventory,parse
import guide

target=Path("output/refinery-v3")
def caption(n,name,g):
    y=g[0].level
    if name=="Footings":
        if y==0:return "Keep the longest ramp toward you. Align the loose bricks on the grid until the caps lock in at step 72."
        if y==3:return "Cross the lower joints. Check the spacing at all four ramp ends before pressing down."
        return "Check the loose corner columns before continuing across the center."
    if name.startswith("Ramp"):
        return {3:"Face the low slope edges away from the center. Keep the high studs toward the tower.",
                6:"Slope the long edges outward. Follow the stud markings for each nose and shoulder.",
                9:"Overlap the slope rows by one stud. Point the high edges toward the core.",
                12:"Set grilles across the centerline. Leave the edge tiles flush with the slope tops."}[y]
    if name=="Reactor collar":
        return "Fit the trim along the upper edge of the slopes." if y==18 else "Keep the stepped corners clear and point the high edges of slopes inward."
    if name.startswith("Separator"):
        return {6:"Align the curved columns with the footing. Keep the blue stripe between the corners.",
                9:"Follow the corner curves below. Face any side studs toward you.",
                12:"Continue the blue casing. Hold each loose corner steady as you stack.",
                15:"Lock all four rounded columns together. Press the pipe bridges at their ends only.",
                16:"Roll both shoulders down toward the outside. Keep the clips clear of the central strip.",
                17:"Frame the two black vent grilles with dark gray trim."}[y]
    if name=="Face trim":
        return "Press onto the forward studs of the front and right pods." if y==12 else "Fit both bars of trim into the recessed front of the shaft."
    if name=="Return pipes":return "Align each bar over two clips. Press evenly at both clips and stop if resistance is high."
    if name=="Stack":
        if y==42:return "Cap the four exposed corners around the recessed vent."
        return "Keep each grooved panel facing outward. Keep each vertical rib aligned with the one below."
    if y==42:return "Span the stack with the shorter plates at front and rear. Press only over the supported rows."
    if any(p.part=="60481a" for p in g):
        return "Pair the steep slopes. The high studs face the recessed panel on each side."
    return "Fill the recessed crown with the grille rows and dark trim shown."

def main():
    build()
    steps,names=design()
    table=catalog()
    with Path("refinery-v3-parts.csv").open() as f:
        table.update({(r["file"],int(r["color"])):r for r in csv.DictReader(f)})
    r=audit(out,table,out,out)
    hashes=json.loads((out/"renders.json").read_text())
    stages=json.loads((out/"step-hashes.json").read_text())
    require(stages["model.ldr"].lower()==hashes["model.ldr"].lower(),"stale stages")
    hashes.update(stages)
    for f in ("reverse.png","plan.png","studio-1920.png"):
        require(hashlib.sha256((out/f).read_bytes()).hexdigest()==hashes[f].lower(),"view mismatch")
    (out/"renders.json").write_text(json.dumps(hashes,indent=2))
    (out/"captions.json").write_text(json.dumps([(name,caption(i,name,g)) for i,(name,g) in enumerate(zip(names,steps,strict=True),1)]))
    (out/"audit.json").write_text(json.dumps(r,indent=2))
    require(r["listed_units"]<r["pieces"] and json.loads((out/"validation.json").read_text())["historical_estimate"] is None,"review sourcing")
    guide.make("refinery-v3")
    reader=guide.PdfReader(target/"assembly.pdf")
    t="\n".join(p.extract_text() for p in reader.pages[1:3])
    keys=[(p,int(c)) for p,c in re.findall(r"(\w+\.dat) / (\d+)",t)]
    require(dict(zip(keys,map(int,re.findall(r"(?m)^(\d+)x$",t)),strict=True))==inventory(steps),"inventory pages")
    package()

def package():
    files="model.ldr plan.png hero.png reverse.png studio-1920.png inventory.csv parts.csv modules.csv steps.csv candidate-costs.csv procurement-review.csv spans.json validation.json audit.json candidate-interfaces.csv renders.json captions.json".split()
    for f in files:shutil.copyfile(out/f,target/f)
    if not Path("REFINERY-V3.md").exists():return
    shutil.copyfile("REFINERY-V3.md",target/"README.md")
    archive=Path("build/refinery-v3.zip")
    with zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED) as z:
        for f in files+["README.md","assembly.pdf"]:z.write(target/f,f)
    with zipfile.ZipFile(archive) as z:require(z.testzip() is None and len(z.namelist())==19,"archive")

if __name__=="__main__":main()
