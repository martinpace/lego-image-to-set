"""Matched cameras and depth-tested reference comparisons over true CAD triangles."""
import json,subprocess
import numpy as np
from PIL import Image
from pathlib import Path
from tempfile import TemporaryDirectory
from fidelity_study import meshes,TAGS,PROPS,classify
from fidelity import project,box,overlap,measure,palette
from scene import require,digest
from special_mesh import Library
from concepts import OUT,variants
from unified import placements,key
from parts_engine import evidence,status

def matrix(params,offset=0):
    yaw,el,scale,distance,u,v=params
    a,b=np.radians([yaw+offset,el])
    c,s=np.cos(a),np.sin(a)
    p,q=np.cos(b),np.sin(b)
    return np.array([[c,0,s],[s*q,p,-c*q],[-s*p,q,c*p]])*np.array([scale,scale,1/distance])[:,None],np.array([u,v])

def camera(points,params,offset=0):
    m,uv=matrix(params,offset)
    coords=(points-[0,-50,300])@m.T
    coords[...,2]+=1
    require(coords[...,2].min()>0,"behind camera")
    coords[...,2]=1/coords[...,2]
    coords[...,:2]=coords[...,:2]*coords[...,2:]+uv
    return coords

def fit(cfg):
    a=np.asarray(cfg["alignment"],float)
    def residual(params):return (camera(a[:,:3],params)[:,:2]-a[:,3:]).ravel()
    p=np.array([32.,14.,.88,1400.,350.,390.])
    for _ in range(14):
        r=residual(p)
        jac=np.stack([(residual(p+d)-r)/d[i] for i,d in enumerate(np.eye(6)*1e-5)],1)
        p-=np.linalg.lstsq(jac,r,rcond=None)[0]
        p=np.clip(p,[15,4,.5,850,220,280],[52,30,1.4,4500,460,490])
    return p.tolist(),float(np.sqrt(np.mean(residual(p)**2)))

def polygon(shape,vertices):
    y,x=np.indices(shape)
    mask=np.zeros(shape,bool)
    for (a,b),(c,d) in zip(vertices,vertices[1:]+vertices[:1]):
        if d!=b:mask^=((y<b)!=(y<d))&(x<(c-a)*(y-b)/(d-b)+a)
    return mask

ROAD="empty body wheel rear glass lamp inlet mirror trim roof".split()
def car_tag(r):
    x,y,z=map(float,r[2:5])
    c=int(r[1])
    f=r[-1]
    if f in ("55978.dat","56145.dat") and x>0:return "wheel" if z<300 else "rear"
    if f=="7664.dat":return "glass"
    if c==47 and x>0:return "lamp"
    if x>=130 and 200<=z<=280 and c==0:return "mirror"
    if x>=90 and 320<=z<400 and y==-80 and c==0:return "inlet"
    if y<=-136:return "roof"
    return "body" if c==25 else "trim"

def seam_rate(parts):
    edges=0
    for axis in (0,1):
        a=np.moveaxis(parts,axis,0)
        edges+=int(((a[:-1]!=a[1:])&(a[:-1]!=0)&(a[1:]!=0)).sum())
    return edges/max(np.count_nonzero(parts),1)

def score_car(ids,parts,rgb,photo,cfg,target):
    mask=ids!=0
    require(mask.any(),"empty projection")
    matches={}
    for name,rect in cfg["landmarks"].items():
        found=box(ids==ROAD.index(name))
        matches[name]=dict(box=found,iou=overlap(found,rect))
    orange=(photo[:,:,0].astype(int)-photo[:,:,1]>45)&target
    loss=dict(outline=float(1-(mask&target).sum()/(mask|target).sum()),
              landmarks=1-np.mean([r["iou"] for r in matches.values()]),
              paint=palette(photo[orange],rgb[ids==1]),seams=seam_rate(parts))
    weights=cfg["weights"]
    require(set(weights)==set(loss) and all(w>=0 for w in weights.values()) and sum(weights.values())>0,"weights")
    return dict(loss=float(sum(weights[k]*v for k,v in loss.items())/sum(weights.values())),
                losses=loss,landmarks=matches)

def write_views(work,shape,model,car,cfg,params,views,w,h):
    streams=[(work/f"v{i}.bin").open("wb") for i in range(len(views))]
    try:
        for f in streams:np.array([w,h],"<i4").tofile(f)
        rows=placements(model)
        for i,line in enumerate(rows,1):
            r=line.split()
            tag=ROAD.index(car_tag(r)) if car else TAGS.index(classify(r,160,i>len(rows)-35))
            tri,paint=shape(r[-1],int(r[1]))
            world=tri@np.array(r[5:14],float).reshape(3,3).T+np.array(r[2:5],float)
            normal=np.cross(world[:,1]-world[:,0],world[:,2]-world[:,0])
            normal/=np.maximum(1e-8,np.linalg.norm(normal,axis=1))[:,None]
            light=.66+.34*np.abs(normal@np.array([.32,-.65,.68]))
            a=np.empty((len(tri),11),"<f4")
            a.view("<i4")[:,0]=tag+32*i
            a.view("<i4")[:,1]=(paint*light[:,None]).astype(np.int32)@np.array([1,256,65536])
            for v,f in zip(views,streams):
                pts=camera(world,params,v) if car else project((world-[0,-32,160])*[-.05,-.05,.05],cfg["wall"],cfg["vanishing"],v,40)
                a[:,2:]=pts.reshape(-1,9)
                f.write(a.tobytes())
    finally:
        for f in streams:f.close()
    subprocess.run(["pwsh","-NoProfile","-File","depth.ps1",str(work)],check=True)
    n=w*h
    for i,v in enumerate(views):
        raw=(work/f"v{i}.bin.raw").read_bytes()
        rgb=np.frombuffer(raw,np.uint8,count=3*n).reshape(h,w,3)
        ids,cov,parts=np.frombuffer(raw,"<i4",offset=3*n).reshape(3,h,w)
        yield v,rgb,ids,cov,parts

def assess(batch=variants,filename="search.json"):
    OUT.mkdir(parents=True,exist_ok=True)
    lib=Library("C:/Program Files/LeoCAD/library.bin")
    shape=meshes(lib)
    db=evidence()
    rows=[]
    for family,style,data,report in batch():
        car=family=="coupe"
        cfg=json.loads(Path(family+"-fidelity.json").read_bytes())
        source=Path.home()/"Downloads"/("sportscar_example.webp" if car else "rdr2_house.jpg")
        expected=json.loads(Path("coupe.json").read_bytes()) if car else cfg
        require(digest(source.read_bytes())==expected["image_sha256"],"wrong reference")
        photo=np.asarray(Image.open(source).convert("RGB"))
        h,w=photo.shape[:2]
        if car:
            params,residual=fit(cfg)
            target=polygon((h,w),cfg["contour"])
        else:params,residual,target=None,None,None
        views=cfg["views"] if car else cfg["focals"]
        sha=digest(data)
        out=OUT/sha[:16]
        out.mkdir(exist_ok=True)
        (out/"model.ldr").write_bytes(data)
        scores=[]
        with TemporaryDirectory(dir=OUT) as tmp:
            for v,rgb,ids,cov,parts in write_views(Path(tmp),shape,data,car,cfg,params,views,w,h):
                if car:m=score_car(ids,parts,rgb,photo,cfg,target)
                else:
                    m=measure(cfg,TAGS,ids,cov,rgb,photo,PROPS)
                    m["seams"]=seam_rate(parts)
                scores.append(dict(view=v,**m))
                if v==views[0]:
                    Image.fromarray(np.dstack((rgb,((ids!=0)*255).astype("uint8")))).save(out/"projection.png")
        unknown=sum(status(db.get((l.split()[-1],int(l.split()[1])),[]))[0] not in ("history","snapshot") for l in placements(data))
        row=dict(family=family,style=style,sha=sha,views=scores,mean=float(np.mean([s["loss"] for s in scores])),
                 pieces=len(placements(data)),unknown=unknown,camera=params,fit_rmse=residual,checks=report,
                 reference=expected["image_sha256"],config=key(cfg))
        (out/"score.json").write_text(json.dumps(row,indent=2))
        rows.append(row)
        print(family,style,round(row["mean"],5),unknown,flush=True)
    lib.zip.close()
    (OUT/filename).write_text(json.dumps(rows,indent=2))

def refine():
    from concepts import coupe,ranch,bounds_fn
    from itertools import product
    lib=Library("C:/Program Files/LeoCAD/library.bin")
    rows=json.loads((OUT/"search.json").read_bytes())
    try:
        for family,make,axes in [("coupe",lambda s:coupe(s,bounds_fn(lib),evidence()),("mirror","inlet")),
                                 ("ranch",ranch,("lamp","approach","casks"))]:
            best=min((r for r in rows if r["family"]==family and not r["unknown"]),key=lambda r:r["mean"])
            for flags in product([False,True],repeat=len(axes)):
                if not any(flags):continue
                style=dict(best["style"])
                for name,on in zip(axes,flags):
                    if on:style[name]={"approach":40,"casks":-20}.get(name,True)
                data,report=make(style)
                yield family,style,data,dict(report,parent=best["sha"])
    finally:lib.zip.close()

if __name__=="__main__":
    assess()
    assess(refine,"refined.json")
