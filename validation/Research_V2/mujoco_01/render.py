from pathlib import Path
import csv,sys
from robot import *
from PIL import Image,ImageDraw,ImageFont
import imageio_ffmpeg as ff
p=Path(sys.argv[1]);m=load();s=Sim(m)
q=np.load(p/'qpos.npy');rows=list(csv.DictReader(open(p/'trace.csv')))
assert len(q)==len(rows) and not (p/'motion.mp4').exists()
a,b=[q[max(i for i,t in enumerate(rows) if t['phase']==k)] for k in ['Settle','Hold']]
def yaw(v):
 w,x,y,z=v[3:7];return np.degrees(np.arctan2(2*(w*z+x*y),1-2*(y*y+z*z)))
cam=mj.MjvCamera();mj.mjv_defaultCamera(cam)
cam.distance=2.15;cam.azimuth=112;cam.elevation=-25;cam.lookat[:]=[.51,0,.18]
font=lambda n: ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',n)
title=font(22);small=font(17)
with mj.Renderer(m,540,960) as r:
 gen=ff.write_frames(str(p/'motion.mp4'),(960,540),fps=25,codec='libx264',quality=8,macro_block_size=1,output_params=['-movflags','+faststart'])
 gen.send(None)
 for i in range(0,len(q),2):
  s.d.qpos[:]=q[i];mj.mj_forward(m,s.d)
  r.update_scene(s.d,camera=cam)
  im=Image.fromarray(r.render());dr=ImageDraw.Draw(im,'RGBA')
  dr.rectangle((0,0,960,59),fill=(9,30,46,233));dr.rectangle((0,480,960,540),fill=(9,30,46,235))
  dr.text((22,16),'Gate2D   /   Go1     •     MuJoCo physics simulation',font=title,fill='white')
  dr.text((754,18),f"{rows[i]['phase']}    {float(rows[i]['time_s']):.2f} s",font=small,fill='#66e9d0')
  walk=np.linalg.norm((b if rows[i]['phase'] in ['Turn','Stop'] else q[i])[:2]-a[:2]) if rows[i]['phase']!='Settle' else 0
  turn=yaw(q[i])-yaw(b) if rows[i]['phase'] in ['Turn','Stop'] else 0
  dr.text((22,498),f'Walk   {walk:.3f} / 1.00 m        Turn   {turn:.1f} / 90°',font=title,fill='white')
  dr.text((690,501),'Simulated • No D1 hardware',font=small,fill='#a4c6d4')
  if i in (0,100,300,len(q)-2):im.save(p/f'frame{i}.png')
  gen.send(im.tobytes())
 gen.close()
