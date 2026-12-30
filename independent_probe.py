"""Export one independent bearing cartridge in 18 indexed positions."""
from vehicle_study import Path,Pose,encode,X
from connectors import Port

def sweep(study):
    parts=[Pose.parse(s) for s in (study/"gear.ldr").read_text().splitlines() if s.startswith("1 ")]
    unit=[next(p for p in parts if p.origin[0]==x and p.origin[2]==100) for x in (50,70,88,29,91)]
    axis=Port("axle",unit[2].origin,X)
    steps=[]
    for i in range(18):
        group=unit[:2]+[axis.turn(p,5*i) for p in unit[2:]]
        steps.append([p.move((0,0,80*i)) for p in group])
    return encode(steps)

if __name__=="__main__":
    out=Path("build/vehicle/independent")
    out.mkdir(exist_ok=True)
    (out/"pairs.ldr").write_bytes(sweep(out.parent/"665a37396bc928eb"))
