"""Assemble a local release and a smaller review copy without the supplied manuscript."""
from pathlib import Path as P
import zipfile,hashlib,re,subprocess,sys,tempfile,os
from verify import public,Links
import verify
out=P('Downloads')
out.mkdir(exist_ok=True)
def sha(x):return hashlib.sha256(x).hexdigest()
def inventory(files):return ''.join(f'{sha(data)}  {name}\n' for name,data in sorted(files.items()))
files={str(p):p.read_bytes() for p in public()}
P('SHA256SUMS').write_text(inventory(files))
def bundle(name,parts):
 with zipfile.ZipFile(out/name,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for k,v in parts.items():z.writestr(k,v)
  z.writestr('SHA256SUMS',inventory(parts))
 with zipfile.ZipFile(out/name) as z,tempfile.TemporaryDirectory() as d:
  assert z.testzip() is None
  z.extractall(d)
  for k,data in parts.items():
   p=P(d)/k
   assert sha(p.read_bytes())==sha(data)
   if p.suffix=='.html':
    verify.p=p;Links().feed(p.read_text())
  if name=='Gate2D-v3.zip':
   subprocess.run([sys.executable,'-B','verify.py'],cwd=d,check=True)
   subprocess.run([sys.executable,'-B','audit.py'],cwd=P(d)/'study',check=True)
 print(name,len(parts)+1,'entries verified')
bundle('Gate2D-v3.zip',files)
small={k:v for k,v in files.items() if k in ('index.html','REPORT.html','Contributions.html','Notebook.html','media/Gate.mp4','study/summary.csv','study/intervals.csv','study/turns.csv','study/lattice.csv','study/protocol.md','study/correction.md','history/go1/changes.csv','history/go1/intervals.csv','history/go1/protocol.md','history/benchmark/bridge.log','history/routes100.csv','history/Reports.html','history/simulator.html','history/demo.html') or k.startswith('media/') and k.endswith(('.pdf','.png'))}
for k in list(small):
 if not k.endswith('.html') or k.startswith('history/'):continue
 def strip(m):
  u=m[1]
  if u.startswith(('#','https:','http:')) or u in small:return m[0]
  return m[2]
 s=small[k].decode()
 if k=='index.html':
  s=re.sub('<h2>Reserved for physical evidence</h2>.*?</nav>','<h2>Physical evidence</h2><p>Formal D1 evaluation is pending.</p>',s)
  s=re.sub('<a href="(?:history/Tang.pdf|field/Week.html|README.html|history/calendar/Notebook_Reader.html|history/Previous.mp4)">.*?</a>','',s)
 if k=='Contributions.html':s=s.split('<h2 id="before-sharing">')[0]+'</article></main></body></html>'
 s=re.sub(r'<a\s+href="([^"]+)">(.*?)</a>',strip,s,flags=re.S)
 small[k]=s.encode()
assert all('Tang.pdf' not in k for k in small)
bundle('Gate2D-Review.zip',small)
