from pathlib import Path as P
import csv,json,subprocess,re,html
def markdown(s):
 return subprocess.check_output(['pandoc','-f','gfm','-t','html5'],input=s,text=True).replace('<table','<div class="scroll"><table').replace('</table>','</table></div>')
style="""*{box-sizing:border-box}html{scroll-behavior:smooth}body{background:#f6f6ef;color:#142f40;margin:0;font:17px/1.65 system-ui,-apple-system,sans-serif}main{width:min(94%,1050px);margin:auto;padding:28px 0}header{background:#0a293b;color:white;padding:42px 0}header p{max-width:750px;color:#d5e4e7;font-size:20px}header a{color:#91ebd7}nav{display:flex;gap:10px 22px;flex-wrap:wrap}small{color:#77e2cf;letter-spacing:.16em;font-weight:700}h1,h2,h3{line-height:1.15;letter-spacing:-.035em}h1{font-size:clamp(38px,6vw,72px);margin:.35em 0}h2{font-size:clamp(26px,3.4vw,38px);margin:1.35em 0 .65em}a{color:#076960;text-underline-offset:4px}section,aside{padding:22px;border:1px solid #d2ddd8;border-radius:16px;background:white;margin:20px 0}section h2{margin-top:0}img,video{width:100%;border-radius:12px}figure{margin:1.3em 0}figcaption,footer{font-size:14px;color:#51636b}table{border-collapse:collapse;min-width:590px;width:100%;font-size:15px}td,th{padding:9px 10px;border-bottom:1px solid #cfddd8}th{background:#153b50;color:white}pre,.scroll{overflow:auto}pre{padding:16px;background:white}summary{cursor:pointer;font-weight:bold;color:#006c60}select,input{font:inherit;border:1px solid #95abae;border-radius:6px;padding:6px;background:white;color:#14384a}input{width:100px}label{display:inline-block;margin-right:10px}svg{max-height:380px;width:100%;margin-top:14px}button{border:0;border-radius:6px;padding:9px;color:white;background:#006c60;cursor:pointer}.metrics{display:grid;gap:14px;grid-template-columns:repeat(auto-fit,minmax(180px,1fr))}.metrics div{background:#e1eee8;border-radius:12px;padding:18px}.metrics b{display:block;font-size:32px}.note{border-left:4px solid #cf7338;background:#fff1df;padding:16px}article{max-width:920px;margin:auto}li{margin:.55em 0}code{overflow-wrap:anywhere}@media print{header{background:white;color:black}header p,header a,small{color:black}nav,video,button{display:none}body{font-size:11pt}table{font-size:9pt;min-width:0}.scroll{overflow:visible}figure,tr,h2{break-inside:avoid}h2{break-after:avoid}pre{white-space:pre-wrap}}"""
def page(title,content):return '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+title+' | Gate2D</title><style>'+style+'</style><body>'+content+'</body></html>'
for path in ['REPORT','Contributions','README','field/Week','field/Results','field/REPORT']:
 a=P(path+'.md')
 s=markdown(a.read_text())
 home='../index.html' if '/' in path else 'index.html'
 P(path+'.html').write_text(page(path,'<main><nav><a href="'+home+'">← Research home</a> <a href="'+a.name+'">Markdown</a></nav><article>'+s+'</article></main>'))
raw=json.loads(P('Gate.ipynb').read_text())
P('Notebook.html').write_text(page('Notebook','<main><a href="index.html">← Research home</a> · <a href="Gate.ipynb">Open notebook file</a>'+''.join(markdown(c['source']) if c['cell_type']=='markdown' else '<details><summary>Show Python code</summary><pre>'+html.escape(c['source'])+'</pre></details><pre>'+html.escape(c['outputs'][0]['text'])+'</pre>' for c in raw['cells'])+'</main>'))
m=json.load(open('study/manifest.json'))[:1500]
data=[[[round(x,4) for b in r['boxes'] for x in b],r['goal'],{}] for r in m]
for r in csv.DictReader(open('study/routes.csv')):
 if int(r['id'])<1500 and r['margin']=='0':
  data[int(r['id'])][2][r['rule']]=[json.loads(r['path']),r['exit'],int(r['checks']),round(float(r['length_m']),3) if r['length_m'] else None]
top="""<header><main><small>GATE2D　 /　 V3　 /　 OFFLINE RESEARCH</small><h1>The 90° Gate</h1><p>Can a proof about lattice vectors help a robot find a route around a box? Two steps add to the same displacement in either order. Their bend points differ.</p><nav><a href="REPORT.html">Read the paper</a><a href="history/Tang.pdf">Tang’s manuscript</a><a href="#explore">Explore layouts</a><a href="Notebook.html">Inspect calculations</a><a href="field/Week.html">Field week</a></nav></main></header>
<main><div class="metrics"><div><b>292 / 1,200</b>ADP routes at the start</div><div><b>224 / 1,200</b>Random pairs</div><div><b>178 / 1,200</b>Midpoint pairs</div><div><b>0 / 66</b>Formal D1 trials</div></div>
<h2>The proof and the experiment</h2><video src="media/Gate.mp4" preload="metadata" controls playsinline></video>
<p>1 min 49 s · Silent and captioned. New planar analysis with recorded Go1 physics. <a href="media/Gate.mp4">Open video</a></p>
<section id="explore"><h2>Which bend works?</h2><p>Choose any of the 1,500 blocked square layouts. Dotted circles mark the 55 cm planning radius around each box. The dashed line joins start and goal. The green line is the recorded plan, including fallback search.</p>
<label>Layout <input id="id" type="number" min="0" max="1499" step="1" value="2"></label>
<label>Strategy <select id="method"><option>ADP</option><option>Random</option><option>Midpoint</option><option>Direct</option><option value="Exhaustive">Full scan</option></select></label>
<button onclick="choose(3)">Immediate route</button> <button onclick="choose(2)">Fallback</button> <button onclick="choose(failure)">No route</button>
<svg id="map" viewBox="-1 -7 14 14" aria-label="Recorded planning geometry"></svg><p id="status" aria-live="polite"></p>
<p>Try layout 2 with ADP and Full scan. The two geometric choices miss a valid bend. In the full sample, scanning more bends actually used fewer segment checks on average.</p></section>
<h2>Evidence to inspect</h2>
<p class="note">ADP found an immediate route more often than the two other paired candidates. It averaged 6.30 more checks than Random. The mathematical guarantee applies to an empty half-plane. The project has no new physical measurements.</p>
<nav><a href="study/summary.csv">All comparisons</a><a href="study/intervals.csv">Confidence intervals</a><a href="study/protocol.md">Frozen protocol</a><a href="README.html">Reproduce</a><a href="Contributions.html">Contributions</a></nav>
<figure><img src="media/search.png" alt="Primary comparison across five methods"><figcaption>Work includes failed searches. Motion comparisons use common solutions. <a href="media/search.pdf">Vector figure</a></figcaption></figure>
<h2>Earlier work</h2><nav><a href="history/Reports.html">28 archived documents</a><a href="history/calendar/Notebook_Reader.html">14-day notebooks</a><a href="history/simulator.html">Editable 2D simulator</a><a href="history/demo.html">Route animation</a><a href="history/Previous.mp4">Earlier film</a></nav>
<h2>Reserved for physical evidence</h2><nav><a href="field/Week.html">Seven-day plan</a><a href="field/index.html">Camera diagram</a><a href="field/planned_66.csv">Trial sheet</a><a href="field/Results.html">Pending results</a></nav><footer><p>Mathematics from Ziming Tang’s manuscript. Project and AI contributions are documented separately. The simulator uses earlier assumptions. This site requires no network access.</p></footer></main>"""
js="""<script>
const rows=DATA, failure=rows.findIndex(r=>!r[2].ADP[0].length), el=k=>document.getElementById(k);
function choose(i){el('id').value=i;el('method').value='ADP';draw()}
function draw(){
 const i=Number(el('id').value),method=el('method').value;
 if(!Number.isInteger(i)||!rows[i])return;
 const [b,g,all]=rows[i],[p,kind,n,len]=all[method];
 let s='';
 for(let x=0;x<=12;x+=2)for(let y=-6;y<=6;y+=2)s+='<circle cx="'+x+'" cy="'+y+'" r=".065" fill="#8a9ca9"/>';
 for(let j=0;j<4;j+=2)s+='<circle cx="'+b[j]+'" cy="'+(-b[j+1])+'" r="2.75" fill="none" stroke="#ab632f" stroke-width=".04" stroke-dasharray=".12 .1"/><rect x="'+(b[j]-.75)+'" y="'+(-b[j+1]-.75)+'" width="1.5" height="1.5" fill="#eea361"/>';
 s+='<path d="M0 0L'+g[0]+' '+(-g[1])+'" stroke="#627078" stroke-width=".06" stroke-dasharray=".2 .12"/>';
 if(p.length)s+='<polyline points="'+p.map(t=>t[0]+','+(-t[1])).join(' ')+'" stroke="#008473" stroke-width=".12" fill="none"/>';
 for(const [x,y,name] of [[0,0,'S'],[g[0],-g[1],'G']])s+='<circle cx="'+x+'" cy="'+y+'" r=".16" fill="#183747"/><text font-size=".58" x="'+(x-.16)+'" y="'+(y-.33)+'">'+name+'</text>';
 el('map').innerHTML=s;el('status').textContent='Layout '+i+' · '+method+' · '+(kind==='start'?'Solved at start':p.length?'Solved after search':'No feasible route')+' · '+n+' checks'+(len?' · '+len+' m':'')
}
el('id').oninput=draw;el('method').onchange=draw;draw()
</script>""".replace('DATA',json.dumps(data,separators=(',',':')))
P('index.html').write_text(page('The 90° Gate',top+js))
