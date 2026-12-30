"""Assisted, modular gathering family. Coordinates increase right and toward camera."""
import json,subprocess
from pathlib import Path
from scene import compile_scene,require,digest
from unified import placements,stages,inventory,key,read,render,checked_frames
from collections import Counter
from connectors import Pose
OUT=Path("build/gathering")
I=(1,0,0,0,1,0,0,0,1)
BACK=(-1,0,0,0,1,0,0,0,-1)
RIGHT=(0,0,1,0,1,0,-1,0,0)
LEFT=(0,0,-1,0,1,0,1,0,0)

def interpret(cfg,photo):
    items=[]
    for name,kind,box,relation,look in cfg["roles"]:
        items.append(dict(id=name,kind=kind,box=box,relation=relation,look=look,
            strategy="minifigure" if look else "modular",importance=4,first=0,
            evidence="Assisted single-view annotation",confidence="medium",pieces=None,
            plan=cfg.get("plans",{}).get(name,[4,0,40,8] if name=="house" else None)))
    return compile_scene(dict(version=1,scopes=["Gathering"],basis=cfg.get("basis",[0,cfg["frame"][0],48]),review="Assisted",
           frame=cfg["frame"],image_sha256=cfg["image_sha256"],subjects=items),photo)

class Layout:
    def __init__(self,scene):
        self.scene=scene
        self.groups=[]
        self.tags=[]
        self.anchors={}
    def group(self,tag,caption):
        self.tag=tag
        self.groups.append((caption,[]))
    def add(self,file,color,x,z,h,r=I):
        if len(self.groups[-1][1])==12:self.group(self.tag,self.groups[-1][0])
        self.groups[-1][1].append(Pose(str(file)+".dat",color,(480-20*x,-h,20*z-320),r).line())
        self.tags.append(self.tag)
    def person(self,name,x,z,h,r=BACK,seated=False):
        item=self.scene["subjects"][name]
        legs,shirt,hair,c=item["look"]
        short=item["kind"]=="child"
        if not seated:
            z=round(z)
            self.group("ground","Place a smooth stand for the loose display figure.")
            self.add("3068b",70 if h==16 else 2,x,z,h+8)
            h+=8
        origin=h+(20.75 if seated else 24 if short else 40)
        self.group(name,"Seat "+name+" facing the table." if seated else "Stand "+name+" loose on the smooth tile.")
        self.add("73200b-f2" if seated else "41879b" if short else "73200b",legs,x,z,origin,r)
        self.add("76382p00",shirt,x,z,origin+32,r)
        self.add(item.get("head","3626cp88" if name=="elder" else "3626cp01"),14,x,z,origin+56,r)
        self.add(hair,c,x,z,origin+56,r)
        self.anchors[name]=(x,z,origin+44)
    def data(self):
        return ("0 Vignette Gathering\n"+"0 STEP\n".join("\n".join(g)+"\n" for _,g in self.groups)).encode()

def ground(m):
    a=m.add
    m.group("ground","Align six lawn plates in two rows. Keep the front edge toward you.")
    for z in (8,24):
        for x in (8,24,40):a(91405,2,x,z,8)
    m.group("ground","Bridge both rows with green plates. Keep the rear edge clear for the deck.")
    for x in (1,17,46):a(3020,2,x,16,16,RIGHT)
    m.group("garden","Stack round planters and seat the foliage on the outside borders.")
    for x in (2.5,45.5):
        for z in (10.5,22.5,27.5):
            a("3062b",70,x,z,32)
            a(30176,2,x,z,56)

def porch(m):
    a=m.add
    m.group("house","Bridge lawn seams with the timber deck.")
    for x in range(9,40,10):a(3033,70,x,4,16)
    for level in range(7):
        m.group("house","Stack siding and white trim. Keep the central doorway open.")
        h=40+24*level
        for i in range(5):
            x=8+8*i
            if level==6:a(3008,15,x,1.5,h)
            elif i==1:
                for dx in (-3.5,3.5):a(3005,15,x+dx,1.5,h)
            elif level in (2,3,4,5):
                for dx in (-3,3):a(3004,15,x+dx,1.5,h)
                for dx in (-1,1):a(3065,47,x+dx,1.5,h)
            else:a(3008, sand,x,1.5,h)
        for x in (5,13,19,29,37,43):a(3003,15,x,6,h)

def canopy(m):
    a=m.add
    m.group("house","Rest the canopy on the rear wall and porch posts.")
    for x in (8,16,24,32,40):a(3036,72,x,4,192)
    m.group("house","Join canopy panels with contrasting front and rear beams.")
    for x in (9,19,29,39):
        for z in (2,6):a(3030,72,x,z,200)
    m.group("house","Slope the eaves down toward the garden.")
    for x in range(5,44,2):a(3039,72,x,6.5,224,BACK)
    m.group("lights","Space warm bulbs along the eaves.")
    for x in range(5,44,2):a(6141,46,x+.5,6.5,232)
    for i in range(4):
        m.group("house","Build the upper windows and side piers.")
        for x in (17,21,25,29):
            if i in (1,2) and x in (17,25):
                for dx in (-1,1):a(3065,47,x+dx,4.5,224+i*24)
            else:a(3010,15 if i==0 else sand,x,4.5,224+i*24)
    m.group("house","Cap the upper wall and rake both ends of the roof.")
    for x in (19,27):a(3034,72,x,5,304)
    a(2445,72,23,5,312)
    for x in (16,30):a(3022,72,x,5,312)
    for level in range(4):
        for x in range(16+level*2,31-level*2,2):
            edge=x in (16+level*2,30-level*2)
            if edge:a(3039,72,x+(.5 if x<23 else -.5),5,336+24*level,LEFT if x<23 else RIGHT)
            else:a(3003,sand,x,5,336+24*level)
    m.anchors.update(house=(24,4,144),lights=(24,6.5,232))

sand=379

def table(m,t,z):
    a=m.add
    m.group("table","Set four leg stacks. Bridge them with the long tabletop.")
    for h in (32,56):
        for x in (t-1,t+1):
            for dz in (-4,4):a(3003,70,x,z+dz,h)
    a(3029,70,t,z,64,RIGHT)

def meal(m,t,z):
    a=m.add
    m.group("food","Build small sandwiches, fruit and drinks on the table.")
    for d in (-4,0,4):
        a('3068b',15,t+1,z+d,72)
        a(33051,4 if d else 2,t+1,z+d,72)
        for n,c in enumerate((19,2,4,19)):a("3023b",c,t-1,z+d-.5,72+8*n)
        a(3899,15,t-1.5,z+d+1.5,88)
    m.anchors.update(table=(t,z,64),food=(t,z,96),chairs=(t,z,40))

def seat(m,x,z,sign,name):
    a=m.add
    m.group("chairs","Build a seat and stack three bricks along the outside edge for the backrest.")
    a(3003,28,x,z,32)
    a("3068b",70,x,z,40)
    for h in (32,56,80):a(3004,70,x+sign*1.5,z,h,RIGHT)
    m.person(name,x,z,40,RIGHT if sign<0 else LEFT,True)

def dining(m,t,z):
    table(m,t,z)
    meal(m,t,z)
    for sign,names in [(-1,["gold","red","hat"]),(1,["elder","guest","pink"])]:
        for d,name in zip((-5,0,5),names):
            seat(m,t+4*sign,z+d,sign,name)

def grill(m,x,z):
    m.group("grill","Make the dark cabinet, side shelves and raised lid.")
    a=m.add
    for h in (32,56):
        for dz in (-1,1):a(2456,0,x,z+dz,h)
    a(3034,71,x,z-1,64)
    a(3034,71,x,z+1,64)
    for h in (88,112):a(3009,0,x,z-1.5,h)
    for i in (-2,0,2):a("3069b",72,x+i,z-.5,72)
    for i in (-2,0,2):a("3069b",70,x+i,z+.5,72)
    for i in (-2.5,-.5,1.5):a(98138,71,x+i,z+1.5,72)
    m.anchors["grill"]=(x,z,60)

def layout(scene,params):
    t,z,x,k=params
    m=Layout(scene)
    ground(m)
    porch(m)
    m.person("host",16,4.5,16)
    canopy(m)
    grill(m,x,16)
    m.person("cook",x+6,17.5,8,LEFT)
    dining(m,t,z)
    m.person("runner",k,14.5,8,RIGHT)
    m.person("chaser",k+4,17.5,8,RIGHT)
    return m
def probe(m):
    data=m.data()
    sha=digest(data)
    p=Path("build/parts")/sha
    p.mkdir(parents=True,exist_ok=True)
    if not (p/"exports.json").exists():
        (p/"model.ldr").write_bytes(data)
        subprocess.run(["pwsh","-NoProfile","-File","parts_mesh.ps1","-Key",sha],check=True)
    for f,h in json.loads((p/"exports.json").read_bytes()).items():
        require(digest((p/f).read_bytes())==h.lower(),"mesh drift")
    require((p/"model.ldr").read_bytes()==data,"source drift")
    hits=[(int(r["group_a"]),int(r["group_b"]),int(r["crossings"])) for r in read(p/"model-pairs.csv") if int(r["crossings"])]
    return p,hits

def benchmark():
    cfg=json.loads(Path("gathering.json").read_bytes())
    scene=interpret(cfg,(Path.home()/"Downloads/australian_family_bbq.jpg").read_bytes())
    return {k:layout(scene,v) for k,v in cfg["layouts"].items()}

def score(m):
    import math
    errors={}
    for name,(x,z,h) in m.anchors.items():
        a,b,c,d=m.scene["subjects"][name]["box"]
        errors[name]=round(math.hypot(500+19*(x-24)-(a+c)/2,265+9*(z-8)-.78*h-(b+d)/2),2)
    return dict(mean=sum(errors.values())/len(errors),pixels=errors)

def collisions(m,hits):
    lines=placements(m.data())
    def internal(i,j):
        tag=m.tags[i]
        if tag!=m.tags[j] or not m.scene["subjects"].get(tag,{}).get("look"):return False
        a,b=lines[i].split()[-1],lines[j].split()[-1]
        return (a,b)==("76382p00.dat","73200b-f2.dat") or (a in ("4530.dat","40233.dat","3901.dat") and b.startswith("3626c"))
    return [h for h in hits if not internal(*h[:2])]

def baseline():
    from unified import validate
    draft=dict(id="yard",family="gathering",directions=[dict(id="first")],
               reference="australian_family_bbq.jpg",requirements=dict(
               required=["house","table","food","chairs","grill","people"],max_pieces=None,max_usd=None))
    try:validate(dict(schema=1,projects=[draft]))
    except ValueError as e:
        require(str(e)=="project fields","unexpected baseline failure")
        return "Rejected at family validation"
    return "Accepted schema only"

def relations(m):
    a=m.anchors
    t,z,_=a["table"]
    diners=[n for n,r in m.scene["subjects"].items() if r["relation"]=="at chairs"]
    seats=[(24-x/20,16+y/20) for l,tag in zip(placements(m.data()),m.tags)
           if tag=="chairs" and l.endswith("3068b.dat") for x,_,y in [map(float,l.split()[2:5])]]
    return dict(grill_left=a["grill"][0]<t,house_behind=a["house"][1]<z,
                children_right=all(a[n][0]>t+5 for n in ("runner","chaser")),
                cook_near=abs(a["cook"][0]-a["grill"][0])<=6 and abs(a["cook"][1]-a["grill"][1])<=3,
                deck=4<a["host"][0]<44 and 1<a["host"][1]<7,
                seated=len(seats)==len(diners)==6 and sorted(seats)==sorted(a[n][:2] for n in diners),
                food=a["food"][:2]==(t,z) and a["food"][2]>64)

def audit(m,OUT=OUT):
    from production import motions
    from unified import access
    p,h=probe(m)
    require(not collisions(m,h),"unexpected mesh crossings")
    b=read(p/"model-bounds.csv")
    data=m.data()
    paths,n=motions(data,b)
    if hasattr(m,"extra_paths"):paths.extend(m.extra_paths())
    (OUT/"sweep.csv").write_text("".join(",".join(map(str,r))+"\n" for r in paths))
    subprocess.run(["pwsh","-NoProfile","-File","gathering_paths.ps1","-Key",digest(data),"-Folder",OUT.name],check=True)
    hits=read(OUT/"sweep-paths.csv")
    import numpy as np
    boxes=np.array([[float(r[c+str(i)]) for i in range(2) for c in "xyz"] for r in b])
    loose=[]
    for i,r in enumerate(boxes):
        overlap=np.minimum(boxes[:i,3:],r[3:])-np.maximum(boxes[:i,:3],r[:3])
        if r[2]>.2 and not np.any((overlap>=-.2).all(1)&((overlap>.1).sum(1)>=2)):loose.append(i)
    return boxes,dict(internal_pairs=h,access_flags=access(stages(data),b),moves=n,path_hits=hits,
        between_subjects=[r for r in hits if m.tags[int(r["incoming"])]!=m.tags[int(r["prior"])]],
        no_near_neighbor=loose)

def publish():
    import shutil
    from parts_engine import supply_report,evidence
    from unified_book import booklet
    from zipfile import ZipFile,ZIP_DEFLATED
    OUT.mkdir(exist_ok=True,parents=True)
    models=benchmark()
    results={}
    for name,m in models.items():
        p,h=probe(m)
        require(not collisions(m,h) and all(relations(m).values()),"layout conflict "+name)
        folder=render(m.data())
        checked_frames(folder)
        shutil.copyfile(folder/"hero.png",OUT/(name+".png"))
        results[name]=dict(score=score(m),relations=relations(m),model=digest(m.data()),internal_pairs=len(h))
    chosen=min(results,key=lambda k:results[k]["score"]["mean"])
    m=models[chosen]
    data=m.data()
    folder=render(data)
    b,checks=audit(m)
    inv,supply,steps=sequence(m,folder,b,OUT)
    i=len(m.tags)
    deps=dict(model=digest(data),source=m.scene["image_sha256"],family="gathering",direction=dict(id="Backyard"),
              brief=digest(Path("gathering.json").read_bytes()),frames=digest((folder/"artifacts.json").read_bytes()))
    report=dict(dependencies=deps,revision=key(deps),provisional=True,release=False,
           warning="Loose figures and fruit. Check fit.",pieces=i,variants=len(inv),steps=len(steps),
           baseline=baseline(),results=results,chosen=chosen,supply=supply,
           extent=[*b[:,:2].min(0).tolist(),*b[:,3:5].max(0).tolist()],**checks)
    report["holds"]=["Loose people and fruit","Figure interface crossings","Part/color coverage incomplete",
                     "Live supply and physical fit unverified","Creative review pending"]
    for f,obj in [("scene",m.scene),("report",report),("assembly",steps),("subjects",m.tags)]:
        (OUT/(f+".json")).write_text(json.dumps(obj,indent=2))
    booklet(OUT,folder,steps,report)
    page="""<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
    <title>Backyard gathering</title><style>body{max-width:1150px;margin:5vw auto;background:#f5f3eb;color:#173237;font:16px/1.5 system-ui;padding:0 3vw}
    h1,h2{font:normal 40px Georgia}strong,a{color:#9d391e}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(390px,100%),1fr));gap:18px}
    article{background:white;padding:20px;border-radius:9px}img{width:100%}</style>
    <strong>11 / ASSISTED SCENE STUDY</strong><h1>Backyard gathering</h1>
    <p>The original compiler rejected the mixed family. These studies use new recipes and manually annotated positions.
    Lower mean landmark error is better. The score uses a fixed layout projection, independent of the studio camera.</p><section>"""
    for k,r in results.items():
        page+=f'<article><strong>{k.upper()} &nbsp; / &nbsp; {r["score"]["mean"]:.1f} px</strong><img src="{k}.png" alt="{k} CAD"></article>'
    page+=f'</section><h2>{chosen.title()} / {i} pieces</h2><p>{len(steps)} groups · {len(inv)} part/color combinations · {supply["unknown"]} pieces without positive supply evidence</p>'
    page+='<p>Engineering hold. Figures and fruit are loose. Check hair and head fit. Do not order from this draft.</p>'
    page+=' &nbsp; '.join(f'<a href="{f}">{title}</a>' for f,title in [("assembly.pdf","Booklet"),("model.ldr","Model"),("supply.csv","Supply evidence"),("report.json","Audit"),("scene.json","Observations")])
    (OUT/"index.html").write_text(page,encoding="utf8")
    files="index.html scene.json report.json assembly.json subjects.json model.ldr assembly.pdf parts.csv supply.csv centered.png spread.png hero.png sweep.csv sweep-paths.csv".split()
    (OUT/"manifest.json").write_text(json.dumps({f:digest((OUT/f).read_bytes()) for f in files},indent=2))
    with ZipFile(OUT/"phase11.zip","w",ZIP_DEFLATED) as z:
        for f in files+["manifest.json"]:z.write(OUT/f,f)
    return report

def sequence(m,folder,b,OUT):
    import shutil
    from parts_engine import supply_report,evidence
    data=m.data()
    for f in ("model.ldr","hero.png","parts.csv"):shutil.copyfile(folder/f,OUT/f)
    inv=inventory(placements(data))
    supply=supply_report(inv,OUT/"supply.csv",evidence())
    require(Counter({(r["ldraw"],int(r["color"])):int(r["quantity"]) for r in read(OUT/"supply.csv")})==inv,"supply drift")
    steps=[]
    i=0
    counted=Counter()
    for k,((msg,g),rows) in enumerate(zip(m.groups,stages(data),strict=True),1):
        require(g==rows,"step drift")
        parts=[dict(file=f,color=c,qty=n) for (f,c),n in sorted(inventory(g).items())]
        counted.update(inventory(g))
        steps.append(dict(step=k,label=m.tags[i].capitalize(),count=len(g),parts=parts,instruction=msg,
                    placements=g,footprints=b[i:i+len(g),[0,1,3,4]].tolist()))
        i+=len(g)
    require(counted==inv and i==len(b)==len(m.tags),"inventory drift")
    return inv,supply,steps
