"""Nominal direct bearings, in assembly order. Distances are stud counts."""
from collections import defaultdict
from itertools import groupby

def runs(cells,bearing,axis):
    """Separate a gap bounded on both sides, an end projection and an unborne line."""
    longest=[0,0,0]
    for _,line in groupby(sorted(cells,key=lambda c:(c[1-axis],c[axis])),lambda c:c[1-axis]):
        flags=[c in bearing for c in line]
        if not any(flags):
            longest[2]=max(longest[2],len(flags))
            continue
        n=0
        for i,hit in enumerate(flags):
            if hit:
                k=int(n==i)
                longest[k]=max(longest[k],n)
                n=0
            else:n+=1
        longest[1]=max(longest[1],n)
    return dict(zip(("bridge","overhang","unborne_line"),longest))

def analyze(steps):
    tops=defaultdict(set)
    partial=[]
    skipped=index=0
    for number,group in enumerate(steps,1):
        for p in group:
            index+=1
            if p.turn>=4:
                skipped+=1
                continue
            cells=p.bearing_cells()
            contacts=cells & tops[p.level]
            if p.level and contacts!=cells:
                partial.append(dict(step=number,index=index,part=p.part,level=p.level,
                    supported=len(contacts),area=len(cells),x=runs(cells,contacts,0),
                    z=runs(cells,contacts,1),unsupported=sorted(cells-contacts)))
            tops[p.level+p.size[2]].update(p.studs())
    return dict(partial_count=len(partial),special_excluded=skipped,
                max_bridge=max((r[a]["bridge"] for r in partial for a in "xz"),default=0),
                missing_studs=sum(r["area"]-r["supported"] for r in partial),partial=partial)
