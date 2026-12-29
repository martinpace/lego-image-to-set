"""Rebuild both local studies and verify existing LeoCAD exports before packaging."""
from pathlib import Path
import json,zipfile
from audit_v3 import audit,catalog,require
from supply_v3 import source,root
from supports import study
from engineering import parse

def diagram(panels):
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1240" height="560" viewBox="0 0 1240 560">',
         '<rect width="1240" height="560" fill="#f4f7fa"/><g font-family="Segoe UI,Arial" fill="#173047">',
         '<text x="36" y="44" font-size="26" font-weight="700">Main roof   /   Plate joints</text>',
         '<text x="36" y="73" font-size="16">Top view • entrance below • dots show direct bearing • orange rings mark four-way joints</text>']
    for i,(label,file,m) in enumerate(panels):
        ps=[p for g in parse(file.read_bytes()) for p in g if p.turn<4]
        deck=[p for p in ps if p.level==32 and 2<=p.z<26]
        owners={c:p for p in deck for c in p.cells()}
        support={c for p in ps if p.level+p.size[2]==32 for c in p.studs()}
        svg.append(f'<g transform="translate({36+i*304},138)"><text y="-18" font-weight="700" font-size="19">{label}</text>')
        for p in deck:
            fill="#a9bfce" if p.color==71 else "#43627b"
            svg.append(f'<rect x="{14*(p.x-10)}" y="{14*(p.z-2)}" width="{14*p.size[0]}" height="{14*p.size[1]}" fill="{fill}" stroke="white" stroke-width="2"/>')
        rings=0
        for x,z in sorted(owners):
            u,v=14*(x-10),14*(z-2)
            if (x,z) in support:svg.append(f'<circle cx="{u+7}" cy="{v+7}" r="2.5" fill="#10283e"/>')
            if x>10 and z>2 and len({owners[x-a,z-b] for a in (0,1) for b in (0,1)})==4:
                rings+=1
                svg.append(f'<circle cx="{u}" cy="{v}" r="6" stroke="#ed6209" stroke-width="4" fill="none"/>')
        require(rings==m["four_way"] and len(deck)==m["plates"],"diagram mismatch")
        svg.append(f'<text y="366" font-size="16">{len(deck)} plates  /  {rings} four-way joints</text><text y="391" font-size="16">{m["untied"]} untied seam units</text></g>')
    return "".join(svg+["</g></svg>"])

def main():
    panels=[]
    items={}
    for tag,folder,policy in [("03P",root,"roof-study.json"),("03PS",Path("output/barracks-3ps"),"roof-preserve.json")]:
        model=folder/"model.ldr"
        d=study(model,source,Path(policy))
        r=json.loads((d/"study.json").read_text())
        check=audit(d,catalog(),d,d)
        require(check["listed_cents"]==r["total_cents"] and check["sha256"].lower()==r["candidate_sha256"],"audit mismatch")
        (d/"audit.json").write_text(json.dumps(check,indent=2))
        panels.extend([(tag,model,r["deck_before"]),(tag+" revised",d/"model.ldr",r["deck_after"])])
        for f in "model.ldr steps.csv inventory.csv parts.csv candidate-costs.csv candidate-interfaces.csv validation.json audit.json study.json spans.json hero.png renders.json".split():
            items[tag+"/"+f]=d/f
    image=Path("build/decks.svg")
    image.write_text(diagram(panels),encoding="utf-8")
    for p in (image,source,Path("DECKS.md"),Path("roof-study.json"),Path("roof-preserve.json")):items[p.name]=p
    archive=Path("build/deck-studies.zip")
    with zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED) as z:
        for name,path in items.items():z.write(path,name)
    with zipfile.ZipFile(archive) as z:require(z.testzip() is None and set(z.namelist())==set(items),"archive")

if __name__=="__main__":main()
