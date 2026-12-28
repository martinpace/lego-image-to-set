"""03PS internal shear walls and bonded deck."""
import json,csv
from pathlib import Path
from supply_v3 import design,revise,parse,encode,Placement as P,source,root
from engineering import export,validate
name="barracks-3ps"
work=Path("build/pipeline")/name

def model():
    raw,tips=design()
    steps=revise(parse(raw))
    if steps!=parse((root/"model.ldr").read_bytes()):raise ValueError("03P mismatch")
    for i,n in enumerate([11,22,29,36,43,50,57,62,69,72]):
        z=2
        # Meet deck joints at x16 and x24. Offset alternate courses four studs.
        for part in (["3001","3007","3007","3001"] if i%2 else ["3007"]*3):
            for x in (15,23):
                p=P(part,72,x,z,2+3*i,1)
                steps[n-1].append(p)
            z+=p.size[1]
        tips[n-1]=("Internal walls  /  "+str(i+1),"Build the bulkheads and three parallel walls. Leave two empty columns on either side of the spine.")
    for i in (74,75):
        z=2+12*(i-74)
        keep=[p for p in steps[i] if not 2<=p.z<26]
        steps[i]=keep+[P("3028",71,x,z,32,1) for x in (10,24)]+[P("3035",72,16,j,32) for j in range(z,z+12,4)]
        tips[i]=("Rear deck" if i==74 else "Forward deck","Seat the large plates lengthwise. Bridge the center with three dark plates. Press over walls only.")
    tips[11]=("Portal piers  /  1","Set the long blue bricks front to back. Fit two short blue bricks across each front end.")
    return encode("Brenodi barracks / 03PS",steps),tips

if __name__=="__main__":
    data,tips=model()
    with source.open() as f:r=export(data,work,[x for x in csv.DictReader(f) if x["state"]=="pick"],source.name)
    print(r["pieces"],len(r["partial_support"]),r["historical_estimate"]["subtotal_cents"])
    (work/"model.ldr").write_bytes(data)
    (work/"captions.json").write_text(json.dumps(tips))
