"""A plan-view exposure field for the static Madao water shader.

The first grid resolves breakwaters and hulls; the second follows both bends
past the terminal walls. Values drive slopes and tint, never an image of a
reflection. Units are metres. A prevailing wind is assumed for the study.
"""
from math import exp,hypot
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import bpy

GRID = '水面分区 · 风区与岸距'
NX=2560
NEAR=(.75,672)
FAR=(5.,896)
NY=NEAR[1]+FAR[1]
WATER=('引航道 · 江绿','省水池 · 碧青')
BARRIERS=('停泊墩 · 横梁','主导航墙与停泊段','辅导航墙 · 弧形','辅导墙 · 柱列',
          '导航墩双薄壁墩','跌水 · 左右侧墙','弯岸','外弯岸线','分隔岛 · 草坪',
          '引航道 · 两岸','护砌、分缝','迎水坡脚','外延航道 · 临水','人字门叶',
          '侧墙','闸首中墩','省水池隔墙','消波柱','坡面与上游','阀站排架',
          '消落带、施工缝','右岸','省水池 · 矩形','闸壁 · ','分水岛','闸墩 · 3',
          '闸首边墩','岸墙 ·','圆柱支承 · ','下游限界墙','船体','型线船壳','散货驳船','篷布散货驳船')

def top_trees(scene):
    # Geometry is only read. Keep bridge decks, gantries and cranes out of the
    # cut at water level. Flow should continue beneath the bridge.
    sets=[([],[]),([],[])]
    for ob in scene.objects:
        if ob.type!='MESH' or ob.hide_render or 'count' in ob:continue
        mesh=ob.data
        slots={j for j,m in enumerate(mesh.materials) if m and m.name in WATER}
        if not slots and not ob.name.startswith(BARRIERS):continue
        if '篷布散货驳船' in ob.name and not ob.name.endswith('舷侧与甲板'):continue
        xyz=np.empty(3*len(mesh.vertices),np.float32)
        mesh.vertices.foreach_get('co',xyz)
        matrix=np.asarray(ob.matrix_world,dtype=np.float32)
        xyz=xyz.reshape((-1,3))@matrix[:3,:3].T+matrix[:3,3]
        mesh.calc_loop_triangles()
        faces=np.empty(3*len(mesh.loop_triangles),np.int32)
        mesh.loop_triangles.foreach_get('vertices',faces)
        faces=faces.reshape((-1,3))
        if not faces.size:continue
        mat=np.empty(len(mesh.loop_triangles),np.int32)
        mesh.loop_triangles.foreach_get('material_index',mat)
        fluid=np.isin(mat,list(slots)) if slots else np.zeros(mat.shape,bool)
        z=xyz[faces,2]
        for i,mask in enumerate((fluid & (z.max(1)<64),~fluid & (z.max(1)>34.65) & (z.min(1)<67.6))):
            if i==1:
                if slots and not ob.name.startswith(BARRIERS):continue
                if ob.name.startswith('停泊墩'):
                    mask&=z.min(1)<np.where(xyz[faces[:,0],0]>0,38.,65.)
            if not mask.any():continue
            vv,ff=sets[i];ff.extend((faces[mask]+len(vv)).tolist());vv.extend(xyz.tolist())
    return [BVHTree.FromPolygons(v,f,all_triangles=True) for v,f in sets]

def waterline(trees,step,ny):
    fluid,wall=trees
    height=np.zeros((NX,ny),np.float32)
    dn=Vector((0,0,-1))
    sample=fluid.ray_cast
    barrier=wall.ray_cast
    # Sample water faces and test for exposed geometry above the waterline.
    for i,x in enumerate((np.arange(NX)-NX*.5+.5)*step):
        if x<-6160. or x>6190.:continue
        for j in range(ny):
            y=(j-ny*.5+.5)*step
            a=sample((x,y,66.),dn,34.)[0]
            if a is None:continue
            h=a.z
            q=barrier((x,y,69.75),dn,69.75-h)[0]
            if q is not None and q.z>h+.037:continue
            height[i,j]=h
    return height

def blur(a,r):
    if r<1:return a
    for d in (0,1):
        padding=[(0,0),(0,0)];padding[d]=(r+1,r)
        h=np.pad(a,padding,mode='edge').cumsum(axis=d,dtype=np.float64)
        n=2*r+1
        a=((h[n:]-h[:-n] if d==0 else h[:,n:]-h[:,:-n])/n).astype('f')
    return a

def wind(z,dx,skew,scale):
    # Directional wave growth. Upwind land or a change of water level
    # restarts the fetch. Interpolate two upwind samples to avoid steps.
    a=np.zeros_like(z)
    k=exp(-dx*hypot(1,skew)/scale)
    for i in range(1,z.shape[0]):
        same=np.abs(z[i-1]-z[i])<.4
        a[i]=(1.-k)+k*((1-skew)*a[i-1]*same+
                skew*np.r_[0.,a[i-1,:-1]*(np.abs(z[i-1,:-1]-z[i,1:])<.4)])
        a[i,z[i]<1]=0
    return a
def layers(z,d):
    water=(z>0).astype('f')
    # Soft shoulders allow thin guardrails and individual mooring piers to
    # interrupt the wave field without dark stripes or a visible decal.
    gust=.48*wind(z,d,.335,68.)+.31*wind(z,d,.065,96.)+.21*wind(z,d,.742,41.)
    across=wind(z.T,d,.321,15.).T
    rev=wind(z[::-1,::-1],d,.052,26.)[::-1,::-1]
    other=wind(z.T[::-1,::-1],d,.083,12.)[::-1,::-1].T
    open_=np.minimum(np.minimum(other,across),np.minimum(rev,wind(z,d,.014,21.)))
    fetch=np.clip(.81*gust+.19*(across*other)**.5,0,1)
    shore=1.-np.clip(open_/.84,0,1)
    # Keep undercut quay edges calm. No white lines or painted foam.
    def inside(signal,r):
        return blur(signal*water,r)/np.maximum(.015,blur(water,r))
    r=max(1,round(2.4/d))
    fetch=.72*inside(fetch,r)+.28*inside(fetch,3*r)
    shore=inside(shore,max(1,r//2))
    level=np.where(z>60.,.92,np.where(z>54.,.42,np.where(z>37.,.26,.71)))
    level=inside(level.astype('f'),r)
    return np.stack((fetch,shore,level,np.ones_like(z)),axis=2).transpose(1,0,2)

def compute(scene):
    bpy.context.view_layer.update()
    trees=top_trees(scene)
    bands=[]
    for s,ny in (NEAR,FAR):
        z=waterline(trees,s,ny)
        m=layers(z,s)
        print('WATER field',s,ny,int((z>0).sum()),'min,max',float(m[:,:,0].min()),float(m[:,:,0].max()),flush=True)
        bands.append(m)
    return np.clip(np.concatenate(bands,axis=0)*255+.5,0,255).astype('uint8')

def packed_field(scene):
    photo=bpy.data.images.get(GRID)
    if photo and photo.packed_file:return photo
    pixels=compute(scene)
    assert pixels.shape==(NY,NX,4) and pixels.dtype==np.uint8
    photo=bpy.data.images.new(GRID,width=NX,height=NY,alpha=False,float_buffer=False,is_data=True)
    photo.colorspace_settings.name='Non-Color'
    photo.file_format='PNG'
    photo.pixels.foreach_set((pixels.astype(np.float32)/255.).ravel())
    photo.update()
    photo.pack()
    photo.filepath_raw='//Madao_fetch.png'
    photo.use_fake_user=False
    assert photo.packed_file and photo.packed_file.size>1024
    print('WATER packed',photo.name,photo.source,photo.packed_file.size,flush=True)
    return photo

