"""Render the offline build guide using the Codex bundled Python runtime."""
from book_model import work,out,pieces,counts,bom,report,procure,csv,hashlib
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from PIL import Image
from pypdf import PdfReader
import re
from collections import Counter
from book_model import read

notes = [
("Lay out the base","On a flat table, line up three bricks on each side. Fit two between them at the back and front.","Leave an 8 x 8 opening. The ten bricks are still loose. Keep the base flat as you build."),
("Set the corner posts","Place a black square at each corner. Fill the gaps with pairs of long bricks.","Put one yellow brick at the back left and the other on the right, nearest you."),
("Bridge the seams","Center a long orange brick on each wall. Fill both ends with squares and raise all four posts.","The two yellow squares meet the same black post at the front right."),
("Turn the pattern","Add a square to each post. Use two long bricks between posts on each wall.","Look for a yellow pair at the front left. Keep the opening square and the base flat."),
("Finish the lower panels","Bridge each wall seam with a long brick and fill the short gaps with squares.","Center the yellow rectangle at the back. The yellow square goes on the left near you."),
("Start the latch","Center the gray brick between the two short orange bricks on the front wall.","Leave one row of two gray studs projecting toward you. Four studs grip the wall below."),
("Wrap the black band","Stack the second gray brick directly on the first. Lay the black bricks around the perimeter.","Each thin 1 x 2 runs across a corner. The side walls now overlap the corner posts."),
("Complete the latch","Stack the last gray brick. Flank it with two orange 2 x 3 bricks and finish the walls.","Sight down the front. All three gray bricks should line up with the same one-stud overhang."),
("Frame the opening","Build the front and back strips first. Then fill the two narrow side strips.","Leave the 8 x 8 center clear. The two projecting gray studs stay exposed."),
("Span the opening","Lay the four long beams from back to front, each running from left to right.","Seat each end on a 1 x 2 patch. Press above the walls, avoiding pressure on the span."),
("Outline the lid","Start a new layer. Lay three long black strips across each of the front and back edges.","Fill each side with lengths 4, 2 and 4. The opening inside this border is 10 studs square."),
("Fill the right panel","Work from the right border toward the center. Run the long bricks from back to front.","From right to left, place the yellow squares in the middle, at the back, then at the front."),
("Close the lid","Fill the last two strips. Start the far-left strip with a yellow square at the back.","Check for five yellow squares on top. The lid is fixed. Lift the chest from underneath.")
]
inks={0:"243343",14:"FFD639",25:"F58924",71:"AFBAC5"}
names={0:"Black",14:"Yellow",25:"Orange",71:"Light gray"}
byid={r["elementId"]:r for r in report}
navy="11263A"; teal="00675F"; muted="486070"; amber="FFB632"; pale="EFF4F5"; white="FFFFFF"
out.mkdir(exist_ok=True,parents=True)
pdf=out/"Amber-Cache.pdf"
c=Canvas(str(pdf),pagesize=(612,792),invariant=True)
c.setTitle("Amber Cache | Illustrated assembly guide")
c.setAuthor("lego-image-to-set")
def color(h):return HexColor("#"+h)
def box(x,y,w,h,fill,r=0):
    c.setFillColor(color(fill)); c.roundRect(x,y,w,h,r,fill=1,stroke=0)
def text(x,y,s,size=11,ink=navy,b=True,align="left",limit=540):
    font="Helvetica-Bold" if b else "Helvetica"
    if c.stringWidth(s,font,size)>limit:raise ValueError(s)
    c.setFillColor(color(ink));c.setFont(font,size)
    {"left":c.drawString,"right":c.drawRightString,"center":c.drawCentredString}[align](x,y,s)
def center(x,y,s,size=10,ink=navy):
    text(x,y,s,size,ink,True,"center")
def art(n,x,y,w,h):
    im=Image.open(work/f"view{n:02}.png").convert("RGBA")
    im=im.crop(im.getbbox())
    c.drawImage(ImageReader(im),x,y,w,h,mask="auto",preserveAspectRatio=True,anchor="c")
def brick(x,y,w,d,u,k,ghost=False):
    fill="DAE3E7" if ghost else inks[k]
    edge="B8C8CF" if ghost else "A7BAC4" if k==0 and u>12 else "122532"
    box(x+.35,y+.35,w*u-.7,d*u-.7,edge,1.4)
    a=1.3 if u>12 else .85
    box(x+a,y+a,w*u-2*a,d*u-2*a,fill,1)
    for i in range(w):
        for j in range(d):
            xx=x+(i+.5)*u; yy=y+(j+.5)*u
            c.setFillColor(color("B9C9D0" if ghost else "788A99" if k==0 else edge))
            c.circle(xx,yy-.03*u,.304*u,stroke=0,fill=1)
            c.setFillColor(color(fill))
            c.circle(xx,yy,.26*u,stroke=0,fill=1)
            if k==14 and not ghost and u>12:
                c.setFillColor(color(navy));c.circle(xx,yy,.075*u,stroke=0,fill=1)
def icon(e,x,y,u=10):
    r=byid[e];d,w=map(int,r["part"].split()[1].split("x"))
    brick(x-u*w/2,y-u*d/2,w,d,u,r["ldraw_color"])
def foot(n):
    box(36,48,540,1,"D5E0E3")
    text(36,28,"AMBER CACHE    /    V4                                      BUILD GUIDE",9,muted)
    text(576,28,f"{n:02}   /   16",10,navy,True,"right")
    c.showPage()
box(0,0,612,792,navy)
box(36,738,29,9,amber)
text(76,738,"BUILD GUIDE    /    04",11,white)
text(36,645,"Amber Cache",72,white)
text(39,611,"A brick-built treasure chest",21,amber,False)
box(36,114,540,460,"F4F2EB",15)
art(13,58,135,496,418)
for x,t,v in [(38,"PIECES","153"),(210,"STEPS","13"),(365,"FOOTPRINT","12 x 12 studs")]:
    text(x,72,t,10,amber);text(x,39,v,23,white)
c.showPage()
text(36,742,"BEFORE YOU BUILD",11,teal)
text(36,690,"Sort the bricks",36)
text(36,662,"Match the stud counts and colors. Each row lists one LEGO element ID.",12,muted,False)
box(36,605,540,32,navy,5)
for x,s in [(50,"BRICK"),(176,"STUDS"),(256,"COLOR"),(389,"ELEMENT ID"),(520,"QTY")]:
    text(x,617,s,10,white)
for i,r in enumerate(report):
    y=586-34*i
    if i%2==0:box(36,y-16,540,33,pale)
    e=r["elementId"];icon(e,100,y,9)
    for x,s in [(176,r["part"][6:]),(256,names[r["ldraw_color"]]),(389,e),(520,str(bom[e]))]:
        text(x,y-4,s,12)
text(36,134,"153 pieces    /    13 elements",14,teal)
text(36,105,"Keep the latch side facing you throughout. Each plan looks straight down.",11,navy,False)
text(36,84,"Pale studs show earlier work. Yellow studs have a center dot in the plans.",11,navy,False)
foot(2)
placed={}
running=0
for n,(step,parts,(title,action,tip)) in enumerate(zip(pieces,counts,notes,strict=True),1):
    running+=sum(parts.values())
    c.bookmarkPage(str(n));c.addOutlineEntry(f"{n:02}   {title}",str(n))
    box(36,687,70,70,navy,9);center(71,710,f"{n:02}",30,white)
    text(124,740,f"STEP {n} OF 13    /    LAYER {step[0][-1]+1}",10,teal)
    text(123,700,title,29)
    text(36,655,action,11.6,navy,False)
    box(36,526,540,105,pale,8)
    text(50,608,f"ADD {sum(parts.values())} BRICKS",10,teal)
    spacing=min(126,526/len(parts))
    for j,(e,q) in enumerate(parts.items()):
        x=43+spacing*(j+.5);r=byid[e]
        icon(e,x,579,11)
        center(x,551,f"{q}x   {r['part'][6:]}",11)
        center(x,536,names[r["ldraw_color"]],9,muted)
    text(36,491,"PLACEMENT   /   TOP VIEW",10,teal)
    text(368,491,"AFTER THIS STEP",10,teal)
    u=24
    for row in range(12):
        for col in range(12):
            x,y=49+col*u,443-row*u
            if (col,row) in placed:brick(x,y,1,1,u,0,True)
            else:box(x+.6,y+.6,u-1.2,u-1.2,"F4F6F7")
    if n>=7:brick(49+5*u,155,2,1,u,71,True)
    for e,x,z,w,d,layer in step:
        left=12-x-w
        brick(49+left*u,467-(z+d)*u,w,d,u,byid[e]["ldraw_color"])
        for i in range(left,left+w):
            for j in range(z,z+d):
                if placed.get((i,j),-1)>=layer:raise ValueError("Order or overlap")
                placed[i,j]=layer
    center(193,137,"FRONT    /    LATCH SIDE",9,teal)
    art(n,359,223,219,225)
    center(468,192,f"{running} of 153 pieces",11,muted)
    box(367,175,202,5,"DCE6E8");box(367,175,202*running/153,5,teal)
    box(36,69,540,48,"FFF2D7",6);box(36,69,5,48,amber)
    text(50,89,tip,11,navy,False,limit=516)
    foot(n+2)
text(36,740,"FINAL CHECK    /    153 PIECES",11,teal)
text(36,687,"Your finished chest",36)
art(13,66,291,480,363)
for i,(a,b) in enumerate([("Frame","Count ten layers. The black band is the seventh from the bottom."),
                          ("Latch","Three gray bricks project one stud beyond the front wall."),
                          ("Lid","Five yellow squares sit inside a continuous black border.")]):
    y=250-37*i;text(36,y,a,12,teal);text(119,y,b,11.5,navy,False)
text(36,127,"Display model with an open underside. Support the base when moving it.",11)
text(36,104,"Digital build review only. Physical assembly has not yet been tested.",10,muted,False)
text(36,77,"Model v4   /   LeoCAD 26.12   /   LDraw.org Parts Library contributors   /   CC BY 4.0",9,muted,False)
foot(16)
c.save()
reader=PdfReader(pdf)
if len(reader.pages)!=16:raise ValueError("Page count")
keys={(r["part"][6:],names[r["ldraw_color"]]):e for e,r in byid.items()}
printed=[]
for i,page in enumerate(reader.pages[2:15]):
    txt=page.extract_text()
    items=Counter()
    for q,size,name in re.findall(r"(\d+)x +(\dx\d+)\s+([A-Za-z ]+)\n",txt):
        items[keys[size,name.strip()]]+=int(q)
    printed.append(items)
    if items!=counts[i] or f"ADD {items.total()} BRICKS" not in txt:
        raise ValueError(f"Printed inventory mismatch in step {i+1}")
def quantities(path):
    return {r["elementId"]:int(r["quantity"]) for r in read(path)}
manifest=quantities(procure.OUT/"pick-a-brick.csv")
preview=quantities(procure.ROOT/"pab-preview-20261228.csv")
with (out/"Amber-Cache-audit.csv").open("w",newline="") as f:
    writer=csv.writer(f)
    writer.writerow(["elementId","manifest","preview"]+[f"step{i}" for i in range(1,14)]+["total","difference"])
    for e in bom:
        row=[p[e] for p in printed]
        writer.writerow([e,manifest[e],preview[e],*row,sum(row),sum(row)-manifest[e]])
print(pdf,hashlib.sha256(pdf.read_bytes()).hexdigest())
