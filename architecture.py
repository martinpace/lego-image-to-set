"""Version 1 architectural design representation and LDraw construction adapters."""
from dataclasses import replace
from itertools import product
from copy import deepcopy
import hall,radial,engineering as eng

SIDES=("front","right","rear","left")

def check(condition,message):
    if not condition:raise ValueError(message)

def from_features(f):
    """Translate calibrated evidence to editable architectural intent."""
    p=f["selected"]
    if f["family"]=="hall":
        root=dict(kind="hall",width=p["width"],courses=p["courses"],
                  roof=dict(bays=p["bays"]),sides=dict(braces=p["braces"]),front=dict(opening=p["opening"]))
    elif f["family"]=="radial":
        root=dict(kind="tower",courses=p["courses"],roof=dict(crown=p["crown_style"]),
                  front=dict(windows=p["windows"]),wings=dict(zip(SIDES,p["arms"],strict=True)))
    else:raise ValueError("unknown calibration family")
    return dict(version=1,reference=dict(image_sha256=f["image_sha256"],assumptions=f["assumptions"]),
                volumes={"main":root},choices=[],requirements={})

def fields(d,*keys):
    check(type(d)==dict and set(d)==set(keys),"expected fields "+", ".join(keys))

def hall_spec(node):
    fields(node,"kind","width","courses","roof","sides","front")
    fields(node["roof"],"bays")
    fields(node["sides"],"braces")
    fields(node["front"],"opening")
    return hall.Hall(node["width"],node["courses"],node["roof"]["bays"],
                     node["sides"]["braces"],node["front"]["opening"])

def tower(node):
    fields(node,"kind","courses","roof","front","wings")
    fields(node["wings"],*SIDES)
    fields(node["front"],"windows")
    fields(node["roof"],"crown")
    windows=node["front"]["windows"]
    check(type(node["courses"])==int and type(windows)==list and all(type(i)==int for i in windows)
          and windows==sorted(set(windows)),"invalid shaft or window rows")
    arms=[node["wings"][side] for side in SIDES]
    for arm in arms:
        fields(arm,"roof","length","pods","vents")
        check(type(arm["pods"])==list and len(arm["pods"])==2 and all(type(v)==bool for v in arm["pods"]),"pod pair")
        check(type(arm["length"])==type(arm["vents"])==int and arm["vents"]<=arm["length"]//2-int(arm["roof"]=="ramp"),"vent clearance")
    args=node["courses"],node["roof"]["crown"],arms,windows
    try:return radial.compose(*args)
    except ValueError as e:
        if str(e)!="disconnected model":raise
        return radial.compose(*args,tie_noses=True)

def construct(volumes):
    check(type(volumes)==dict and 1<=len(volumes)<=4,"one to four volumes")
    check(all(k.isidentifier() and type(v)==dict for k,v in volumes.items()),"volume names or nodes")
    roots=[k for k,v in volumes.items() if "right_of" not in v]
    check(len(roots)==1,"one root required")
    key=roots[0]
    if volumes[key].get("kind")=="timber":
        from timber import compose
        check(len(volumes)==1,"timber shell requires one root")
        node=volumes[key]
        fields(node,"kind","width","depth","porch_depth","windows","dormer","emblem")
        return compose(**{k:v for k,v in node.items() if k!="kind"})
    if volumes[key].get("kind")=="elevation":
        raise ValueError("interpretation only: unresolved depth and construction strategy")
    if volumes[key].get("kind")=="tower":
        check(len(volumes)==1,"tower accepts wing attachments only")
        data,names=tower(volumes[key])
        return eng.parse(data),[key+" / "+m for m in names]
    # Halls sharing a wall line are joined at the foundation. Retile both
    # sides together so no bottom-course plate seam coincides with a join.
    specs={}
    while True:
        node=volumes[key].copy()
        node.pop("right_of",None)
        check(node.get("kind")=="hall","unknown construction type")
        specs[key]=hall_spec(node)
        children=[k for k,v in volumes.items() if v.get("right_of")==key]
        if not children:break
        check(len(children)==1 and children[0] not in specs,"branching or cyclic join")
        key=children[0]
    check(len(specs)==len(volumes),"unreachable volume")
    groups=[];names=[];x=0
    multiple=len(specs)>1
    for key,h in specs.items():
        check(not multiple or not h.braces,"joined walls require clear sides")
        raw,labels=hall.compose(h)
        for g,label in zip(eng.parse(raw),labels,strict=True):
            moved=[replace(p,x=p.x+x) for p in g if not multiple or label!="Foundation" or p.z>=h.depth]
            if moved:
                groups.append(moved)
                names.append(key+" / "+label)
        x+=h.width
    if multiple:
        base=[]
        for z in range(0,max(h.depth for h in specs.values()),2):
            left=0;start=0;seams=[]
            for h in specs.values():
                if z>=h.depth:
                    if left>start:base.extend(hall.line(start,z,0,left-start,plate=True,avoid=tuple(seams)))
                    start=left+h.width
                    seams=[]
                elif left>start:seams.append(left-start)
                left+=h.width
            if left>start:base.extend(hall.line(start,z,0,left-start,plate=True,avoid=tuple(seams)))
        groups.insert(0,base);names.insert(0,"Shared foundation")
    return groups,names

def variants(spec):
    fields(spec,"version","reference","volumes","choices","requirements")
    check(spec["version"]==1 and type(spec["choices"])==list,"unsupported version or choices")
    choices=spec["choices"]
    count=1;paths=set()
    for choice in choices:
        fields(choice,"path","values","weight")
        path=choice["path"]
        check(type(path)==str and path not in paths,"duplicate or invalid path")
        paths.add(path)
        current=spec["volumes"]
        for k in path.split("."):
            check(type(current)==dict and k in current and k not in ("kind","right_of"),"invalid choice "+path)
            current=current[k]
        values=choice["values"]
        check(type(values)==list and current in values and type(current) in (int,str) and
              all(type(v)==type(current) for v in values) and len(set(values))==len(values),"invalid domain "+path)
        check(type(choice["weight"])==int and choice["weight"]>0,"positive integer weight required")
        count*=len(values)
        check(count<=256,"search exceeds 256 combinations")
    for values in product(*(c["values"] for c in choices)):
        volumes=deepcopy(spec["volumes"])
        penalty=0;changed={}
        for choice,value in zip(choices,values):
            *parents,k=choice["path"].split(".")
            node=volumes
            for part in parents:node=node[part]
            if node[k]!=value:
                domain=choice["values"]
                penalty+=choice["weight"]*abs(domain.index(node[k])-domain.index(value))
                changed[choice["path"]]=value
                node[k]=value
        yield volumes,penalty,changed
