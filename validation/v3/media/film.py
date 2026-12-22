"""Run from v3. Recut archived simulation clips with new geometry and evidence."""
from PIL import Image,ImageDraw,ImageFont
import imageio_ffmpeg as ff
from functools import lru_cache
from pathlib import Path
import numpy as np,json,math
W,H=960,540
ink='#0b2536';white='#f7fbfa';green='#59e4c1';orange='#ffa675';blue='#a8cdda'
@lru_cache(None)
def font(n,b=True):
 return ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial'+(' Bold' if b else '')+'.ttf',n)
def txt(x,y,t,n=24,c=white,b=True):
 assert x+font(n,b).getlength(t)<958,t
 draw.text((x,y),t,font=font(n,b),fill=c)
def base(tag):
 global im,draw
 im=Image.new('RGB',(W,H),ink);draw=ImageDraw.Draw(im)
 txt(35,23,'THE 90° GATE    /    '+tag,17,green)
 txt(722,23,'SIMULATION ONLY',17,blue)
 draw.line((35,60,925,60),fill='#325260')
def send(k=1):
 buf=im.tobytes()
 for _ in range(k):writer.send(buf)
def card(tag,head,lines,sec):
 base(tag);txt(35,110,head,40)
 for j,t in enumerate(lines):txt(38,210+j*57,t,25,green if j==0 else white,False)
 send(25*sec)
def clip(path,tag,lines):
 global im,draw
 r=ff.read_frames(path);assert next(r)['size']==(960,540)
 for j,frame in enumerate(r):
  im=Image.frombytes('RGB',(960,540),frame);draw=ImageDraw.Draw(im)
  draw.rectangle((0,0,960,55),fill=ink);txt(24,14,tag,24,green)
  txt(745,18,'MuJoCo   /   Go1',20)
  draw.rectangle((0,470,960,540),fill=ink)
  t=[s for start,s in lines if j>=start*25][-1]
  txt(25,490,t,23);send()
def route_view(key,origin,frac):
 x,y=origin
 def point(a,b):return (x+int(a*98),y-int(b*98))
 path=np.array(plan[key]['path'])*.2
 for b in plan[key]['boxes']:
  u,v=point(*b);draw.rectangle((u-15,v-15,u+15,v+15),fill=orange)
 draw.line([point(*a) for a in path],fill='#688391',width=4)
 q,hit=data[key]
 i=min(len(q)-1,int(frac*len(q)))
 line=[point(*a) for a in q[:i+1:10,:2]]
 if len(line)>1:draw.line(line,fill=green,width=3)
 w,a,b,c=q[i,3:7];theta=np.arctan2(2*(w*c+a*b),1-2*(b*b+c*c))
 z=complex(*q[i,:2]);u=np.exp(1j*theta)
 rec=[z+u*complex(s*.369,t*.145) for s,t in [(1,1),(-1,1),(-1,-1),(1,-1)]]
 draw.polygon([point(v.real,v.imag) for v in rec],outline=white,width=3)
 if hit[:i+1].any():txt(x+180,420,'Contact recorded',20,orange)
 else:txt(x+180,420,'No contact so far',20,green)
if __name__=='__main__':
 assert not Path('media/Gate.mp4').exists()
 writer=ff.write_frames('media/Gate.mp4',(960,540),fps=25,codec='libx264',quality=8,macro_block_size=1,output_params=['-movflags','+faststart'])
 writer.send(None)
 card('01    ZIMING TANG    /    MATHEMATICS','Can a proof help plan a walk?',[
 'Classification of acute decomposition in rank-two lattices',
 'Corollary 12 gives a way to split a forward displacement.',
 'Can the same two vectors help a robot get around a box?',
 'The theorem assumes an empty lattice.'],9)
 for frame in range(200):
  base('02    GEOMETRY');txt(35,85,'One target, two turn orders',36)
  for j,(name,points) in enumerate([('Early turn',[(0,0),(1,1),(6,1)]),('Late turn',[(0,0),(5,0),(6,1)])]):
   x=50+460*j
   txt(x,168,name,24,green)
   for a in range(7):
    for b in range(-2,3):
     u,v=x+a*48,323-b*48;draw.ellipse((u-3,v-3,u+3,v+3),fill=blue)
   p=np.array([[x+a*48,323-b*48] for a,b in points])
   draw.line([tuple(t) for t in p],fill='#597984',width=4)
   t=min(1,frame/150)*2;k=min(int(t),1);u,v=p[k]+(p[k+1]-p[k])*(t-k)
   draw.line([tuple(a) for a in p[:k+1]]+[(u,v)],fill=green,width=5)
   draw.ellipse((u-9,v-9,u+9,v+9),fill=orange)
  txt(35,475,'Forward moves only. Every turn must be under 90°. Grid pitch: 0.40 m.',23)
  send()
 card('03    COROLLARY 12','One construction, two orders',[
 'In grid units, (6, 1) = (1, 1) + (5, 0). Their dot product is 5.',
 'The same endpoint survives reversal. The turn location changes.',
 'The code matched both orders on 630 off-axis grid pairs.',
 'Each candidate still needs a heading and clearance check.'],9)
 card('04    NEW TEST    /    1,200 BLOCKED LAYOUTS','Which shortcuts worked at the start?',[
 'ADP solved 292 at the start, random pairs 224 and midpoints 178.',
 'ADP averaged 64.81 checks versus 58.51 for random pairs.',
 'Scanning every possible bend until success solved 866 at the start.',
 'A higher start count alone cannot establish faster search.'],10)
 card('05    CALIBRATION','From paper to simulated motion',[
 '180 earlier Go1 trials calibrated planar movement.',
 'Across 20 trials per route, endpoint RMSE was 34.65 cm for',
 'the early turn and 24.35 cm for the late turn.',
 'Starting turns also differed. The Go1 footage is archived.'],9)
 clip('history/raw_B.mp4','06    Layout B    /    First trial',[(0,'A box blocks both shortcuts. Search finds a detour.'),(6,'Green marks are planned waypoints. Motion commands use fixed times.'),(11,'No contacts in 20 trials. The first endpoint missed by 36.5 cm.')])
 clip('history/raw_C.mp4','07    Layout C    /    First trial',[(0,'A planned center line can clear a box while a leg hits it.'),(6,'Watch the left side of the robot as it passes the first box.'),(9.48,'Left front hip contact at 9.456 s. The center rule missed it.'),(13,'In 20 trials, the model touched a box 15 times.')])
 plan=json.loads(Path('history/go1/new_plan.json').read_text());data={}
 for key in ['40_G','40_Wide']:
  t=np.load('history/traces/'+key+'_28000405.npz');data[key]=t['q'],t['touch']
 for j in range(275):
  base('08    NEW LAYOUT 40    /    TOP VIEW');txt(35,82,'Compare the footprint on two paths',34)
  txt(35,142,'Center rule',23,orange);txt(500,142,'Rectangle rule',23,green)
  for k,key in enumerate(data):route_view(key,(90+k*455,300),min(1,j/235))
  txt(35,455,'Recorded trajectories, normalized time. White outline: estimated footprint.',21,white,False)
  txt(35,489,'Selected failure example   /   Same start perturbation   /   Seed 28000405',19,blue)
  send()
 card('09    HELD-OUT LAYOUTS','Detecting contact and preventing it',[
 'On replay, the rectangle flagged all 45 contacts with 3 false alarms.',
 'Before execution it changed route choice on only 2 of 50 layouts.',
 'Contacts fell from 27 to 23 per 500 runs. The interval includes zero.',
 'A larger independent test is needed.'],10)
 card('10    CREDITS','Physical D1 testing remains unfinished',[
 'Next: independent camera checks and 66 planned D1 trials.',
 'Models: Unitree Go1 via Menagerie and MuJoCo Playground.',
 'Codex assisted with code, analysis, writing and video.',
 'No physical performance or safety claim is made.'],9)
 writer.close()
