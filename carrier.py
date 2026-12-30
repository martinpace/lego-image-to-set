"""Lift-off roof and reduced clutch rails for a four-stud cabin."""
def service_roof(h,n):
    from vehicle import D,B,R
    from scene import require
    require(n==28,"12-stud service opening requires 28 chassis")
    add=h.add
    for x in (-4,2):
        add("3022",D,x,6,21)
        for z in range(10,22,2):
            if z in (10,20):
                for i in (x,x+1):
                    add("3024" if i in (-4,3) else "3070b",D,i,z,21)
                add("3069b",D,x,z+1,21)
            else:add("3068b",D,x,z,21)
    for x in (-2,0):
        add("3004",D,x,7,15)
        add("11211",B,x,7,18)
    add("3020",D,-2,6,21)
    add("3068b",D,-2,6,22)
    add("3068b",D,0,6,22)
    for z in (8,22,24):
        add("3034",R,-4,z,21)
        for x in range(-4,4,2):
            add("3068b" if z==8 else "2412b",D,x,z,22)
            if z!=8:add("3069b",R,x,z+1,22)
    # Roof module. Both long side tiles and the station straddle its seam.
    h.split=len(h.parts)
    for z in (10,16):add("3036",R,-4,z,22)
    for x in (-4,-3,2,3):
        for z in (10,14,18):add("2431",R,x,z,23,1)
    for x in (-2,0):
        for z in (10,12,18,20):add("3068b",R,x,z,23)
    add("6222",D,-2,14,23)
    add("60474",B,-2,14,26)
    add("11211",D,-1,15,27)
    add("3004",D,-1,16,27)
    add("2412b",B,-1,16,30)
    add("3069b",D,-1,15,30)
    require(sum(i>=h.split>j for i,j in h.links)==4,"roof clutch")
