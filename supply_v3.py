"""Rebuild the procurement study from the immutable v3 model."""
from pathlib import Path
import csv, json, hashlib
from engineering import Placement, parse, encode, export
from barracks_v3 import design

root=Path("output/barracks-v3-review")
base=Path("output/barracks-v3")
pin="ddfb8e98a7a921616fb47641b620af2127866d6a149b728fe5f05b795a746790"
source=Path("barracks-us-20261228.csv")

def revise(steps):
    revised=[]
    for step in steps:
        group=[]
        for p in step:
            if p.part=="92280":
                group.append(Placement("44861",0,p.x,p.z,p.level,p.turn))
            elif p.key==("3003.dat",379):
                if p.z==28:
                    group.append(Placement("3001",379,p.x,28,p.level,1))
                elif p.z==32:
                    group.extend(Placement("3004",379,p.x,z,p.level) for z in (32,33))
                elif p.z!=30:
                    raise ValueError("unexpected pier")
            else:
                group.append(p)
        def footprint(parts):
            return sorted((p.level,p.size[2],c,p.color) for p in parts for c in p.cells())
        if footprint(step)!=footprint(group):raise ValueError("changed coverage")
        revised.append(group)
    return revised

def prepare():
    raw=design()[0]
    if hashlib.sha256(raw).hexdigest()!=pin or raw!=(base/"model.ldr").read_bytes():
        raise ValueError("wrong baseline")
    data=encode("Brenodi barracks / 03P",revise(parse(raw)))
    with source.open(newline="") as f:
        offers=[r for r in csv.DictReader(f) if r["state"]=="pick"]
    result=export(data,root,prices=offers,snapshot=source.name)
    (root/"model.ldr").write_bytes(data)
    print(result["pieces"],len(result["partial_support"]),result["sha256"])

if __name__=="__main__": prepare()
