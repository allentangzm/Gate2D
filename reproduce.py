"""Fresh replay, then compare all CSV records to the packaged baseline."""
import subprocess,sys,platform,csv,math,json
from pathlib import Path
from datetime import datetime
from itertools import zip_longest
import numpy as np

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'runs'/datetime.now().strftime('%Y%m%d_%H%M%S_%f')

def same(x,y):
    if x==y: return True
    try: return math.isclose(float(x),float(y),rel_tol=1e-8,abs_tol=1e-9)
    except ValueError: return False

def check_csv(a,b):
    with a.open(newline='') as ah,b.open(newline='') as bh:
        for ix,(x,y) in enumerate(zip_longest(csv.reader(ah),csv.reader(bh)),1):
            if x is None or y is None or len(x)!=len(y) or not all(same(i,j) for i,j in zip(x,y)):
                raise RuntimeError(f'First mismatch: {a.name}, row {ix}. See {b}. Preserve both versions.')

def compare(out):
    base=ROOT/'baseline'
    files=sorted(base.rglob('*.csv'))
    for f in files: check_csv(f,out/f.relative_to(base))
    key=Path('radius/radius_selection.json')
    assert json.loads((out/key).read_text())==json.loads((base/key).read_text())
    return len(files)

def run():
    if not __debug__: raise SystemExit('Use normal Python, not -O.')
    OUT.mkdir(parents=True,exist_ok=False)
    print('Fresh results:',OUT,flush=True)
    for test in ['scenarios','audit','motion']:
        subprocess.run([sys.executable,'-B',test+'.py'],cwd=ROOT,check=True)
    for key,name in [('main','run'),('angles','angles'),('forecast','forecast'),('radius','radius'),('scaling','scaling')]:
        subprocess.run([sys.executable,'-B',name+'.py','--out',str(OUT/key)],cwd=ROOT,check=True)
    n=compare(OUT)
    msg=f'PASS: {n} CSV files and radius selection matched. Python {platform.python_version()}, NumPy {np.__version__}.'
    print(msg)
    (OUT/'REPLAY.txt').write_text(msg+'\n',encoding='utf-8')
if __name__=='__main__': run()
