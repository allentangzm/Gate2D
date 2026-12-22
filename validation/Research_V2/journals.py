import contextlib,io,json
from pathlib import Path
common="""from pathlib import Path
import csv, json
from planner import solve, length
from simulate import walk
def read(name):
    with open(Path('results') / (name + '.csv')) as f:
        return list(csv.DictReader(f))
"""
pages=[
('Grid and rules','Dec 21','What is a feasible route?','Use 7 × 7 nodes at 0.4 m pitch, starting at the middle of the first row. Coordinates in the files use 0.2 m ticks. Incoming direction belongs to the state. Positive dot products exclude right angles. A moves one row and at most one column per step.','''from audit import optimal
from scenarios import scenes
for sid,g,b in scenes():
    p=solve(g,b,'A')[0]
    assert (p is None and optimal(g,b,True)==float('inf')) or (p and abs(length(p)-optimal(g,b,True))<1e-9)
print('A agrees with independent near-edge DP on 4,315 layouts.')''','The independent shortest-path check passed. A separate published implementation comparison and model viewer remain open.'),
('Distance baselines','Dec 22','What does a direct check save?','C permits all forward edges. D checks the direct route first. E also tests one nearest midpoint, resolving ties by node coordinates. The earlier project sometimes tried two.','''for r in read('summary'):
    if r['setting']=='55' and r['subset']=='all' and r['method'] in ['C','D','E']:
        print(r['method'],r['solved'],r['searches'],round(float(r['mean_checks']),2))''','C matched a zero-heuristic run and independent DP in study.py. The output shows solved layouts, search starts and mean checks. Walking policy integration is pending.'),
('Floor test and shots','Dec 23','When does the prescribed split work?','With reduced basis h, p, q and −h/2 ≤ q ≤ 0, use margin p² + q² + hq. At zero or below, the test fails. Enumerate signed first steps separately from arbitrary splits.','''from collections import defaultdict
totals=defaultdict(lambda:[0,0])
for r in read('floor_detail'):
    for j,k in enumerate(['shot_dot','best_dot']):
        totals[r['name']][j]+=int(r[k])>0
print(dict(totals))
for r in read('layouts'):
    if r['method']=='G':print(r['layout'],r['path'])''','Counts are prescribed versus any valid split out of 35. Day 2 negative margin gives 30 versus 34. The older shear uses different parameters. The 3D route follower remains open.'),
('Gate 1 evidence','Dec 24','What would demonstrate locomotion?','The planned test calls for a simulated 1 m walk and 90° turn on video. A drawn route cannot satisfy it. The fallback order is a physics-based wheeled body then an explicitly labelled animation.','''print('Available evidence: 2D geometric routes only.')
print('Layout records:',len(read('layouts')))''','Pending outside the offline workspace. No gait, model loading, video or fallback decision is recorded.'),
('Buffer','Dec 25','What must be preserved?','The guide sets aside this day. Use the sheet only to check input integrity.','''import hashlib
for line in Path('protocol.sha').read_text().splitlines():
    digest,name=line.split()
    assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==digest
print('Input hashes match.')''','No new experiment is assigned to this date.'),
('Noise model','Dec 26','Does the implementation recover the two-leg control?','Use 2% relative distance, 1° initial heading and 3° turn SD. For the historical Day 4 control only, align to the first leg.','''for stop in [(2,2),(6,0)]:
    _,e,_,_=walk([(0,0),stop,(8,2)],[],20261221,100000,aligned=True)
    print(stop,round((e@e/len(e))**.5,3),'cm')''','The aligned control is close to 7.5 and 5.0 cm. The planned 3D calibration has no measurements yet.'),
('Gate 2 ablation','Dec 27','What changes when shortcuts and error cost are enabled?','S1 counts effort over all layouts. S2 compares execution only on routes common to all methods. S3 replans at every clearance radius. The performance table uses assumed parameters.','''for r in read('summary'):
    if r['subset']=='all' and (r['setting']=='55' or r['method']=='H'):
        print(r['setting'],r['method'],r['solved'],r['common'],round(float(r['rmse_cm']),3),round(float(r['all_solved_hit_pct']),4))''','Columns give setting, method, solved, common, common RMSE (cm) and hit percentage over each solved set. Coverage changes with clearance. No calibrated parameter freeze or repository commit.'),
('S4 forecast','Dec 28','What should be saved before a comparison?','The common target is (2.4, 0.4) m. Start facing +x. Direct, early and late share 1,000 noise draws.','''for r in read('forecast')[:3]:
    print(r['case'],r['path'],round(float(r['rmse_cm']),2),'cm')''','The forecast is provisional. The planned 60 physics trials are pending. No measured endpoints were overlaid.'),
('Obstacle forecasts','Dec 29','Can every method find a route around boxes?','B blocks all three guesses. C requires a long edge. The 2D animation shows routes and sample traces for all twelve methods.','''for t in read('forecast')[3:]:
    print(t['case'],t['boxes'],t['path'],t['hits'],'hits / 1000')
for r in read('layouts'):
    if r['layout']=='C' and r['method'] in ['A','C']:print(r['method'],r['path'])''','The planned 40 physics trials and video are pending. A null route is a recorded planning failure.'),
('Gate 3 comparison','Dec 30','What evidence is missing?','Keep all falls, timeouts and contacts in a future evaluation. The prediction file contains only simulated 2D walks.','''rows=read('endpoints')
assert len(rows)==5000
print('2D endpoints:',len(rows),'  Matched 3D records: pending')''','No 3D accuracy claim is possible. Layout C is useful for diagnosing failed near-edge search.'),
('Optional sensitivity','Dec 31','Does the turn model affect the comparison?','Compare constant 3° SD with 0.5° plus 5% of the absolute turn angle. Both models inject noise only on actual turns. H and H0 are replanned.','''for r in read('summary'):
    if r['setting'] in ['55','angle'] and r['subset']=='all' and r['method'] in ['G','H','H0']:
        print(r['setting'],r['method'],round(float(r['rmse_cm']),3))''','The apparent advantage depends on the model. This comparison cannot identify the correct physical noise law.'),
('Portfolio evidence','Jan 1','What can be demonstrated honestly?','Show a shortcut success, an obstacle failure and the model assumptions. Separate Allen’s documented work from AI-assisted code.','''print('Demo exists:',Path('results/demo.html').is_file())
print('Forecast plot exists:',Path('results/forecast.png').is_file())''','The English storyboard is a draft. No finished video or personal authorship claims are implied.'),
('Clean rerun','Jan 2','Can a fresh folder reproduce the numerical results?','Replay planning, simulated walks and forecasts from the same inputs. Compare all 15 CSVs byte for byte.','''lines=Path('replay.log').read_text().splitlines()
assert len(lines)==15 and all(s.startswith('PASS ') for s in lines)
print(len(lines),'tables match')''','The stored check is a software replay, not independent experimental evidence.'),
('Submission boundary','Jan 3','What is ready to share?','Inventory the simulation deliverables. Check model attribution, contribution statements, the video and actual portal status before making any submission claim.','''print('Methods:',len(set(r['method'] for r in read('summary'))))
print('Status: offline build only')''','No upload, submission confirmation, physical validation or recorded 3D experiment.')]
for i,(name,date,q,method,src,conclusion) in enumerate(pages,1):
    code=common+src
    buf=io.StringIO()
    with contextlib.redirect_stdout(buf):exec(code,{})
    def md(text,key):return dict(cell_type='markdown',metadata={},source=text,id=key)
    cells=[md(f'# Day {i:02} | {name}\n\n**Guide milestone {date}.** Prepared on 2026-12-21. This is a reconstruction and planning sheet, not a dated claim of future work.\n\n## {q}\n\n{method}','question'),
    dict(cell_type='code',metadata={},source=code,outputs=[dict(output_type='stream',name='stdout',text=buf.getvalue())],execution_count=1,id='analysis'),
    md('## Interpretation\n\n'+conclusion+'\n\n[Project index](README.md) · [Protocol](protocol.md) · [Attribution](ORIGINS.md)\n\nCodex prepared and executed this offline analysis from the supplied project. No physical or 3D measurements.','interpretation')]
    item=dict(nbformat=4,nbformat_minor=5,metadata={'kernelspec':dict(name='python3',display_name='Python 3',language='python')},cells=cells)
    with open(f'Day{i:02}.ipynb','x') as f:json.dump(item,f,indent=1,ensure_ascii=False)
    print(i,name)
