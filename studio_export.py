"""Package the raw 64-sample render of the local LeoCAD export."""
import hashlib,json
from pathlib import Path
from PIL import Image

root=Path("build/pipeline/barracks-v3")
record=root/"renders.json"
hashes=json.loads(record.read_text())
mesh=hashlib.sha256((root/"scene.obj").read_bytes()).hexdigest().upper()
if hashes["scene.obj"]!=mesh:raise ValueError("Mesh changed")
raw=(root/(mesh+".rgb")).read_bytes()
if len(raw)!=2400*1800*3:raise ValueError("Incomplete render")
target=root/"studio.png"
Image.frombytes("RGB",(2400,1800),raw).save(target)
hashes["studio.png"]=hashlib.sha256(target.read_bytes()).hexdigest()
record.write_text(json.dumps(hashes,indent=2))
