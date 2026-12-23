from check import *
import statistics as st
B=read('batch_idle')
for n in [1280,1024]:
 for k in dict.fromkeys(x['method'] for x in B):
  g=[x for x in B if x['method']==k and int(x['N'])==n]
  assert len(g)==21 and all(int(x['count'])==(274 if n==1280 else 462) for x in g)
  print(n,k,round(st.median([float(x['us']) for x in g]),4))
for name in ['fresh','replay']:
 a=read(name);o=read('first_pass/'+name)
 assert len(a)==len(o)
 print('Changed outputs',sum(any(x[k]!=y[k] for k in ['turn','length','x','y']) for x,y in zip(a,o)))
 if name=='fresh':
  S={m:[r for r in a if r['grid']=='square' and int(r['n'])==1280 and r['method']==m] for m in ['HaltonFirst','LayerFirst','LayerAngle','LayerLength']}
  for k,u in S.items():
   print(k,[(round(st.mean(float(r['us']) for r in u if (float(r['x'])>0)==z),4)) for z in [True,False]],'mean,median layers', st.mean(int(r['layers']) for r in u if float(r['x'])>0),st.median(int(r['layers']) for r in u if float(r['x'])>0))
  for i,r in enumerate(S['LayerAngle']):
   if float(S['LayerLength'][i]['turn'])-float(r['turn'])>9:print('tradeoff',i,[(k,S[k][i]['turn'],S[k][i]['length']) for k in S])
  for i in range(120):
   r=S['LayerAngle'][i]
   if 23<float(r['turn'])<44 and float(S['HaltonFirst'][i]['turn'])>60 and float(r['y'])>0:
    print('sample',i,r);break
 else:
  old={(int(r['id']),r['method']):r for r in read('historical')}
  for m,t in [('HaltonFirst','Halton'),('DyadicFirst','Dyadic')]:
   assert all(old[int(r['id']),t]['front']=='0' or all(float(old[int(r['id']),t][k])==float(r[k]) for k in ['x','y']) for r in a if r['method']==m)
