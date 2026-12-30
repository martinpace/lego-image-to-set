"""Reference-space comparison for tagged, depth-tested CAD projections."""
import numpy as np


def project(points,wall,vanishing,focal,width):
    left,right,floor=wall
    cx,cy=vanishing
    if not (width>0 and right>left and focal>0):
        raise ValueError("invalid camera")
    scale=(right-left)/width
    x,y,z=np.moveaxis(points,-1,0)
    inv=1-z*scale/focal
    if np.any(inv<=0):
        raise ValueError("geometry behind camera")
    return np.stack((cx+((left+right)/2-cx+x*scale)/inv,
                     cy+(floor-cy-y*scale)/inv,1/inv),axis=-1)


def box(mask):
    y,x=np.nonzero(mask)
    return [int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1)] if len(x) else None


def overlap(a,b):
    if a is None:
        return 0.
    def area(p):
        return max(0,p[2]-p[0])*max(0,p[3]-p[1])
    inter=area([max(a[0],b[0]),max(a[1],b[1]),min(a[2],b[2]),min(a[3],b[3])])
    return inter/(area(a)+area(b)-inter)


def roofline(mask,guide):
    xs,ys=np.array(guide).T
    if not np.all(np.diff(xs)>0):
        raise ValueError("unordered silhouette")
    x=np.arange(xs[0],xs[-1]+1)
    target=np.clip(np.interp(x,xs,ys),0,len(mask))
    columns=mask[:,x]
    actual=np.where(columns.any(axis=0),columns.argmax(axis=0),len(mask))
    return float(np.abs(actual-target).mean())


def palette(a,b):
    # Average marginal channel quantile error. Robust to small translations.
    if not len(a) or not len(b):
        return 1.
    q=np.linspace(.05,.95,19)
    return float(np.abs(np.quantile(a,q,axis=0)-np.quantile(b,q,axis=0)).mean()/255)


def measure(cfg,tags,ids,cover,rgb,photo,props):
    landmarks={}
    for key,target in cfg["targets"].items():
        tag=tags.index(key)
        visible=ids==tag
        rect=box(visible)
        projected=int(np.count_nonzero(cover & (1<<tag)))
        landmarks[key]=dict(box=rect,iou=overlap(rect,target),
                            visibility=float(visible.sum()/projected) if projected else None)
    colors={}
    for name,(x,y,u,v) in cfg["palette"].items():
        a=photo[y:v,x:u].reshape(-1,3)
        b=rgb[ids==tags.index(name)]
        colors[name]=dict(error=palette(a,b),reference=np.median(a,axis=0).astype(int).tolist(),
                          render=np.median(b,axis=0).astype(int).tolist() if len(b) else None)
    roof=roofline((cover & sum(1<<i for i,key in enumerate(tags) if i and key not in props))!=0,cfg["top"])
    losses=dict(roof=roof/len(ids),colors=sum(v["error"] for v in colors.values())/len(colors))
    for name,is_prop in [("architecture",False),("props",True)]:
        group=[1-v["iou"] for k,v in landmarks.items() if (k in props)==is_prop]
        losses[name]=sum(group)/len(group)
    weights=cfg["weights"]
    if set(weights)!=set(losses) or min(weights.values())<0 or sum(weights.values())<=0:
        raise ValueError("invalid weights")
    return dict(loss=sum(weights[k]*v for k,v in losses.items())/sum(weights.values()),
                losses=losses,roof_pixels=roof,landmarks=landmarks,colors=colors)
