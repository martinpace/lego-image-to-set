"""External evaluation of the pinned Phase 18 compiler."""
import json
from copy import deepcopy
from hashlib import sha256
from itertools import product
from pathlib import Path
from zipfile import ZipFile

OUT = Path("build/phase19")

def load(path):
    return json.loads(Path(path).read_bytes())

def verify():
    pins = load("phase19-freeze.json")
    with ZipFile(OUT/"baseline.zip") as archive:
        for name, expected in pins.items():
            data = Path(name).read_bytes()
            if archive.read(name) != data or sha256(data).hexdigest() != expected:
                raise RuntimeError(name)
    return len(pins)

def run():
    count = verify()
    import numpy as np
    from PIL import Image
    from composition import compose
    from scene import compile_scene
    from synthesis import infer, rank
    from vehicle import recognize

    doc = load("pickup19.json")
    path = Path.home()/"Downloads"/doc["reference"]
    scene = compile_scene(load(doc["observations"]), path.read_bytes())
    image = np.asarray(Image.open(path).convert("L"))

    def rejection(brief):
        try:
            compose(brief)
        except ValueError as exc:
            return str(exc)
        raise AssertionError("Unexpected acceptance. Review independently.")

    report = dict(files=count, plan=load("phase19-plan.json"),
                  source=scene["image_sha256"], family=infer(doc)["vehicle"]["body"],
                  rejection=rejection(doc), silhouette=None, details=None)
    if report["rejection"] != "no suitable wheelbase":
        raise AssertionError(report)

    def measure(front, rear):
        sample = deepcopy(scene)
        aspects = []
        for name, pad in (("front",front),("rear",rear)):
            wheel = sample["subjects"][name]
            x,y,u,v = wheel["box"] = [a+b*pad for a,b in zip(wheel["box"],(-1,-1,1,1))]
            aspects.append((u-x)/(v-y))
        projection = sum(aspects)/2
        row = dict(padding=[front,rear], projection=projection)
        try:
            evidence = recognize(sample, image=image, projection=projection)
        except ValueError as exc:
            return row | dict(error=str(exc))
        ratio = evidence["screen_ratio"]
        best = rank(ratio, projection, "tall")[0]
        return row | dict(fits=evidence["wheel_fits"], front=evidence["front"],
                          ratio=ratio, implied_studs=8*ratio/projection,
                          closest=best, within_limit=best["error"] < .25)

    report["baseline"] = measure(0,0)
    report["sensitivity"] = [measure(*xy) for xy in product((-12,0,12),repeat=2)]
    control = load("truck18.json")
    report["military_control"] = {k:rejection(control | {"required":[k]})
                                  for k in ("cargo bed","crew cab","running board")}
    if verify() != count:
        raise RuntimeError("freeze changed")
    (OUT/"results.json").write_text(json.dumps(report,indent=2))
    print(report["baseline"], report["military_control"])
    print([r.get("implied_studs",r.get("error")) for r in report["sensitivity"]])

if __name__ == "__main__":
    run()
