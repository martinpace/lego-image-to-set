"""Offline review of interpreted elevations. Source pixels are never painted into the SVG."""
from html import escape as esc
import base64,zipfile

def polygon(points):
    return ' '.join(f'{x:.2f},{y:.2f}' for x,y in points)

def svg(node,scale=None,overlay=False):
    p=node["projection"]
    x0,y0=p["origin"];span=p["width"];w,h=p["frame"]
    header=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
    body=[]
    ink="#392e29"
    if not overlay:
        body.append(f'<rect width="{w}" height="{h}" fill="#f3efe6"/>')
        if scale:
            units=scale["wall_studs"]
            pitch=span/units
            body.append(f'<defs><pattern id="stud{units}" x="{x0}" y="{y0}" width="{pitch}" height="{pitch*.4}" patternUnits="userSpaceOnUse"><path d="M 0 {pitch*.4} V 0 H {pitch}" stroke="#baa886" fill="none"/></pattern></defs><rect width="100%" height="100%" fill="url(#stud{units})"/>')
    def line(x,y,u,v,color=ink,size=3):
        return f'<path d="M{x:.2f} {y:.2f}L{u:.2f} {v:.2f}" stroke="{color}" stroke-width="{size}"/>'
    for key,n in node["components"].items():
        xy=n["profile"]
        if scale:
            u=scale["wall_studs"]
            xy=[(a/u,b/(2.5*u)) for a,b in scale["components"][key]["profile"]]
        pts=[(x0+a*span,y0-b*span) for a,b in xy]
        x,y=map(min,zip(*pts));r,b=map(max,zip(*pts))
        color=node["palette"][n["material"]]
        label=esc(key+' / '+n["kind"]+' / '+n["note"])
        body.append(f'<g><title>{label}</title>')
        if overlay:
            tint="#ffbf47" if n["weak"] or n["source"]!="measured" else "#58ffdd"
            body.append(f'<polygon points="{polygon(pts)}" stroke="{tint}" fill="{tint}" fill-opacity=".09" stroke-width="4"/>')
        else:
            body.append(f'<polygon points="{polygon(pts)}" stroke="{ink}" fill="{color}" stroke-width="3"/>')
            if n.get("siding_pitch"):
                pitch=n["siding_pitch"]*span
                for i in range(1,int((b-y)/pitch)+1):body.append(line(x,y+i*pitch,r,y+i*pitch,"#78583d",2))
            if n["kind"] in ("window","window bank","steps"):
                count=n.get("count",1)
                if n["kind"]=="steps":
                    for i in range(1,count):body.append(line(x,y+(b-y)*i/count,r,y+(b-y)*i/count,ink,8))
                else:
                    for i in range(1,count*2):
                        a=x+(r-x)*i/(count*2)
                        body.append(line(a,y,a,b,"#d6b182" if i%2 else ink,3 if i%2 else 7))
                    body.append(line(x,(y+b)/2,r,(y+b)/2,"#d6b182"))
            if n["kind"]=="open gable":
                for a,c in zip(pts,pts[1:]):body.append(line(*a,*c,"#6b4d37",14))
            if scale and key in scale["collapsed"]:
                body.append(line(x,y,r,b,"#cf3f2b",8))
        body.append("</g>")
    return header+"".join(body)+"</svg>"

def render(folder,raw,spec,e,scales):
    node=spec["volumes"]["main"]
    original=svg(node)
    (folder/"elevation.svg").write_text(original,encoding="utf8")
    overlay=svg(node,overlay=True)
    subject=esc(spec["reference"]["subject"])
    stable=sum(not g["review"] for g in e["guides"].values())
    # Embed an exact copy only in the ignored, local review. Do not include in portable archive.
    mime='jpeg' if raw[:2]==bytes([255,216]) else 'png'
    src=f'data:image/{mime};base64,'+base64.b64encode(raw).decode()
    header="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Elevation review</title><style>
*{box-sizing:border-box}body{margin:0;color:#263936;background:#f5f3ed;font:16px/1.5 system-ui}
main{max-width:1180px;margin:auto;padding:38px 4vw}small,summary,a{color:#036457;font-weight:700}small{letter-spacing:2px}
h1,h2{font-family:Georgia,serif;font-weight:normal;margin:5px 0}h1{font-size:clamp(30px,5vw,58px)}h2{font-size:32px}
section{margin:28px 0;border-top:1px solid #bdbbaf;padding-top:18px}
button{border:1px solid #a5ada6;border-radius:5px;background:white;color:#27493d;padding:10px 16px;font-weight:600;cursor:pointer}
button[aria-pressed=true]{background:#20493e;color:white}
figure{position:relative;margin:14px 0;background:#e8e5da}img,svg{width:100%;height:auto;display:block}
#trace{position:absolute;inset:0}table{width:100%;text-align:left;border-collapse:collapse;font-size:14px}td,th{border-bottom:1px solid #d8d5c9;padding:9px}summary{cursor:pointer;padding:12px 0}details{overflow:auto}.flag{color:#994211}
.swatches{display:flex;flex-wrap:wrap;gap:8px}.swatches div{flex:1;min-width:92px;font-size:14px}
i{display:block;height:53px;border-radius:3px}li{margin:7px 0}footer{margin-top:26px}
</style><main><small>VISUAL INTERPRETATION &nbsp; / &nbsp; 01</small>"""
    def listing(lines):return "<ul>"+''.join("<li>"+esc(x)+"</li>" for x in lines)+"</ul>"
    head=header+f'<h1>{subject}</h1><p>{len(node["components"])} architectural components · {stable} of {len(e["guides"])} line searches stable under ±4 px shifts · Single view</p>'
    views=f'''<button aria-pressed="false" onclick="view(this,0)">Original</button>
    <button aria-pressed="true" onclick="view(this,1)">Interpretation</button>
    <button aria-pressed="false" onclick="view(this,2)">Elevation</button>
    <figure><img id="photo" alt="Reference" src="{src}"><div id="trace">{overlay}</div><div id="drawing" hidden>{original}</div></figure>
    <p>Mint marks measured profiles. Amber marks partial, semantic or unstable features. Hover a profile for its interpretation. The elevation uses projected outlines and simplified details.</p>
    <script>function view(btn,i){{document.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',b===btn));document.querySelector('#photo').hidden=i===2;document.querySelector('#photo').style.display=i===2?'none':'block';document.querySelector('#trace').hidden=i!==1;document.querySelector('#drawing').hidden=i!==2}}</script>'''
    details='<section><h2>Evidence and uncertainty</h2>'
    scores=e["boundaries"]
    details+=f'<p>Visible contrast near {scores["aligned"]:.1%} of outline samples against {scores["displaced"]:.1%} for shifted controls. This tests local edge alignment only.</p>'
    for key,v in e["texture"].items():
        if v["period"]:details+=f'<p>{esc(key)} · repeated horizontal texture every {v["period"]:.1f} pixels.</p>'
    for key,j in e["junctions"].items():
        details+=f'<p>{esc(key)} · projected intersection {j["xy"]} px · {"outside frame" if j["outside"] else "inside frame"}</p>'
    for c in e["pitch_checks"]:
        details+=f'<p>{esc(c["group"])} / {esc(c["unit"])} · {c["width_ratio"]}× projected width. Suggested count {c["suggested_count"]} assuming equal units.</p>'
    details+='<p>Highlighted outlines denote projected surfaces. The open gable is shown shaded to indicate its underside. Depth estimates are provisional.</p>'
    details+=listing([k+' — '+n["note"] for k,n in node["components"].items() if n["note"]])
    details+='<details><summary>Inspect line measurements</summary><table><tr><th>Guide</th><th>Contrast support</th><th>Shift drift</th><th>Used axis position</th><th>Decision</th></tr>'
    for k,g in e["guides"].items():
        details+=f'<tr><td>{esc(k)}</td><td>{g["support"]:.0%}</td><td>{g["shift_drift"]} px</td><td>{g["used"]} px</td><td class="{"flag" if g["review"] else ""}">{"Review" if g["review"] else "Stable"}</td></tr>'
    details+='</table></details></section><section><h2>Sampled colors</h2><p>Median image colors include lighting and shadow. LEGO color selection is pending.</p><div class="swatches">'
    details+=''.join(f'<div><i style="background:{value}"></i>{esc(key)}<br>{value}</div>' for key,value in e["colors"].items())+'</div></section>'
    details+='<section><h2>Grid studies</h2><p>Wall width excludes the side porches. Mean vertex displacement is relative to wall width. Red marks a collapsed profile. No parts, joints or roof mechanics are represented.</p>'
    if e["preferred_wall_studs"]:details+=f'<p><strong>First choice for prototyping · {e["preferred_wall_studs"]} studs across the main wall</strong></p>'
    for s in scales:
        drawing=svg(node,s)
        width=s["wall_studs"]
        (folder/f"grid-{width}.svg").write_text(drawing,encoding="utf8")
        merged=", ".join(esc(k) for k,c in s["components"].items() if c["merged_vertices"]) or "none"
        details+=f'<details><summary>{width} studs · {s["mean_error_pct"]}% displacement · {len(s["collapsed"])} collapsed</summary><p>Components with merged vertices: {merged}</p>{drawing}</details>'
    details+='</section><section><h2>Assumptions</h2>'+listing(spec["reference"]["assumptions"])+'<h2>Excluded context</h2>'+listing(spec["reference"]["excluded"])+'</section><footer>Interpretation only · Creative review pending</footer></main></html>'
    (folder/"review.html").write_text(head+views+details,encoding="utf8")
    (folder/"summary.html").write_text(head+original+details,encoding="utf8")
    with zipfile.ZipFile(folder/"interpretation.zip","w",zipfile.ZIP_DEFLATED) as z:
        for name in ["summary.html","elevation.svg","intent.json","evidence.json","observations.json","scales.json"]+[f'grid-{s["wall_studs"]}.svg' for s in scales]:
            z.write(folder/name,name)
