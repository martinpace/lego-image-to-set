"""Closed 12-stud chest. Coordinates count studs from the rear left."""
from collections import Counter
from pathlib import Path
from prototype import LONG_X, LONG_Z

BLACK, GOLD, WOOD, SILVER = 0, 14, 25, 71
SIZES = {3001:(4,2), 3002:(3,2), 3003:(2,2), 3004:(2,1), 3006:(10,2), 3010:(4,1)}
PART = {v:k for k,v in SIZES.items()}


def model(revision=4):
    refined = revision >= 2
    lines = ["0 Amber cache", "0 Name: chest.ldr", "0 Author: lego-image-to-set"]
    def put(x,z,w,d,color):
        part = PART[max(w,d),min(w,d)]
        rot = LONG_X if w >= d else LONG_Z
        lines.append(f"1 {color} {(2*x+w-12)*10} {-24*y} {(2*z+d-12)*10} {rot} {part}.dat")

    for y in range(10):
        if y:
            lines.append("0 STEP")
        if y < 8:
            # Alternate through walls to bind the corners.
            for side in range(4):
                vertical = side >= 2
                full = vertical == (y % 2 == 0)
                latch = side == 1 and 5 <= y <= 7
                straight = revision >= 3 and y not in (0,6)
                if straight:
                    lengths = ([2] if full else []) + ([3,2,3] if latch else
                               [4,4] if y%2 else [2,4,2]) + ([2] if full else [])
                elif latch and not full:
                    lengths = [3,2,3]
                elif full:
                    lengths = [1,4,2,4,1] if y != 0 else [4,4,4]
                else:
                    lengths = [4,4] if y in (0,2,3,7) else [2,4,2]
                pos = 0 if full else 2
                for j,n in enumerate(lengths):
                    color = BLACK if y in (0,6) or n == 1 else WOOD
                    if straight and pos in (0,10):
                        color = BLACK
                    if refined and color == WOOD and (3*y+side+2*j)%7 == 0 and not latch:
                        color = GOLD
                    edge = (side%2)*10
                    if latch and pos == 5:
                        put(pos,edge,2,3 if refined else 2,SILVER)
                    elif vertical:
                        put(edge,pos,2,n,color)
                    else:
                        put(pos,edge,n,2,color)
                    pos += n
        elif y == 8:
            for z in range(0,12,2):
                if revision == 4 and z in (0,10):
                    for x,n in ((1,4),(5,2),(7,4)):
                        put(x,z,n,2,WOOD)
                else:
                    put(1,z,10,2,BLACK if revision == 4 else WOOD)
            for x in (0,11):
                if revision >= 3:
                    for z,n in ((0,2),(2,4),(6,4),(10,2)):
                        put(x,z,1,n,BLACK if n==2 else WOOD)
                    continue
                for z in (0,4,8):
                    put(x,z,1,4,BLACK if z != 4 else WOOD)
        else:
            for z in (0,11):
                for x in (0,4,8):
                    put(x,z,4,1,BLACK)
            for x in (0,11):
                for z,n in ((1,4),(5,2),(7,4)):
                    put(x,z,1,n,BLACK)
            for i in range(5):
                z = 1
                for j,n in enumerate(([4,2,4],[2,4,4],[4,4,2])[i%3]):
                    put(1+2*i,z,2,n,GOLD if refined and (i+j)%3 == 1 else WOOD)
                    z += n
    return "\r\n".join(lines)+"\r\n"


def inspect(text):
    counts, graph, floor = Counter(), [], {}
    for y,step in enumerate(text.split("0 STEP")):
        current = {}
        for line in step.splitlines():
            if not line or line.startswith("0 "):
                continue
            f = line.split()
            if len(f)!=15 or f[0]!="1" or not f[-1].endswith(".dat"):
                raise ValueError("record")
            w,d = SIZES[int(f[-1][:-4])]
            rot = " ".join(f[5:14])
            if rot == LONG_Z:
                w,d = d,w
            elif rot != LONG_X:
                raise ValueError("rotation")
            x,h,z = map(int,f[2:5])
            if h != -24*y or (x-10*w)%20 or (z-10*d)%20:
                raise ValueError("grid or insertion order")
            cells = {(x+20*i-10*(w-1), z+20*j-10*(d-1)) for i in range(w) for j in range(d)}
            if cells & current.keys():
                raise ValueError("overlap")
            contact = cells & floor.keys()
            if y and (len(contact)<2 or any(not min(p[a] for p in contact)<=c<=max(p[a] for p in contact)
                                           for a,c in enumerate((x,z)))):
                raise ValueError("bearing")
            idx = len(graph)
            graph.append({floor[p] for p in contact})
            for neighbor in graph[idx]:
                graph[neighbor].add(idx)
            current.update(dict.fromkeys(cells,idx))
            counts[f[-1],int(f[1])] += 1
        if not current:
            raise ValueError("empty course")
        floor = current
    seen, stack = set(), [0]
    while stack:
        node = stack.pop()
        if node not in seen:
            seen.add(node)
            stack.extend(graph[node]-seen)
    if len(seen)!=len(graph):
        raise ValueError(f"split {len(seen)} of {len(graph)}")
    return counts


if __name__ == "__main__":
    for rev in (1,2,3,4):
        out = Path(__file__).parent / "build" / f"chest-v{rev}"
        out.mkdir(parents=True,exist_ok=True)
        text = model(rev)
        counts = inspect(text)
        (out/"chest.ldr").write_bytes(text.encode("ascii"))
        csv = "ldraw_file,ldraw_color,quantity\n"+"".join(
            f"{p},{c},{q}\n" for (p,c),q in sorted(counts.items()))
        (out/"inventory.csv").write_bytes(csv.encode("ascii"))
        print(rev,counts.total(),csv)

