from check import *
import json,html
base=Path("output/pdf")
summary=list(rows("results/summary.csv"))
table={(r["dataset"],int(r["N"]),r["method"],r["subset"]):r for r in summary}
names={'OpenMix':'Halton on open fields + V6','V6':'V6 first feasible','H1V6':'1 Halton probe + V6','H4V6':'4 Halton probes + V6','H20V6':'20 Halton probes + V6','H20Tree':'20 Halton probes + tree','HaltonTree':'Halton + tree, uncached','Tree':'Spatial tree alone','TangentTree':'One blocker + tree','H20only':'20 probes only*','UniformTree':'Uniform samples + tree','ColumnTree':'Mid-column + tree','DyadicTree':'Dyadic probes + tree','V6-Lazy':'V6 first + Lazy Theta*','V6Length-Lazy':'V6 shortest + Lazy Theta*','V6Angle-Lazy':'V6 minimum turn + Lazy Theta*','H20Tree-Lazy':'Halton + tree + Lazy Theta*','H20-Lazy':'Halton + Lazy Theta*','Lazy':'Lazy Theta*','Theta':'Basic Theta*','Weighted':'Weighted A* (1.5)','Astar':'A*','Dijkstra':'Dijkstra'}
one=['OpenMix','H1V6','V6','H4V6','H20V6','TangentTree','H20Tree','ColumnTree','HaltonTree','UniformTree','DyadicTree','Tree','H20only']
graph=['V6-Lazy','V6Angle-Lazy','V6Length-Lazy','H20Tree-Lazy','H20-Lazy','Weighted','Lazy','Theta','Astar','Dijkstra']
def body(seq,grp,full=False):
 out=''
 for k in seq:
  r=table[('graph',160,k,grp) if full else ('new',1280,k,grp)]
  bright=' class="hi"' if k in ('V6','V6-Lazy','V6Length-Lazy','OpenMix') else (' class="miss"' if k=='H20only' else '')
  out+=f'<tr{bright}><td>{names[k]}</td>'
  out+='<td>'+r['found']+'</td>'
  for name in ['mean_us','median_us','p95_us']:
   x=float(r[name])
   out+='<td>'+(f'{x:.1f}' if x>=10 else f'{x:.3f}')+'</td>'
  if full:out+='<td>'+r['forward_acute']+'</td>'
  else:out+='<td>'+(f"{float(r['mean_turn']):.1f}°" if r['mean_turn'] else '–')+'</td>'
  out+='<td>'+(f"{float(r['mean_stretch']):.3f}" if r['mean_stretch'] else '–')+'</td></tr>'
 return out
def grid(full=False):
 return '<table><thead><tr><th>Method</th><th>Found</th><th>Mean µs</th><th>Median</th><th>P95</th><th>'+('Acute' if full else 'Turn')+'</th><th>Stretch</th></tr></thead><tbody id="'+('many' if full else 'single')+'">'+body(graph if full else one,'all',full)+'</tbody></table>'
def plot(i):
 n=1280;w,g,obs=scenes('new')[i]
 a={r['method']:r for r in rows("results/queries.csv") if r["set"]=="new" and r["n"]=="1280" and int(r['id'])==i}
 out='<svg viewBox="0 0 280 260" role="img" aria-label="Scene 481 with exclusion disks and two feasible detours"><defs><clipPath id="crop"><rect x="10" y="0" width="260" height="260"/></clipPath></defs><rect x="10" y="0" width="260" height="260" fill="#f1f5f7"/><g clip-path="url(#crop)">'
 for x,y in obs:out+=f'<circle cx="{10+260*x}" cy="{130-260*y}" r="{.55*260/w}" fill="#eab373" fill-opacity=".49" stroke="#c37a38" stroke-width=".8"/>'
 out+=f'<path d="M10,130L270,{130-260*g}" stroke="#455865" stroke-dasharray="4 4"/>'
 for j in range(1,21):
   def rad(a,b):
    t=0;f=1
    while a:f/=b;t+=f*(a%b);a//=b
    return t
   x=10+260*round(n*rad(j,2))/n;y=130-260*round(n*(rad(j,3)-.5))/n
   out+=f'<circle cx="{x}" cy="{y}" r="2.3" fill="#687788" />'
 for k,color in [('H20Tree','#ad4328'),('V6','#007968')]:
  x=10+260*float(a[k]['x'])/n;y=130-260*float(a[k]['y'])/n
  out+=f'<path d="M10,130L{x},{y}L270,{130-260*g}" stroke="{color}" fill="none" stroke-width="2.6"/><circle cx="{x}" cy="{y}" r="4" fill="{color}"/>'
 return out+f'</g><g fill="#10334b"><circle cx="10" cy="130" r="5"/><circle cx="270" cy="{130-260*g}" r="5"/><text x="15" y="151">S</text><text x="251" y="248">G</text></g></svg>'
def header(i,t):
 return f'<section><header><b>GATE2D &nbsp; / &nbsp; V6</b><span>{t}</span></header><footer><span>SEARCH BENCHMARK &nbsp; / &nbsp; OFFLINE STUDY</span><b>0{i} &nbsp; / &nbsp; 03</b></footer>'
h='''<!doctype html><html lang="en"><meta charset="utf-8"><title>Gate2D | When does V6 save time?</title><style>
@page{size:A4;margin:0} *{box-sizing:border-box}body{margin:0;background:#e8eef0;color:#15364b;font:15px/1.36 Arial;font-variant-numeric:tabular-nums;-webkit-print-color-adjust:exact}
section{position:relative;width:210mm;height:296mm;margin:0 auto 20px;padding:14mm 16mm 17mm;background:white;break-after:page}section:last-of-type{break-after:auto}header,footer{display:flex;justify-content:space-between;font-size:11.5px;letter-spacing:1.45px;font-weight:bold;color:#076c60}header{border-top:4px solid;padding-top:9px;margin-bottom:20px}footer{position:absolute;bottom:10mm;left:16mm;right:16mm;border-top:1px solid #b5cbcf;padding-top:9px;color:#4a6a7a}
h1,h2{font:700 36px/1.1 Georgia;letter-spacing:-1px;margin:0 0 12px}h1{font-size:42px}h3{font-size:18px;margin:13px 0 6px;color:#00685e}p{margin:0 0 10px}.lead{font:18px/1.3 Georgia;margin-bottom:14px}table{border-collapse:collapse;width:100%;font-size:13.7px;margin:9px 0 8px;line-height:1.22}tr{border-bottom:1px solid #d8e2e5}td,th{padding:5px;text-align:right}th{color:white;background:#15394d}th:first-child,td:first-child{text-align:left;padding-left:8px}.hi{background:#dff2ed;font-weight:600}.miss{color:#93442d}a,strong{color:#00695c}small{display:block;color:#496170;font-size:13px;line-height:1.32;margin:6px 0}.panels{display:grid;grid-template-columns:1fr 1fr;gap:18px;margin:12px 0}.panels div{border-top:2px solid #407a77;padding-top:7px;font-size:14.5px}.panels b{display:block;font-size:16px;margin-bottom:3px}.call{margin:10px 0;padding:10px 13px;background:#eff5f5;border-left:4px solid #008574;font-size:15px}.compare{display:grid;grid-template-columns:254px 1fr;gap:22px;margin:15px 0 6px}.compare b{display:block;margin-bottom:3px}.compare p{font-size:15px;margin:7px 0 13px}svg{width:100%;font:12px Arial}nav{position:sticky;z-index:10;top:0;background:#123747;color:white;font-size:14px;text-align:center;padding:10px}select{font-size:15px;padding:4px 10px}hr{border:0;border-top:1px solid #adc5c3;margin:13px 0}.legend{font-size:13px;color:#536877;font-weight:bold;letter-spacing:1px} @media print{nav{display:none}section{margin:0}} @media screen{section{height:auto;min-height:296mm}}
</style><body><nav>Filter the first table &nbsp; <select id="subset"><option value="all">All 720 fields</option><option value="tight">240 tight fields</option><option value="open">240 open fields</option><option value="clutter">240 cluttered fields</option><option value="feasible">559 solvable</option><option value="failed">161 infeasible</option></select> &nbsp; Narrative refers to the full sample.</nav>'''
h+=header(1,'ONE-BEND SEARCH')+'''
<h1>When does V6 save time?</h1>
<p class="lead">V6 averaged <strong>0.078 µs</strong> per field. Cached Halton probes plus a spatial tree took <strong>0.873 µs</strong>. Both solved the same 559 of 720 new fields.</p>
<p>Halton tries evenly distributed points before a fallback. V6 uses the geometry of obstacles to skip blocked points. Each field blocks the direct line. The planner must choose a single bend from 1,638,399 grid points. Both legs must go forward, clear all disks and meet at a turn below 90°. A separate program tried every eligible point and confirmed all 161 rejections.</p>
<h3>First clear bend or a complete rejection</h3>'''+grid()+'''
<small>Times in microseconds, including failures. P95 is the 95th percentile. Turn and stretch (length divided by direct distance) use successes. *Halton alone missed 118 feasible routes. Cached probes reuse positions only.</small>
<div class="panels"><div><b>Clutter made the difference</b>On 240 cluttered fields, V6 averaged 0.143 µs versus 2.410 for cached Halton + tree. On 240 open fields Halton won, 0.054 versus 0.064 µs.</div><div><b>Why the median reverses</b>Halton often finds a clear bend quickly. Rejecting hard cases is expensive. On 161 infeasible fields it averaged 2.322 µs versus 0.126 for V6.</div></div>
<div class="call"><b>Fastest complete method in this mix.</b> Try four cached Halton points only on the predefined 12 m open fields, then use V6 on a miss or on any other field. This saved 9.2% over V6 alone, but mean turn rose from 34.4° to 41.3°. The rule uses the benchmark’s field class.</div>
<small>Mean time saved against cached Halton + tree was 91.0% for V6 (95% interval 89.7% to 92.1%) and 91.8% for the open-field hybrid (90.6% to 92.8%). The rule may not transfer to other map families.</small></section>'''
h+=header(2,'GEOMETRY AND CONTRIBUTION')+'''
<h2>Why the geometry helps</h2>
<p class="lead">Ziming Tang’s paper asks when a displacement admits an acute split into two forward vectors. V6 asks which split clears the obstacles with the gentlest turn.</p>
<div class="compare"><div>'''+plot(481)+'''</div><div>
<span class="legend">EXAMPLE &nbsp; / &nbsp; FIELD 481</span>
<p>The dashed direct path is blocked. Each orange disk marks the 55 cm clearance around an obstacle. None of the 20 gray Halton probes yields a valid route.</p>
<p style="color:#a43e26"><b>Halton + tree</b>The red route takes 1,406 segment-disk tests. Turn 84.52°, length 8.630&nbsp;m.</p>
<p style="color:#007061"><b>V6 first feasible</b>96 tests find the green bend. Turn 80.55°, length 8.343&nbsp;m.</p></div></div>
<small>First cluttered field in ID order where the 20 probes missed a solution. Selected after analysis. S marks the start, G the goal. Field width is 6 m.</small>
<h3>How V6 chooses a bend</h3>
<p><b>1. Bound each detour.</b> Every acute bend lies inside the circle with the start and goal as opposite ends of a diameter. Tangents from both endpoints bound the detour on either side of the direct line.</p>
<p><b>2. Jump to the grid.</b> Group points by forward distance, as in the paper. On each layer, round the tighter bound outward to a grid point. If another disk blocks it, update that layer’s bound and jump again.</p>
<p><b>3. Stop when improvement is impossible.</b> Search outward from the intersection of the bounds until the best possible angle farther out cannot improve the current answer. Length uses its own bound.</p>
<table><tr><th>Minimum-turn solver</th><th>Mean layer visits</th><th>Mean µs</th></tr>
<tr><td>Local jumps on every layer</td><td>2,558</td><td>61.439</td></tr>
<tr><td>Also propagate unavoidable obstacles</td><td>1,559.7</td><td>4.250</td></tr>
<tr class="hi"><td>Also stop using the best verified turn</td><td>7.49</td><td>0.140</td></tr></table>
<small>All three matched exhaustive search. A visit counts one layer on one side. V6 averaged 28.36° across the 559 solutions. A fixed 45° limit would have discarded 139 of them.</small>
<h3>What may be original</h3>
<p>The combination of two-endpoint bounds, lattice jumps and an objective-specific stopping rule merits review. The timing gains are measurable. Priority remains open.</p>
<small>Previous methods include <a href="https://www.jstage.jst.go.jp/article/jrsj1983/9/2/9_2_184/_article/-char/ja/">tangent graphs</a> for curved obstacles, <a href="https://harabor.net/data/papers/hgoa-oaapip-16.pdf">Anya</a> for interval search and <a href="https://arxiv.org/abs/1811.00797">eLIAN</a> for constrained turns. These are references for comparison, outside the timed implementations.</small></section>'''
h+=header(3,'GENERAL PATH PLANNING')+'''
<h2>What happens when one bend fails?</h2>
<p class="lead">V6 handled 557 of 720 queries. Lazy Theta* found routes in 145 more. All ten methods below solved the same 702 cases and missed the same 18.</p>
<p>We used 160 forward intervals here, down from 1,280. General planners allow multiple bends and backward moves. Hybrids try a shortcut first, then use Lazy Theta* if needed.</p>'''+grid(True)+'''
<small>Times in µs. Acute counts forward routes with all turns below 90°. All returned routes passed a separate clearance check. Stretch uses 702 successes. The 18 misses do not prove continuous infeasibility.</small>
<div class="call"><b>Most time went to fallback.</b> For V6 first + Lazy Theta*, 163 queries took 99.9% of total time. Both complete shortcuts avoided 557 graph searches. V6 first saved 2.0% in mean time over Halton + tree with the same fallback (95% interval 1.1% to 2.9%).</div>
<h3>Which one would we use?</h3>
<p><b>For a balance of speed and length,</b> V6 shortest + Lazy Theta* took 67.6 µs and added 6.45% over direct distance. Lazy Theta* averaged 147.0 µs and added 5.15%. Basic Theta* had the lowest mean stretch.</p>
<p><b>For strict forward and acute motion,</b> check the fallback too. Fourteen of 702 V6 hybrid routes failed those constraints. The timings measure planning only.</p>
<hr><small><b>Reproduction.</b> Apple clang 21, C++17, -O3, arm64, one thread. We tested 240 tight, 240 open and 240 cluttered fields (seed 20270127). Means use per-field medians over seven rounds for one bend and five for general planning. Only the second includes setup. Shuffled batches also favored V6.</small>
<small><b>Uncertainty.</b> The 2,000 paired resamples preserve regime and slope (seed 20270128). Intervals describe this mix and machine. Batching and caches matter. All implementations are local, including <a href="https://cdn.aaai.org/ojs/18152/18152-77-21668-1-2-20210717.pdf">Lazy Theta*</a>.</small>
<small><b>Credits.</b> Ziming Tang wrote <i>Classification of acute decomposition in rank-two lattices</i>. The user suggested circle and angle pruning. Codex assisted with math, code, analysis and writing. No robot or SDK was used.</small></section>'''
h+='<script>const tabs='+json.dumps({k:body(one,k) for k in ['all','tight','open','clutter','feasible','failed']})+''';
const ui=document.getElementById('subset'),dest=document.getElementById('single');
ui.onchange=()=>{dest.innerHTML=tabs[ui.value]};
window.onbeforeprint=()=>dest.innerHTML=tabs.all;
window.onafterprint=()=>ui.onchange();
</script></body></html>'''
(base/'V6_Search_Benchmark.html').write_text(h)
