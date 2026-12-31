"""Replay the two predeclared Phase 21 cases against the Phase 20 snapshot."""
import json
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

OUT = Path("build/phase21")

def load(name):
    return json.loads(Path(name).read_bytes())

def freeze():
    pins = load("phase21-freeze.json")
    with ZipFile(OUT/"baseline.zip") as z:
        for name,h in pins.items():
            data = z.read(name)
            if sha256(data).hexdigest()!=h or Path(name).read_bytes()!=data:
                raise RuntimeError(name)
    return len(pins)

def run():
    result = {"pins":freeze()}
    from synthesis import infer, interpret, resolve
    from composition import compose
    from scene import require
    obs = load("pickup21-scene.json")
    require(obs["image_sha256"]!=load("pickup19-scene.json")["image_sha256"],"duplicate")
    result.update(image=obs["image_sha256"],plan=obs["review"])
    for case in ("default","assisted"):
        doc = load("pickup21-"+case+".json")
        if case=="default":
            first=doc
        else:
            require(doc==first|{"vehicle":first["vehicle"]|dict(bed=14,hood=10,windows=1,rows=1)},"brief drift")
        try:
            compose(doc)
        except ValueError as exc:
            require(str(exc)=="cab run","unexpected failure")
        else:
            raise AssertionError("unexpected acceptance")
        auto=infer(doc)
        _,r=interpret(auto)
        v=resolve(auto["vehicle"],r["observed"])
        length=r["wheelbase"]+10
        minimum=max(4+4*v["rows"],v["cab_height"]+3+3*v["windows"])
        available=length-v["hood"]-v["bed"]
        result[case]=dict(rejection="cab run",calibration=r,modules=v,length=length,
                          minimum=minimum,available=available,silhouette=None,trim=None)
    require(result["default"]["calibration"]==result["assisted"]["calibration"],"calibration drift")
    for brief,folder in [("pickup19","baaee66b0a578f41"),("truck18","aeba6d644103c1a7"),
                         ("friends14","7b3d731bd659af7c"),("race16","ed69831d73773f33")]:
        data=compose(load(brief+".json"))[0].data()
        require(data==Path("build/composition",folder,"model.ldr").read_bytes(),brief)
        result[brief]=sha256(data).hexdigest()
    require(result["pins"]==freeze(),"snapshot drift")
    (OUT/"results.json").write_text(json.dumps(result,indent=2))

if __name__=="__main__":
    run()
