"""Self-contained private review. Reference and CAD layers stay separate."""
import base64
import json
from scene import digest,require


def review(out,source):
    doc=json.loads((out/"results.json").read_bytes())
    require(digest(source.read_bytes())==doc["config"]["image_sha256"],"reference mismatch")
    pictures={k:base64.b64encode((out/(k+".png")).read_bytes()).decode() for k in doc["results"]}
    pictures["reference"]=base64.b64encode(source.read_bytes()).decode()
    html=PAGE.replace("@DATA",json.dumps(doc).replace("<","\\u003c")).replace("@IMAGES",json.dumps(pictures))
    (out/"review.html").write_text(html,encoding="utf8")


PAGE="""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Ranch • Matched views</title>
<style>
body{max-width:1400px;margin:auto;padding:2vw;background:#f6f3eb;color:#213933;font:16px/1.5 system-ui}
h1,h2{font-family:Georgia;margin:10px 0}small{letter-spacing:2px}nav,section,header{display:flex;gap:12px;flex-wrap:wrap}
button,article,header{padding:12px;background:white;border:none;border-radius:6px}button{font:inherit;flex:1;cursor:pointer;color:inherit;text-align:left}
button[aria-pressed=true]{background:#155447;color:white}header{align-items:center;margin:10px 0}
figure{position:relative;margin:0;background:#ddd7c8}img,svg{display:block;width:100%}#model,svg{position:absolute;inset:0}
article{flex:1;min-width:min(420px,92%);overflow:auto}table{width:100%;border-collapse:collapse}td,th{padding:5px;text-align:right;border-bottom:1px solid #ddd}td:first-child,th:first-child{text-align:left}
i{display:inline-block;width:30px;height:18px;margin:0 2px;vertical-align:middle}input{accent-color:#155447}
</style>
<small>RANCH STUDY &nbsp; / &nbsp; PRIVATE REFERENCE</small><h1>Where the models differ</h1>
<nav></nav>
<header><label>CAD opacity <input type=range id=fade min=0 max=100 value=60></label>
<label><input type=checkbox id=hide> Hide photo</label><label><input type=checkbox id=marks> Landmark boxes</label>
<label><input type=checkbox id=roof> Roof guide</label> Cyan = reference · Gold = CAD</header>
<figure><img id=photo alt="Original screenshot"><img id=model alt="CAD projection"><svg></svg></figure>
<p>Matched to the wall edges and floor. A clipped peak or horse can extend beyond the frame. The camera is estimated. Switch models at the same opacity to compare.</p>
<section><article><h2>Landmarks</h2><table id=land></table>
<p>Overlap compares bounding rectangles. Visible share measures the in-frame CAD surface left after other parts cover it. Glazing is treated as opaque.</p></article>
<article><h2>Camera sensitivity</h2><table id=scores></table>
<p>Lower loss is better. Columns show focal length in pixels. The first camera drives the image. The measure combines roof displacement, landmark overlap and color error.</p>
<h2>Palette</h2><table id=colors></table><p>Median colors from reference patches and visible CAD surfaces. Lighting and shadows affect the comparison.</p></article></section>
<script>
const doc=@DATA, pictures=@IMAGES, q=s=>document.querySelector(s), cfg=doc.config, keys=Object.keys(doc.results);
const pct=x=>x==null?'—':(100*x).toFixed(1)+'%', nominal=cfg.focals[0];
q('#photo').src='data:image/jpeg;base64,'+pictures.reference;
q('svg').setAttribute('viewBox','0 0 '+cfg.frame.join(' '));
function row(t,values,head=false){
 const r=q(t).insertRow();
 for(const v of values){let cell=document.createElement(head?'th':'td');cell.textContent=v;r.append(cell)}
 return r;
}
row('#scores',['Model',...cfg.focals],true);
let current=keys[0];
keys.forEach(k=>{
 const r=doc.results[k],b=document.createElement('button');
 b.textContent=cfg.models[k]+' · '+k.substring(0,5)+' · '+r.pieces+' pieces';
 b.onclick=()=>{current=k;draw()};q('nav').append(b);
 row('#scores',[cfg.models[k],...cfg.focals.map(f=>r.views[f].loss.toFixed(4))]);
});
function outline(points,color){
 const line=document.createElementNS('http://www.w3.org/2000/svg','polyline');
 line.setAttribute('points',points.map(p=>p.join(',')).join(' '));line.setAttribute('stroke',color);
 line.setAttribute('stroke-width',3);line.setAttribute('fill','none');q('svg').append(line)
}
function rect([a,b,c,d],color){outline([[a,b],[c,b],[c,d],[a,d],[a,b]],color)}
function draw(){
 const m=doc.results[current].views[nominal];
 keys.forEach((k,i)=>q('nav').children[i].setAttribute('aria-pressed',k===current));
 q('#model').src='data:image/png;base64,'+pictures[current];
 q('svg').replaceChildren();q('#land').replaceChildren();q('#colors').replaceChildren();
 if(q('#roof').checked)outline(cfg.top,'cyan');
 row('#land',['Feature','Overlap','Visible share'],true);
 for(const [key,v] of Object.entries(m.landmarks)){
 row('#land',[key,pct(v.iou),pct(v.visibility)]);
 if(q('#marks').checked){rect(cfg.targets[key],'cyan');if(v.box)rect(v.box,'gold')}
 }
 row('#land',['Roof deviation',m.roof_pixels.toFixed(1)+' px','']);
 row('#colors',['Surface','Photo','CAD','Error'],true);
 for(const [name,v] of Object.entries(m.colors)){
 const r=row('#colors',[name,'','',pct(v.error)]);
 [v.reference,v.render].forEach((c,i)=>{if(c){const s=document.createElement('i');s.style.background='rgb('+c.join(',')+')';r.cells[i+1].append(s)}})
 }
}
function blend(){q('#model').style.opacity=q('#fade').value/100;q('#photo').style.visibility=q('#hide').checked?'hidden':'visible'}
q('#fade').oninput=blend;q('#hide').onchange=blend;q('#marks').onchange=draw;q('#roof').onchange=draw;blend();draw()
</script></html>"""
