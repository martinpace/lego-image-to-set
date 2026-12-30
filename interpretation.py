"""Local semantic observations + measured image evidence. No remote inference."""
import json,math
from pathlib import Path
from architecture import check
from design_search import canonical,digest,write

def edge(gray,hint,scale):
    """Fit a line inside a proposed strip using consensus across its length."""
    import numpy as np
    p,q,r=hint
    p,q=np.array(p)*scale,np.array(q)*scale
    mid=(p+q)*.5
    length=np.linalg.norm(q-p)
    check(length>=12 and 0<r<=80,"invalid line strip")
    direction=(q-p)/length
    normal=np.array([-direction[1],direction[0]])
    reach=max(1,round(r*scale))
    check(reach<=200,"strip too wide")
    samples=np.linspace(-.5,.5,min(140,max(16,int(length))))
    offsets=np.arange(-reach,reach+1)
    angles=np.arange(-4,4.01,.5)
    u=samples[None,None,:]*length
    v=offsets[None,:,None]+np.tan(np.deg2rad(angles))[:,None,None]*u
    h,w=gray.shape
    x=mid[0]+direction[0]*u+normal[0]*v
    y=mid[1]+direction[1]*u+normal[1]*v
    gap=max(1,round(2*scale))
    def sample(side):
        a=np.rint(x+side*normal[0]*gap).astype(int)
        b=np.rint(y+side*normal[1]*gap).astype(int)
        return gray[b.clip(0,h-1),a.clip(0,w-1)]
    delta=sample(1)-sample(-1)
    delta[(x<gap)|(y<gap)|(x>=w-gap)|(y>=h-gap)]=0
    consensus=np.abs(np.clip(delta,-55,55).mean(axis=2))
    score=consensus-abs(offsets)[None,:]*.14/scale-abs(angles)[:,None]*.32
    i,j=np.unravel_index(score.argmax(),score.shape)
    contrast=float(consensus[i,j])
    support=float((np.sign(delta[i,j].mean())*delta[i,j]>=10).mean())
    ok=contrast>=9 and support>=.42
    d=float(offsets[j]) if ok else 0.
    slope=math.tan(math.radians(angles[i])) if ok else 0.
    center=mid+normal*d
    tangent=direction+normal*slope
    ends=[((center+tangent*length*k)/scale).round(2).tolist() for k in (-.5,.5)]
    return dict(points=ends,position=round(float(center[np.argmax(abs(normal))])/scale,2),
        axis=int(np.argmax(abs(normal))),support=round(support,3),contrast=round(contrast,2),
        offset=round(d/scale,2),status="supported" if ok else "prior only")

def intersect(a,b):
    (x,y),(u,v)=a
    (i,j),(k,l)=b
    det=(u-x)*(l-j)-(v-y)*(k-i)
    check(abs(det)>1e-4,"parallel guides")
    t=((i-x)*(l-j)-(j-y)*(k-i))/det
    return [round(x+t*(u-x),2),round(y+t*(v-y),2)]

def pitch(gray,region,period,scale):
    """Estimate repeat spacing after removing gradual changes in lighting."""
    import numpy as np
    x,y,r,b=[round(k*scale) for k in region]
    trace=np.median(gray[y:b,x:r],axis=1)
    step=max(1,round(4*scale))
    residual=trace[step:-step]-(trace[:-step*2]+trace[step*2:])*.5
    points=[]
    for lag in range(max(2,round(period[0]*scale)),round(period[1]*scale)+1):
        if len(residual)<3*lag or np.std(residual)<1:continue
        a=residual[:-lag];b=residual[lag:]
        if np.std(a)*np.std(b)>0:points.append((float(np.corrcoef(a,b)[0,1]),lag))
    if not points:return None
    score,lag=max(points)
    return dict(period=round(lag/scale,2),correlation=round(score,3)) if score>=.25 else None

def measure(image,obs,shift=0):
    import numpy as np
    from PIL import ImageOps
    im=ImageOps.exif_transpose(image).convert("RGB")
    w,h=obs["frame"]
    scale=im.width/w
    check(abs(im.height-h*scale)<1 and scale>=.25,"reference aspect or resolution mismatch")
    gray=np.asarray(im.convert("L"),dtype=np.float32)
    guides={}
    for key,(a,b,r) in obs["guides"].items():
        guides[key]=edge(gray,[[a[0]+shift,a[1]+shift],[b[0]+shift,b[1]+shift],r],scale)
    junctions={}
    for key,(a,b) in obs.get("junctions",{}).items():
        xy=intersect(guides[a]["points"],guides[b]["points"])
        junctions[key]=dict(xy=xy,outside=not (0<=xy[0]<w and 0<=xy[1]<h),
                            supported=all(guides[k]["status"]=="supported" for k in (a,b)))
    colors={}
    for key,(a,b,c,d) in obs["palette"].items():
        check(0<=a<c<=w and 0<=b<d<=h,"palette region outside frame")
        sample=np.asarray(im.crop(tuple(round(x*scale) for x in (a,b,c,d)))).reshape(-1,3)
        check(len(sample)>0,"empty color sample")
        colors[key]="#%02x%02x%02x"%tuple(np.median(sample,axis=0).astype(int))
    texture={}
    for row in obs.get("texture",[]):
        samples=[pitch(gray,region,row["period"],scale) for region in row["regions"]]
        values=[s["period"] for s in samples if s]
        spacing=float(np.median(values)) if len(values)>=2 and max(values)-min(values)<=2 else None
        texture[row["component"]]=dict(samples=samples,period=spacing)
    return dict(guides=guides,junctions=junctions,colors=colors,texture=texture)

def resolve(obs,e):
    guides=e["guides"]
    def coord(k,axis):
        if type(k) in (int,float):return k
        if k in guides:
            check(guides[k]["axis"]==axis,"wrong guide axis "+k)
            return guides[k].get("used",guides[k]["position"])
        return e["junctions"][k]["xy"][axis]
    left,right,base=obs["basis"]
    x0=coord(left,0);y0=coord(base,1);width=coord(right,0)-x0
    check(width>0,"reversed reference width")
    nodes={}
    for key,parent,kind,color,source,z,d,shape in obs["components"]:
        check(key.isidentifier() and key not in nodes and (parent in nodes or (not nodes and parent is None)),"invalid component tree")
        check(source in ("measured","partial","semantic") and d>0 and color in e["colors"],"component data")
        pts=[[coord(a,0),coord(b,1)] for a,b in shape]
        if len(pts)==2:
            (a,b),(c,f)=pts
            check(a<c and b<f,"collapsed component "+key)
            pts=[[a,b],[c,b],[c,f],[a,f]]
        check(len(pts)>=3,"polygon")
        links=sorted({v for pair in shape for v in pair if isinstance(v,str)})
        weak=[k for k in links if (guides[k].get("review",True) if k in guides else not e["junctions"][k]["supported"])]
        nodes[key]=dict(parent=parent,kind=kind,material=color,source=source,anchors=links,
            weak=weak,profile=[[round((x-x0)/width,5),round((y0-y)/width,5)] for x,y in pts],
            front=z,depth=d,note=obs["notes"].get(key,""))
    for key,texture in e.get("texture",{}).items():
        if texture["period"]:nodes[key]["siding_pitch"]=round(texture["period"]/width,5)
    for key,n in obs.get("repeats",[]):
        check(type(n)==int and n>0,"repeat count")
        nodes[key]["count"]=n
    return dict(kind="elevation",components=nodes,palette=e["colors"],depth_status="assumed",
                projection=dict(origin=[x0,y0],width=round(width,3),frame=obs["frame"]))

def grid(node,width):
    check(type(width)==int and 8<=width<=200,"invalid stud scale")
    components={}
    deviations=[]
    for k,n in node["components"].items():
        pts=[[round(x*width),round(y*width*2.5)] for x,y in n["profile"]]
        deviations.extend(math.hypot(a/width-x,b/(width*2.5)-y) for (a,b),(x,y) in zip(pts,n["profile"]))
        components[k]=dict(profile=pts,front=round(n["front"]*width),depth=max(1,round(n["depth"]*width)),
                           merged_vertices=len(pts)-len(set(map(tuple,pts))),
                           collapsed=len(set(map(tuple,pts)))<3)
    return dict(wall_studs=width,components=components,max_error_pct=round(max(deviations)*100,2),
                mean_error_pct=round(sum(deviations)/len(deviations)*100,2),
                collapsed=[k for k,c in components.items() if c["collapsed"]])

def interpret(image_path,observations,root=Path("build/interpretation")):
    from PIL import Image
    from io import BytesIO
    obs=json.loads(observations.read_text(encoding="utf-8-sig"))
    check(obs["version"]==1,"observation version")
    raw=image_path.read_bytes()
    check(not obs.get("image_sha256") or obs["image_sha256"]==digest(raw),"wrong reference")
    with Image.open(BytesIO(raw)) as im:
        check(im.width*im.height<=24000000,"large reference")
        report=measure(im,obs)
        sweeps=[measure(im,obs,i) for i in (-4,4)]
        if im.width>=obs["frame"][0]*.75 and im.getexif().get(274,1)==1:
            reduced=measure(im.resize((round(im.width*.75),round(im.height*.75)),Image.Resampling.LANCZOS),obs)
            report["reduced_drift"]={k:round(abs(r["position"]-report["guides"][k]["position"]),2)
                                     for k,r in reduced["guides"].items()}
    for key,g in report["guides"].items():
        g["shift_drift"]=round(max(abs(s["guides"][key]["position"]-g["position"]) for s in sweeps),2)
        g["review"]=g["status"]!="supported" or g["shift_drift"]>5 or any(s["guides"][key]["status"]!="supported" for s in sweeps)
        axis=g["axis"]
        a,b,r=obs["guides"][key]
        prior=(a[axis]+b[axis])/2
        # Avoid accepting a distractor at the boundary of the search strip.
        g["used"]=prior if g["review"] and abs(g["offset"])>=.9*r else g["position"]
    check(any(not g["review"] for g in report["guides"].values()),"no stable image evidence")
    node=resolve(obs,report)
    def span(key):
        xs=[p[0] for p in node["components"][key]["profile"]]
        return max(xs)-min(xs)
    report["pitch_checks"]=[]
    for unit,bank in obs.get("pitch_checks",[]):
        ratio=span(bank)/span(unit)
        report["pitch_checks"].append(dict(unit=unit,group=bank,width_ratio=round(ratio,2),
          suggested_count=round(ratio),agrees=round(ratio)==node["components"][bank].get("count")))
    report["status"]="interpretation only / creative review pending"
    ref=dict(image_sha256=digest(raw),observations_sha256=digest(canonical(obs)),subject=obs["subject"],
             assumptions=obs["assumptions"],excluded=obs["context"])
    spec=dict(version=1,reference=ref,volumes=dict(main=node),choices=[],requirements={})
    report["reference"]=ref
    scales=[grid(node,n) for n in obs["scales"]]
    with Image.open(BytesIO(raw)) as im:
        report["boundaries"]=boundary_check(im,node)
        for scale in scales:scale["boundaries"]=boundary_check(im,node,scale)
    eligible=[s for s in scales if not s["collapsed"] and s["boundaries"]["aligned"]>s["boundaries"]["displaced"]]
    report["preferred_wall_studs"]=max(eligible,key=lambda s:s["boundaries"]["aligned"])["wall_studs"] if eligible else None
    folder=root/digest(canonical([spec,report,scales]))[:16]
    folder.mkdir(parents=True,exist_ok=True)
    for name,data in (("evidence",report),("intent",spec),("scales",scales),("observations",obs)):
        write(folder/(name+".json"),data)
    from elevation_review import render
    render(folder,raw,spec,report,scales)
    print(folder,len(node["components"]),"components",len(report["guides"]),"guides")
    return folder

def boundary_check(image,node,grid_study=None):
    """Contrast near projected outlines compared with displaced copies in the same image."""
    import numpy as np
    from PIL import ImageOps
    gray=np.asarray(ImageOps.exif_transpose(image).convert("L"),dtype=np.float32)
    h,w=gray.shape
    projection=node["projection"]
    factor=w/projection["frame"][0]
    origin=np.array(projection["origin"])
    totals=np.zeros((5,2),dtype=np.int64)
    detail={}
    for k,c in node["components"].items():
        points=np.array(c["profile"])
        if grid_study:
            points=np.array(grid_study["components"][k]["profile"])/np.array([1,2.5])/grid_study["wall_studs"]
        points=(origin+points*projection["width"]*[1,-1])*factor
        counts=np.zeros_like(totals)
        for a,b in zip(points,np.roll(points,-1,axis=0)):
            d=b-a
            length=np.linalg.norm(d)
            if length<8*factor:continue
            n=np.array([-d[1],d[0]])/length
            center=np.linspace(a,b,max(3,int(length/(3*factor))))[1:-1]
            offsets=np.array([[0,0],[29,37],[-29,37],[29,-37],[-29,-37]])*factor
            probes=center[None,:,:]+offsets[:,None,:]
            probes=probes[:,:,None,:]+np.arange(-5,6)[None,None,:,None]*n*factor
            x,y=np.rint(probes).astype(int).transpose(3,0,1,2)
            valid=((x>=0)&(x<w)&(y>=0)&(y<h)).all(axis=2).all(axis=0)
            trace=gray[y.clip(0,h-1),x.clip(0,w-1)]
            hits=(abs(trace[:,:,4:]-trace[:,:,:-4]).max(axis=2)>=25)
            counts[:,0]+=hits[:,valid].sum(axis=1)
            counts[:,1]+=valid.sum()
        totals+=counts
        if counts[0,1]:detail[k]=round(float(counts[0,0]/counts[0,1]),4)
    check(totals[0,1]>0,"no visible profile samples")
    rates=totals[:,0]/totals[:,1]
    return dict(samples=int(totals[0,1]),aligned=round(float(rates[0]),4),
                displaced=round(float(rates[1:].mean()),4),components=detail)
