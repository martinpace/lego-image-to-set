"""Nominal LDraw surface bounds and orthographic candidate previews."""
from functools import lru_cache
import zipfile

import numpy as np
from PIL import Image, ImageDraw


class Library:
    def __init__(self, path):
        self.zip = zipfile.ZipFile(path)
        self.paths = {p.lower():p for p in self.zip.namelist()}

    @lru_cache(None)
    def lines(self, name):
        key = name.lower().replace(chr(92),"/")
        for root in ("ldraw/parts/","ldraw/p/"):
            if root+key in self.paths:
                return [l.split() for l in self.zip.read(self.paths[root+key]).decode("utf8").splitlines() if l.strip()]
        raise ValueError("Unknown LDraw file "+name)

    def faces(self, rows, color=16, origin=None, matrix=None):
        if origin is None:
            origin, matrix = np.zeros(3), np.eye(3)
        for row in rows:
            if row[0] not in ("1","3","4"):
                continue
            paint = color if row[1]=="16" else int(row[1],0)
            if row[0]=="1":
                offset = origin + matrix @ np.array(row[2:5],float)
                rotation = matrix @ np.array(row[5:14],float).reshape(3,3)
                yield from self.faces(self.lines(row[14]),paint,offset,rotation)
            else:
                yield paint, np.array(row[2:],float).reshape(-1,3) @ matrix.T + origin


def preview(lib, lines, target, portrait=False):
    faces = list(lib.faces([line.split() for line in lines]))
    points = np.vstack([p for _,p in faces])
    size = (points.max(0)-points.min(0))/20
    center = (points.max(0)+points.min(0))/2
    palette = {1:(16,92,161),14:(250,200,16),0:(43,42,46),70:(107,59,36),308:(68,42,28),15:(245,241,232),
               6:(112,69,43),4:(173,36,32),72:(80,83,86)}
    canvas = Image.new("RGB",(1600,800),"#f6f2e9")
    draw = ImageDraw.Draw(canvas)
    for x,angle in [(400,np.pi),(1200,2.42)] if portrait else [(400,1.57),(1200,.48)]:
        c,s = np.cos(angle),np.sin(angle)
        rot = np.array([[c,0,s],[0,1,0],[-s,0,c]])
        rot = np.array([[1,0,0],[0,.98,.199],[0,-.199,.98]]) @ rot
        polys = []
        for color,vertices in faces:
            p = (vertices-center) @ rot.T
            a,b,d = p[:3]
            normal = np.cross(b-a,d-a)
            if normal[2]<0:
                normal *= -1
            light = .84 + .48*normal.dot([-.4,-.7,.5])/max(.00001,np.linalg.norm(normal))
            rgb = tuple(min(255,int(v*light+5)) for v in palette.get(color,(125,119,108)))
            polys.append((p[:,2].mean(),[tuple(xy) for xy in p[:,:2]*(6 if portrait else 3.8)+[x,400]],rgb))
        for _,poly,rgb in sorted(polys,key=lambda t:t[0]):
            draw.polygon(poly,rgb)
    canvas.resize((800,400),Image.Resampling.LANCZOS).save(target)
    return [round(float(v),3) for v in size]
