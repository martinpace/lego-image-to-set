"""Brenodi garrison, revision 2. Stud coordinates run left to right and rear to front."""
from engineering import Placement, encode

BLACK, LIGHT, STEEL, BLUE, SAND = 0,71,72,272,379
stations=range(0,33,8)
bays=range(2,33,8)

def design():
    steps,notes=[],[]
    def stage(title,note):
        steps.append([])
        notes.append((title,note))
    deck=0
    def add(part,color,x,z,y,r=0):
        steps[-1].append(Placement(str(part),color,x,z,y+deck,r))
    def pair(part,color,x,z,y,width,r=0):
        add(part,color,x,z,y,r)
        add(part,color,40-x-width,z,y,r)

    stage("Five outrigger rows","Leave six empty rows between the cross strips. Keep everything flat during the foundation steps.")
    for z in stations:
        pair(2445,STEEL,0,z,0,12)
        pair(3034,STEEL,12,z,0,8)
    stage("Deck infill","Alternate the wide and narrow floor plates. The two wider front plates form the loading apron.")
    for i,z in enumerate(bays):
        add(3028,STEEL,10 if i%2==0 else 18,z,0)
        add(3036,STEEL,22 if i%2==0 else 10,z,0)
    pair(3028,STEEL,8,34,0,12)
    stage("Lock the center","Three columns cross the joints below. Start with the center column, then the two outer columns.")
    for x in (18,10,26):
        for z in range(0,40,8):add(3035,STEEL,x,z,1,1)
    stage("Stagger the joints","Place the short squares at the ends. Run four long plates between them on each side.")
    for x in (14,22):
        for z in (0,36):add(3031,STEEL,x,z,1)
        for z in (4,12,20,28):add(3035,STEEL,x,z,1,1)
    stage("Outrigger soles","Cover the ten projecting feet. Fill the two short gaps along the edges of the apron.")
    for z in stations:pair(3832,STEEL,0,z,1,10)
    pair(3795,STEEL,8,34,1,2,1)
    deck=1

    def wings(i):
        y=1+3*i
        end=10 if i%2 else 12
        remaining=end-i-2
        lengths={1:[1],2:[2],3:[3],4:[4],5:[3,2],6:[6],7:[4,3],8:[8],10:[10]}
        if remaining not in lengths:raise ValueError(remaining)
        for side in range(2):
            stage(("Left" if side==0 else "Right")+f" braces  /  {i+1}",
                  "Repeat at all five stations. The studded edge of each slope faces the hall.")
            for z in stations:
                add(3039,LIGHT,i if not side else 38-i,z,y,3 if not side else 1)
                x=i+2
                for n in lengths[remaining]:
                    part={1:3004,2:3003,3:3002,4:3001,6:2456,8:3007,10:3006}[n]
                    color=BLACK if n==10 else STEEL
                    add(part,color,x if not side else 40-x-n,z,y,1 if n==1 else 0)
                    x+=n

    def sides(i):
        y=1+i*3
        stage(f"Side walls  /  {i+1}","Run the bricks lengthwise. Tie the braces to the hall wherever the long bricks cross a seam.")
        if i%2:
            for z,n in [(0,4),(4,8),(12,8),(20,8),(28,6)]:
                pair({4:3001,6:2456,8:3007}[n],STEEL,10,z,y,2,1)
        else:
            for z in bays:pair(2456,STEEL,10,z,y,2,1)

    def core(i):
        y=1+i*3
        stage(f"Spine and bulkheads  /  {i+1}","Build the rear wall, center support and recessed inner wall. Keep the vestibule clear.")
        for z in (2,10,18):add(3007,STEEL,19,z,y,1)
        for z in (0,26):
            color=BLACK if z==26 else STEEL
            if i==9 and z==26:
                pair(3001,BLACK,12,z,y,4)
                pair(3002,BLACK,16,z,y,3)
            elif i%2:
                for x,n in [(12,4),(16,8),(24,4)]:add(3001 if n==4 else 3007,color,x,z,y)
            else:
                pair(3007,color,12,z,y,8)
        if i<8:
            hint="Keep the center post on the front edge of the landing. Align the jambs with the stair edges."
            if not i:hint="Frame the landing. Keep twelve studs clear between the piers."
            if 2<=i<=6:hint="Face the vertical grooves toward you. The plain 1 x 2 bricks sit behind the grilles."
            stage(f"Portal piers  /  {i+1}",hint)
            for z in (28,30,32):
                if z==32 and 2<=i<=6:
                    pair(3004,STEEL,12,z,y,2)
                    pair(2877,LIGHT,12,z+1,y,2)
                else:
                    pair(3003,LIGHT if z==32 and i in (1,7) else SAND,12,z,y,2)
            if i:add(3003,STEEL,19,32,y)
        else:
            if i==8:stage("Portal header","Meet the two lintels over the center post. Press over the post and outer piers.")
            else:stage("Roof bearing","Bridge from the doorway to the inner wall. Place the shorter bricks on the header.")
            for z in (28,30):pair(3003,SAND,12,z,y,2)
            if i==8:
                pair(3007,LIGHT,12,32,y,8)
            else:
                pair(3001,STEEL,12,32,y,4)
                pair(3002,STEEL,16,32,y,3)
                add(3007,STEEL,19,26,y,1)

    for i in range(10):
        sides(i)
        if i<9:wings(i)
        core(i)
        if i==0:
            stage("Stair foundation","Bridge the apron seam with the wide plate. Seat the two narrow plates behind it.")
            add(3028,LIGHT,14,32,1)
            for z in (28,30):add(2445,STEEL,14,z,1)
            for z in (38,39):pair(6636,LIGHT,14,z,1,6)
            stage("Middle tread","Leave two exposed rows at the front of the bottom tread.")
            add(3028,STEEL,14,28,2)
            add(2445,LIGHT,14,34,2)
            for z in (36,37):pair(6636,LIGHT,14,z,2,6)
            stage("Vestibule floor","Set the upper landing flush with the piers. The front edge takes the center post.")
            add(3028,LIGHT,14,28,3)
            for z in (34,35):pair(6636,LIGHT,14,z,3,6)
            stage("Thresholds","Tile the two passages. Leave the center two columns open for the door post.")
            for z in (30,31,32,33):pair(2431,LIGHT,15,z,4,4)
    stage("Rear roof deck","Lay paired plates across the side walls and spine. Join the halves above the center support.")
    for z in range(0,34,2):
        if z==18:stage("Forward roof deck","Continue to the facade. Press only above the walls and the center support.")
        pair(3832,STEEL,10,z,31,10)
    stage("Transverse frames","Cross the center roof seam. Alternate the longer half between left and right.")
    for i,z in enumerate(stations):
        add(2445,STEEL,10 if i%2 else 18,z,32)
        add(3034,STEEL,22 if i%2 else 10,z,32)
    for i,z in enumerate(bays):
        stage(f"Glazing bay  /  {i+1}","Start and end with sand blue. Separate the four blue strips with groups of four light tiles.")
        pair(3795,STEEL,10,z,32,2,1)
        for x in range(12,28):add(6636,SAND if x in (12,17,22,27) else LIGHT,x,z,32,1)
    stage("Raise the roof ribs","Bridge the alternating joints below with two equal plates at each station.")
    for z in stations:pair(3832,STEEL,10,z,33,10)
    stage("Side rails","Tie each bay together with a pair of lengthwise tiles at each side.")
    for z in bays:
        for x in (10,11):pair(6636,STEEL,x,z,33,1,1)
    stage("Cap the roof ribs","Lay two rows of two long tiles per rib. Leave two studs clear at each end.")
    for z in stations:
        for dz in (0,1):pair(4162,STEEL,12,z+dz,34,8)
    stage("Rib ends","Set square sand blue caps above the braces.")
    for z in stations:pair("3068b",SAND,10,z,34,2)

    for i in range(3):
        y=1+8*i
        points=[(9,35),(26,35)] if i==0 else [(26,35)]
        def fill(part,col,dx,dz,h,r=0):
            for x,z in points:add(part,col,x+dx,z+dz,y+h,r)
        stage(f"Cargo base  /  {i+1}","Start both stacks beside the stairs." if not i else "Continue on the right stack only.")
        fill(3031,STEEL,0,0,0)
        stage("Armored case","Place two dark blue bricks across each base.")
        for z in (0,2):fill(3001,BLUE,0,z,1)
        stage("Reinforced corners","Face the horizontal grooves toward you. Place the dark blue bricks on either side.")
        fill(3001,BLUE,0,0,4)
        fill(3004,BLUE,0,2,4,1)
        fill(3004,STEEL,1,2,4)
        fill(2877,STEEL,1,3,4,2)
        fill(3004,BLUE,3,2,4,1)
        stage("Case band","Cross the last seam with two plates.")
        for x in (0,2):fill(3020,STEEL,x,0,7,1)

    for x in (9,26):
        stage("Vent covers","Fit four black grilles between two smooth dark tiles.")
        y=9 if x==9 else 25
        for z in (35,38):add(2431,STEEL,x,z,y)
        for z in (36,37):
            for dx in (0,2):add("2412b",BLACK,x+dx,z,y)
    return encode("Brenodi barracks / 02",steps),notes

