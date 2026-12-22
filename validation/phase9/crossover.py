import csv,json,math,numpy as np
coeff=np.zeros((2,26))
counts=[0,0]
for r in csv.DictReader(open('../phase6/B.csv')):
 if not r['mse_cm2']:continue
 m=int(r['code']=='1101');counts[m]+=1
 w=np.diff(np.array(json.loads(r['path'])),axis=0)
 u=np.vstack(([1,0],w[:-1]))
 t=np.cumsum(u[:,0]*w[:,1]!=u[:,1]*w[:,0])
 gram=(w@w.T)*.04
 c=coeff[m];c[0]+=gram.sum()+.0004*np.trace(gram)
 np.add.at(c,abs(t[:,None]-t),gram)
 np.add.at(c,t,-2*math.exp(-math.radians(1)**2/2)*gram.sum(1))
assert counts==[4488,4488]
coeff/=4488
for r in csv.DictReader(open('exact.csv')):
 x=math.exp(-math.radians(float(r['sd']))**2/2)
 assert abs(np.polynomial.polynomial.polyval(x,coeff[int(r['method']=='H')])*1e4-float(r['exact_cm'])**2)<1e-6
c=coeff[1]-coeff[0]
print('H minus G exact MSE cm2')
for a in [0,.1,.2,.3,.4,.5,1,3,6,10]:
 print(a,np.polynomial.polynomial.polyval(math.exp(-math.radians(a)**2/2),c)*1e4)
for x in np.polynomial.polynomial.polyroots(c):
 if x.imag==0 and math.exp(-math.radians(10)**2/2)<=x.real<=1:print('estimated crossing degrees',math.degrees(math.sqrt(-2*math.log(x.real))))
np.savetxt('coefficients.csv',coeff.T,delimiter=',',header='G,H',comments='')
