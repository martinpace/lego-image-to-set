"""Build isolated local joint studies from the pinned ranch revision."""
import json
import numpy as np
from pathlib import Path
from connectors import Pose,Port,X,Y,Z,I,rotation,check,mate
from scene import digest,require

REV="d0e65780cf4e639f0a79c82dff4b072992843c4bd06e202715f8bae4edd4bb8e"
FEET=[(-10,57,-26),(10,57,54),(-10,57,13.8)]


def mounts(base,horse,seat,pads,spacers,reverse):
    parts=[base]
    if pads:
        for index,(x,z) in enumerate([(-10,-26),(10,54),(-10,14)]):
            file="3070b.dat" if pads==2 and index==2 else "3024.dat"
            parts.append(Pose(file,19,tuple(horse.point((x,49,z)))))
        horse=horse.move((0,-8,0))
    parts.append(horse)
    for i in range(spacers):
        parts.append(Pose("3023b.dat",70,tuple(horse.point((0,-8*(i+1),0)))))
    seat=seat.move((0,-8*(int(bool(pads))+spacers),0))
    if reverse:
        seat=Port("socket",seat.origin,Y).turn(seat,180)
    return parts+[seat]


def interfaces(parts):
    base=parts[0]
    i=next(i for i,p in enumerate(parts) if p.file=="10509p02.dat")
    horse=parts[i]
    studs=[Port("stud",(x,0,z),Y).world(base) for x in range(-90,100,20) for z in range(-50,60,20)]
    def match(top,port,tol=.01):
        return min((check(s,port,tol) for s in top),key=lambda m:m["lateral"]+abs(m["axial"]))
    found=[]
    if i>1:
        for p in parts[1:i]:
            found.append(match(studs,Port("socket",(0,8,0),Y).world(p)))
        studs=[Port("stud",(0,0,0),Y).world(p) for p in parts[1:i] if p.file=="3024.dat"]
    for foot in FEET:
        if foot==FEET[-1] and parts[i-1].file=="3070b.dat":
            delta=parts[i-1].point((0,0,0))-horse.point(foot)
            found.append(dict(mode="rest only",aligned=bool(abs(delta[1])<.01 and max(abs(delta))<1),
                              axial=float(delta[1]),lateral=float(np.linalg.norm(delta))))
            continue
        found.append(match(studs,Port("socket",foot,Y).world(horse),.21))
    for a,b in zip(parts[i:],parts[i+1:]):
        studs=[Port("stud",(x,0,0),Y).world(a) for x in (-10,10)]
        for x in (-10,10):
            found.append(match(studs,Port("socket",(x,8,0),Y).world(b)))
    return found


def fixtures(rows):
    plate,horse,seat=rows[-7:-4]
    for pad in (0,1,2):
        for spacers in (0,1,2):
            for reverse in (False,True):
                parts=mounts(plate,horse,seat,pad,spacers,reverse)
                yield f"horse-{pad}-{spacers}-{int(reverse)}",0,parts,interfaces(parts)
    final=mounts(plate,horse,seat,2,1,False)
    for lift in (24,16,8,4,2,1):
        for idx,label in [(4,"place-horse"),(5,"place-spacer"),(6,"place-saddle")]:
            yield label,lift,final[:idx]+[final[idx].move((0,-lift,0))],[]
    holder=next(p for p in rows if p.file=="4488.dat")
    wheel=next(p for p in rows if p.file=="4489a.dat")
    fixed=Port("wheel-pin",(22,5,0),X).world(holder)
    hub=Port("wheel-hub",(0,0,8),(0,0,-1))
    # Full equipment module with the rotating member last.
    stand=[p for p in rows[-24:-7] if p!=wheel]
    for angle in range(0,360,5):
        rotor=fixed.turn(wheel,angle)
        yield "wheel",angle,stand+[rotor],[check(fixed,hub.world(rotor))]
    blank=Pose("4275b.dat",71,(0,0,0))
    for name,a,b,port,guest,matrix,angles in [
        ("hinge",blank,Pose("4276b.dat",72,(0,0,0)),Port("three-finger",(30,4,0),Z),
         Port("two-finger",(30,4,0),(0,0,-1)),rotation(Y,180),range(-120,121,10)),
        ("axle",Pose("3700.dat",71,(0,0,0)),Pose("3705.dat",0,(0,0,0)),
         Port("round-bore",(0,10,0),Z),Port("axle",(0,0,0),X),rotation(Y,-90),range(0,90,5)),
        ("clip",Pose("4085c.dat",71,(0,0,0)),Pose("30374.dat",72,(0,0,0)),
         Port("clip",(0,4,-20),Y),Port("bar",(0,40,0),Y),I,range(0,90,5))]:
        b=mate(a,port,b,guest,matrix)
        axis=port.world(a)
        for angle in angles:
            moved=axis.turn(b,angle)
            yield name,angle,[a,moved],[check(axis,guest.world(moved))]
    # A deliberate off-axis intrusion tests both the frame and mesh screens.
    yield "blocked-wheel",0,[holder,wheel.move((0,3,0))],[check(fixed,hub.world(wheel.move((0,3,0))))]


def build(source):
    data=source.read_bytes()
    require(digest(data)==REV,"wrong ranch revision")
    rows=[Pose.parse(l) for l in data.decode().splitlines() if l.startswith("1 ")]
    groups=[]
    lines=["0 Joint probes"]
    for i,(name,angle,parts,checks) in enumerate(fixtures(rows)):
        offset=[(i%13)*360,0,(i//13)*360]
        shift=[x-y for x,y in zip(offset,parts[0].origin)]
        group=[p.move(shift).line() for p in parts]
        groups.append(dict(name=name,angle=angle,start=len(lines)-1,count=len(group),checks=checks,shift=shift))
        lines.extend(group)
    model=("\n".join(lines)+"\n").encode()
    meta=dict(source=REV,sha256=digest(model),groups=groups)
    raw=json.dumps(meta,indent=2).encode()
    out=Path("build/mechanics")/digest(raw)[:16]
    out.mkdir(parents=True,exist_ok=True)
    (out/"probes.ldr").write_bytes(model)
    (out/"frames.json").write_bytes(raw)
    print(out,len(groups))
    return out
