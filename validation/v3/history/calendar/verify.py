from pathlib import Path
import csv,sys,hashlib
a,b=map(Path,sys.argv[1:])
files=sorted(a.glob('*.csv'))
assert len(files)==15,len(files)
for f in files:
 assert f.read_bytes()==(b/f.name).read_bytes(),f
 print('PASS',f.name,hashlib.sha256(f.read_bytes()).hexdigest())
