from check import read
a,b=read('historical'),read('archivecheck/original')
assert len(a)==len(b)==3840
assert all(all(r[k]==s[k] for k in r if k not in ('us','t1','t2','t3')) for r,s in zip(a,b))
print('All 3840 original V5 rows match except timing')
