import subprocess,tempfile,sys,json,contextlib,io
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
with tempfile.TemporaryDirectory(dir='.') as root:
 dest=root+'/tables'
 def run(file,*args):
  subprocess.run([sys.executable,'-B',file,dest,*args],check=True)
 run('study.py','manifest')
 with ThreadPoolExecutor(4) as pool:
  list(pool.map(lambda t:run('study.py',t),['40','45','50','55','60','65','70','angle']))
 run('tables.py')
 run('forecast.py')
 run('verify.py','results')
for file in sorted(Path('.').glob('Day*.ipynb')):
 env={}
 for cell in json.loads(file.read_text())['cells']:
  if cell['cell_type']=='code':
   buf=io.StringIO()
   with contextlib.redirect_stdout(buf):exec(cell['source'],env)
   old=''.join(''.join(t.get('text','')) for t in cell.get('outputs',[]))
   assert buf.getvalue().strip()==old.strip(),(file,buf.getvalue(),old)
 print('PASS',file)
