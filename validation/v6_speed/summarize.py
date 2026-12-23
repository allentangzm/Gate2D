from check import *
import numpy as np
R=Path('results')
def store(fn,d):
 with (R/(fn+'.csv')).open('w') as out:
  w=csv.DictWriter(out,list(d[0]));w.writeheader();w.writerows(d)
d=defaultdict(lambda:defaultdict(dict))
for r in rows('results/queries.csv'):d[r['set'],int(r['n'])][r['method']][int(r['id'])]=r
for r in rows('results/graph.csv'):d['graph',160][r['method']][int(r['id'])]=r
batches=defaultdict(list)
for f,tag,n in [('rounds','new',1280),('graph_batch','graph',160)]:
 for r in rows('results/'+f+'.csv'):
  if tag=='graph':
   z=list(d[tag,n][r['method']].values())
   assert int(r['solved'])==sum(float(a['length'])>0 for a in z)
   assert abs(float(r['sum_length'])-sum(float(a['length']) for a in z))<1e-6
  batches[tag,n,r['method']].append(float(r['us']))
summary=[];boot=[];batch=[]
for key,times in batches.items():
 tag,n,k=key
 assert len(times)==11
 batch.append(dict(dataset=tag,N=n,method=k,median=np.median(times),minimum=min(times),maximum=max(times)))
for (tag,n),M in d.items():
 ss=scenes(tag if tag!='graph' else 'new')
 size=len(ss);isgraph=tag=='graph'
 assert all(len(v)==len(ss) for v in M.values()) and len(M)==(12 if isgraph else 22)
 def arr(k,key):return np.array([float(M[k][i][key]) for i in range(size)])
 time={k:arr(k,'us') for k in M}
 lengths={k:arr(k,'length') for k in M}
 s=lengths['Lazy' if isgraph else 'V6']>0
 if isgraph:assert all(np.array_equal(s,r>0) for r in lengths.values())
 w=np.array([r[0] for r in ss]);g=np.array([r[1] for r in ss])
 dist=w*np.hypot(1,g)
 for k in M:
  t=time[k];L=lengths[k]
  for grp,f in [('all',w>0),('tight',w==2.4),('open',w==12),('clutter',w==6),('feasible',s),('failed',~s)]:
   if not f.any():continue
   ok=(L>0)&f
   def m(a):return np.mean(a[ok]) if ok.any() else ''
   summary.append(dict(dataset=tag,N=n,method=k,subset=grp,queries=sum(f),found=sum(ok),mean_us=t[f].mean(),median_us=np.median(t[f]),p95_us=np.percentile(t[f],95),mean_stretch=m(L/dist),mean_turn=m(arr(k,'turn')) if not isgraph else '',mean_disk_tests=arr(k,'tests')[f].mean() if not isgraph else '',before_fallback=int(arr(k,'early')[f].sum()) if isgraph else '',forward_acute=int(arr(k,'legal')[f].sum()) if isgraph else ''))
 rng=np.random.default_rng(20270128)
 idx=np.concatenate([rng.choice(ii,(2000,len(ii))) for W,G in sorted(set(zip(w,g))) if len(ii:=np.where((w==W)&(g==G))[0])],axis=1)
 if not isgraph:
  pairs=[(q,r) for q in ('V6','OpenMix') for r in M if r!=q and not r.endswith(('Length','Angle')) and r!='H20only']
  pairs+=[('V6Angle',q) for q in M if q.endswith('Angle') and q!='V6Angle']+[('V6Length','HaltonTreeLength')]
 else:
  pairs=[(q,r) for q in ('V6-Lazy','V6Length-Lazy','OpenMix-Lazy') for r in M if q!=r]
 for k,comp in pairs:
  x=time[k];y=time[comp]
  ratio=x[idx].mean(1)/y[idx].mean(1)
  lo,hi=np.percentile(100*(1-ratio),[2.5,97.5])
  boot.append(dict(dataset=tag,N=n,method=k,reference=comp,ratio_speed=y.mean()/x.mean(),saved_pct=100*(1-x.mean()/y.mean()),lo=lo,hi=hi,faster_cases=sum(x<y),ties=sum(x==y)))
store('summary',summary);store('paired',boot);store('batch_summary',batch)
for tag,n in [('new',1280),('graph',160)]:
 print(tag,'coverage, mean, median, p95, stretch, turn, tests, early, legal, batch')
 for r in sorted(summary,key=lambda a:a['mean_us']):
  if (r['dataset'],r['N'],r['subset'])!=(tag,n,'all'):continue
  print(r['method'],*[round(float(v),5) if v!='' else '-' for v in list(r.values())[5:]],round(np.median(batches[tag,n,r['method']]),6) if (tag,n,r['method']) in batches else '')
print('Saved pct and CI')
for r in boot:
 if (r['dataset'],r['N']) not in [('new',1280),('graph',160)] or r['method'] not in ['V6','OpenMix','V6-Lazy','V6Length-Lazy'] or r['reference'] not in ['HaltonTree','V6','H20Tree','H1V6','H4V6','H20Tree-Lazy','Lazy','Weighted','H20-Lazy']:continue
 print(*list(r.values())[2:4],*[round(x,3) for x in list(r.values())[4:]])
for tag,n in d:
 if tag=='graph':continue
 for k in ['V6','OpenMix','H20Tree','HaltonTree','H1V6']:
  print(tag,n,k,[(r['subset'],r['found'],round(r['mean_us'],4),round(r['median_us'],4)) for r in summary if (r['dataset'],r['N'],r['method'])==(tag,n,k) and (n==1280 and tag=='new' or r['subset']=='all')])
