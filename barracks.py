"""Brenodi barracks study. Builder faces the entry at positive Z."""
from engineering import Placement,encode
D,L,B,K=72,71,272,0

def design():
    steps=[]
    tips=[]
    def stage(title,hint):
        steps.append([])
        tips.append((title,hint))
    def put(part,c,x,z,h,r=0):
        steps[-1].append(Placement(str(part),c,x,z,h,r))
    stage("Service apron","Lay two rows of four plates on a flat table. Keep them aligned through step 3.")
    for z in (0,12):
        for x in (0,6,12,18):put(3028,D,x,z,0,1)
    stage("Footings","Cross the plate seams with the long bricks. Keep the front six rows clear.")
    for x in (3,5,17,19):
        for z,p in [(0,2456),(6,3001),(10,3007)]:put(p,D,x,z,1,1)
    def shell(y):
        put(3006,K,7,0,y)
        for x in (7,15):
            for z in (2,8):put(2456,D,x,z,y,1)
            put(3002,D,x if x==7 else 14,14,y)
        put(3001,K,10,14,y)
        for x in (7,14):put(3002,L if y==1 else D,x,16,y)
        # A transverse spine supports the long roof plates.
        put(2456,D,9,8,y)
        put(2456,D,11,2,y,1)
        put(3001,D,11,10,y,1)
    stage("Hall foundation","Join the center seam with the rear beam and spine. Keep the black entrance recessed.")
    shell(1)
    stage("Apron ties","Mark the outer edges and bridge the center seam just below the staircase.")
    for x in (0,22):put(3020,D,x,18,1,1)
    put(3020,D,10,22,1)
    def slopes(i):
        stage(["Lower skirts","Middle skirts","Upper skirts"][i],
              "Face the low edges outward. Align the light stripes from front to back.")
        for x,r in [(2*i,3),(21-2*i,1)]:
            for z in range(0,18,2):put(3298,L if z%4==0 else D,x,z,1+3*i,r)
    slopes(0)
    stage("Stair landing","Center the steps on the black doorway. Each tread is two studs deep.")
    put(3032,L,10,16,1,1)
    stage("Middle tread","Leave two rows visible at the front.")
    put(3031,L,10,16,2)
    stage("Top tread","Align the back edge with the doorway.")
    put(3020,L,10,16,3)
    stage("Second wall course","Build both inner walls, then the front pillars and recessed door.")
    for x in (5,17):
        for z,p in [(0,2456),(6,3007),(14,3001)]:put(p,D,x,z,4,1)
    stage("Door recess","Continue the center support and leave the stairs clear.")
    shell(4)
    slopes(1)
    stage("Third wall course","Match the course below. Keep the roof support across the center.")
    shell(7)
    slopes(2)
    stage("Upper hall","Overlap the high rows of the slopes. Recess the black door by two studs.")
    def upper(y):
        for x in (6,16):
            for z in (2,8):put(2456,D,x,z,y,1)
            put(3001,D,x,14,y,1)
        for x in (6,12):put(2456,D,x,0,y)
        put(2456,D,9,8,y)
        put(2456,D,11,2,y,1)
        put(3001,D,11,10,y,1)
    upper(10)
    for x in (8,14):put(3003,L,x,16,10)
    put(3001,K,10,14,10)
    stage("Entry lintel","Bridge the doorway with the long light brick. Keep its ends level.")
    upper(13)
    put(3007,L,8,16,13)
    stage("Roof deck","Span the hall from side to side. Seat the ends directly above the walls.")
    for z in range(0,18,2):put(2445,D,6,z,16)
    stage("Raised frames","Run the five dark crossbars across the roof. Leave two rows between bars.")
    for z in range(0,18,4):put(3832,D,7,z,17)
    stage("Skylight strips","Fit the smooth tiles in pairs. Run their long edges from left to right.")
    for z in (2,6,10,14):
        for dz in (0,1):
            put(6636,L,7,z+dz,17)
            put(2431,L,13,z+dz,17)
    stage("Roof rails","Tie the ends of the deck together with three smooth tiles along each side.")
    for x in (6,17):
        for z in (0,6,12):put(6636,D,x,z,17,1)

    for x,z,num in [(5,19,1),(16,18,2)]:
        for j in range(num):
            y=1+5*j
            stage("Cargo on the "+("left" if x==5 else "right"),"Start this crate with a black plate. Check the location against the plan.")
            put(3020,K,x,z,y)
            stage("Crate body","Seat the dark blue brick directly on its black plate.")
            put(3001,B,x,z,y+1)
            stage("Crate rim","Cover the blue brick with a dark gray plate.")
            put(3020,D,x,z,y+4)
        stage("Cargo lid","Cover the plate with two square tiles.")
        for u in (x,x+2):put("3068b",D,u,z,1+5*num)
    return encode("Brenodi barracks",steps),tips



