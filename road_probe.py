from vehicle_study import *
from connectors import Port
pairs=[(a,b) for b in ("55978","44309") for a in ("56145","54087")]
def fixture():
    steps=[]
    for i,(rim,tire) in enumerate(pairs):
        steps.append([Pose(p+".dat",c,(0,0,-200-i*160)) for p,c in [(rim,G),(tire,256)]])
    for i in range(18):
        z=80*i
        shaft=Pose("3708.dat",B,(0,-22,z))
        steps.append([Pose("3700.dat",B,(x,-32,z),tuple(rotation((0,1,0),90).flat)) for x in (-50,50)]
                     +[Port("axle",shaft.origin,X).turn(shaft,5*i)])
    return encode(steps)
if __name__=="__main__":
    path=Path("build/vehicle/road")
    path.mkdir(exist_ok=True)
    (path/"pairs.ldr").write_bytes(fixture())
