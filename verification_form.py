"""Build an unfilled two-page physical trial record from the released v4 audit."""
from pathlib import Path
import csv
import hashlib
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from pypdf import PdfReader

out=Path("output/pdf")
def rows(p):
    with open(p,newline="") as f:
        return list(csv.DictReader(f))

audit=rows(out/"Amber-Cache-audit.csv")
preview={r["elementId"]:int(r["quantity"]) for r in rows("pab-preview-20261228.csv")}
parts={r["element"]:r for r in rows("pab-us-20261228.csv")}
if hashlib.sha256((out/"Amber-Cache.pdf").read_bytes()).hexdigest()!="3e7e29d4decb40ef62ae38a1c131783a6d73026af38a51ac22a600856f3eb140":
    raise ValueError("Review the new booklet before issuing a checklist")
if len(audit)!=13 or {r["elementId"]:sum(int(r[f"step{i}"]) for i in range(1,14)) for r in audit}!=preview or sum(preview.values())!=153:
    raise ValueError("Audit mismatch")
path=out/"Amber-Cache-test.pdf"
c=Canvas(str(path),pagesize=(612,792))
c.setTitle("Amber Cache v4 | Physical verification record")
navy="#11263A"; teal="#00675F"; pale="#EDF4F5"; white="#FFFFFF"
def rect(x,y,w,h,col):
    c.setFillColor(HexColor(col));c.rect(x,y,w,h,fill=1,stroke=0)
def label(x,y,s,size=10,col=navy,b=False):
    font="Helvetica-Bold" if b else "Helvetica"
    if x+c.stringWidth(s,font,size)>588:raise ValueError(s)
    c.setFont(font,size);c.setFillColor(HexColor(col));c.drawString(x,y,s)
fields=[]
def field(name,x,y,w,limit=1,h=17):
    fields.append(name)
    c.acroForm.textfield(name=name,tooltip=name.replace("_"," "),x=x,y=y,width=w,height=h,
        borderColor=HexColor("#92A8B0"),fillColor=HexColor(white),textColor=HexColor(navy),
        borderWidth=.6,fontSize=10,maxlen=limit,fieldFlags="multiline" if h>24 else "")
def head(n,title):
    rect(0,706,612,86,navy)
    label(32,763,"AMBER CACHE    /    V4      +      PHYSICAL TEST RECORD",10,"#FFB632",True)
    label(32,725,title,24,white,True)
    label(530,761,f"0{n} / 02",10,white,True)
    label(32,681,"Run ID",10,teal,True);field(f"Run_ID_{n}",72,676,147,21)
    label(234,681,"Date",10,teal,True);field(f"Date_{n}",265,676,100,12)
    label(381,681,"Builder",10,teal,True);field(f"Initials_{n}",425,676,60,6)
    label(499,681,"153 pieces",10,teal,True)
    label(32,25,"Keep a local copy for each run. Blank fields mean untested. See PHYSICAL-VERIFICATION.md.",9,teal)
def bar(y,columns):
    rect(32,y,548,21,teal)
    for x,s in columns:label(x,y+7,s,9,white,True)

head(1,"Kit and build sequence")
label(32,652,"Count by element ID before building. Set extras aside. Stop if a required part is missing.",10)
for side in range(2):
    x=32+side*280
    rect(x,620,268,21,teal)
    for dx,s in [(6,"ELEMENT"),(70,"BRICK / LEGO COLOR"),(193,"NEED"),(232,"HAVE")]:
        label(x+dx,627,s,8,white,True)
    for j,(e,q) in enumerate(list(preview.items())[7*side:7*side+7]):
        y=600-j*20
        rect(x,y,268,19,pale)
        label(x+6,y+6,e,9)
        label(x+70,y+6,parts[e]["size"]+"  "+parts[e]["lego_color"],9)
        label(x+199,y+6,str(q),9,navy,True)
        field("Count_"+e,x+232,y+1,30,3)
label(32,457,"Use the booklet first. Check each row afterward. P = pass    F = fail    B = blocked",10,teal,True)
bar(425,[(37,"STEP"),(73,"PAGE"),(111,"ADD"),(143,"TOTAL"),(186,"CHECK FROM THE LATCH SIDE"),(507,"P/F/B"),(543,"ISSUE")])
checks=[
"12 x 12 loose ring lies flat around an 8 x 8 opening.",
"Four corner posts align. Yellow at back left and near right.",
"Long bricks span seams. Yellow pair at front right.",
"Yellow pair at front left. Corners remain square.",
"Yellow at back center and near left. Walls stay upright.",
"Gray latch projects one stud. Four contacts underneath.",
"Side bricks tie into posts. Second gray brick aligns.",
"Three gray bricks align. Latch stays seated.",
"Opening stays 8 x 8. Two gray studs remain exposed.",
"Four beams span left to right. Each end seats on two studs.",
"Black border encloses a 10 x 10 area. No beams lift.",
"Right to center, yellow sits in middle, back, then front.",
"Five yellow squares. Lid sits flush with no open seam."]
total=0
for i,s in enumerate(checks,1):
    y=425-26*i
    if i%2:rect(32,y,548,26,pale)
    q=sum(int(r[f"step{i}"]) for r in audit)
    total+=q
    for x,v in [(40,i),(80,i+2),(115,q),(150,total)]:
        label(x,y+9,str(v),10,navy,True)
    label(186,y+9,s,9.6)
    field(f"Step_{i}_result",508,y+4,22)
    field(f"Step_{i}_issue",541,y+4,35,4)
label(32,62,"Stop on forced fits, bending or separation. Keep the base on the table during assembly.",10,navy,True)
c.showPage()
head(2,"Final inspection and findings")
label(32,650,"Prior experience / kit condition",10,teal,True);field("Experience",196,645,384,59)
bar(608,[(40,"FINAL CHECKS     /     P = PASS     F = FAIL     B = BLOCKED"),(508,"P/F/B"),(545,"ISSUE")])
for i,s in enumerate([
"All 153 required bricks used. No shortages, unexplained leftovers or substitutions.",
"All steps completed using the booklet alone, without hidden support or forced fits.",
"Ten layers, black seventh band, fixed lid and straight latch match booklet page 16.",
"After five minutes on a level surface, no rocking, spreading or visible roof sag.",
"Three short moves supported underneath. No loose parts, gaps or latch movement."],1):
    y=608-27*i
    if i%2:rect(32,y,548,27,pale)
    label(40,y+9,s,10)
    field(f"Final_{i}_result",508,y+5,22)
    field(f"Final_{i}_issue",541,y+5,35,4)
label(32,448,"Do not lift by the latch or press on the roof. Stop at the first sign of damage or detachment.",10,teal,True)
for i,y in enumerate([404,237],1):
    bar(y,[(40,f"ISSUE {i}     /     USE EXTRA LOCAL NOTES IF NEEDED")])
    for x,s,width,limit in [(32,"ID",40,4),(83,"Step / page",75,10),(169,"Element ID",85,10),(266,"Location / category",192,29),(470,"Severity",110,15)]:
        label(x,y-15,s,9,teal,True)
        field(f"Issue_{i}_{s.split()[0]}",x,y-36,width,limit)
    label(32,y-51,"Expected vs. observed behavior, help needed and local evidence reference",9,teal,True)
    field(f"Issue_{i}_observations",32,y-94,548,164,39)
    label(32,y-108,"Proposed correction / revision / retest ID",9,teal,True)
    field(f"Issue_{i}_retest",32,y-130,548,85)
label(32,84,"Any F means failed. Otherwise a blank or blocked check means incomplete. Pass only with no open defects.",9)
label(32,56,"Result (pass / failed / incomplete)",10,teal,True);field("Outcome",205,51,120,14)
label(344,56,"Reviewer / date",10,teal,True);field("Reviewer",433,51,147,21)
c.showPage();c.save()
pdf=PdfReader(path)
assert len(pdf.pages)==2 and len(pdf.get_fields())==len(fields)
assert all(not v.get("/V") for v in pdf.get_fields().values())
print(total,len(fields),"blank fields")
