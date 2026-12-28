"""Offline US Pick a Brick snapshot for the approved Amber Cache geometry."""
import csv
import hashlib
import json
from pathlib import Path
from chest import inspect

ROOT = Path(__file__).resolve().parent
MODEL = ROOT / "build/chest-v4/chest.ldr"
SHA = "7d4c2d18084bcde078b052943ddb32be327a93d60deed892f08fc13e01068fdb"
OUT = MODEL.parent / "us-20261228"
URL = "https://www.lego.com/en-us/pick-and-build/pick-a-brick?query="


def prepare(data, catalog):
    if hashlib.sha256(data).hexdigest() != SHA:
        raise ValueError("Model changed, review procurement again")
    counts = inspect(data.decode("ascii"))
    order, report = {}, []
    total = 0
    for r in catalog:
        key = r["ldraw"]+".dat", int(r["code"])
        eid, cents = r["element"], int(r["cents"])
        if key not in counts or eid in order or not eid.isdecimal() or cents <= 0:
            raise ValueError("Invalid or duplicate mapping")
        qty = counts.pop(key)
        order[eid] = qty
        total += qty*cents
        report.append(dict(date_us="2026-12-28",part="Brick "+r["size"],
                           ldraw=key[0],ldraw_color=key[1],color=r["lego_color"],
                           design=r["design"],elementId=eid,quantity=qty,
                           unit_usd=f"{cents/100:.2f}",line_usd=f"{qty*cents/100:.2f}",
                           listing="PICK enabled",quantity_confirmed="US preview accepted 2026-12-28, not reserved",
                           source=URL+r["ldraw"]+"&selectedElement="+eid))
    if counts or not 0 < len(order) <= 200:
        raise ValueError("Incomplete or oversized manifest")
    return [dict(elementId=e,quantity=q) for e,q in order.items()],report,total


def generate():
    with (ROOT/"pab-us-20261228.csv").open(newline="") as f:
        order,report,total = prepare(MODEL.read_bytes(),csv.DictReader(f))
    OUT.mkdir(exist_ok=True)
    for name,rows in [("pick-a-brick",order),("costs",report)]:
        with (OUT/(name+".csv")).open("w",newline="",encoding="utf-8") as f:
            writer = csv.DictWriter(f,fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    (OUT/"pick-a-brick.json").write_text(json.dumps(order,indent=2),encoding="ascii")
    service = 700 if total < 1400 else 0
    shipping = 695 if total < 3500 else 0
    print(f"US snapshot 2026-12-28. Parts ${total/100:.2f}, service ${service/100:.2f}, "
          f"standard shipping ${shipping/100:.2f}, before tax ${(total+service+shipping)/100:.2f}")


if __name__ == "__main__":
    generate()
