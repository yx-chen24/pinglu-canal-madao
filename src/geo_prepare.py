"""Optional source refresh. Shipped npz is already sampled; rebuilding the scene does not need GDAL or internet."""
from pathlib import Path
from xml.etree import ElementTree as ET
from PIL import Image
import numpy as np,sys,math,json
def sample(a,v,u):
    i=np.floor(v).astype(int);j=np.floor(u).astype(int)
    assert i.min()>=0 and j.min()>=0 and i.max()<a.shape[0]-1 and j.max()<a.shape[1]-1
    dv=v-i;du=u-j
    return (1-dv)*((1-du)*a[i,j]+du*a[i,j+1])+dv*((1-du)*a[i+1,j]+du*a[i+1,j+1])
dst=Path(__file__).resolve().parents[1]/'references'
src=Path(sys.argv[1])
tree=ET.parse(src/'osm.xml')
nodes={n.attrib['id']:(float(n.attrib['lon']),float(n.attrib['lat'])) for n in tree.iter('node')}
ways={w.attrib['id']:w for w in tree.iter('way')}
def get(wid):
    return np.array([nodes[n.attrib['ref']] for n in ways[str(wid)].findall('nd')])
p=np.array([get(1557992512),get(1557992515)])
t0=p.mean((0,1))
scale=np.array([111319.49*math.cos(math.radians(t0[1]))/(1-.00669438*math.sin(math.radians(t0[1]))**2)**.5,110735])
xy=(p-t0)*scale;f=xy.mean(0)[1]-xy.mean(0)[0];f/=np.linalg.norm(f)
basis=np.array([f,[-f[1],f[0]]])
def tolocal(p):return ((p-t0)*scale)@basis.T
ba,bb=tolocal(get(1527442687))
offset=ba[0]+(-ba[1])*(bb[0]-ba[0])/(bb[1]-ba[1])-209
ctr=t0+offset*f/scale
def local(p):return ((p-ctr)*scale)@basis.T
xs=np.arange(-6200,8441,20);ys=np.arange(-3600,3601,20)
x,y=np.meshgrid(xs,ys)
ll=ctr+(np.stack([x,y],axis=-1)@basis)/scale
im=Image.open(src/'dem.tif');assert tuple(im.tag_v2[33922][3:5])==(108.,23.)
z=sample(np.asarray(im),(23-ll[:,:,1])*3600,(ll[:,:,0]-108)*3600)
assert np.isfinite(z).all() and np.min(z)>0
np.savez_compressed(dst/'relief.npz',heights=z.astype('f'),step=20,x0=xs[0],y0=ys[0])
items={'lock_a':1557992512,'lock_b':1557992515,'bridge':1527442687,'viewpoint':1565154477,'management':1565154443,'canal':1527442697,'wildlife':1527442684}
e={'source':'Copernicus DEM GLO-30 N22E108, Native ~30 m, sampled on a 20 m grid for meshing. Preconstruction DSM. Local plane fit, NOT survey grade.','osm':'© OpenStreetMap contributors / ODbL 1.0 https://www.openstreetmap.org/copyright','origin':ctr.tolist(),'xy_to_EN':basis.tolist(),'scale':scale.tolist(),'grid_m':[-6200,8440,-3600,3600,20],'osm_ways':items,'local':{},'bridge_constraint_m':209}
for k,wid in items.items():
    q=local(get(wid))
    q=q[abs(q[:,0])<6700]
    e['local'][k]=q.round(2).tolist()
    print(k,e['local'][k][:17])
print('Centre',ctr,'basis',basis)
for i in [-500,-300,-150,0,120,240,420]:print('x',i,[(j,round(float(z[(3600+j)//20,(6200+i)//20]))) for j in [-620,-450,-300,-250,-210,0,210,250,310,430,600]])
(dst/'local.json').write_text(json.dumps(e,ensure_ascii=False,indent=2),encoding='utf-8')

