import html,subprocess
from pathlib import Path
s=subprocess.check_output(['pandoc','-s','--embed-resources','--wrap=none','-c','style.css','-M','pagetitle=Gate2D V6 | One-bend lattice search','REPORT.md']).decode()
s=s.replace('href="Explorer.html"','href="#interactive" onclick="document.getElementById(\'interactive\').open=true"')
s=s.replace('</figure>','</figure>\n<details id="interactive"><summary>Explore 360 scenes and adjust the angle limit</summary><iframe title="Acute bend explorer" srcdoc="'+html.escape(Path('Explorer.html').read_text())+'"></iframe></details>',1)
for name in ['proofs','prior','interactive']:assert 'id="'+name+'"' in s
assert s.count('data:image/png')==2
Path('REPORT.html').write_text(s)
