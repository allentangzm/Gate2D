from robot import *
s=Sim(load());m=s.m;d=s.d
bounds=[]
for i in range(m.ngeom):
 if not m.geom_bodyid[i] or not m.geom_contype[i]:continue
 center=d.geom_xpos[i]-d.qpos[:3]
 rot=d.geom_xmat[i].reshape(3,3)
 # MuJoCo local AABB is center followed by halfsizes
 box=m.geom_aabb[i];bounds.append(abs(center+rot@box[:3])+abs(rot)@box[3:])
print(np.array(bounds).max(axis=0))
