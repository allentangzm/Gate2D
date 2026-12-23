from pathlib import Path as P
from base64 import b64encode
import csv, math
def image(path):
 return 'data:image/jpeg;base64,'+b64encode(P(path).read_bytes()).decode()
def frame(n,title):
 return f'<section><header><b>GATE2D &nbsp; / &nbsp; FINAL REVIEW</b><span>{title}</span></header><footer><span>THE 90° GATE &nbsp; / &nbsp; GATE2D RESEARCH PROJECT</span><b>{n:02d} &nbsp; / &nbsp; 10</b></footer>'
def points():
 data=[r for r in csv.DictReader(open('../v4/data/endpoints.csv')) if r['selection']=='original']
 assert len(data)==20
 graph='<svg viewBox="0 0 280 190"><g font-family="Arial" font-size="11" fill="#536b7b">'
 for v in (0,20,40):
  y=150-2.85*v
  graph+=f'<text x="21" y="{y+4}" text-anchor="end">{v}</text><path d="M27 {y}H268" stroke="#ccd8dc"/>'
 graph+='<path d="M103 18V163" stroke="#718b95" stroke-dasharray="3 3"/><text x="152" y="13">Left of target (cm)</text><text x="150" y="184" text-anchor="middle">Forward error (cm)</text>'
 for v in (-10,0,10,20):
  x=103+6.5*v
  graph+=f'<text x="{x}" y="164" text-anchor="middle">{v}</text>'
 for r in data:
  x=103+6.5*(float(r['x_cm'])-240); y=150-2.85*(float(r['y_cm'])-40)
  color='#ac4d2d' if y>150 else '#037868'
  graph+=f'<circle cx="{x}" cy="{y}" r="4.5" fill="{color}" fill-opacity=".82" stroke="#fff" stroke-width=".8"/>'
 graph+='<path stroke="#132d44" stroke-width="2" d="M97 150h12 M103 144v12"/><text x="115" y="143">Target</text></g></svg>'
 return graph
def layout():
 def pt(pair):return f'{27+pair[0]*1.27:.3f},{157-pair[1]*1.27:.3f}'
 graph='<svg viewBox="0 0 360 227"><rect width="360" height="227" fill="#f1f5f6"/><circle cx="179.4" cy="131.6" r="69.85" fill="#f1d5b5" stroke="#bc8148"/><path d="M27,157L331.8,106.2" stroke="#778996" stroke-dasharray="3 4"/>'
 for p,t,d in [((130,-41),'#768896','5 4'),((128,102),'#af4926','none'),((110,81),'#007364','none')]:
  x,y=pt(p).split(',')
  graph+=f'<path d="M27,157L{pt(p)}L331.8,106.2" fill="none" stroke="{t}" stroke-width="2.8" stroke-dasharray="{d}"/><circle cx="{x}" cy="{y}" r="4" fill="{t}"/>'
 return graph+'''<g font-size="12" font-family="Arial" fill="#19334a" text-anchor="middle"><circle cx="27" cy="157" r="4.5"/><circle cx="331.8" cy="106.2" r="4.5"/><text x="28" y="180">Start</text><text x="333" y="92">Goal</text><text x="179.4" y="120">One box</text><text x="179.4" y="148">55 cm radius</text><text x="190" y="17" fill="#a94020">Halton</text><text x="118" y="55" fill="#006e60">V6</text><text x="265" y="214">Tied solution</text></g></svg>'''
def pair(a,b,sec):
 return f'<div class="pair"><b>{sec}</b><div class="line"><i style="background:#aa5030;width:100%"></i></div><span>Halton + tree &nbsp; {a} µs</span><div class="line"><i style="width:{100*b/a:.2f}%"></i></div><span>V6 &nbsp; {b} µs</span></div>'
style="""<!doctype html><html lang="en"><meta charset="utf-8"><title>The 90° Gate | Final review</title><style>
@page{size:A4;margin:0}*{box-sizing:border-box}body{margin:0;font:15.5px/1.4 Arial;color:#18374c;background:white;-webkit-print-color-adjust:exact}section{position:relative;background:white;width:210mm;height:296mm;margin:auto;break-after:page;padding:14mm 16mm 18mm}section:last-of-type{break-after:auto}
header,footer{display:flex;justify-content:space-between;font-size:11.5px;letter-spacing:1.55px;font-weight:bold}header{color:#006d61;border-top:4px solid;padding-top:9px;margin-bottom:21px}footer{position:absolute;left:16mm;right:16mm;bottom:10mm;border-top:1px solid #bacdd0;padding-top:9px;color:#59737f}
h1,h2{font-family:Georgia;letter-spacing:-1.1px;line-height:1.1;margin:0 0 12px}h1{font-size:56px}h2{font-size:36px}h3{font-size:18px;line-height:1.24;margin:16px 0 7px;color:#006e62}p{margin:0 0 10px}a,strong{color:#006d61}a{text-underline-offset:2px}.lead{font:19px/1.35 Georgia;margin-bottom:14px}small,figcaption{display:block;color:#496676;font-size:13.2px;line-height:1.38;margin:7px 0}figcaption{margin:5px 0 11px}svg,img{display:block;width:100%}
.panel{color:white;background:#14364c;position:relative;padding:25px 28px 24px;margin:0 0 20px}.panel svg{width:170px;position:absolute;right:15px;top:18px}.panel p{font:20px/1.37 Georgia;margin:0;width:455px;color:#e6f1f0}.grid,.field,.endpoint{display:grid;gap:22px;grid-template-columns:1fr 1fr;align-items:center}.pair b{font-size:15.5px}.line{margin:10px 0 2px;background:#edf2f3;height:13px}.line i{display:block;height:100%;background:#08786b}.pair span{font-size:13px;color:#3e5c6c}.pair{border-top:1px solid #bfd3d5;padding-top:9px}.endpoint{grid-template-columns:285px 1fr;border-block:1px solid #c9d9dc;margin:17px 0 12px;padding:12px 0}.endpoint h3{margin-top:0}.endpoint p{font-size:15px}
.toc{display:grid;grid-template-columns:1fr 1fr;gap:10px 24px;margin-bottom:13px}.toc b{color:#096d62;text-decoration:underline;text-underline-offset:3px}.toc span{font-size:12px;letter-spacing:1px;color:#617581;display:inline-block;width:57px;font-weight:bold}
.field{grid-template-columns:355px 1fr;gap:21px}.field p{font-size:14.8px;line-height:1.36;margin:6px 0 10px}.green{color:#00695d}.red{color:#9f4525}.field b{display:block}
table{border-collapse:collapse;width:100%;margin:8px 0 10px;font-size:14.3px;line-height:1.3}td,th{text-align:right;padding:7px 8px;border-bottom:1px solid #cddbdd}th{color:white;background:#193b51}td:first-child,th:first-child{text-align:left}.text td,.text th{text-align:left;vertical-align:top}.text td:first-child{font-weight:bold;color:#006c61;width:144px}
aside{background:#e8f4f1;border-left:4px solid #007869;padding:12px 15px;margin:14px 0;font-size:15px}.steps{display:grid;grid-template-columns:30px 1fr;column-gap:10px;row-gap:11px;margin:12px 0}.steps span{font:700 20px/1.05 Georgia;color:#097668}.steps div{line-height:1.37}.num{color:#006d61;font:bold 25px Georgia}.band{background:#f1f5f7;padding:11px 15px}.band p{margin:3px 0 4px;font-size:14.5px}.track{display:flex;gap:3px;margin:10px 0 7px}.track div{font-size:13px;font-weight:bold;line-height:1.35;color:white;background:#0c7669;padding:9px 10px}.track div:nth-child(even){background:#1a4055}.track span{display:block;font-weight:400;font-size:12px;letter-spacing:.6px;margin-bottom:2px}hr{border:none;border-top:1px solid #c2d3d6;margin:13px 0 9px}.small{font-size:14px}.min{font-size:14.2px}.min td{padding:7px}.min td:first-child{width:150px}pre{margin:7px 0 12px;padding:12px 15px;color:white;background:#14364c;font:13px/1.5 Menlo,monospace} code{font-size:13.4px}
</style><body>"""
h=style+frame(1,'RESEARCH AND ROBOTICS')+"""
<div class="panel"><svg viewBox="0 0 160 150"><circle cx="80" cy="77" r="55" fill="none" stroke="#638497" stroke-dasharray="4 4"/><circle cx="81" cy="78" r="20" fill="#d89b66"/><path d="M25 77L135 77" stroke="#afc7c9" stroke-dasharray="4 3"/><path d="M25 77L88 40L135 77" stroke="#73dcca" fill="none" stroke-width="3"/><g fill="white"><circle cx="25" cy="77" r="4"/><circle cx="88" cy="40" r="4"/><circle cx="135" cy="77" r="4"/></g></svg>
<h1>The 90° Gate</h1><p>Can a mathematical rule for splitting a journey help a walking robot choose a better detour?</p></div>
<p class="lead">V6 can find a clear bend quickly. How much room does the D1 need to follow it when its position is uncertain?</p>
<h3>Where the time went</h3>
""" + '<div class="grid">'+pair(.873,.078,'One bend  /  11.1× speedup')+pair(68.6,67.2,'With Lazy Theta*  /  2.0% saved')+'</div>'+"""
<small>Mean time on 720 new fields. Each panel uses its own scale. Left, cached Halton + tree versus V6 at 1,280 intervals. Right, the same shortcuts with a common fallback at 160 intervals.</small>
<div class="endpoint">"""+points()+"""<div><h3>What the robot actually did</h3>
<p>Video estimates put the D1’s marker left of the target on <b>19 of 20</b> completed original routes. Each dot represents one stop. The cross marks the goal.</p>
<p>V4 used fixed commands. The root mean squared endpoint error was 20.52 cm. No D1 trial has tested V6 yet.</p></div></div>
<h3>Reading guide</h3>
<div class="toc"><div><span>02–04</span><b>Method and field evidence</b></div><div><span>05–07</span><b>720-field benchmark</b></div><div><span>08–09</span><b>Clearance and D1 tests</b></div><div><span>10</span><b>Reproduce the results</b></div></div>
<p class="small">The original reports retain their own numbering. The first used 360 fields and an uncached baseline. The follow-up also tested cached probes on 720 new fields.</p>
<small>Ziming Tang wrote the mathematics paper. The team supplied the field data. Codex assisted with math, code, experiments, analysis and writing. The clearance study is offline. The new physical trials are proposals.</small>
</section>"""
h+=frame(8,'NEW ANALYSIS &nbsp; / &nbsp; OFFLINE')+"""
<h2>A gentler turn can leave less room</h2>
<p class="lead">The best turn in the nominal one-box layout passes just <strong>0.49 mm</strong> outside the exclusion circle. A route can satisfy the geometry with very little room for error.</p>
<div class="field">"""+layout()+"""<div>
<p class="red"><b>Halton’s first clear bend</b>67.52° turn &nbsp; / &nbsp; 2.917 m path<br>4.14 cm beyond the exclusion radius</p>
<p class="green"><b>V6 minimum turn, same side</b>53.87° turn &nbsp; / &nbsp; 2.729 m path<br>0.049 cm beyond the exclusion radius</p>
<p>Two grid points tie for the smallest turn. The gray route is the solution on page 4. The green route keeps the detour on the same side as Halton.</p>
</div></div>
<figcaption>Layout B, in cm. Start (0, 0), goal (240, 40), box center (120, 20). The dashed line is blocked. The margins measure distance beyond a model circle. They do not measure physical box clearance.</figcaption>
<h3>What if we require more clearance?</h3>
<p>We rechecked all 57,599 possible bends on the 1 cm grid for each radius. Moving the boundary out by just 1 cm eliminates the original optimum. The new optimum needs only 1.47° more turn.</p>
<table><tr><th>Exclusion radius</th><th>Feasible bends</th><th>Smallest turn</th><th>Path at that turn</th></tr>
<tr><td>55 cm</td><td>7,986</td><td>53.87°</td><td>2.729 m</td></tr>
<tr><td>56 cm</td><td>7,504</td><td>55.34°</td><td>2.747 m</td></tr>
<tr><td>58 cm</td><td>6,542</td><td>57.51°</td><td>2.775 m</td></tr>
<tr><td>60 cm</td><td>5,638</td><td>59.74°</td><td>2.806 m</td></tr></table>
<aside><b>Design decision.</b> Measure how far the body and feet extend during a turn and how far the robot drifts along the route. Set a clearance requirement before comparing planners. These four illustrative radii cannot establish a safe setting for the D1.</aside>
<h3>Keep the two-box case as a rejection test</h3>
<p>No single bend cleared layout C at 55 cm. Show the rejection on screen and request another bend. The recorded P66 route used two turns.</p>
<small>Deterministic scan, no seed. Both legs move forward. Require a positive dot product and use exact squared segment distances, allowing tangency. Rank bends by the tangent of the turn. No robot trial was run.</small>
</section>"""
h+=frame(9,'PHYSICAL ENGINEERING &nbsp; / &nbsp; PROPOSED')+f"""
<h2>Can the D1 follow the bend?</h2>
<p class="lead">Verify the camera and the robot’s footprint before comparing two route policies.</p>
<img src="{image('../v4/figures/setup.jpg')}">
<figcaption>V4 field. The tape measured 310 × 309 cm with 437.5 cm diagonals. The marker sat about 40 cm above the floor and required its own calibration plane.</figcaption>
<h3>First build a test that needs no powered motion</h3>
<p>Build a rigid stand at marker height. Place it at surveyed start, bend and goal points inside the calibrated area. Fix the camera. Have a second observer check extra points withheld from calibration. Plot the errors.</p>
<p>Overlay the plans on the field image. Move a full-size footprint template through each turn by hand. Document any overlap. This tests the overlay. Leg motion and drift still need separate measurement.</p>
<h3>Then run a paired pilot only if the setup is ready</h3>
<div class="steps">
<span>1</span><div><b>Freeze the comparison.</b> Survey the standing start, heading and box. Keep controller, clearance rule and detour side fixed. Save both plans, Halton + tree and V6 minimum turn. Record rejections.</div>
<span>2</span><div><b>Plan ten pairs in B.</b> Run five pairs in each order. Reset the start. Check body and leg clearance through the turn. Keep protections active and require an operator start every time. Stop if clearance or tracking becomes uncertain.</div>
<span>3</span><div><b>Measure independently.</b> Save synchronized video, commands and logs. A second observer, blind to the planner, scores the same standing window. Log every stop, contact, retry and missing view.</div>
</div>
<aside><b>Score the pilot.</b> Report completions and contacts over all attempts. For completed pairs, compare endpoint distance, lateral bias and closest body clearance. Give RMSE with its sample size. Time planning and walking separately.</aside>
<small>Route length and starting turn may differ. This exploratory study compares policies and cannot isolate bend angle alone. V4 used a different setup and lacks independent scores.</small>
</section>"""
h+=frame(10,'REPRODUCIBILITY &nbsp; / &nbsp; OFFLINE')+"""
<h2>Check the results on your computer</h2>
<p class="lead">Download <a href="https://github.com/allentangzm/Gate2D">the Gate2D repository</a> and extract it. Each check below runs locally. No robot or SDK is required.</p>
<h3>1 &nbsp; Inspect one bend</h3>
<p>Open <code>validation/Gate2D_Final/demo/Explorer.html</code>. On field 25, lower the limit from 45° to 40°. All stored routes exceed it. The minimum turn is 41.59°.</p>
<h3>2 &nbsp; Run the 360-field check and timing demo</h3>
<p>Use a C++17 compiler. From the repository root, run the following in a terminal.</p>
<pre>cd validation/Gate2D_Final/demo
clang++ -O3 -std=c++17 review.cpp -o review
./review</pre>
<p>Expect 274 feasible cases and 86 rejections. Both optima are checked against exhaustive search. Seven timing rounds reuse those fields. Timings vary by machine.</p>
<h3>3 &nbsp; Check the second study on 720 new fields</h3>
<p>With Python 3.11, NumPy and shasum, check the saved data from the repository root. The study README explains how to rerun the timers.</p>
<pre>cd validation/v6_speed
sh reproduce.sh check</pre>
<p>At 1,280 intervals, V6 and the complete Halton baseline should both find 559 routes. At 160 intervals, the general planners solve 702 cases. The latter permit more than one bend.</p>
<h3>4 &nbsp; Recompute the physical observations and clearance study</h3>
<p>From the repository root, recheck the archived endpoints and both box layouts. Compare the output with <code>calculations.txt</code>.</p>
<pre>cd validation/Gate2D_Final
python3 field_check.py</pre>
<aside><b>One important distinction.</b> The 0.49 mm margin is a modeled distance beyond a circle. V4 video estimates where the marker stopped. Neither measures the gap between a moving foot and a box.</aside>
<small>See the repository for <a href="https://github.com/allentangzm/Gate2D/tree/main/validation/v4">V4 field evidence</a>, the <a href="https://github.com/allentangzm/Gate2D/blob/main/validation/v6/REPORT.md">V6 derivation</a> and <a href="https://github.com/allentangzm/Gate2D/tree/main/validation/v6_speed">benchmark sources and measurements</a>. The studies document seeds, failures, assumptions and AI assistance.</small>
</section></body></html>"""
P('tmp/pdfs').mkdir(parents=True,exist_ok=True)
P('tmp/pdfs/additions.html').write_text(h)
