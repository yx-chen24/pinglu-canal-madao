"""Coarse eye matching from hand-marked structures on a 720x406 view. All points are estimated."""
import numpy as np,json
from pathlib import Path
from scipy.optimize import least_squares
# Model local xyz then approximate reference pixel u v. Reference URL is given in the README.
marks=np.array([
 [209,-194,69,179,218],[209,238,69,438,263],[209,0,69,294,237],
 [308,0,39.5,259,283],[196,54,35,328,260],[196,-54,35,254,249],
 [-196,-64,83.8,336,151],[-196,64,83.8,397,159],
 [190,-64,83.8,255,211],[190,64,83.8,337,225],
 [-178,190.5,82,478,172],[-199,172,73.5,463,174],
 [0,-97,74.5,295,191],[0,97,74.5,396,203],
 [141,-114.5,58.25,238,218],[141,114.5,58.25,383,242]
],float)
def axes(p):
    x,y,z,ang,tilt,lens=p;f=np.array([-np.cos(ang)*np.cos(tilt),-np.sin(ang)*np.cos(tilt),-np.sin(tilt)])
    u=np.cross(f,[0,0,1]);u=u/np.linalg.norm(u)
    return np.array([u,np.cross(u,f),f])
def project(p):
    q=(marks[:,:3]-p[:3])@axes(p).T
    return np.array([360,203])+p[-1]*20*q[:,:2]*np.array([1,-1])/q[:,2:]
p=least_squares(lambda v:(project(v)-marks[:,3:]).ravel(),[890,290,371,.35,.3,36],bounds=([420,8,130,.02,.08,15],[2460,1240,850,.9,.85,100]),loss='soft_l1',f_scale=4).x
e=np.linalg.norm(project(p)-marks[:,3:],axis=1)
print('residuals',e.round(1))
d={'eye':p[:3].tolist(),'aim':(p[:3]+axes(p)[2]*np.linalg.norm(p[:3]-np.array([0,0,58]))).tolist(),'lens36':p[-1],'width':720,'height':406,'median_pixel_residual':float(np.median(e)),'marks_xyz_uv':marks.tolist(),'predicted_uv':project(p).round(1).tolist()}
print(d['eye'],d['aim'],p[-1],np.median(e))
(Path(__file__).resolve().parents[1]/'references'/'shot.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')

