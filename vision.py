"""Local projective sampling of user-delimited architectural planes."""
from math import hypot
from statistics import mean
from itertools import groupby

def project(quad):
    (x,y),(u,v),(a,b),(s,t)=quad
    dx,dy=x-u+a-s,y-v+b-t
    det=(u-a)*(t-b)-(s-a)*(v-b)
    if abs(det)<1e-6:raise ValueError("degenerate plane")
    g=(dx*(t-b)-dy*(s-a))/det
    h=(dy*(u-a)-dx*(v-b))/det
    def sample(i,j):
        d=1+g*i+h*j
        return (x+(u-x+g*u)*i+(s-x+h*s)*j)/d,(y+(v-y+g*v)*i+(t-y+h*t)*j)/d
    return sample

def profile(im,quad,vertical=False,window=(.1,.9)):
    pos=project(quad)
    def lum(i,j):
        x,y=pos(i,j)
        return im.getpixel((round(x*(im.width-1)),round(y*(im.height-1))))
    return [round(mean(lum(u,t) if vertical else lum(t,u) for u in
                  (window[0]+(k+.5)/80*(window[1]-window[0]) for k in range(80))),1)
            for t in ((i+.5)/120 for i in range(120))]

def bands(values,bright=True,contrast=22):
    smooth=[mean(values[max(0,i-1):i+2]) for i in range(len(values))]
    lo,hi=sorted(smooth)[5],sorted(smooth)[-6]
    if hi-lo<contrast:return []
    cut=(lo+hi)/2
    hits=[]
    for active,series in groupby(range(len(values)),lambda i:(smooth[i]>cut)==bright):
        row=list(series)
        if active and len(row)>=3:hits.append([row[0],row[-1]+1])
    return hits

def recognize(im,view):
    if min(im.size)<80:raise ValueError("image too small")
    gray=im.convert("L")
    traces={}
    for key,window in [("roof",(.08,.92)),("front",(.36,.61)),("side",(.08,.88))]:
        if key not in view and key=="side":continue
        q=view[key]
        if len(q)!=4 or any(not (0<=x<=1 and 0<=y<=1) for x,y in q):raise ValueError("plane bounds")
        turns=[(b[0]-a[0])*(c[1]-b[1])-(b[1]-a[1])*(c[0]-b[0])
               for a,b,c in zip(q,q[1:]+q[:1],q[2:]+q[:2])]
        if min(turns)<=0<=max(turns):raise ValueError("nonconvex plane")
        traces[key]=profile(gray,q,key=="roof",window)
    roof=bands(traces["roof"])
    side=bands(traces["side"]) if "side" in traces else []
    # A dark central span may be interrupted by a narrow mullion.
    dark=[r for r in bands(traces["front"],False) if r[1]-r[0]>=8 and r[0]>=10 and r[1]<=110]
    w=view["width"]
    portal=0
    if dark:
        left,right=dark[0][0],dark[-1][1]
        if left<66 and right>54:
            portal=min((4,6,8),key=lambda n:abs(n-w*(right-left)/120))
    q=view["front"]
    def length(i,j):
        return hypot(im.width*(q[i][0]-q[j][0]),im.height*(q[i][1]-q[j][1]))
    ratio=(length(0,3)+length(1,2))/(length(0,1)+length(3,2))
    params=dict(width=w,bays=len(roof),braces=len(side),opening=portal,
                courses=min((4,6,8),key=lambda h:abs(h-w*ratio/1.2)))
    return dict(parameters=params,profiles=traces,roof_fields=roof,side_bands=side,
                dark_front=dark,apparent_ratio=round(ratio,3),
                assumptions=["Manual planes and stud scale","Centered portal inferred from shadow; occlusion possible",
                             "Mirrored side, inferred rear, six studs per bay and hidden spine"])
