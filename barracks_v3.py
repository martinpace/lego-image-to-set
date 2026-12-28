"""Facade, skylight and rail kit fitted to the frozen revision 2 structure."""
from engineering import Placement as P, parse, encode, FACE, BRACKET, BAR
from barracks_v2 import design as baseline, STEEL, LIGHT, SAND, BLUE, BLACK, bays
ICE,SILVER=43,315

def design():
    raw,notes=baseline()
    steps=[]
    captions=[]
    def stage(title,hint,parts):
        if parts:
            steps.append(parts)
            captions.append((title,hint))

    def fit(parts):
        fitted=[]
        for p in parts:
            top=p.level+p.size[2]
            if p.part=="30414":
                fitted.extend([P("99563",SILVER,p.x,p.z,top,FACE),
                               P("2412b",BLACK,p.x+2,p.z,top,FACE)])
            if p.part=="11211":
                fitted.append(P("99563",SILVER,p.x,p.z,top,FACE))
            if p.part=="99781":
                fitted.append(P("3069b",ICE,p.x,p.z,top,BRACKET))
        return fitted

    for group,(title,hint) in zip(parse(raw),notes,strict=True):
        parts=[]
        panels=[]
        for p in group:
            x,z,y=p.x,p.z,p.level
            w,d,h=p.size
            if "braces" in title and z==32 and p.part!="3039" and w>=2:
                # Corrugated end panels, offset the odd-width remainder toward the slope.
                start=x+(w%2 if x<20 else 0)
                if w%2:panels.append(P("3004",STEEL,x if x<20 else x+w-1,z,y,1))
                for xx in range(start,start+w-1,2):
                    panels.extend([P("3004",STEEL,xx,z,y),P("2877",STEEL,xx,z+1,y)])
            elif title=="Roof bearing" and z==32 and w==4:
                parts.extend([P("3010",STEEL,x,z,y),P("30414",STEEL,x,z+1,y,2)])
            elif title=="Rib ends" and z==32:
                parts.extend([P("3069b",SAND,x,z,y),P("99781",STEEL,x,z+1,y,2)])
            elif title=="Reinforced corners" and p.part=="2877":
                parts.append(P("11211",BLUE,x,z,y,2))
            elif title.startswith("Glazing bay") and p.part=="6636" and p.color==LIGHT:
                for dz in (0,2,4):parts.append(P("3069b",ICE,x,z+dz,y,1))
            elif "roof deck" in title and z%8:
                parts.append(P(p.part,LIGHT,x,z,y))
            elif title=="Side rails":
                if x not in (10,28):continue
                for dz in (0,5):parts.append(P("2412b",BLACK,x,z+dz,y))
                for dz in (1,4):parts.append(P("92280",BLACK,x,z+dz,y,0 if x==10 else 2))
                parts.append(P("3068b",SAND,x,z+2,y))
            elif title=="Cap the roof ribs" and z%8==1:
                for dx in range(0,8,2):parts.append(P("99563",SAND,x+dx,z,y))
            elif title=="Vent covers" and p.part=="2431":
                for dx in (0,2):parts.append(P("99563",STEEL,x+dx,z,y))
            else:parts.append(p)

        if title=="Side rails":
            for side,x in [("Left",10),("Right",28)]:
                stage(side+" rail sockets","Face each clip toward the outside edge. Leave the single stud on the hall side.",
                      [p for p in parts if p.x==x])
            stage("Clip the safety rails","Press each bar straight down into the two clips. Keep the ends equally spaced.",
                  [P("30374",LIGHT,x,z+1,35,BAR) for x in (10,29) for z in bays])
            continue
        if title=="Rib ends":hint="Fit the two down brackets at the front corners, with the exposed studs facing you."
        if title=="Roof bearing":hint="Bridge back to the inner wall. Both modified 1 x 4 bricks have studs facing you."
        if title=="Reinforced corners":hint="Point the two side studs toward you. Flank the mount with the dark blue returns."
        if title=="Vent covers":hint="Fit the black grilles between the chamfered edges of the case."
        if title.startswith("Glazing bay"):hint="Place three transparent tiles end to end in each strip between the sand blue dividers."
        if title=="Cap the roof ribs":
            stage("Spine caps","Leave two studs at both ends of each crossbeam.",[p for p in parts if p.part=="4162"])
            for name,subset in [("Rear",range(18)),("Front",range(18,34))]:
                stage(name+" rib armor","Face the chamfered side up. Complete the second row of each beam.",
                      [p for p in parts if p.part=="99563" and p.z in subset])
            continue
        stage(title,hint,parts)
        if panels:
            stage("Corrugated return","Grooves face forward. Use plain bricks behind each grooved brick.",panels)
        fittings=fit(parts)
        if fittings:
            stage({"Roof bearing":"Intake fascias","Rib ends":"Blue corner lamps",
                   "Reinforced corners":"Cargo clasps"}[title],
                  "Press the trim onto the forward studs. The drawing below is a front elevation.",fittings)
    return encode("Brenodi barracks / 03",steps),captions
