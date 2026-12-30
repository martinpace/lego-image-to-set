"""Rigid LDraw frames, keyed interfaces and sampled joint motion. Units are LDU."""
from dataclasses import dataclass, replace
import numpy as np

I=(1,0,0,0,1,0,0,0,1)
X,Y,Z=(1,0,0),(0,1,0),(0,0,1)


def unit(v):
    v=np.array(v,float)
    if v.shape!=(3,) or not np.isfinite(v).all() or not np.linalg.norm(v):
        raise ValueError("invalid axis")
    return v/np.linalg.norm(v)


def rotation(axis,angle):
    a,b,c=unit(axis)
    k=np.array([[0,-c,b],[c,0,-a],[-b,a,0]])
    theta=np.deg2rad(angle)
    return np.eye(3)+np.sin(theta)*k+(1-np.cos(theta))*(k@k)


@dataclass(frozen=True)
class Pose:
    file:str
    color:int
    origin:tuple
    matrix:tuple=I

    @classmethod
    def parse(cls,line):
        r=line.split()
        if len(r)!=15 or r[0]!="1":
            raise ValueError("expected LDraw part")
        return cls(r[-1],int(r[1]),tuple(map(float,r[2:5])),tuple(map(float,r[5:14])))

    def __post_init__(self):
        if not (np.isfinite(self.origin).all() and len(self.origin)==3 and
                np.allclose(self.R.T@self.R,np.eye(3),atol=1e-5) and np.linalg.det(self.R)>0):
            raise ValueError("expected proper rigid transform")

    @property
    def R(self):
        return np.asarray(self.matrix).reshape(3,3)

    def point(self,p):
        return self.R@p+self.origin

    def move(self,offset):
        return replace(self,origin=tuple(np.add(self.origin,offset)))

    def line(self):
        coords=" ".join(f"{v:.8g}" if abs(v)>1e-9 else "0" for v in (*self.origin,*self.matrix))
        return f"1 {self.color} {coords} {self.file}"


@dataclass(frozen=True)
class Port:
    kind:str
    center:tuple
    axis:tuple

    def world(self,part):
        return Port(self.kind,tuple(part.point(self.center)),tuple(unit(part.R@self.axis)))

    def turn(self,part,degrees):
        r=rotation(self.axis,degrees)
        t=r@(np.subtract(part.origin,self.center))+self.center
        return replace(part,origin=tuple(t),matrix=tuple((r@part.R).flat))


# Each frame uses the same directed reference axis on both sides of the joint.
PAIRS={("stud","socket"):"fixed",("wheel-pin","wheel-hub"):"spin",
       ("three-finger","two-finger"):"hinge",("round-bore","axle"):"spin/slide",
       ("clip","bar"):"pivot/slide"}


def check(a,b,tolerance=.01):
    if not np.isfinite(tolerance) or tolerance<0:
        raise ValueError("invalid tolerance")
    axis=unit(a.axis)
    v=np.subtract(b.center,a.center)
    axial=float(v@axis)
    lateral=float(np.linalg.norm(v-axial*axis))
    angle=float(np.rad2deg(np.arccos(np.clip(axis@unit(b.axis),-1,1))))
    mode=PAIRS.get((a.kind,b.kind))
    return dict(mode=mode,lateral=lateral,axial=axial,degrees=angle,
                aligned=bool(mode and lateral<=tolerance and abs(axial)<=tolerance and angle<.01))


def mate(parent,host,child,guest,matrix):
    """Solve translation at a specified proper orientation. Never stretch to fit."""
    a=host.world(parent)
    part=replace(child,matrix=tuple(np.asarray(matrix).flatten()))
    part=replace(part,origin=tuple(a.center-part.R@guest.center))
    if not check(a,guest.world(part))["aligned"]:
        raise ValueError("incompatible or reversed joint")
    return part
