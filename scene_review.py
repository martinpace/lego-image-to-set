"""Private offline review. Embed the unchanged image and escape all supplied text."""
import base64
import json


def render(report, image):
    mime = "webp" if image.startswith(b"RIFF") else "jpeg" if image.startswith(b"\xff") else "png"
    return PAGE.replace("@image", mime+";base64,"+base64.b64encode(image).decode()).replace(
        "@report",json.dumps(report).replace("<","\\u003c"))


PAGE = """<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width, initial-scale=1">
<title>Scene study • Scope comparison</title>
<style>
*{box-sizing:border-box}body{margin:auto;padding:3vw;max-width:1480px;background:#f5f2eb;color:#203931;font:16px/1.45 system-ui}
h1,h2,p{margin:0 0 12px}h1{font: bold 38px Georgia}small{letter-spacing:2px;font-weight:bold}
nav,main,section{display:flex;gap:12px;margin:18px 0}
button{font:inherit;cursor:pointer;color:inherit;background:white;border:1px solid #ccd3ca;border-radius:6px;text-align:left;padding:12px}
button[aria-pressed=true]{background:#184d42;color:white}nav button{flex:1}
article{flex:2;min-width:0}aside{flex:1;min-width:280px}#list{overflow:auto;max-height:480px}
#list button{width:100%;margin-bottom:4px;padding:7px}
#detail,footer{background:#e5e8dd;padding:16px;border-radius:6px}
figure{position:relative;margin:0 0 16px}img,svg{width:100%;display:block}figure svg{position:absolute;inset:0}
section div{flex:1}#plan{width:49%;background:#fff;border-radius:6px}
@media(max-width:850px){main,nav,section{flex-direction:column}#plan{width:100%}}
</style>
<small>DESIGN REVIEW &nbsp; / &nbsp; PRIVATE REFERENCE</small><h1>One image, different sets</h1>
<p id=note></p><nav></nav>
<main><article><figure><img alt="Original scene"><svg id=overlay></svg></figure>
<section><svg id=plan></svg><div><h2>Proposed layout</h2>
<p>Top view · front toward bottom. Boxes reserve space and can overlap. Attached details share their host's space.</p>
<p id=scale></p><p>Gold marks the selection. Widths projected from the image are affected by perspective and cropping.</p></div></section>
</article><aside><div id=detail aria-live=polite></div><h2>Subject index</h2><div id=list></div></aside></main>
<footer>Only bound model counts are measured. Other piece ranges are design allowances. Color samples average the entire box, including background. Cost unknown. No scene assembly or sourcing checks.</footer>
<script>
const data=@report, ids=Object.keys(data.subjects), get=q=>document.querySelector(q);
get('img').src="data:image/@image";
get('#note').textContent=data.review;
get('#scale').textContent=data.basis[2]+' studs across reference pixels '+data.basis.slice(0,2).join(' to ')+'.';
let current=data.scopes[Math.min(1,data.scopes.length-1)], selected=current.included[0];
function button(parent,label,on,action){
 const b=document.createElement('button');b.textContent=label;b.setAttribute('aria-pressed',on);
 b.onclick=action;get(parent).append(b);return b;
}
function rect(svg,coords,color,opacity,stroke){
 const r=document.createElementNS('http://www.w3.org/2000/svg','rect');
 ['x','y','width','height'].forEach((k,i)=>r.setAttribute(k,coords[i]));
 r.setAttribute('fill',color);r.setAttribute('fill-opacity',opacity);
 r.setAttribute('stroke',color);r.setAttribute('stroke-width',stroke);get(svg).append(r);
}
function draw(){
 const [x,y,u,v]=current.bounds;
 get('#overlay').setAttribute('viewBox','0 0 '+data.frame.join(' '));
 get('#plan').setAttribute('viewBox',[x-1,y-1,u-x+2,v-y+2].join(' '));
 get('#overlay').replaceChildren();get('#plan').replaceChildren();
 let host=selected;
 while(!data.subjects[host].plan && data.subjects[host].relation)
   host=data.subjects[host].relation.split(' ').pop();
 ids.forEach((id,i)=>{
   const s=data.subjects[id], included=current.included.includes(id);
   get('#list').children[i].setAttribute('aria-pressed',id===selected);
   if(included && s.plan && host!==id)rect('#plan',s.plan,'#296c60',.12,.24);
   if(included && id!==selected){
     const [a,b,c,d]=s.box;rect('#overlay',[a,b,c-a,d-b],'#8ffff0',0,3);
   }
 });
 if(current.included.includes(selected))rect('#plan',data.subjects[host].plan,'#d88b16',.45,.55);
 const s=data.subjects[selected], [a,b,c,d]=s.box;
 rect('#overlay',[a,b,c-a,d-b],'#ffca47',.1,8);
 const detail=get('#detail');detail.replaceChildren();
 for(const line of [selected.toUpperCase()+' · '+s.kind,s.evidence,s.relation,
 'Importance '+s.importance+'/5 · '+s.confidence+' confidence · '+s.projected_width+' projected studs',
 current.omitted[selected] || s.strategy,
 current.omitted[selected] ? '' : (s.pieces?[...new Set(s.pieces)].join(' – '):'Unknown')+' pieces · '+s.source]){
 if(line){const p=document.createElement('p');p.textContent=line;detail.append(p)}
 }
 detail.style.borderLeft='10px solid rgb('+s.region_rgb.join(',')+')';
}
function choose(scope){
 current=scope;get('#list').replaceChildren();
 data.scopes.forEach((s,i)=>get('nav').children[i].setAttribute('aria-pressed',s===scope));
 ids.forEach(id=>button('#list',(scope.included.includes(id)?'Included · ':'Omitted · ')+id,id===selected,()=>{selected=id;draw()}));
 draw();
}
data.scopes.forEach(s=>{
 const [x,y,u,v]=s.bounds, q=s.pieces;
 button('nav',s.name+'  /  '+s.included.length+(s.included.length===1?' subject · ':' subjects · ')+(u-x)+' × '+(v-y)+' studs · '+
 (q?(q[0]===q[1]?q[0]:q.join('–')):'?')+' pieces',false,()=>choose(s));
});
selected=current.included.find(k=>data.subjects[k].kind==='animal')||selected;
choose(current);
</script></html>"""
