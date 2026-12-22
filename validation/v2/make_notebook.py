import json,io,contextlib
from pathlib import Path
cells=[]
def md(s):cells.append(dict(cell_type='markdown',metadata={},source=s))
def code(s):
 o=io.StringIO()
 with contextlib.redirect_stdout(o):exec(s,env)
 print(o.getvalue())
 cells.append(dict(cell_type='code',metadata={},source=s,execution_count=sum(c['cell_type']=='code' for c in cells)+1,outputs=[dict(output_type='stream',name='stdout',text=o.getvalue())]))
env={}
md('# Gate2D · Paired ablation\nRun from validation/v2 with Python 3.11, NumPy and Matplotlib. Each run creates a new directory here. Offline assumed-noise simulations only. Codex prepared this notebook from the supplied study.')
code("""import os, sys, subprocess, tempfile, csv
from pathlib import Path
base=Path.cwd()
assert (base/'run_v2.py').exists()
folder=Path(tempfile.mkdtemp(prefix='replicate_',dir=base))
config=dict(os.environ,PYTHONPATH=str(base.parents[1]),MPLCONFIGDIR=str(folder/'mpl'),MPLBACKEND='Agg')
def run(*args):
 print(subprocess.check_output([sys.executable,'-B',*args],env=config,text=True))
print(sys.version,folder.name)
run('-c',"import reproduce;print(reproduce.compare(reproduce.ROOT/'runs/20261220_231217_057446'),'matched CSVs and frozen radius')")""")
md('## Recheck v1 statistics\nThe frozen study resamples paired layouts within goal. Compare the entire numerical output including pooled P95 intervals.')
code("""import shutil
shutil.copyfile('../v1/stats.npz',folder/'stats.npz')
result=subprocess.check_output([sys.executable,'-B',base.parent/'v1/summary.py'],env=config,cwd=folder)
assert result==Path('../v1/results.txt').read_bytes()
print('v1 numerical output matches')""")
md('## Six planners and fixed-route merging\nChecks include failures. Execution uses 627 solved blocked layouts. The merge diagnostic reports unmerged RMSE in cm and raw minus merged contact counts.')
code("""run('run_v2.py',folder/'data')
run('merge_test.py',folder/'data')
for name in ['means.csv','effects.csv','routes.csv','merge.csv']:
 assert (folder/'data'/name).read_bytes()==(base/'data'/name).read_bytes(),name
print('Four output tables match')
print((folder/'data/means.csv').read_text())
print((folder/'data/effects.csv').read_text())""")
md('## Figures\nThe density panel reuses the archived S6 sample. See RESEARCH_REPORT.md for interpretation and limitations.')
code("""run('plots.py',folder/'data')
for path in sorted((folder/'data/figures').glob('*.png')):
 print(path.name)
 if 'get_ipython' in globals():
  from IPython.display import display,Image
  display(Image(filename=str(path),width=720))""")
for i,c in enumerate(cells):c['id']='gate-'+str(i)
Path('Gate2D.ipynb').write_text(json.dumps(dict(nbformat=4,nbformat_minor=5,metadata={'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'}},cells=cells),indent=1))
