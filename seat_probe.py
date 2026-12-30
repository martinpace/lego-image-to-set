from vehicle_study import *
out=Path("build/vehicle/seat")
out.mkdir(exist_ok=True)
pairs=[]
for i,file in enumerate(["73200b-f2.dat","73200-f2.dat"]):
    for j in range(5):
        x=100*(5*i+j)
        pairs.extend([Pose("4079.dat",0,(x,-48,300)),Pose(file,0,(x,-68.75,287+j*.5))])
(out/"pairs.ldr").write_bytes(encode([pairs]))
