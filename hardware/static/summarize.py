"""Recompute static distances from published coordinates. Run in this folder."""
import csv
from pathlib import Path
import numpy as np

def read(name):
    with Path(name).open() as f:
        return list(csv.DictReader(f))

def xy(rows, x, y):
    return np.array([[float(r[x]), float(r[y])] for r in rows])

def project(pixels, reference):
    # Four-point homography from the first four positions only.
    matrix = []
    for (u,v),(x,y) in zip(pixels[:4], reference[:4]):
        matrix.extend([[u,v,1,0,0,0,-x*u,-x*v],
                       [0,0,0,u,v,1,-y*u,-y*v]])
    h = np.r_[np.linalg.solve(matrix,reference[:4].ravel()),1].reshape(3,3)
    p = np.c_[pixels,np.ones(len(pixels))] @ h.T
    assert np.all(p[:,2]*p[0,2] > 0)
    return p[:,:2]/p[:,2,None]

placements = read('placements.csv')
print('Clip RMSE Max Within2 Within3 ReturnA X (cm)')
for clip in '12345':
    rows = [r for r in placements if r['clip']==clip]
    assert ''.join(r['site'] for r in rows)=='ABCDEFGHIJKLEFGHIJKLAX'
    z = xy(rows,'ref_x_cm','ref_y_cm')
    if clip in '12':
        p = xy(rows,'projected_x_cm','projected_y_cm')
    else:
        p = project(xy(rows,'registered_u_px','registered_v_px'),z)
    e = np.linalg.norm(p-z,axis=1)
    grid = e[4:20]
    rms = np.sqrt(np.mean(grid**2))
    print(clip, f'{rms:.6f} {max(grid):.6f}',sum(grid<=2),sum(grid<=3),
          f'{e[20]:.6f} {e[21]:.6f}')
    if clip=='5':
        print('Coarse numeric screen:', bool(rms<=2 and max(grid)<=3 and e[21]<=3))
        for i in range(4,12):
            print(rows[i]['site'],f'{e[i]:.4f} {e[i+8]:.4f}')

guides = read('guides.csv')
for method in ['visual','guided']:
    r = [a for a in guides if a['method']==method]
    centers = np.array([xy([a for a in r if int(a['visit'])==j],
                           'x_cm','y_cm').mean(0) for j in range(6)])
    for i,site in enumerate('EJ'):
        v = centers[i::2]
        print(method,site,'span cm',np.linalg.norm(v[:,None]-v,axis=2).max())
