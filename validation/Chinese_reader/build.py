import base64,csv,json,re,subprocess
from pathlib import Path as P
import numpy as np
pf=P('../Research_V2/preflight')
def md(p):
 p=P(p)
 s=p.read_text()
 def embed(m):
  raw=(p.parent/m[2]).read_bytes()
  return f'<figure><img alt="{m[1]}" src="data:image/png;base64,{base64.b64encode(raw).decode()}"><figcaption>{m[1]}</figcaption></figure>'
 s=re.sub(r'!\[(.*?)\]\(([^)]+\.png)\)',embed,s)
 s=re.sub(r'\[([^\]]+)\]\((?!https?://)[^)]+\)',r'\1',s)
 out=subprocess.check_output(['pandoc','-f','gfm','-t','html5','--id-prefix',p.parent.name+p.stem+'-'],input=s,text=True)
 return out.replace('<table','<div class="table"><table').replace('</table>','</table></div>')
def svg(body,w,h):
 return f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">{body}</svg>'
def plot(a):
 return ' '.join(f'{x:.1f},{y:.1f}' for x,y in a)
def turn(long):
 a=[(30,155),(255,155) if long else (105,80),(330,80)]
 x,y=a[1]
 return svg(f'<text x="20" y="29">{"Long first" if long else "Short first"}</text><polyline points="{plot(a)}" fill="none" stroke="#128273" stroke-width="5"/><circle cx="{x}" cy="{y}" r="6" fill="#b04b25"/><path d="M{x} {y}L330 80" stroke="#b04b25" stroke-width="3" stroke-dasharray="5 3" transform="rotate(-3 {x} {y})"/><circle cx="330" cy="80" r="5"/><text x="268" y="55">Goal</text><text x="20" y="185">Start</text><text x="145" y="120">{"0.566" if long else "1.200"} m left</text>',370,200)
plan=json.loads((pf/'new_plan.json').read_text())
def route(k):
 key='40_'+k
 rec=plan[key]
 data=np.load(pf/'traces'/(key+'_28000405.npz'))
 q=data['q'];hit=np.flatnonzero(data['touch'].reshape(len(q),-1).any(axis=1))
 assert bool(len(hit))==(k=='G')
 def xy(p):return np.asarray(p)*[105,-105]+[34,167]
 body=f'<text x="16" y="27">{"Center · contact" if k=="G" else "Rectangle · no contact"}</text>'
 for x,y in xy(rec['boxes']):body+=f'<rect x="{x-15.75}" y="{y-15.75}" width="31.5" height="31.5" fill="#eaa35c"/>'
 body+=f'<polyline points="{plot(xy(np.array(rec["path"])*.2))}" stroke="#526578" fill="none" stroke-width="2" stroke-dasharray="5 4"/><polyline points="{plot(xy(q[::5,:2]))}" fill="none" stroke="#128273" stroke-width="3"/><circle cx="286" cy="83" r="5"/><text x="280" y="64">Goal</text>'
 if len(hit):
  x,y=xy(q[hit[0],:2]);body+=f'<circle cx="{x}" cy="{y}" r="7" fill="#b04b25"/>'
 return svg(body,350,328)
rows=list(csv.DictReader(open(pf/'new_cases.csv')))
trials=list(csv.DictReader(open(pf/'trials.csv')))
for field,expected in [('Center',[27,23]),('Rectangle',[23,23])]:
 for subset,exp in zip([rows,[r for r in rows if r['id']!='40']],expected):
  keys={r[field] for r in subset}
  vals=[int(r['hit']) for r in trials if r['case'] in keys]
  assert len(vals)==10*len(subset) and sum(vals)==exp
switch='''<aside><button onclick="view(0)" aria-pressed="true">All 50 layouts</button> <button onclick="view(1)" aria-pressed="false">Exclude layout 40</button><div aria-live="polite" id="values"><p>Center model · 27 / 500 5.4%</p><p>Rectangle model · 23 / 500 4.6%</p><b>The rectangle model recorded 4 fewer contacts, a decrease of 0.8 percentage points.</b></div><noscript>Excluding layout 40 gives 23 contacts in 490 trials for both methods.</noscript></aside>
<script>const panel=document.getElementById('values'),original=panel.innerHTML;function view(i){panel.innerHTML=i?'<p>Center model · 23 / 490 4.69%</p><p>Rectangle model · 23 / 490 4.69%</p><b>Both methods recorded the same number of contacts. Layout 40 accounts for the entire difference.</b>':original;document.querySelectorAll('button').forEach((b,j)=>b.setAttribute('aria-pressed',String(j===i)))}</script>'''
def pair(a,b,c):return '<figure><div class="pair">'+a+b+'</div><figcaption>'+c+'</figcaption></figure>'
guide=md('guide.md').replace('<p>TURNFIG</p>',pair(turn(True),turn(False),'The orange dot marks the turn. Green shows the plan. The dashed orange line shows the second leg after a 3° over-rotation. Both plans share a start and goal.')).replace('<p>ROUTEFIG</p>',pair(route('G'),route('Wide'),'Layout 40, seed 28000405. Orange squares show the boxes. Dashed gray lines show the plan. Green tracks the simulated Go1 body center. The red dot shows the center at first contact, which occurred at the edge of the body. Both paths missed the black goal marker.')).replace('<p>SWITCH</p>',switch)
extras=[('../v1/REPORT.md','Independent validation'),('../v2/RESEARCH_SUMMARY_CN.md','Stepwise ablations')]+[(f'../phase{i}/SUMMARY_CN.md',n) for i,n in enumerate(['Full factorial study','Order and turning','Route selection by risk','Mathematics and counterexamples'],6)]+[('../Research_V2/SUMMARY_CN.md','Revised 2D study'),('../Research_V2/mujoco_02/SUMMARY_CN.md','3D route comparison')]+[(f'../day0{i}_plan_update/Day0{i}_Gate_Update.md',f'Day {i} retrospective notes') for i in [5,6,7]]
parts=[('guide','Three-minute introduction',guide),('paper','Full 2D paper',md('paper.md')),('review','3D follow-up',md('review.md')),('notes','Appendices','<h1>Read by study phase</h1>'+''.join(f'<details><summary>{n}</summary>{md(p)}</details>' for p,n in extras))]
out='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>The 90° Gate | Which route is more accurate for a quadruped?</title><style>
body{margin:0;background:#faf9f4;color:#183347;font:18px/1.88 system-ui,sans-serif}main,nav{max-width:850px;margin:auto;padding:0 5%}header{background:#103649;color:white;padding:40px 0}header b{font-size:clamp(26px,5vw,44px);display:block}small,header div{color:#a2e0d0}nav{display:flex;gap:1em;flex-wrap:wrap;padding-block:14px;font-size:16px}a,strong,h2{color:#08665e}h1,h2,h3{line-height:1.45}h1{font-size:1.65em}h2{font-size:1.35em;margin-top:2em}article{padding:1em 0 3em;border-top:1px solid #acc5bf}figure,aside,pre,details{background:white;margin:20px 0;padding:16px;border-radius:12px}svg,img{width:100%}svg{font:16px system-ui;fill:#173749;background:#f3f7f5}.pair{display:grid;grid-template-columns:1fr 1fr;gap:12px}figcaption{font-size:15px;color:#445d69}button,summary{cursor:pointer;font:inherit;color:#08665e;font-weight:600}button{padding:6px 14px;border:1px solid #08665e;border-radius:10px;background:white;font-size:16px}button[aria-pressed=true],th{background:#08665e;color:white}table{border-collapse:collapse;width:100%;font-size:16px;min-width:520px}td,th{padding:9px;border-bottom:1px solid #b9cec7}.table{overflow:auto}pre{white-space:pre-wrap;overflow-wrap:anywhere}li{margin-bottom:12px}@media(max-width:620px){.pair{grid-template-columns:1fr}body{font-size:16px}}@media print{article{break-before:page}article:first-child{break-before:auto}figure,table{break-inside:avoid}nav,button{display:none}body{font-size:11pt}table{font-size:9pt}}
</style><header id="top"><main><small>GATE2D  /  Research reader</small><b>Which route is more accurate for a quadruped?</b><div>The 90° Gate · An introduction to path planning</div></main></header><nav>'''+''.join(f'<a href="#{k}">{n}</a>' for k,n,s in parts)+'</nav><main>'+''.join(f'<article id="{k}">{s}<p><a href="#top">Back to contents ↑</a></p></article>' for k,n,s in parts)+'</main></html>'
assert all(x not in out for x in ['TURNFIG','ROUTEFIG','SWITCH'])
assert out.count('<svg')==4 and out.count('data:image/png')>=6
P('Gate2D_Chinese.html').write_text(out)
print(len(out),out.count('data:image/png'),out.count('<details>'))
