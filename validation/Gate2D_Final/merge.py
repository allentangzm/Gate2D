"""Join existing page streams and verify the entire PDF after reopening it."""
from pathlib import Path
import pymupdf as pdf,hashlib,sys
from pypdf import PdfReader
from collections import Counter
out=Path('Gate2D_Research.pdf')
a=pdf.open('../v6/brief/Gate2D_Reviewer_Brief.pdf')
b=pdf.open('../v6_speed/output/pdf/V6_Search_Benchmark.pdf')
c=pdf.open('tmp/pdfs/additions.pdf')
assert [len(a),len(b),len(c)]==[3,3,4]
d=pdf.open()
source=[]
for src,u,v in [(c,0,0),(a,0,2),(b,0,2),(c,1,3)]:
 d.insert_pdf(src,from_page=u,to_page=v)
 source.extend((src,p) for p in range(u,v+1))
def raster(p,sz):
 return p.get_pixmap(matrix=pdf.Matrix(sz,sz),alpha=False,annots=True)
titles=['Overview and reading guide','The 90° Gate | Method','First study | 360 fields','V4 footage and nominal layouts','Second study | 720 fields','Search bounds and ablation','General planning and fallback','New analysis | Clearance margin','Proposed D1 study | Measure and test','Offline reproducibility guide']
d.set_toc([[1,name,n+1] for n,name in enumerate(titles)])
d.set_metadata(dict(title='The 90° Gate | Geometry, robot trials and the next experiment',author='Gate2D research project',subject='One-bend search, D1 measurements, proposed physical study and reproducibility guide',keywords='Gate2D, V6, acute decomposition, D1, reproducibility',creator='Gate2D research project'))
for title,dest in [('Method and field evidence',1),('720-field benchmark',4),('Clearance and D1 tests',7),('Reproduce the results',9)]:
 p=d[0]
 rect=p.search_for(title)
 assert len(rect)==1,(title,rect)
 p.insert_link({'kind':pdf.LINK_GOTO,'from':rect[0]+(-3,-3,3,3),'page':dest,'to':pdf.Point(0,0)})
d.save(out,garbage=3,deflate=True)
d.close()
d=pdf.open(out)
assert len(d)==10 and [t[2] for t in d.get_toc()]==list(range(1,11))
rd=PdfReader(out)
assert len(rd.pages)==10 and len(rd.outline)==10
print('Verified ten pages and ten bookmarks with two PDF readers.')
def urls(p):return sorted(z['uri'] for z in p.get_links() if z.get('uri'))
for n,(src,idx) in enumerate(source):
 s=src[idx];p=d[n]
 assert p.rect==s.rect
 assert s.get_text()==p.get_text(),n
 assert urls(s)==urls(p),(n,urls(p),urls(s))
 assert p.read_contents()==s.read_contents(),n
 img=raster(p,1.5)
 assert raster(s,1.5).samples==img.samples,n
 raster(p,575/p.rect.width).save(f'tmp/pdfs/page{n+1}.png')
 print('Page',n+1,'content, rendered pixels, text and',len(urls(p)),'web links match. Text length',len(p.get_text()))
go=[i['page']+1 for i in d[0].get_links() if i['kind']==pdf.LINK_GOTO]
print('Internal navigation',go)
assert sorted(go)==[2,5,8,10]
print('PDF SHA-256',hashlib.sha256(out.read_bytes()).hexdigest())
