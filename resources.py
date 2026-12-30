"""Discrete scene resource comparison. Monetary values are integer cents."""
import csv
from collections import Counter
from math import isfinite
from scene import require


def prices(path):
    table = {}
    with path.open(encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            key = (row["ldraw"]+".dat",int(row["code"]))
            require(key not in table,"duplicate price mapping")
            table[key] = (int(row["cents"]) if row["cents"] else None,row["state"])
    return table


def account(bom,table):
    subtotal = covered = 0
    gaps, unavailable = [],[]
    for key,q in sorted(bom.items()):
        require(type(q) is int and q>0,"invalid quantity")
        cents,state = table.get(key,(None,None))
        if state and state!="pick":
            unavailable.append(key)
        if cents is None:
            gaps.append([*key,q])
        else:
            require(type(cents) is int and cents>=0,"invalid price")
            subtotal += cents*q
            covered += q
    return dict(pieces=sum(bom.values()),variants=len(bom),priced=covered,
                subtotal=subtotal,cents=None if gaps else subtotal,gaps=gaps,
                snapshot_flags=unavailable)


def scale_errors(measures,weights):
    """Each measure gives actual dimension and plausible [low,high] target."""
    require(measures and set(measures)==set(weights),"scale criteria")
    errors = {}
    for key,(actual,low,high) in measures.items():
        require(0<low<=high and actual>0 and weights[key]>0 and
                all(isfinite(x) for x in (low,high,actual,weights[key])),"scale measurement")
        errors[key] = max(low-actual,actual-high,0)/(low if actual<low else high)
    return errors,sum(weights[k]*v for k,v in errors.items())/sum(weights.values())


def assess(row,limits):
    require(set(limits)<={"width","depth","pieces","variants","cents","objective"},"unknown constraint")
    require(limits.get("objective","loss") in ("loss","pieces","cents"),"objective")
    violations = []
    for k,v in limits.items():
        if k=="objective":
            continue
        require(type(v) is int and v>=0,"invalid limit")
        actual = row["subtotal"] if k=="cents" else row[k]
        if actual>v:
            violations.append(k)
    if violations:
        return "over "+", ".join(violations)
    if ("cents" in limits or limits.get("objective")=="cents") and row["cents"] is None:
        return "unknown price"
    return "eligible"


def compare(rows,scenarios):
    require(rows and len({r["id"] for r in rows})==len(rows),"candidate IDs")
    outcomes = {}
    for name,limits in scenarios.items():
        states = {r["id"]:assess(r,limits) for r in rows}
        eligible = [r for r in rows if states[r["id"]]=="eligible"]
        key = limits.get("objective","loss")
        best = min(eligible,key=lambda r:(r[key],r["loss"],r["pieces"],r["id"]),default=None)
        outcomes[name] = dict(selected=best["id"] if best else None,
                              counts=dict(Counter(states.values())),states=states,limits=limits)
    return outcomes


def frontier(rows):
    axes = ("pieces","width","depth","loss")
    def dominates(a,b):
        return all(a[k]<=b[k] for k in axes) and any(a[k]<b[k] for k in axes)
    return [r["id"] for r in rows if not any(dominates(other,r) for other in rows)]
