"""Read only the accepted Amber Cache file. Split courses for the build guide."""
from collections import Counter
import csv
import hashlib
from pathlib import Path
import procure
import chest

work = Path("build/book")
out = Path("output/pdf")
def read(p):
    with p.open(newline="") as f:
        return list(csv.DictReader(f))

data = procure.MODEL.read_bytes()
order, report, total = procure.prepare(data,read(Path("pab-us-20261228.csv")))
lookup = {(r["ldraw"],r["ldraw_color"]):r for r in report}
def piece(line):
    f=line.split()
    x,h,z=map(int,f[2:5])
    w,d=chest.SIZES[int(f[-1][:-4])]
    if " ".join(f[5:14])==chest.LONG_Z:
        w,d=d,w
    return lookup[f[-1],int(f[1])]["elementId"],(x+120-10*w)//20,(z+120-10*d)//20,w,d,-h//24

raw = [[l for l in s.splitlines() if l.startswith("1 ")] for s in data.decode().split("0 STEP")]
rim = [l for l in raw[8] if not l.endswith("3006.dat")]
steps = raw[:8]+[rim,[l for l in raw[8] if l.endswith("3006.dat")],raw[9][:12],raw[9][12:21],raw[9][21:]]
pieces = [[piece(l) for l in step] for step in steps]
counts = [Counter(p[0] for p in step) for step in pieces]
bom = sum(counts, Counter())
if Counter(sum(steps,[]))!=Counter(sum(raw,[])) or sum(bom.values())!=153:
    raise ValueError("Placement mismatch")
for path in [procure.OUT/"pick-a-brick.csv",Path("pab-preview-20261228.csv")]:
    rows=read(path)
    if len(rows)!=len(bom) or {r["elementId"]:int(r["quantity"]) for r in rows}!=bom:
        raise ValueError(path)
if __name__=="__main__":
    work.mkdir(exist_ok=True,parents=True)
    (work/"guide.ldr").write_bytes(("0 Amber Cache instructions\r\n0 Name: guide.ldr\r\n0 Author: lego-image-to-set\r\n"+"\r\n0 STEP\r\n".join("\r\n".join(s) for s in steps)+"\r\n").encode())
    print(counts)
