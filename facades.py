"""Measure repeated enclosed dark panes, separate from continuous cladding lines."""
from collections import deque
from statistics import median
from vision import bands,profile

def windows(gray,box):
    x0,y0,x1,y1=box
    W,H=x1-x0,y1-y0
    if W<12 or H<12 or W*H>1000000:raise ValueError("facade sampling area")
    values={(x,y):gray.getpixel((x+x0,y+y0)) for y in range(H) for x in range(W)}
    threshold=median(values.values())-32
    mask={p for p,v in values.items() if v<threshold}
    panes=[]
    while mask:
        queue=deque([mask.pop()])
        block=[]
        while queue:
            x,y=queue.popleft()
            block.append((x,y))
            for p in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
                if p in mask:
                    mask.remove(p)
                    queue.append(p)
        xs,ys=zip(*block)
        l,t,r,b=min(xs),min(ys),max(xs)+1,max(ys)+1
        w,h=r-l,b-t
        if (0<l and 0<t and r<W and b<H and w>=max(3,W*.055) and h>=max(3,H*.07)
            and .45<=w/h<=2.5 and len(block)>=.75*w*h):
            panes.append((l,t,r,b))
    rows=[]
    for p in sorted(panes,key=lambda p:p[1]):
        for row in rows:
            q=row[0]
            if abs(p[1]-q[1])<=max(1,H*.04) and abs(p[3]-q[3])<=max(1,H*.04):
                row.append(p)
                break
        else:rows.append([p])
    result=[]
    for row in rows:
        if len(row)<2:continue
        row.sort()
        widths=[r-l for l,t,r,b in row]
        pitch=[b[0]-a[0] for a,b in zip(row,row[1:])]
        if max(widths)<=1.4*min(widths) and max(pitch)<=1.35*min(pitch):
            result.append(row)
    return result

def radial(im,view):
    gray=im.convert("L")
    w,h=view["size"]
    def point(p):
        x,y=p
        if not (0<=x<w and 0<=y<h):raise ValueError("point outside calibration")
        return round(x*(im.width-1)/(w-1)),round(y*(im.height-1)/(h-1))
    rect=view["shaft"]
    box=(*point(rect[:2]),*point(rect[2:]))
    x,y,r,b=box
    rows=windows(gray,box)
    if len(rows)>3 or any(len(row)>2 for row in rows):
        raise ValueError("window layout exceeds two columns by three rows")
    height=max(4,min(8,round(10*(b-y)/(r-x)/1.2)))
    # Top-to-bottom rows projected onto distinct courses.
    levels=sorted({min(height-1,int(height*(1-(row[0][1]+row[0][3])/(2*(b-y))))) for row in rows})
    if len(levels)!=len(rows):raise ValueError("overlapping window courses")
    arms=[]
    traces=[]
    for item in view["arms"]:
        def sample(anchor):
            if anchor is None:return None
            u,v=point(anchor)
            return median(gray.getpixel((i,j)) for i in range(max(0,u-3),min(im.width,u+4))
                          for j in range(max(0,v-3),min(im.height,v+4)))
        readings=list(map(sample,item["pods"]))
        curve=[]
        hits=[]
        if "strip" in item:
            for p in item["strip"]:point(p)
            curve=profile(gray,[(i/w,j/h) for i,j in item["strip"]])
            hits=bands(curve,False)
        slots=[p for p in hits if 5<=p[1]-p[0]<=30 and p[0]>0 and p[1]<120]
        traces.append(dict(pod_medians=readings,profile=curve,dark_runs=hits,slots=slots,
                           possible_occlusion=any(b-a>30 for a,b in hits)))
        arms.append(dict(length=item["length"],roof=item["roof"],
                         pods=[v is not None and v<100 for v in readings],vents=min(3,len(slots))))
    return dict(parameters=dict(courses=height,crown_style=view["crown"],arms=arms,windows=levels),
                window_rows=rows,arm_samples=traces,assumptions=view.get("inferred",[]))
