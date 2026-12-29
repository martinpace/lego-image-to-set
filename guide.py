"""Reusable US Letter instructions for one-height, top-down build steps."""
from pathlib import Path
import csv,hashlib,json,sys,re
from collections import Counter
from PIL import Image
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from pypdf import PdfReader
import engineering as eng

palette={379:"70819A",0:"142230",71:"B9C7CE",72:"586976",272:"204E82",4:"CB3730",15:"FFFFFF",25:"E8791D",14:"FFD03B"}
ink="102B3C";blue="006778";accent="FFA62B";paper="EFF4F6";white="FFFFFF"
palette.update({43:"87D8EE",315:"A3A6AC"})

def make(project):
    root=Path("build/pipeline")/project
    out=Path("output")/project
    out.mkdir(exist_ok=True,parents=True)
    hashes=json.loads((root/"renders.json").read_text())
    def verified(name):
        path=root/name
        if hashlib.sha256(path.read_bytes()).hexdigest()!=hashes[name].lower():
            raise ValueError("Stale render "+name)
        return path
    data=verified("model.ldr").read_bytes()
    steps=eng.parse(data)
    info=eng.validate(steps)
    bom=eng.inventory(steps)
    tips=json.loads((root/"captions.json").read_text())
    title=data.decode().splitlines()[0][2:]
    if not tips:tips=[(f"Course {i+1}","Position the pieces as shown. Keep the front edge toward you.") for i in range(len(steps))]
    with open(root/"parts.csv",encoding="utf-8-sig") as f:
        rows={(r["Part ID"],int(r["Color Code"])):r for r in csv.DictReader(f)}
    if {k:int(v["Quantity"]) for k,v in rows.items()}!=bom:raise ValueError("CAD mismatch")
    cells=set().union(*(p.cells() for s in steps for p in s))
    x0,z0=map(min,zip(*cells));x1,z1=map(max,zip(*cells))
    width=x1-x0+1;depth=z1-z0+1
    pages=len(steps)+1+(len(rows)+23)//24
    pdf=out/"assembly.pdf"
    c=Canvas(str(pdf),pagesize=(612,792),invariant=True)
    c.setTitle(title+" | Assembly study")
    def rect(x,y,w,h,col):
        c.setFillColor(HexColor("#"+col));c.rect(x,y,w,h,fill=1,stroke=0)
    def txt(x,y,s,size=11,col=ink,b=True,limit=544):
        font="Helvetica-Bold" if b else "Helvetica"
        size=min(size,limit*size/max(c.stringWidth(s,font,size),1))
        c.setFont(font,size);c.setFillColor(HexColor("#"+col));c.drawString(x,y,s)
    def art(name,x,y,w,h):
        im=Image.open(verified(name)).convert("RGBA")
        im=im.crop(im.getbbox())
        c.drawImage(ImageReader(im),x,y,w,h,preserveAspectRatio=True,mask="auto")
    def foot():
        rect(34,49,544,1,"CBDBE1")
        txt(34,29,title.upper()+"    /    DIGITAL STUDY     +     PHYSICAL TEST PENDING",9,blue)
        txt(520,29,f"{c.getPageNumber():02}  /  {pages:02}",10)
        c.showPage()
    rect(0,0,612,792,ink)
    rect(35,737,36,9,accent)
    txt(84,737,"FIELD MANUAL     /     ASSEMBLY STUDY",11,white)
    txt(34,648,title,58,white)
    txt(36,612,f"{info['pieces']} pieces      /      {len(steps)} steps      /      {width} x {depth} studs",17,accent)
    rect(34,124,544,448,paper)
    art(next(k for k in ("studio.png","studio-1920.png","hero.png") if k in hashes),48,140,516,416)
    txt(34,83,"Keep the front toward you. Build on a flat surface.",14,white)
    txt(34,55,"Digital prototype  /  LeoCAD 26.12  /  LDraw.org contributors, CC BY 4.0",10,white,False)
    c.showPage()
    def row(key,q,y):
        part,color=key
        r=rows[key]
        rect(37,y-3,14,14,ink);rect(38,y-2,12,12,palette[color])
        txt(58,y,str(q)+"x",11)
        txt(99,y," ".join(r["Part Name"].lstrip("=").split()),10,ink,True,204)
        txt(310,y,r["Color"],10,ink,False)
        txt(443,y,part+" / "+str(color),10,blue)
    for start in range(0,len(rows),24):
        txt(34,735,"Inventory",32)
        txt(34,705,"Match the shape and color. The last column gives LDraw file and color code.",11,blue)
        for i,key in enumerate(list(rows)[start:start+24]):
            y=669-i*23
            if i%2==0:rect(34,y-6,544,22,paper)
            row(key,bom[key],y)
        txt(34,91,"Plans show new parts in color. Pale squares mark earlier work. Each circle is a stud.",11)
        txt(34,71,"On slopes, the studded edge is high. Unmarked rectangles are tiles. Count grid cells for spacing.",10,blue)
        foot()
    occupied=set()
    running=0
    for n,(s,(heading,hint)) in enumerate(zip(steps,tips,strict=True),1):
        inv=eng.inventory([s])
        if len(inv)>8 or len({p.level for p in s})!=1:raise ValueError("Split step "+str(n))
        running+=len(s)
        c.bookmarkPage(str(n));c.addOutlineEntry(f"{n:02}  {heading}",str(n))
        rect(34,695,63,63,ink);txt(44,714,f"{n:02}",34,white,limit=46)
        txt(114,741,f"STEP {n} OF {len(steps)}    /    ADD {len(s)}",10,blue)
        face=s[0].turn in (eng.FACE,eng.BRACKET)
        label="MOUNT TOP" if face else "CLIP BASE TOP" if s[0].turn in (eng.BAR,eng.BAR_X) else "BASE HEIGHT"
        txt(367,741,f"{label}    /    {s[0].level} PLATES",9,blue)
        txt(113,705,heading,27)
        txt(34,663,hint,12,ink,False)
        rect(34,613,544,24,blue)
        for x,label in [(43,"QTY"),(99,"PART"),(310,"COLOR"),(443,"LDRAW")]:
            txt(x,621,label,9,white)
        for i,k in enumerate(inv):
            y=592-19*i
            if i%2==0:rect(34,y-4,544,18,paper)
            row(k,inv[k],y)
        txt(34,437,"PLACEMENT   /   TOP",10,blue)
        txt(368,437,"COMPLETED STEP",10,blue)
        u=min(307/width,307/depth)
        for j in range(depth):
            for i in range(width):
                rect(34+i*u,418-(j+1)*u,u-.95,u-.95,"D7E2E6" if (i+x0,j+z0) in occupied else "F1F5F6")
        for i in range(0,width,4):txt(34+(i+.15)*u,422,str(i+1),7,blue)
        for j in range(0,depth,4):txt(18,418-(j+.77)*u,str(j+1),7,blue)
        for p in s:
            w,d,h=p.size
            x=34+(p.x-x0)*u;y=418-(p.z-z0+d)*u
            rect(x,y,u*w,u*d,white)
            rect(x+.55,y+.55,u*w-1.1,u*d-1.1,ink)
            rect(x+1.3,y+1.3,u*w-2.6,u*d-2.6,palette[p.color])
            c.setStrokeColor(HexColor("#"+(ink if p.color in (71,14,15,25) else "D0DEE4")))
            c.setLineWidth(.7)
            for a,b in p.studs():
                c.circle(34+(a-x0+.5)*u,418-(b-z0+.5)*u,.27*u,stroke=1,fill=0)
            if p.part=="85080":
                dx,dz=((0,1),(1,1),(1,0),(0,0))[p.turn]
                rect(x+(dx+.30)*u,y+(dz+.30)*u,.40*u,.40*u,accent)
            if p.part=="15068":
                for a,b in p.high_row():
                    rect(34+(a-x0+.30)*u,418-(b-z0+.70)*u,.4*u,.4*u,accent)
            if p.part=="2412b":
                c.setLineWidth(.5)
                for line in range(1,6):
                    c.line(x+w*u*line/6,y+1.6,x+w*u*line/6,y+d*u-1.6)
            if p.part in eng.anchors:
                for j in range(w):rect(x+(j+.24)*u,y-1,u*.52,2,accent)
            if p.part in eng.clip_parts:
                cx,cz=p.clip_cell()
                rect(x+(cx-p.x+.22)*u,y+(d-1-cz+p.z+.22)*u,u*.56,u*.56,accent)
            if p.turn==eng.BAR_X:
                rect(x,y+.25*u,4*u,.5*u,blue)
                for j in (0,3):rect(x+(j+.34)*u,y,.32*u,u,accent)
            if p.turn==eng.BAR:
                rect(x+.25*u,y,.5*u,4*u,blue)
                for j in (0,3):rect(x,y+(j+.34)*u,u,.32*u,accent)
            occupied.update(p.cells())
        txt(34,88,"FRONT",10,blue)
        txt(211,88,f"{width} x {depth} STUD GRID",9,blue)
        if any(p.part in eng.anchors for p in s):txt(34,470,"Amber tabs mark the side studs. Point them toward you.",10,blue)
        if any(p.part in eng.clip_parts or p.turn in (eng.BAR,eng.BAR_X) for p in s):txt(34,470,"Amber marks the clip centers. Align each bar with both clips." if not any(p.part=="15068" for p in s) else "Amber marks clip centers and the high edge of each curved slope.",10,blue)
        if any(p.part=="85080" for p in s) and not any(p.part in eng.anchors for p in s):
            txt(34,470,"Amber squares mark the outside of each rounded corner.",10,blue)
        if (project in ("refinery-v3","refinery-v3p") and not any(p.part=="85080" for p in s) and any(r["step"]==n for r in info["partial_support"])) or (project=="barracks-3ps" and n in (75,76)) or (project=="refinery-v2" and (67<=n<=72 or n==112)):
            supports=set().union(*(p.studs() for group in steps[:n-1] for p in group
                                   if p.turn<eng.FACE and p.level+p.size[2]==s[0].level))
            for a,b in supports & set().union(*(p.cells() for p in s)):
                rect(34+(a-x0+.35)*u,418-(b-z0+.65)*u,.30*u,.30*u,accent)
            txt(34,470,"Amber dots show support underneath. Press along those rows.",10,blue)
        if face:
            rect(12,76,340,380,white)
            txt(34,437,"PLACEMENT   /   FRONT ELEVATION",10,blue)
            # Project earlier courses in increasing Z. Draw the selected pair on its actual stud centers.
            prior=[p for g in steps[:n-1] for p in g if p.turn<eng.FACE]
            for p in sorted(prior,key=lambda p:p.z+p.size[1]):
                w,d,h=p.size
                rect(34+(p.x-x0)*u,243+p.level*u*.4,w*u-.3,h*u*.4-.25,"D4E0E7")
            for p in s:
                x=34+(p.x-x0)*u
                y=243+(p.level*.4-1)*u
                rect(x,y,2*u,u,ink);rect(x+.7,y+.7,2*u-1.4,u-1.4,palette[p.color])
                rect(x+u-.55,y-16,1.1,16,blue)
                txt(x,y-26,str(p.x-x0+1),8,blue)
            txt(34,174,"Numbers mark the left stud of each new fitting.",10,blue)
            for j,p in enumerate(s):
                txt(34,150-j*15,f"Columns {p.x-x0+1} and {p.x-x0+2}    /    {p.part}.dat    /    "+rows[p.key]["Color"],10)
        art(f"step{n:02}.png",356,191,222,227)
        txt(366,166,f"{running} / {info['pieces']} pieces",12)
        rect(366,151,204,5,paper);rect(366,151,204*running/info["pieces"],5,accent)
        parts=info["components"][n-1]
        if parts>1:txt(366,122,f"Keep {parts} loose sections flat.",10,blue)
        elif any(v["step"]==n for v in info["partial_support"]):
            txt(366,122,"Press over supports only.",10,blue)
        foot()
    c.save()
    reader=PdfReader(pdf)
    if len(reader.pages)!=pages:raise ValueError("page count")
    audit=Counter()
    for page,s in zip(reader.pages[-len(steps):],steps,strict=True):
        tokens=page.extract_text().splitlines()
        quantities=[int(t.strip()[:-1]) for t in tokens if re.fullmatch(r"\d+x",t.strip())]
        keys=[(a,int(b)) for a,b in re.findall(r"(\w+\.dat) / (\d+)",page.extract_text())]
        read=Counter(dict(zip(keys,quantities,strict=True)))
        if read!=eng.inventory([s]):raise ValueError("printed inventory mismatch")
        audit+=read
    if audit!=bom:raise ValueError("total mismatch")
    print(project,pages,"pages verified",audit.total(),"pieces")

if __name__=="__main__":make(sys.argv[1])
