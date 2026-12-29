"""Image to editable feature report to a validated flat LDraw study."""
import csv,hashlib,json
from pathlib import Path
from io import BytesIO
from hall import Hall,compose
from engineering import export,parse,inventory
from vision import recognize
from supports import offers

def build_reference(image,calibration,snapshot):
    from PIL import Image,ImageOps
    raw=image.read_bytes()
    view=json.loads(calibration.read_text())
    with Image.open(BytesIO(raw)) as im:
        if im.width*im.height>24000000:raise ValueError("use a smaller reference")
        family=view.get("family","hall")
        if family=="radial":
            from facades import radial
            evidence=radial(ImageOps.exif_transpose(im),view)
        elif family=="hall":evidence=recognize(ImageOps.exif_transpose(im),view)
        else:raise ValueError("unknown architecture")
    params={**evidence["parameters"],**view.get("override",{})}
    if family=="hall":
        hall=Hall(**params)
        data,names=compose(hall)
        evidence.update(depth=hall.depth,rib_rows=hall.ribs)
    else:
        import radial
        data,names=radial.compose(**params)
    steps=parse(data)
    with snapshot.open(newline="",encoding="utf-8-sig") as f:table=offers(csv.DictReader(f))
    missing=inventory(steps).keys()-table.keys()
    if missing:raise ValueError("missing priced elements "+str(sorted(missing)))
    digest=lambda s:hashlib.sha256(s).hexdigest()
    folder=Path("build/supports")/digest(raw+calibration.read_bytes()+snapshot.read_bytes()+data)[:16]
    r=export(data,folder,table.values(),snapshot.name)
    (folder/"model.ldr").write_bytes(data)
    evidence.update(image_sha256=digest(raw),view=view,selected=params,family=family,
                    model_sha256=r["sha256"],snapshot_sha256=digest(snapshot.read_bytes()))
    (folder/"features.json").write_text(json.dumps(evidence,indent=2))
    from architecture import from_features
    (folder/"intent.json").write_text(json.dumps(from_features(evidence),indent=2))
    with (folder/"modules.csv").open("w",newline="") as f:
        writer=csv.writer(f)
        writer.writerow(["step","module","height_plates","quantity","first_index","last_index"])
        start=1
        for n,(label,g) in enumerate(zip(names,steps,strict=True),1):
            writer.writerow([n,label,g[0].level,len(g),start,start+len(g)-1])
            start+=len(g)
    print(folder,params,r["pieces"],r["steps"],r["historical_estimate"]["subtotal_cents"])
    return folder
