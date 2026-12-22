"""Offline only. Observation and action conventions adapted from Playground play_go1_joystick.py."""
import numpy as np,mujoco as mj,onnxruntime as ort
opts=ort.SessionOptions()
opts.intra_op_num_threads=1;opts.inter_op_num_threads=1
net=ort.InferenceSession('source/go1_policy.onnx',opts,providers=['CPUExecutionProvider'])
def load(xml='scene.xml'):
    m=mj.MjModel.from_xml_path(xml)
    assert m.nu==12 and m.opt.timestep==.004
    return m
class Sim:
    def __init__(self,m):
        self.m=m;self.d=d=mj.MjData(m)
        mj.mj_resetDataKeyframe(m,d,m.key('home').id)
        self.home=d.qpos[7:].copy();self.last=np.zeros(12)
        mj.mj_forward(m,d)
    def tick(self,cmd,observe=None):
        d=self.d
        obs=np.concatenate([d.sensor('local_linvel').data,d.sensor('gyro').data,-d.site('imu').xmat.reshape(3,3)[2],d.qpos[7:]-self.home,d.qvel[6:],self.last,cmd])
        self.last=net.run(None,{'obs':obs.astype('f')[None]})[0][0]
        d.ctrl[:]=self.home+.5*self.last
        for _ in range(5):
            mj.mj_step(self.m,d)
            if observe is not None: observe(d)
        mj.mj_forward(self.m,d)
    def pose(self):
        d=self.d;R=d.body('trunk').xmat.reshape(3,3)
        return np.array([*d.qpos[:3],np.arctan2(R[1,0],R[0,0]),R[2,2]])
if __name__=='__main__':
    s=Sim(load())
    for n,u in [(50,[0,0,0]),(100,[.5,0,0]),(50,[0,0,0]),(80,[0,0,1]),(50,[0,0,0])]:
        for _ in range(n):s.tick(u)
        print(s.pose())
