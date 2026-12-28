from structure import *
from audit_v3 import audit,catalog,require,quote,read
from engineering import inventory

def measures(data):
    s=parse(data)
    lower=set().union(*(p.studs() for g in s for p in g if p.turn<4 and p.level+p.size[2]==32))
    area={(x,z) for x in range(10,30) for z in range(2,26)}
    deck=[p for g in s for p in g if p.level==32 and p.cells()&area]
    require(set().union(*(p.cells() for p in deck))==area,"deck footprint")
    gaps=[]
    for z in range(2,26):
        run=0
        for x in range(10,30):
            run=0 if (x,z) in lower else run+1
            gaps.append(run)
    return dict(main_supported=len(area&lower),main_area=len(area),max_gap=max(gaps),
                deck_plates=len(deck),partial=len(validate(s)["partial_support"]))

if __name__=="__main__":
    out=Path("output")/name
    data=(out/"model.ldr").read_bytes()
    require(data==model()[0],"stale model")
    old=(root/"model.ldr").read_bytes()
    report=audit(out,catalog(),out)
    report.update(before=measures(old),after=measures(data))
    q=quote(inventory(parse(data)),catalog())
    require(report["listed_cents"]==q["subtotal_cents"] and report["listed_units"]==report["pieces"],"pricing")
    (out/"draft.json").write_text(json.dumps(q["lines"],indent=2))
    with (out/"draft.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,["elementId","quantity"])
        writer.writeheader()
        writer.writerows(q["lines"])
    (out/"audit.json").write_text(json.dumps(report,indent=2))
    print(report)
