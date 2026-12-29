"""Offline checks, illustrated manual and release bundle for the second refinery."""
import hashlib,json,csv,zipfile,shutil,re
from pathlib import Path
from refinery_v2 import out,design,build
from audit_v3 import audit,catalog,require
from engineering import inventory,parse
import guide

target=Path("output/refinery-v2")
def caption(n,name,g):
    y=g[0].level
    if name=="Footings":
        if y==0:return "Keep the longest ramp toward you. Align the loose bricks on the grid until step 11."
        if y==3:return "Cross the lower joints. Check the spacing at all four ramp ends before pressing down."
        return "Work across the center, keeping the cut corners clear."
    if name.startswith("Ramp"):
        return {3:"Face the low slope edges away from the center. Keep the high studs toward the tower.",
                6:"Slope the long edges outward. Follow the stud markings for each nose and shoulder.",
                9:"Cover the low nose studs with smooth trim. The next slopes rise toward the core.",
                12:"Set grilles across the centerline. Leave the edge tiles flush with the slope tops."}[y]
    if name=="Reactor collar":
        return "Fit the trim along the upper edge of the slopes." if y==18 else "Keep the stepped corners clear and point the high edges of slopes inward."
    if name.startswith("Separator"):
        return {6:"Build the dark blue band on the pod footprint. Align the short bricks at the ends.",
                9:"Tie the lower band together. Check the position of the pipe support against the central collar.",
                12:"Continue the blue casing. Keep the two inner support blocks level with the pod.",
                15:"Bridge the gap with two long plates. Press only at the ends. Slope the outer cap away.",
                16:"Fit the two facing pairs of clips. Leave the adjacent studs exposed.",
                18:"Seat the sand blue tiles beside the long cap plate.",
                19:"Alternate the two silver ends with a dark pair in the middle."}[y]
    if name=="Face trim":
        return "Press onto the forward studs of the front and right pods." if n==46 else "Fit both bars of trim into the recessed front of the shaft."
    if name=="Return pipes":return "Align each bar over two clips. Press evenly at both clips and stop if resistance is high."
    if name=="Stack":
        if y==42:return "Cap the four exposed corners around the recessed vent."
        return "Keep each grooved panel facing outward. Tie the recessed corners into the adjacent ribs."
    if y==42:return "Span the stack with the shorter plates at front and rear. Press only over the supported rows."
    if y==46:return "The eight fins rise toward the outside. Match the row of high studs to the plan."
    return "Build around the center vent and leave the raised pairs exposed for the fin caps."

def main():
    build()
    steps,names=design()
    r=audit(out,catalog(),out,out)
    hashes=json.loads((out/"renders.json").read_text())
    stages=json.loads((out/"step-hashes.json").read_text())
    require(stages["model.ldr"].lower()==hashes["model.ldr"].lower(),"stale stages")
    hashes.update(stages)
    for f in ("reverse.png","plan.png","studio-1920.png"):
        require(hashlib.sha256((out/f).read_bytes()).hexdigest()==hashes[f].lower(),"view mismatch")
    (out/"renders.json").write_text(json.dumps(hashes,indent=2))
    (out/"captions.json").write_text(json.dumps([(name,caption(i,name,g)) for i,(name,g) in enumerate(zip(names,steps,strict=True),1)]))
    (out/"audit.json").write_text(json.dumps(r,indent=2))
    quote=json.loads((out/"validation.json").read_text())["historical_estimate"]
    require(quote["subtotal_cents"]==r["listed_cents"] and sum(x["quantity"] for x in quote["lines"])==r["pieces"],"cost mismatch")
    with (out/"draft.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,["elementId","quantity"])
        writer.writeheader()
        writer.writerows(quote["lines"])
    guide.make("refinery-v2")
    reader=guide.PdfReader(target/"assembly.pdf")
    t="\n".join(p.extract_text() for p in reader.pages[1:3])
    keys=[(p,int(c)) for p,c in re.findall(r"(\w+\.dat) / (\d+)",t)]
    require(dict(zip(keys,map(int,re.findall(r"(?m)^(\d+)x$",t)),strict=True))==inventory(steps),"inventory pages")
    files="model.ldr plan.png hero.png reverse.png studio-1920.png inventory.csv parts.csv modules.csv steps.csv candidate-costs.csv draft.csv spans.json validation.json audit.json candidate-interfaces.csv renders.json captions.json".split()
    for f in files:shutil.copyfile(out/f,target/f)
    if not Path("REFINERY-V2.md").exists():return
    shutil.copyfile("REFINERY-V2.md",target/"README.md")
    archive=Path("build/refinery-v2.zip")
    with zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED) as z:
        for f in files+["README.md","assembly.pdf"]:z.write(target/f,f)
    with zipfile.ZipFile(archive) as z:require(z.testzip() is None and len(z.namelist())==19,"archive")

if __name__=="__main__":main()
