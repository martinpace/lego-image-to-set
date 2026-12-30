"""Bounded edits for the compact ranch. Preserve the original recipe and input files."""
from collections import defaultdict
from dataclasses import replace
from copy import deepcopy
from engineering import Placement,encode,parse,validate
from spans import analyze
from timber import compose
from scene import require


def shell(drop=0,recess=False,light=False,windows=0):
    require(drop in (0,3,6),"unsupported header height")
    require(windows in (0,1,2),"unsupported glazing shift")
    steps,names=compose(depth=16)
    groups=defaultdict(list)
    for group,name in zip(steps,names,strict=True):
        for p in group:
            if (windows and name=="Timber wall" and p.z in (6,7) and
                    (p.x==-15 or 8<=p.x<16) and 10<=p.level<=19):
                if p.level==19:
                    for level in (*range(10,10+windows),*range(19+windows,22)):
                        for z in ((6,7) if p.x==-15 else (6,)):
                            groups[level,name].append(Placement("3023b" if p.x==-15 else "3034",70,p.x,z,level))
                    continue
                p=replace(p,level=p.level+windows)
            if name=="Main roof" and p.level>=38-drop and p.level<38 and 0<=p.z<8 and -10<=p.x<10:
                continue
            if name=="Porch":
                if p.level>=28:
                    p=replace(p,level=p.level-drop)
                elif p.part=="3003":
                    if p.level>=28-drop:
                        continue
                    if light:
                        p=replace(p,color=28)
            if name in ("Entry gable","Horn pair"):
                if recess and p.z==14 and p.level in (41,44,47,50) and p.part!="3039":
                    # Keep the king post. Bridge above two recessed bays with one 2x8.
                    if p.level==50 or p.x!=-1:
                        continue
                p=replace(p,level=p.level-drop)
            groups[p.level,name].append(p)
    if recess:
        for i,part in enumerate(("3001","3002","3003"),1):
            y=38+3*i-drop
            for x in (-8+i,3):
                groups[y,"Entry gable"].append(Placement(part,70,x,14,y))
        groups[50-drop,"Entry gable"].append(Placement("3007",70,-4,14,50-drop))
    return [ps[i:i+16] for key,ps in sorted(groups.items()) for i in range(0,len(ps),16)]


def host(state):
    steps=shell(state["drop"],state["recess"],state["light"],state["windows"])
    data=encode("Timber ranch / 40",steps)
    require(parse(data)==steps,"round trip")
    info=validate(steps)
    stats=analyze(steps)
    require(stats["max_bridge"]<=8,"span exceeds baseline")
    return data,dict(bridge=stats["max_bridge"],partial=stats["partial_count"],
                     connected=info["components"].index(1)+1,host_pieces=info["pieces"])


def layout(original,state):
    plan=deepcopy(original)
    casks,gear,horse=plan["modules"]
    casks["target"][0]+=state["casks"]
    horse["target"][0]+=state["horse"]
    if state["lamp"]:
        gear["content"][1][0]="raised-lamp"
        gear["content"][1][2]=.5
        gear["content"][0][2]=3
    return plan
