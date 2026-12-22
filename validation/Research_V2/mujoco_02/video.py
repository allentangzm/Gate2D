from robot import *
from design import *
from PIL import Image,ImageDraw,ImageFont
import imageio_ffmpeg as ff
seed=2026122300
plan=json.loads(Path('plan.json').read_text())
font=lambda n:ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',n)
f1=font(22);f2=font(16)
def encode(name):
 m=load(name+'.xml');s=Sim(m)
 data=np.load(f'traces/{name}_{seed}.npz')
 q=data['q'];t=plan[name]
 cam=mj.MjvCamera();mj.mjv_defaultCamera(cam)
 cam.distance=4.05;cam.azimuth=90;cam.elevation=-52;cam.lookat[:]=[1.15,.36,.08]
 file=Path(f'{name}.mp4')
 if file.exists():raise FileExistsError(file)
 gen=ff.write_frames(str(file),(960,540),fps=25,codec='libx264',quality=8,macro_block_size=1,output_params=['-movflags','+faststart'])
 gen.send(None)
 raw=ff.write_frames(f'raw_{name}.mp4',(960,540),fps=25,codec='libx264',quality=8,macro_block_size=1)
 raw.send(None)
 with mj.Renderer(m,540,960) as renderer:
  for i in [*range(0,len(q)-1,10),len(q)-1]:
   s.d.qpos[:]=q[i];mj.mj_forward(m,s.d)
   renderer.update_scene(s.d,camera=cam)
   img=renderer.render();raw.send(img.tobytes())
   im=Image.fromarray(img);dr=ImageDraw.Draw(im,'RGBA')
   dr.rectangle((0,0,960,52),fill='#0d273a');dr.rectangle((0,477,960,540),fill='#0d273a')
   dr.text((20,13),f'Go1    /    Layout {name}    •    MuJoCo simulation',font=f1,fill='white')
   dr.text((681,17),f'Run 01 of 20     |     {i*.004:05.2f} s',font=f2,fill='#82e8db')
   hit=data['touch'][:i+1].any()
   dr.text((20,488),'Box contact recorded' if hit else 'No box contact so far',font=f1,fill='#ffad72' if hit else '#82e8db')
   dr.text((20,516),'Physics replay    /    No D1 hardware',font=f2,fill='white')
   dr.text((400,498),t['seq'][data['phase'][i]][0].upper(),font=f2,fill='white')
   dr.text((620,494),f'Target distance   {100*np.linalg.norm(q[i,:2]-[2.4,.4]):.1f} cm',font=f1,fill='white')
   if i==len(q)-1:im.save(name+'_end.png')
   gen.send(im.tobytes())
 gen.close();raw.close()
for name in ('B','C'):encode(name)
