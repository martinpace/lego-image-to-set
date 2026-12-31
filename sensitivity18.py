"""Recompile after removing one assisted observation at a time."""
from pathlib import Path
from collections import Counter
from tempfile import NamedTemporaryFile
import json
from composition import compose
from unified import placements
from scene import require,digest

def load(p):
    return json.loads(Path(p).read_bytes())

def run():
    brief=load("truck18.json")
    observations=load(brief["observations"])
    original,report=compose(brief)
    expected=Counter(placements(original.data()))
    results={}
    for feature in ("short hood","side windows","split windshield","grille and bumper","roof module",
                    "three roof lamps","antennas","mirrors","doors"):
        reduced=observations|{"subjects":[s for s in observations["subjects"] if s["kind"]!=feature]}
        with NamedTemporaryFile(dir=".",suffix=".json",delete=False) as file:
            file.write(json.dumps(reduced).encode())
            path=Path(file.name)
        try:
            changed=brief|{"observations":path.name,"required":[]}
            m,r=compose(changed)
            actual=Counter(placements(m.data()))
            require(actual!=expected,feature+" ignored")
            results[feature]=dict(pieces=r["pieces"],removed=(expected-actual).total(),
                                  added=(actual-expected).total(),model=r["model"])
            try:compose(changed|{"required":brief["required"]})
            except ValueError as e:require(str(e)=="unmet truck requirements","unexpected failure")
            else:raise ValueError("missing requirement accepted")
        finally:
            path.unlink()
    return dict(source=digest(original.data()),checks=results)

if __name__=="__main__":
    results=run()
    Path("build/composition/truck18-sensitivity.json").write_text(json.dumps(results,indent=2))
    for k,v in results["checks"].items():print(k,v["removed"],v["added"])
