from pathlib import Path
import json,io,contextlib,zipfile,hashlib,re,csv,tempfile,subprocess,sys
code=Path('verify_review.py').read_text()
out=io.StringIO()
with contextlib.redirect_stdout(out):exec(code,{})
nb=dict(nbformat=4,nbformat_minor=5,metadata=dict(kernelspec=dict(name='python3',display_name='Python 3',language='python')),cells=[
dict(id='overview',cell_type='markdown',metadata={},source='# The 90° Gate | Saved evidence\nRun from the extracted folder with Python 3. This check uses saved simulation tables only. Methods share trajectories. The 38-layout analysis is exploratory.'),
dict(id='recheck',cell_type='code',metadata={},source=code,execution_count=1,outputs=[dict(output_type='stream',name='stdout',text=out.getvalue())]),
dict(id='results',cell_type='markdown',metadata={},source=Path('REPORT.md').read_text())])
Path('Gate_Final.ipynb').write_text(json.dumps(nb,ensure_ascii=False,indent=1))
files='index.html Gate_Final.mp4 Gate_Final.ipynb REPORT.md SUMMARY_CN.md HANDOFF_CN.md planned_66.csv schedule.py protocol.md verify_review.py figures.py planar.png planar.pdf calibrated/summary.csv trials.csv comparison.csv intervals.csv diagnostic.csv changes.csv prediction.csv new_cases.csv new_plan.json calibration.csv'.split()
assert set(re.findall('(?:src|href)="([^"]+)"',Path('index.html').read_text()))<=set(files)
assert [r['status'] for r in csv.DictReader(open('planned_66.csv'))]==['PLANNED']*66
Path('SHA256SUMS').write_text(''.join(hashlib.sha256(Path(p).read_bytes()).hexdigest()+'  '+p+'\n' for p in files))
with zipfile.ZipFile('Offline_review.zip','x',zipfile.ZIP_DEFLATED) as z:
 for p in files+['SHA256SUMS']:z.write(p)
with tempfile.TemporaryDirectory(dir='.') as d,zipfile.ZipFile('Offline_review.zip') as z:
 assert z.testzip() is None
 z.extractall(d)
 for row in (Path(d)/'SHA256SUMS').read_text().splitlines():
  h,p=row.split('  ');assert hashlib.sha256((Path(d)/p).read_bytes()).hexdigest()==h
 cell=json.loads((Path(d)/'Gate_Final.ipynb').read_text())['cells'][1]
 assert subprocess.check_output([sys.executable,'-c',cell['source']],cwd=d,text=True)==cell['outputs'][0]['text']
print('PASS',len(files),'files, hashes, links, extracted notebook, schedule')
