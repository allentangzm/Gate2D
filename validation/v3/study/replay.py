import shutil,tempfile,sys,csv,subprocess
from pathlib import Path
with tempfile.TemporaryDirectory(dir='.') as d:
 for name in ['geometry.py','design.py','empirical.py','freeze.py','calibration.csv','run.py']:
  shutil.copy(name,d)
 for name in ['freeze.py','run.py']:
  subprocess.run([sys.executable,'-B',name],cwd=d,check=True)
 assert Path('manifest.json').read_bytes()==(Path(d)/'manifest.json').read_bytes()
 def numerical(p):
  with open(p) as f:return [r[:7]+r[8:] for r in csv.reader(f)]
 a=numerical('routes.csv')
 assert len(a)==15601 and a==numerical(Path(d)/'routes.csv')
 print('PASS matched manifest and all 15,600 records excluding wall time')
