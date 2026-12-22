import tempfile,subprocess,sys,hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
with tempfile.TemporaryDirectory(dir='.') as root:
 dest=root+'/tables'
 def run(file,*args):
  subprocess.run([sys.executable,'-B',file,dest,*args],check=True)
 run('study.py','manifest')
 with ThreadPoolExecutor(4) as pool:
  list(pool.map(lambda t:run('study.py',t),['40','45','50','55','60','65','70']))
 run('tables.py')
 for line in Path('expected.sha').read_text().splitlines():
  h,name=line.split()
  assert hashlib.sha256((Path(dest)/name).read_bytes()).hexdigest()==h,name
  print('PASS',name)
