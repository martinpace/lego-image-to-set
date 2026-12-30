"""Revision-bound CAD sequence review. No order or build approval."""
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from pypdf import PdfReader

def booklet(out,assets,steps,report):
    from unified import images
    path=out/"assembly.pdf"
    c=Canvas(str(path),pagesize=(900,600),invariant=1,pageCompression=1)
    dep=report["dependencies"]
    name="Timber ranch" if dep["family"]=="vignette" else "Coastal coupe"
    name+="  /  "+dep["direction"]["id"].capitalize()
    c.setTitle(name+" | Assembly review")
    ink="#173237"
    warm="#b1411d"
    def rect(x,y,w,h,color):
        c.setFillColor(HexColor(color))
        c.rect(x,y,w,h,stroke=0,fill=1)
    def text(x,y,s,size=12,color=ink,font="Helvetica"):
        assert c.stringWidth(s,font,size)+x<=890,s
        c.setFont(font,size)
        c.setFillColor(HexColor(color))
        c.drawString(x,y,s)
    def frame(page):
        rect(0,0,900,600,"#f5f3eb")
        text(30,565,"ASSEMBLY REVIEW     /     DESIGN DRAFT",11,warm,"Helvetica-Bold")
        text(646,565,name,13,ink,"Helvetica-Bold")
        text(30,22,"Revision  "+report["revision"][:16]+"     |     Model  "+dep["model"][:16],10)
        text(648,22,"Physical sequence unverified",10,warm)
        text(838,22,str(page),11)
    frame(1)
    text(30,491,name,37,ink,"Times-Bold")
    rect(30,60,582,404,"#ffffff")
    c.drawImage(str(out/"hero.png"),30,60,582,404,preserveAspectRatio=True,mask="auto")
    text(641,448,str(report["pieces"])+" pieces",26,ink,"Helvetica-Bold")
    text(641,416,f'{report["variants"]} variants   /   {len(steps)} groups',14)
    for i,s in enumerate(["Read each group in order.","Cyan outlines mark additions.",
            "The list gives quantity, LDraw","part number and color code.","",
            "Check hidden connections in CAD.","Use the model and assembly log","to inspect placement coordinates.","",
            "Stop for fit or access conflicts.","Do not force connections."]):
        text(641,359-i*22,s,12)
    c.showPage()
    flagged={v["step"] for v in report["access_flags"]}
    for step,png in zip(steps,images(assets),strict=True):
        k=step["step"]
        frame(k+1)
        text(30,506,f'Group {k:02}  /  {len(steps)}',28,ink,"Times-Bold")
        text(442,510,f'+ {step["count"]} pieces',15,warm,"Helvetica-Bold")
        rect(30,79,585,408,"#ffffff")
        c.drawImage(str(png),30,79,585,408,preserveAspectRatio=True,mask="auto")
        text(640,513,"QTY       PART                 COLOR",11,warm,"Helvetica-Bold")
        for j,row in enumerate(step["parts"]):
            y=478-24*j
            if j%2==0:rect(636,y-5,232,22,"#e4e9e4")
            text(645,y,str(row["qty"]),12)
            text(690,y,row["file"][:-4],11,ink,"Courier")
            text(802,y,str(row["color"]),12)
        ids={row["file"] for row in step["parts"]}
        message="Check support before adding the next group."
        if k in flagged:message="Check the insertion direction. Earlier parts may obstruct a vertical approach."
        if "3708.dat" in ids:message="Slide the axle through both bearings. Fit spacers, then add the tire and rim assemblies."
        if "10509p02.dat" in ids:message="Assemble the horse module separately. Check footing and saddle engagement."
        if "7664.dat" in ids:message="Seat occupants before fitting the windscreen. Check the roof clearance."
        text(30,54,message,11,warm)
        c.showPage()
    c.save()
    reader=PdfReader(path)
    assert len(reader.pages)==1+len(steps)
    for i,p in enumerate(reader.pages):
        assert report["revision"][:16] in p.extract_text() and "/XObject" in p["/Resources"]
