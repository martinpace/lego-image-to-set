"""Keep strict mesh evidence separate from nominal interface diagnostics."""
from collections import Counter
from pathlib import Path
from csv import DictReader
import json
import numpy as np
from mechanisms import REV,fixtures,Pose
from scene import digest,require


def read(path):
    with path.open(encoding="utf-8-sig") as f:
        return list(DictReader(f))


def band(point,center,axis,radius,span):
    """Witness in a nominal cylindrical contact zone, never a collision exemption."""
    delta=np.subtract(point,center)
    distance=np.linalg.norm(np.delete(delta,axis))
    return bool(radius*np.cos(np.pi/16)-.01<=distance<=radius+.01 and
                span[0]<=delta[axis]<=span[1])


def study(root,source):
    meta=json.loads((root/"frames.json").read_bytes())
    hashes=json.loads((root/"scan.json").read_bytes())
    require(digest(source.read_bytes())==meta["source"]==REV,"source mismatch")
    for name in ("probes.ldr","frames.json","probes.obj","mesh-points.csv","mesh-pairs.csv","mesh-bounds.csv"):
        require(digest((root/name).read_bytes())==hashes[name].lower(),"stale "+name)
    model=source.read_text().splitlines()
    rows=[Pose.parse(l) for l in model if l.startswith("1 ")]
    probes=(root/"probes.ldr").read_text().splitlines()[1:]
    items=[]
    index=[]
    solutions=[]
    for g,(name,angle,parts,checks) in zip(meta["groups"],fixtures(rows),strict=True):
        require((g["name"],g["angle"],g["start"],g["count"])==(name,angle,len(index),len(parts)),"group")
        require(probes[len(index):len(index)+len(parts)]==[p.move(g["shift"]).line() for p in parts],"pose mismatch")
        item=dict(name=name,sample=angle,aligned=all(v["aligned"] for v in checks) if checks else None,
                  crossings=0,in_band=0,other=0)
        items.append(item)
        index.extend([(item,g,parts)]*len(parts))
        if name.startswith("horse-") and item["aligned"]:
            solutions.append((item,parts))
    require(len(index)==len(probes)==len(read(root/"mesh-bounds.csv")),"mesh order")
    hits=Counter()
    for r in read(root/"mesh-points.csv"):
        i,j=int(r["group_a"]),int(r["group_b"])
        hits[i,j]+=1
        item,g,parts=index[i]
        require(item is index[j][0],"probe interference")
        point=np.subtract([float(r[k]) for k in "xyz"],g["shift"])
        name=item["name"]
        inside=False
        if name=="wheel" and parts[j-g["start"]].file=="4488.dat" and parts[i-g["start"]].file=="4489a.dat":
            inside=band(point,parts[j-g["start"]].point((22,5,0)),2,4,(0,11))
        if name=="axle":
            inside=band(point,(0,10,0),2,6,(-10,10))
        if name=="clip":
            inside=band(point,(0,4,-20),1,4,(-4,4))
        item["crossings"]+=1
        item["in_band" if inside else "other"]+=1
    pairs=Counter({(int(r["group_a"]),int(r["group_b"])):int(r["crossings"]) for r in read(root/"mesh-pairs.csv")})
    require(hits==pairs,"witness count mismatch")
    require(items[-1]["name"]=="blocked-wheel" and not items[-1]["aligned"] and items[-1]["crossings"],"negative control")
    require(not any(t["crossings"] for t in items if t["name"].startswith("place-")),"insertion flag")
    clear=[(item,parts) for item,parts in solutions if not item["crossings"]]
    require(clear,"no screened mount")
    selected,parts=min(clear,key=lambda pair:len(pair[1]))
    require(selected["name"]=="horse-2-1-0","repeat insertion probes for changed choice")
    replacement=[p.line() for p in parts]+model[-4:]
    scene=model[:-7]+replacement
    (root/"model.ldr").write_bytes(("\n".join(scene)+"\n").encode())
    (root/"mount.ldr").write_text("0 Display module\n"+"\n".join(replacement)+"\n")
    result=dict(source=REV,selected=selected["name"],model=digest((root/"model.ldr").read_bytes()),
                mount=digest((root/"mount.ldr").read_bytes()),samples=items)
    (root/"motion.json").write_text(json.dumps(result,indent=2))
    for k in ("wheel","hinge","axle","clip"):
        group=[t for t in items if t["name"]==k]
        print(k,len(group),"flagged",sum(bool(t["crossings"]) for t in group),"outside band",sum(t["other"] for t in group))
    return result
