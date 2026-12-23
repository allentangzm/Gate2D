import csv,json,math
import numpy as np
from pathlib import Path
def read(f):
 with open(f) as s:return list(csv.DictReader(s))
def commands(path):
 last=0.
 for a,b in zip(path,path[1:]):
  x,y=np.subtract(b,a);theta=math.atan2(y,x)
  if abs(theta-last)>1e-9:yield 'turn',math.degrees(theta-last)
  yield 'walk',.2*math.hypot(x,y)
  last=theta
