"""Separate rim/tire catalog pairs and a rotating axle against both bearings."""
from pathlib import Path
from vehicle import *


def build():
    rows=[]
    h=vehicle(24,["vision slit","roof station","rear detail"])
    linear,_=running_gear(h,[5,19])
    for i,(a,b) in enumerate([("56145","55976"),("56145","61481"),("56145","44309"),("4266","2857"),("4266","4267")]):
        rows.extend([Pose(a+".dat",D,(200*i,0,0)),Pose(b+".dat",256,(200*i,0,0))])
    for i in range(18):
        delta=(0,0,200+80*i)
        rows.extend(p.move(delta) for p in h.bearings if p.origin[2]==100)
        axle=linear[0]
        rows.append(Port("axle",axle.origin,X).turn(axle,i*5).move(delta))
    out=Path("build/vehicle/probes")
    out.mkdir(parents=True,exist_ok=True)
    (out/"pairs.ldr").write_text("0 Axle and rim probes\n"+"\n".join(p.line() for p in rows)+"\n")


if __name__=="__main__":
    build()
