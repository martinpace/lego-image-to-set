"""Compile assisted observations into nested, reversible scene proposals."""
import hashlib
import io
import json
import re
from pathlib import Path


def digest(data):
    return hashlib.sha256(data).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def vector(value, n):
    return isinstance(value, list) and len(value) == n and all(type(x) is int for x in value)


def compile_scene(doc, image, model=None):
    from PIL import Image
    require(doc["version"] == 1 and digest(image) == doc["image_sha256"], "image or version mismatch")
    names = doc["scopes"]
    require(names and len(set(names)) == len(names) and all(isinstance(n, str) and n for n in names), "scopes")
    left, right, studs = doc["basis"]
    subjects = {}
    binding = doc.get("model")
    require(bool(binding) == (model is not None), "provide exactly the bound model")
    bound = None
    if binding:
        bound = binding["subject"]
        require(digest(model) == binding["sha256"], "model revision mismatch")
        rows = [r.split() for r in model.decode().splitlines() if r.strip()]
        parts = [r for r in rows if r[0] == "1"]
        require(parts and all(r[0] in ("0", "1") and r[1:2] != ["FILE"] for r in rows)
                and all(len(r) == 15 and r[-1].lower().endswith(".dat") for r in parts), "flat LDraw only")
    with Image.open(io.BytesIO(image)) as photo:
        w, h = photo.size
        require([w,h] == doc["frame"] and photo.format in ("JPEG","PNG","WEBP"), "frame or format")
        require(vector(doc["basis"],3) and 0 <= left < right <= w and studs > 0, "scale")
        for item in doc["subjects"]:
            key = item["id"]
            require(re.fullmatch("[a-z][a-z0-9_-]*",key) and key not in subjects, "duplicate or invalid ID")
            require(all(isinstance(item[f],str) and item[f].strip() for f in ("kind","strategy","evidence")), key)
            require(item["confidence"] in ("low","medium","high") and item["importance"] in range(1,6), key)
            x,y,u,v = item["box"]
            require(vector(item["box"],4) and 0 <= x < u <= w and 0 <= y < v <= h, key+" box")
            tier, plan, qty = item["first"], item["plan"], item["pieces"]
            require(tier is None or type(tier) is int and tier in range(len(names)), key+" scope")
            require(plan is None or vector(plan,4) and min(plan[2:]) > 0, key+" plan")
            if key == bound:
                require(qty is None and tier == 0 and plan, "model must be counted once")
                qty = [len(parts)]*2
            require(qty is None or vector(qty,2) and 0 < qty[0] <= qty[1], key+" allowance")
            swatch = photo.crop(item["box"]).convert("RGB").resize((1,1),Image.Resampling.BOX)
            subjects[key] = dict(item, pieces=qty, source="model" if key == bound else "allowance",
                                 region_rgb=list(swatch.getpixel((0,0))),
                                 projected_width=round((u-x)*studs/(right-left),1))
    require(subjects and (not binding or bound in subjects), "missing subject")
    for key, item in subjects.items():
        node, seen = item, set()
        while node["relation"]:
            target = node["relation"].rsplit(" ",1)[-1]
            require(target in subjects and target not in seen, key+" relationship")
            seen.add(target)
            parent = subjects[target]
            if node["first"] is not None:
                require(parent["first"] is not None and parent["first"] <= node["first"], key+" missing context")
            node = parent
        if item["first"] is not None and not item["plan"]:
            require(node["plan"], key+" missing placement")
    scopes = []
    for index,name in enumerate(names):
        chosen, omitted = [], {}
        for key,item in subjects.items():
            tier = item["first"]
            if tier is None:
                omitted[key] = item["strategy"]
            elif tier > index:
                omitted[key] = "Deferred to " + names[tier]
            else:
                chosen.append(key)
        plans = [subjects[k]["plan"] for k in chosen if subjects[k]["plan"]]
        require(plans, "empty layout")
        bounds = [min(p[i] for p in plans) for i in (0,1)] + [
            max(p[i]+p[i+2] for p in plans) for i in (0,1)]
        missing = [k for k in chosen if not subjects[k]["pieces"]]
        total = None if missing else [sum(subjects[k]["pieces"][i] for k in chosen) for i in (0,1)]
        scopes.append(dict(name=name, included=chosen, omitted=omitted, bounds=bounds,
                           pieces=total, unknown=missing, cost_usd=None))
    return dict(version=1, image_sha256=digest(image), frame=doc["frame"], basis=doc["basis"],
                model=binding, review=doc["review"], subjects=subjects, scopes=scopes,
                status="Interpretation only. Plans and allowances are hypotheses. No scene fit or sourcing checks.")


def build(source, view, prior):
    from scene_review import render
    image, raw = source.read_bytes(), view.read_bytes()
    report = compile_scene(json.loads(raw), image, prior.read_bytes() if prior else None)
    report["observations_sha256"] = digest(raw)
    data = json.dumps(report, indent=2, ensure_ascii=False).encode()
    page = render(report,image)
    out = Path("build/scene") / digest(data+page.encode())[:16]
    out.mkdir(parents=True, exist_ok=True)
    (out/"scene.json").write_bytes(data)
    (out/"review.html").write_text(page,encoding="utf-8")
    print(out/"review.html")
    for scope in report["scopes"]:
        print(scope["name"],len(scope["included"]),scope["pieces"],scope["bounds"])
