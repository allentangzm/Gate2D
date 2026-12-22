"""Write a self-contained SVG animation in HTML. Display nominal paths and 32 paired traces per panel."""
DEMO={'B':((6,1),),'C':((4,3),(8,-1))}
from planner import solve,METHODS
from simulate import walk
from study import check
from pathlib import Path
import sys
out=Path(sys.argv[1])
def point(x,y):return f'{60+x*145:.2f},{230-y*145:.2f}'
def panel(name,b,m):
 p,_,checks,_,_=solve((12,2),b,m)
 s=f'<figure><figcaption>{m} &nbsp; · &nbsp; {checks} checks</figcaption><svg viewBox="0 0 480 470">'
 for i in range(7):
  for j in range(-3,4):
   s+=f'<circle cx="{60+58*i}" cy="{230-58*j}" r="2.5" fill="#a4b3ba"/>'
 for x,y in b:
  s+=f'<circle cx="{60+x*29}" cy="{230-y*29}" r="79.75" fill="#ea9455" opacity=".16"/><rect x="{60+x*29-21.75}" y="{230-y*29-21.75}" width="43.5" height="43.5" fill="#b54d24"/>'
 if p:
  check(p,(12,2),b,.55)
  seed=44001 if name=='B' else 44002
  _,err,h,end=walk(p,b,seed,1000)
  for j in range(32):
   pts=' '.join([point(0,0)]+[point(v.real,v.imag) for v in end[:,j]])
   s+=f'<polyline points="{pts}" stroke="#338397" fill="none" opacity=".14"/>'
  pts=' L '.join(point(x*.2,y*.2) for x,y in p)
  s+=f'<path d="M {pts}" fill="none" stroke="#006653" stroke-width="4"/><circle r="8" fill="#002e4b"><animateMotion dur="5s" repeatCount="indefinite" path="M {pts}"/></circle>'
  label=f'{(err@err/1000)**.5:.2f} cm RMSE · {h.sum()} / 1,000 hits'
 else:label='No feasible route'
 return s+'<text x="60" y="450" font-size="18">'+label+'</text></svg></figure>'
with (out/'demo.html').open('x') as f:
 f.write('''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Gate2D | Route comparison</title><style>body{background:#edf3f3;color:#14354b;font:16px system-ui;max-width:1120px;margin:3% auto;padding:1em}article{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(280px,100%),1fr));gap:15px}figure{margin:0;padding:15px;background:white;border-radius:14px}figcaption{font-weight:650}svg{width:100%}p{line-height:1.6}summary{cursor:pointer;font-size:20px;font-weight:600;margin:18px 0}</style><h1>Gate2D | Compare the routes</h1><p>Offline 2D simulation with assumed noise. The moving dot follows the nominal route at illustrative speed. Thin lines show the first 32 of 1,000 simulated walks. Orange squares represent boxes. Shaded circles mark the planning clearance. Blue traces can cross those circles. No hardware or 3D data.</p>''')
 for name,b in DEMO.items():
  f.write('<details open><summary>Layout '+name+'</summary><article>'+''.join(panel(name,b,m) for m in METHODS)+'</article></details>')
 f.write('</html>')
