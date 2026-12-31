"""Discrete side-elevation fit for pickups with annotated body regions."""
from collections import Counter
from itertools import product
from scene import require


def minimum_cab(v):
    return max(4+4*v["rows"], v["cab_height"]+3+3*v["windows"])


def layouts(scene, report, requested, modules):
    boxes = {s["kind"]:s["box"] for s in scene["subjects"].values()}
    cabs = set(boxes) & {"single cab", "crew cab"}
    if not cabs or "cargo bed" not in boxes or report["projection"] < .8:
        return None  # oblique regions can include most of the front face
    require(len(cabs)==1, "conflicting cab labels")
    kind = cabs.pop()
    rows = 1 if kind=="single cab" else 2
    require(modules["rows"]==rows, "door row conflict")
    windows = requested.get("windows", rows if "side windows" in boxes else 0)
    require(windows==rows or "side windows" not in boxes, "window count conflict")
    v = modules | {"windows":windows}
    cab, bed = boxes[kind], boxes["cargo bed"]
    right = report["front"]=="right"
    require((cab[0]+cab[2]>bed[0]+bed[2])==right, "cargo facing conflict")
    front, rear = [w["center"][0] for w in report["wheels"]]
    spacing = abs(front-rear)
    ratio = (bed[2]-bed[0])/(cab[2]-cab[0])
    rear_fraction = abs(rear-bed[0 if right else 2])/spacing
    rejected = Counter()
    choices = []
    spans = [t["span"] for t in report["trials"] if t["compatible"]]
    hoods = [v["hood"]] if "hood" in requested else (6,8,10)
    beds = [v["bed"]] if "bed" in requested else range(4,17,2)
    for span,f,b,hood,length in product(spans,(5,7),(5,7,9),hoods,beds):
        n = span+f+b
        run = n-hood-length
        axle_error = max(abs(span-est) for est in report["span_estimates"])
        if axle_error>=2:
            rejected["wheelbase"]+=1
        elif run<minimum_cab(v):
            rejected["cab"]+=1
        elif length not in range(4,17,2) or abs(length/run/ratio-1)>.20 or (
                ratio>1.1 and length<=run) or (ratio<.9 and length>=run):
            rejected["bed"]+=1
        elif ("long hood" in boxes and hood<10) or ("short hood" in boxes and hood>8):
            rejected["hood"]+=1
        else:
            # L1 distances in studs. The nose is often obscured by the grille,
            # so use a weak prior for its overhang rather than the image edge.
            errors=dict(axle=axle_error, rear=abs(b-rear_fraction*span),
                        nose=.5*(f-5), cab=abs(run-(cab[2]-cab[0])*span/spacing),
                        bed=abs(length-(bed[2]-bed[0])*span/spacing))
            choices.append(dict(score=sum(errors.values()),errors=errors,span=span,
                                front=f,rear=b,hood=hood,cab=run,bed=length,total=n))
    require(choices,"no feasible body proportions")
    choices.sort(key=lambda x:x["score"])
    return dict(target_ratio=ratio,rows=rows,windows=windows,
                rejected=dict(rejected),candidates=choices)
