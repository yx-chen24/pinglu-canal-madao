"""Object-space motion for the existing water spectrum, plus bow and stern turbulence."""
import bpy
from canal_water import Graph,GROUP,ZONES
from passage_timing import ship_x,wash,END,FPS

def install(scene,rig,animate):
    def origin(title):
        o=bpy.data.objects.new(title,None)
        rig.objects.link(o)
        o.empty_display_type='PLAIN_AXES'
        o.empty_display_size=.9
        return o
    clock=origin('风波传播 · 米')
    for f in (1,END):
        t=(f-1)/FPS
        clock.location=(t,t*.31,0)
        clock.keyframe_insert('location',frame=f)
    animate(clock)
    raft=origin('艉流 · XY 跟船 / Z 强度')
    for f in list(range(1,END,3))+[END]:
        t=(f-1)/FPS
        raft.location=(ship_x(t),37.,wash(t))
        raft.keyframe_insert('location',frame=f)
    animate(raft)
    waves=bpy.data.node_groups[GROUP].copy()
    waves.name='通航 · 行波、船首浪与尾迹'
    g=object.__new__(Graph)
    g.tree=waves;g.nodes=waves.nodes;g.links=waves.links
    geo=next(n for n in g.nodes if n.type=='NEW_GEOMETRY')
    end=next(n for n in g.nodes if n.type=='GROUP_OUTPUT')
    p=geo.outputs['Position']
    destinations=[e.to_socket for e in p.links]
    flat=g.vec('MULTIPLY',p,(1.,1.,0.),'水面平动坐标')
    for socket in destinations:g.put(socket,flat)
    def offset(o):
        n=g.node('TexCoord');n.object=o
        return g.vec('SUBTRACT',p,n.outputs['Object'])
    tick=offset(clock)
    # Move each spectral band independently in metres. Keep terrain fetch fixed.
    for node in list(g.nodes):
        if node.type!='TEX_IMAGE' or not node.label.startswith(('长波','短浪','细波')):continue
        v=node.inputs[0]
        factor={'长波':-.0037,'短浪':-.0127,'细波':-.0159}[node.label[:2]]
        g.put(v,g.vec('ADD',v.links[0].from_socket,g.vec('SCALE',tick,factor),'波列推进'))
    boat=offset(raft)
    x,y,z=g.sep(g.vec('SUBTRACT',p,boat))
    _,_,drive=g.sep(boat)
    d=g.math('ABSOLUTE',y,0.)
    def smooth(v,a,b):return g.remap(v,a,b,0.,1.,ease=True)
    def mul(*args):
        t=args[0]
        for u in args[1:]:t=g.mul(t,u)
        return t
    def absolute(v):return g.math('ABSOLUTE',v,0.)
    def hi(*terms):
        r=terms[0]
        for a in terms[1:]:r=g.math('MAXIMUM',r,a)
        return r
    # Narrow the fan along the lock walls. Separate port and starboard screws.
    px=g.sep(flat)[0]
    outer=smooth(absolute(px),181.,261.)
    cutoff=smooth(d,g.add(16.85,g.mul(outer,38.)),g.add(15.,g.mul(outer,30.)))
    stern=g.sub(-44.,x)
    stream=g.vec('SUBTRACT',flat,g.vec('SCALE',tick,1.6))
    coarse=g.noise(stream,.46,3.1,(.63,1.42,.1),'推进器扰动')[0]
    small=g.noise(stream,2.35,2.6,(.67,1.49,.1),'破碎泡沫')[0]
    eddy=g.mul(g.sub(coarse,.5),3.1)
    freq=g.add(g.mul(small,.47),g.mul(coarse,.53))
    churn=g.add(.15,g.mul(smooth(freq,.342,.673),.85))
    twin=absolute(g.sub(g.add(d,eddy),3.05))
    jets=mul(smooth(stern,0.,4.),smooth(stern,112.,2.),smooth(twin,g.add(2.74,g.mul(stern,.115)),.15))
    # The stems line up with the hull stations used by vessel.py.
    bow=g.sub(46.7,x)
    shoulder=g.add(g.mul(8.32,smooth(bow,-2.2,11.7)),g.mul(bow,.019))
    side=mul(smooth(bow,-1.,2.1),smooth(bow,110.,20.),smooth(absolute(g.sub(g.add(d,g.mul(eddy,.28)),shoulder)),2.32,.06))
    def breaks(lag,origin,slope):
        space=g.sub(d,g.add(origin,g.mul(lag,slope)))
        phase=g.add(g.sub(space,g.mul(eddy,.15)),g.mul(lag,.006))
        crests=g.add(.53,g.mul(.47,g.math('COSINE',g.mul(phase,2.45),0.)))
        return mul(smooth(lag,1.,6.),smooth(lag,115.,16.),smooth(absolute(space),4.6,.0),crests)
    fan=hi(breaks(g.sub(bow,8.),7.28,.25),breaks(stern,6.6,.204))
    wake=mul(cutoff,drive,hi(jets,side,g.mul(.46,fan)))
    white=mul(wake,churn,.93)
    raw=[i.links[0].from_socket for i in end.inputs[:3]]
    color=g.mix(raw[0],(.67,.81,.77,1.),white,'艏侧白浪与双桨尾迹')
    rough=g.add(raw[1],g.mul(wake,.24))
    height=mul(g.add(fan,g.add(side,mul(jets,small))),cutoff,drive)
    bump=g.node('Bump','船行波 · 轻微起伏')
    bump.inputs['Distance'].default_value=.29
    bump.inputs['Strength'].default_value=.47
    g.put(bump.inputs['Height'],height);g.put(bump.inputs['Normal'],raw[2])
    g.put(end.inputs[0],color);g.put(end.inputs[1],rough);g.put(end.inputs[2],bump.outputs[0])
    g.layout(end)
    copies={}
    for key,(name,*_) in ZONES.items():
        if key=='pond':continue
        m=bpy.data.materials[name]
        new=m.copy()
        new.name='通航 / '+m.name
        node=next(n for n in new.node_tree.nodes if n.type=='GROUP')
        params=[v.default_value[:] if hasattr(v.default_value,'__len__') else v.default_value for v in node.inputs]
        node.node_tree=waves
        for t,val in zip(node.inputs,params):t.default_value=val
        new['水面说明']='频谱随风推进。艏浪、尾流和船位联动。近似表现，未模拟螺旋桨流场。'
        copies[m]=new
    for o in scene.objects:
        if o.type!='MESH':continue
        for idx,m in enumerate(list(o.data.materials)):
            if m in copies:
                if o.data.users>1:o.data=o.data.copy()
                o.data.materials[idx]=copies[m]

