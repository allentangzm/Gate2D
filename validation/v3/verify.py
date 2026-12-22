from pathlib import Path as P
from html.parser import HTMLParser
import json,io,contextlib,re,csv,hashlib,sys,subprocess,collections
root=P('.')
def public():
 return sorted(p for p in root.rglob('*') if p.is_file() and not any(x.startswith('.') or x=='__pycache__' for x in p.parts) and 'Downloads' not in p.parts and p.name!='SHA256SUMS')
class Links(HTMLParser):
 def handle_starttag(self,tag,attrs):
  for k,u in attrs:
   if k in ('href','src') and u and not u.startswith(('http:','https:','data:','#','mailto:')):
    assert (p.parent/u.split('#')[0]).exists(),(p,u)
for p in public():
 assert not p.is_symlink()
 assert not re.search('_E'+'N',str(p))
 if p.suffix in ('.html','.md','.py','.csv','.json','.ipynb','.txt','.log','.sha'):
  s=p.read_text()
  assert not re.search(r'[\u4e00-\u9fff]|_E'+'N',s),p
  if p.suffix=='.html':Links().feed(s)
  if p.suffix=='.md':
   for u in re.findall(r'\]\(([^)]+)\)',s):
    if not u.startswith(('http','#')):assert (p.parent/u).exists(),(p,u)
env={}
for c in json.loads(P('Gate.ipynb').read_text())['cells']:
 if c['cell_type']=='code':
  f=io.StringIO()
  with contextlib.redirect_stdout(f):exec(c['source'],env)
  assert f.getvalue()==c['outputs'][0]['text']
assert len(list(csv.DictReader(open('field/capture.csv'))))==21
assert all(len(list(csv.DictReader(open('field/'+p+'.csv'))))==n for p,n in [('forecasts',5),('evidence',66),('planned_66',66)])
assert P('history/Reports.html').read_text().count('<section')==28
if __name__=='__main__' and P('SHA256SUMS').exists():
 for line in P('SHA256SUMS').read_text().splitlines():
  h,p=line.split('  ')
  assert hashlib.sha256(P(p).read_bytes()).hexdigest()==h,p
print('PASS',len(public()),'files. Names, document text, local links, notebook outputs, planned slots and available hashes checked.')
