"""3D engineering film. Same world meshes, camera, logic and ship as Blender 05.
Python 3.11 + numpy + ModernGL 5.13 + Pillow. Uses the GPU with no Blender window.
"""
from pathlib import Path
import sys,os,time,subprocess as sp
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parents[1]/'_cycle'
sys.path.insert(0,str(D/'lib'))
import moderngl as gl
from cycle_model import *
from PIL import Image
VERT="""#version 330
in vec3 p;
in vec3 vcolor;
uniform mat4 camera,model;
out vec3 pos;
out vec3 color;
void main(){
  pos=(model*vec4(p,1)).xyz;
  color=vcolor;
  gl_Position=camera*vec4(pos,1);
}"""
FRAG="""#version 330
in vec3 pos;
in vec3 color;
uniform float water;
uniform float boost;
uniform float t;
out vec4 outcolor;
float hash(vec2 q){return fract(52.982*fract(dot(q,vec2(.06711,.00584))));}
void main(){
 vec3 n=normalize(cross(dFdx(pos),dFdy(pos)));
 vec3 l=normalize(vec3(-.6,-.26,.95));
 float d=dot(l,n);
 float v=.78+.34*d+min(.03,n.z*.05);
 vec3 rgb=color*v+vec3(.01,.03,.05)*(1.-n.z);
 if(water>0. || (abs(color.r-.161)<.002 && abs(color.g-.604)<.003 && abs(color.b-.667)<.003)){
   vec2 p=pos.xy;
   float a=sin(.26*p.x+.32*p.y+t*.55+sin(.32*p.y))*.3+.4*sin(p.y*2.+p.x*.5+sin(p.x*1.74+t)+t*1.15)+.15*cos(p.x*.85-p.y*2.73+t*1.16);
   rgb=mix(vec3(.039,.30,.41),color,.62+.31*a)+smoothstep(.66,.92,a)*vec3(.26,.3,.31);
 }
 rgb+=.015*(hash(gl_FragCoord.xy)-.5);
 if(boost>.0)rgb=mix(rgb,color*1.26,boost);
 outcolor=vec4(rgb,1.);
}"""
FVERT="""#version 330
out vec2 uv;
void main(){
  vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
  gl_Position=vec4(p*2.-1.,0,1);
  uv=vec2(p.x,1.-p.y);
}"""
POST="""#version 330
uniform sampler2D source;
uniform sampler2D depth;
in vec2 uv;
out vec4 outcolor;
uniform float wide;
uniform float aspect;
void main(){
 vec2 step=1./vec2(textureSize(source,0));
 vec3 c=texture(source,uv).rgb;
 float h=texture(depth,uv).r;
 float shade=0.,edge=0.;
 for(int i=0;i<12;i++){
   float a=float(i)*2.4;
   float r=(1.+float(i)*.90);
   vec2 st=vec2(cos(a),sin(a))*r*step;
   float near=(h-texture(depth,uv+st).r)*2400.;
   shade+=smoothstep(.04,.35,near)*(1.-smoothstep(4.,24.,near));
   if(i<4)edge+=smoothstep(.05,.50,abs(near));
 }
 vec2 p=(uv-.5)*vec2(1.,1./aspect);
 vec3 bg=mix(vec3(.022,.075,.12),vec3(.077,.176,.221),smoothstep(.59,.08,length(p)));
 vec2 grid=abs(fract(p*23.+.5)-.5);
 bg+=vec3(.009,.013,.016)*(1.-smoothstep(.001,.018,min(grid.x,grid.y)));
 if(h>.99999)c=bg;
 else c=c*(1.-shade*.038-edge*.033);
 outcolor=vec4(c,1.);
}"""
def basis(t):
    foc,az,el,w,view,i=camera(t)
    n=np.array([sin(az)*cos(el),-cos(az)*cos(el),sin(el)])
    x=np.array([cos(az),sin(az),0.])
    y=np.cross(n,x)
    mat=np.eye(4,dtype='f4')
    mat[:3,:3]=np.vstack((x*2/w,y*2*16/9/w,-n/1200))
    mat[:3,3]=-mat[:3,:3]@np.array(foc)
    return mat,view
def transform(m,t):
    x,y,z,a,s=pose(m,t)
    return np.array([[cos(a),-sin(a)*s,0,x],[sin(a),cos(a)*s,0,y],[0,0,1,z],[0,0,0,1]],'f4')
def geometry(p):
    v,f,c=p.triangles()
    return np.concatenate((v[f].reshape((-1,3)),np.repeat(c,3,axis=0)/255),axis=1).astype('f4')
class Render:
    def __init__(self,width,ss=1.5):
        self.ctx=g=gl.create_standalone_context(require=330)
        print(g.info['GL_RENDERER'],flush=True)
        self.W=width;self.H=width*9//16;self.img=(int(self.W*ss),int(self.H*ss))
        self.c=g.texture(self.img,4);self.d=g.depth_texture(self.img)
        self.d.compare_func='';self.c.repeat_x=self.c.repeat_y=self.d.repeat_x=self.d.repeat_y=False
        self.d.filter=(gl.NEAREST,gl.NEAREST)
        self.base=g.framebuffer([self.c],self.d)
        self.out=g.simple_framebuffer((self.W,self.H),components=4)
        self.prog=g.program(vertex_shader=VERT,fragment_shader=FRAG)
        self.post=g.program(vertex_shader=FVERT,fragment_shader=POST)
        self.post['source']=0;self.post['depth']=1;self.post['aspect']=16/9
        self.quad=g.vertex_array(self.post,[])
        model=Model()
        self.data=[(p,g.simple_vertex_array(self.prog,g.buffer(geometry(p)),'p','vcolor')) for p in model.parts]
        arr=geometry(arrow())
        self.av=arr[:,:3];self.routes=flowdirs(model)
        self.buf=g.buffer(reserve=1000000,dynamic=True)
        self.flow=g.simple_vertex_array(self.prog,self.buf,'p','vcolor')
        self.ident=np.eye(4,dtype='f4')
    def draw(self,t):
        g=self.ctx;proj,v=basis(t)
        self.base.use();self.base.clear(0.,0.,0.,0.,depth=1.)
        g.enable(gl.DEPTH_TEST);p=self.prog
        p['camera'].write(proj.T.copy());p['t']=t
        k=cs.process(t)[0]
        for o,vao in self.data:
            if not show(o,t,v):continue
            p['model'].write(transform(o.motion,t).T.copy() if o.motion else self.ident)
            p['water']=1. if o.motion.startswith('w') else 0.
            p['boost']=.5 if k and (o.g==3+k and k<4 or o.motion=='v'+str(k)) else 0.
            vao.render(gl.TRIANGLES)
        if k and v!=0:
            # Draw route chevrons through cutaway walls, like an X-ray annotation.
            g.disable(gl.DEPTH_TEST)
            p['model'].write(self.ident);p['water']=0.;p['boost']=1.
            ar=list(markers(self.routes,t))
            if ar:
                q=np.array([a[2] for a in ar]);d=np.array([a[3] for a in ar]);r=np.array([a[4] for a in ar])
                side=np.cross(np.array([0,0,1]),d);side[np.abs(d[:,2])>.999]=[1,0,0]
                side/=np.linalg.norm(side,axis=1)[:,None]
                mats=np.stack((d,side,np.cross(d,side)),axis=1)
                xyz=(self.av@mats*r[:,None,None]+q[:,None,:]).reshape((-1,3))
                verts=np.empty((len(xyz),6),'f4');verts[:,:3]=xyz;verts[:,3:]=(.85,.70,.23) if t<90 else (.27,.94,.77)
                self.buf.write(verts);self.flow.render(gl.TRIANGLES,vertices=len(xyz))
        g.disable(gl.DEPTH_TEST)
        self.out.use();self.c.use(0);self.d.use(1);self.quad.render(gl.TRIANGLES,vertices=3)
        return self.out.read(components=3,alignment=1)
def main():
    start=time.time()
    test='--video' not in sys.argv
    width=960 if test else 1920
    obj=Render(width,1.5)
    if test:
        for a in sys.argv[1:]:
            t=float(a)
            pix=obj.draw(t)
            Image.frombytes('RGB',(obj.W,obj.H),pix).save(D/('look'+a+'.jpg'),quality=94)
    else:
        dest=D/'engineering.mp4'
        ff=sp.Popen(['ffmpeg','-loglevel','error','-n','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','pipe:0','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-c:v','h264_nvenc','-preset','p4','-rc','vbr','-cq','14','-b:v','0','-g','60',str(dest)],stdin=sp.PIPE)
        for f in range(END*30):
            ff.stdin.write(obj.draw(f/30))
            if f%300==0:print(f,round(time.time()-start,1),flush=True)
        ff.stdin.close()
        if ff.wait():raise RuntimeError('ffmpeg')
    print('Done',time.time()-start,flush=True)
if __name__=='__main__':main()
