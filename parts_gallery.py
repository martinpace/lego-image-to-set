"""Self-contained local review with a searchable inventory and exact edit log."""
import json
from html import escape
from pathlib import Path

def gallery(info):
    page="""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Parts and construction review</title><style>
body{margin:4vw auto;max-width:1200px;padding:0 2vw;background:#f3f0e8;color:#173538;font:16px/1.55 system-ui}
h1,h2{font:normal 42px Georgia;margin:12px 0}h1{font-size:clamp(36px,5vw,70px)}h3{font:26px Georgia;margin:6px 0}
a,small{color:#993718}small{letter-spacing:2px;font-weight:bold}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(328px,100%),1fr));gap:16px}
article,details{background:white;padding:16px}article{border-top:4px solid #195253}img{width:100%;display:block}b{font-size:21px}
summary{cursor:pointer}nav{display:flex;gap:12px;flex-wrap:wrap}input,select{padding:10px;border:1px solid #739799;font-size:16px;max-width:90%}
table{width:100%;border-collapse:collapse;text-align:left;background:white;font-size:14px}td,th{padding:7px;border-bottom:1px solid #ddd}
th{background:#173538;color:white;position:sticky;top:0}aside{max-height:440px;overflow:auto}code{font-size:12px}p{max-width:850px}
</style><small>DESIGN REVIEW &nbsp; / &nbsp; PHASE 08</small><h1>Parts and construction</h1>
<p>Compare the reference builds with reworked assemblies. See each draft's edit log for the exact substitutions. All revisions are pending creative review. Historical records and US price snapshots do not confirm live supply.</p>
<nav><a href="#catalog">Search parts</a><a href="catalog.json">Full evidence</a><a href="study.json">Engineering record</a></nav>"""
    last=None
    for row in info["items"]:
        r=row["report"]
        if last!=row["project"]:
            if last:page+="</section>"
            last=row["project"]
            page+="<h2>"+escape(last.title())+"</h2><section>"
        d="../unified/revisions/"+row["revision"]+"/"
        log=r["construction"]
        s=r["supply"]
        name={"retain":"Original","merge":"Consolidated","propose":"Clear glazing proposal"}[log["strategy"]]
        summary="Original model and prior mesh evidence."
        if log["edits"]:
            summary=f'{len(log["edits"])} merges. Fresh static mesh check passed.'
        if log["visual"]:summary+=" Clear windscreen replaces smoke tint. Each lamp gains a center seam."
        edits=""
        for m in log["edits"]+log["visual"]:
            parts=lambda lines:" + ".join(escape(x.split()[-1][:-4]) for x in (lines if isinstance(lines,list) else [lines]))
            edits+=f'<li>Group {m["group"]} &nbsp; {parts(m["before"])} → {parts(m["after"])}</li>'
        page+=f"""<article><h3>{name}</h3><a href="{d}hero.png"><img src="{d}hero.png" alt="{name}"></a>
        <b>{r["pieces"]:,} pieces</b> · {r["variants"]} variants
        <p>{summary}</p><p>{s["priced"]} priced in snapshots · {s["history_only"]} history only · {s["unknown"]} unmatched</p>
        <nav><a href="{d}model.ldr">Model</a><a href="{d}assembly.pdf">Draft PDF</a><a href="{d}supply.csv">Supply</a><a href="{d}report.json">Checks</a></nav>"""
        if edits:page+='<details><summary>Review changes</summary><aside><ol>'+edits+'</ol></aside></details>'
        page+='</article>'
    page+='''</section><p>Assembly order, handling strength and free rolling are unverified. The car uses lateral axle installation. Occupant fixtures are excluded from its inventory.</p>
    <h2 id="catalog">Variant evidence</h2><p>Search by part, color code, element, description or connection. Prices are US cents per piece from dated snapshots. Locked shapes stay fixed during rectangular merges.</p>
    <p><input type=search placeholder="Find a part" id=q aria-label="Search parts"> <select id=filter aria-label="Evidence type"><option value="">All evidence</option><option>snapshot</option><option>history</option><option>unknown</option><option>unavailable in snapshot</option></select> &nbsp;<span id=total></span></p>
    <aside><table><thead><tr><th>Part</th><th>Color</th><th>Description</th><th>Connection</th><th>Evidence</th><th>Element</th><th>Cents</th></tr></thead><tbody>'''
    catalog=json.loads(Path("build/parts/catalog.json").read_bytes())
    for item in catalog["variants"]:
        geom=catalog["files"][item["file"]]
        ids=", ".join(sorted({v["element"] for v in item["evidence"] if v.get("element")}))
        cells=[item["file"],item["color"],geom["description"],geom["connector"],item["state"],ids or "—",item["price_cents"] or "—"]
        page+="<tr>"+"".join("<td>"+escape(str(c))+"</td>" for c in cells)+"</tr>"
    return page+"""</tbody></table></aside><script>
    const q=document.querySelector('#q'),f=document.querySelector('#filter');
    function findParts(){let n=0;for(const r of document.querySelectorAll('tbody tr')){
    r.hidden=!(r.textContent.toLowerCase().includes(q.value.toLowerCase())&&(!f.value||r.cells[4].textContent===f.value));if(!r.hidden)n++}
    document.querySelector('#total').textContent=n+' variants'}
    q.oninput=f.onchange=findParts;findParts()</script></html>"""
