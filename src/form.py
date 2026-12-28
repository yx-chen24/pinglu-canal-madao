"""Metres. +X downstream, +Y left bank, Z design datum. Mesh batches stay editable by assembly."""
import bpy, os, math, random
from math import sin,cos,pi,sqrt,atan2,hypot
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon
from collections import defaultdict

def linear(c):
    return tuple(((int(c[j:j+2],16)/255+0.055)/1.055)**2.4 for j in (0,2,4))+(1.,)

def mat(name,h,rough=.68,metal=.0,scale=0,bump=0,alt=None):
    m=bpy.data.materials.new(name)
    m.diffuse_color=linear(h); m.use_nodes=True
    t=m.node_tree; n=t.nodes; link=t.links.new
    bs=n.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=linear(h)
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=metal
    if scale:
        co=n.new('ShaderNodeTexCoord');co.location=(-980,100)
        tex=n.new('ShaderNodeTexNoise');tex.location=(-710,120)
        link(co.outputs['Object'],tex.inputs['Vector'])
        tex.inputs['Scale'].default_value=scale
        tex.inputs['Detail'].default_value=4
        tex.inputs['Roughness'].default_value=.63
        ramp=n.new('ShaderNodeValToRGB');ramp.location=(-440,200)
        r=ramp.color_ramp
        r.elements[0].position=.23;r.elements[1].position=.79
        r.elements[0].color=linear(alt) if alt else tuple(v*.74 for v in linear(h)[:3])+(1.,)
        r.elements[1].color=linear(h)
        link(tex.outputs['Fac'],ramp.inputs['Fac']);link(ramp.outputs['Color'],bs.inputs['Base Color'])
        if bump:
            f=n.new('ShaderNodeTexNoise');f.location=(-710,-250)
            f.inputs['Scale'].default_value=scale*8;f.inputs['Detail'].default_value=2.3
            link(co.outputs['Object'],f.inputs['Vector'])
            b=n.new('ShaderNodeBump');b.location=(-270,-230)
            b.inputs['Strength'].default_value=.37;b.inputs['Distance'].default_value=bump
            link(f.outputs['Fac'],b.inputs['Height']);link(b.outputs['Normal'],bs.inputs['Normal'])
    return m

scene=bpy.context.scene
def coll(path):
    p=scene.collection
    for s in path.split('/'):
        q=p.children.get(s)
        if not q:
            q=bpy.data.collections.new(s);p.children.link(q)
        p=q
    return p
def move(obj,path):
    for c in list(obj.users_collection):c.objects.unlink(obj)
    coll(path).objects.link(obj)

groups={}
def batch(path,label,bevel=0):
    key=(path,label,bevel)
    if key not in groups:groups[key]=Batch()
    return groups[key]
def flush():
    for (path,label,bevel),b in groups.items():
        if b.f:b.out(path,label,bevel)
    groups.clear()

X=Vector((1,0,0));Y=Vector((0,1,0));Z=Vector((0,0,1))
class Batch:
    def __init__(self):self.v=[];self.f=[];self.ids=[];self.ms={}
    def add(self,m,pts,faces):
        k=len(self.v);i=self.ms.setdefault(m,len(self.ms))
        self.v.extend(pts)
        for f in faces:
            self.f.append(tuple(j+k for j in f));self.ids.append(i)
    def segment(self,m,l,r):
        # parallel CCW rings looking from the end
        k=len(l);f=[tuple(reversed(range(k))),tuple(range(k,2*k))]
        f += [(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)]
        self.add(m,list(l)+list(r),f)
    def box(self,m,c,size,yaw=0):
        x,y,z=c;a,b,h=[s/2 for s in size]
        co,si=cos(yaw),sin(yaw)
        pts=[(x+u*co-v*si,y+u*si+v*co) for u,v in ((-a,-b),(a,-b),(a,b),(-a,b))]
        self.segment(m,[(u,v,z-h) for u,v in pts],[(u,v,z+h) for u,v in pts])
    def block(self,m,x1,x2,y1,y2,z1,z2):
        self.box(m,((x1+x2)/2,(y1+y2)/2,(z1+z2)/2),(abs(x2-x1),abs(y2-y1),abs(z2-z1)))
    def beam(self,m,a,b,w,h=None):
        a,b=Vector(a),Vector(b);d=(b-a).normalized()
        u=((Z if abs(d.z)<.9999 else X).cross(d)).normalized()
        v=d.cross(u)*((h if h else w)*.5);u*=w*.5
        p=[-u-v,u-v,u+v,-u+v]
        self.segment(m,[tuple(a+q) for q in p],[tuple(b+q) for q in p])
    def tube(self,m,a,b,r,n=10,r2=None):
        a,b=Vector(a),Vector(b);d=(b-a).normalized()
        u=((Z if abs(d.z)<.9999 else X).cross(d)).normalized();v=d.cross(u)
        p=[u*cos(2*pi*i/n)+v*sin(2*pi*i/n) for i in range(n)]
        self.segment(m,[tuple(a+q*r) for q in p],[tuple(b+q*(r if r2==None else r2)) for q in p])
    def profile(self,m,pts,d):
        pts=[Vector(v) for v in pts];d=Vector(d)
        normal=Vector((0,0,0));k=len(pts)
        for i in range(k):normal+=pts[i].cross(pts[(i+1)%k])
        if normal.dot(d)<0:pts.reverse()
        ts=tessellate_polygon([pts])
        ff=[]
        for t in ts:
            if type(t[0])!=int:t=tuple(pts.index(q) for q in t)
            if (pts[t[1]]-pts[t[0]]).cross(pts[t[2]]-pts[t[0]]).dot(d)<0:t=t[::-1]
            ff.extend([tuple(reversed(t)),tuple(j+k for j in t)])
        ff.extend((i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k))
        self.add(m,[tuple(v) for v in pts]+[tuple(v+d) for v in pts],ff)
    def xy(self,m,pts,z0,z1):
        self.profile(m,[(x,y,z0) for x,y in pts],(0,0,z1-z0))
    def yz(self,m,pts,x0,x1):
        self.profile(m,[(x0,y,z) for y,z in pts],(x1-x0,0,0))
    def xz(self,m,pts,y0,y1):
        self.profile(m,[(x,y0,z) for x,z in pts],(0,y1-y0,0))
    def out(self,path,label,bevel=0):
        me=bpy.data.meshes.new(label);me.from_pydata(self.v,[],self.f)
        for m in self.ms:me.materials.append(m)
        me.polygons.foreach_set('material_index',self.ids)
        me.update()
        o=bpy.data.objects.new(label,me);coll(path).objects.link(o)
        if bevel:
            b=o.modifiers.new('倒角 / Edge radius','BEVEL');b.width=bevel;b.segments=2;b.harden_normals=True;b.limit_method='ANGLE';b.angle_limit=.55
            norm=o.modifiers.new("法线 / Normals","WEIGHTED_NORMAL")
            norm.keep_sharp=True
        return o

