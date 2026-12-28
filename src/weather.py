"""Scale-aware surface shaders. All positions in metres, no temporary external textures."""
from pathlib import Path
from palette import *

# Pack the source bytes, so the .blend remains editable on a different computer.
ASSETS=Path(__file__).resolve().parents[1]/'references'/'材质'
_bitmaps={}
def bitmap(name):
    if name not in _bitmaps:
        im=bpy.data.images.load(str(ASSETS/name))
        if '_disp_' in name:im.colorspace_settings.name='Non-Color'
        im.pack()
        im.filepath_raw='//../references/材质/'+name
        _bitmaps[name]=im
    return _bitmaps[name]

class Surface:
    def __init__(self,m):
        self.m=m
        t=m.node_tree
        self.link=t.links.new;self.nodes=t.nodes
        self.bs=self.nodes.get("Principled BSDF")
        for n in list(self.nodes):
            if n.type not in {'BSDF_PRINCIPLED','OUTPUT_MATERIAL'}:self.nodes.remove(n)
        self.bs.location=(530,60)
        for n in self.nodes:
            if n.type=='OUTPUT_MATERIAL':n.location=(840,70)
        self.co=self.make('ShaderNodeNewGeometry',-1800,350)
    def make(self,kind,x,y):
        n=self.nodes.new(kind);n.location=(x,y);n.width=165;return n
    def wire(self,v,s):
        if hasattr(v,'is_output'):self.link(v,s)
        else:s.default_value=v
    def vec(self,sc,x,y,src=None):
        n=self.make('ShaderNodeVectorMath',x,y);n.operation='MULTIPLY'
        self.link(src if src is not None else self.co.outputs['Position'],n.inputs[0]);n.inputs[1].default_value=sc
        return n.outputs[0]
    def scalar(self,op,a,b,x,y):
        n=self.make('ShaderNodeMath',x,y);n.operation=op;self.wire(a,n.inputs[0]);self.wire(b,n.inputs[1]);return n.outputs[0]
    def noise(self,scale,x,y,detail=4,rough=.62,dist=.0,stretch=None):
        co=self.co.outputs['Position'] if stretch is None else self.vec(stretch,x-218,y)
        n=self.make('ShaderNodeTexNoise',x,y);self.link(co,n.inputs['Vector'])
        for key,value in [('Scale',scale),('Roughness',rough),('Detail',detail),('Distortion',dist)]:n.inputs[key].default_value=value
        return n.outputs['Fac']
    def scans(self,key,span,x,y):
        co=self.vec((1/span,)*3,x-211,y-175)
        maps=[]
        for mode,dy in [('diff',0),('disp',-355)]:
            n=self.make('ShaderNodeTexImage',x,y+dy)
            n.image=bitmap(key+'_'+mode+'_2k.jpg')
            n.projection='BOX';n.projection_blend=.12
            self.link(co,n.inputs['Vector'])
            maps.append(n.outputs['Color'])
        return maps
    def ramp(self,input,x,y,*colors):
        n=self.make('ShaderNodeValToRGB',x,y);n.width=202;r=n.color_ramp
        for j,(v,c) in enumerate(colors):
            e=r.elements[j] if j<2 else r.elements.new(v)
            e.position=v;e.color=linear(c)
        self.link(input,n.inputs[0]);return n.outputs['Color']
    def blend(self,a,b,value,x,y,mode='MULTIPLY'):
        m=self.make('ShaderNodeMixRGB',x,y);m.blend_type=mode
        self.wire(value,m.inputs[0]);self.wire(a,m.inputs[1]);self.wire(b,m.inputs[2])
        return m.outputs[0]
    def ao(self,d,x,y):
        n=self.make('ShaderNodeAmbientOcclusion',x,y);n.samples=3;n.inputs['Distance'].default_value=d
        return n.outputs['Color']
    def color(self,c):
        self.wire(c,self.bs.inputs['Base Color'])
    def bump(self,height,strength,depth,x,y,other=None):
        n=self.make('ShaderNodeBump',x,y)
        n.inputs['Strength'].default_value=strength;n.inputs['Distance'].default_value=depth
        self.link(height,n.inputs['Height'])
        if other is not None:self.link(other,n.inputs['Normal'])
        return n.outputs['Normal']
    def normal(self,signal):self.link(signal,self.bs.inputs['Normal'])
    def finish(self,rough,metal=0):
        self.wire(rough,self.bs.inputs['Roughness']);self.wire(metal,self.bs.inputs['Metallic'])
def cast(m,shadow,neutral,hi):
    t=Surface(m)
    stone=t.noise(.23,-1450,760,6,.58,.15)
    tone=t.ramp(stone,-1180,760,(.25,shadow),(.49,neutral),(.78,hi))
    wash=t.noise(.82,-1170,365,4,.56,.3,(1,1,.085))
    patina=t.ramp(wash,-872,350,(.19,"5a5141"),(.38,"978b7e"),(.57,"fffdf6"))
    n=t.make('ShaderNodeSeparateXYZ',-1470,101);t.link(t.co.outputs['Normal'],n.inputs[0])
    f=t.scalar('ABSOLUTE',n.outputs[2],0,-1180,98)
    amount=t.scalar('MULTIPLY',t.scalar('SUBTRACT',1,f,-969,103),.405,-757,103)
    color=t.blend(tone,patina,amount,-502,586)
    height=t.make("ShaderNodeSeparateXYZ",-1420,-285);t.link(t.co.outputs['Position'],height.inputs[0])
    # Vertical concrete faces: 1.5 m lift joints and fractional variations in form colour.
    q=t.scalar('DIVIDE',height.outputs[2],1.5,-1210,-260)
    q=t.scalar('FRACT',q,0,-992,-236)
    seam=t.scalar('LESS_THAN',q,.012,-765,-195)
    line=t.scalar('MULTIPLY',amount,seam,-500,-136)
    color=t.blend(color,linear("595753"),line,-252,510)
    grit=t.noise(6.4,-940,-602,3,.61)
    dust=t.ramp(grit,-493,-589,(.27,'aaa49a'),(.59,'fcfcfb'))
    color=t.blend(color,dust,.28,-34,413)
    # World-scale triplanar scans. Avoid stretching over the 300 m long walls.
    form=m in (conc,deep,wet)
    albedo,relief=t.scans('concrete_wall_007' if form else 'concrete_wall_009',
                          6.2 if form else 5.3,-895,-1035)
    lum=t.scalar('MULTIPLY',albedo,4.25 if form else 3.04,-652,-1042)
    color=t.blend(color,lum,.64,206,625)
    if m==wet:
        # Wet fringe measured from the display waterline of the low chamber.
        z=t.scalar('SUBTRACT',height.outputs[2],38.2,-1171,-1914)
        fade=t.scalar('MULTIPLY',z,2.9,-922,-1934)
        edge=t.scalar('SUBTRACT',t.scalar('MULTIPLY',wash,1.62,-944,-1695),fade,-697,-1721)
        amount=t.scalar('MINIMUM',1,t.scalar('MAXIMUM',edge,0,-440,-1671),-153,-1682)
        color=t.blend(color,linear('656451'),amount,407,867)
    t.bs.location=(910,60)
    next(i for i in t.nodes if i.type=='OUTPUT_MATERIAL').location=(1220,60)
    t.color(t.blend(color,t.ao(2.5,229,303),.49,624,332))
    b=t.bump(stone,.36,.067,-255,-219)
    b=t.bump(grit,.45,.025,9,-259,b)
    b=t.bump(t.scalar('SUBTRACT',1,seam,-273,-35),.25,.008,243,-231,b)
    t.normal(t.bump(relief,.46,.088,602,-350,b))
    r=t.scalar('MULTIPLY',wash,.24,-380,-979)
    t.finish(t.scalar('ADD',r,.43 if m==wet else .63,214,-850))
def slope(m,palette,scale,roughness):
    t=Surface(m)
    mix=t.noise(scale,-1450,606,7,.69,.24)
    c=t.ramp(mix,-985,589,*zip((.263,.425,.50,.59,.714),palette))
    n=t.noise(.77,-1310,115,5,.66,.2)
    d=t.ramp(n,-956,105,(.18,'463827'),(.47,'9f9f87'),(.72,'fffbe4'))
    c=t.blend(c,d,.51,-437,401)
    photo,relief=t.scans('sparse_grass',5.15,-1289,-497)
    luminosity=t.scalar('MULTIPLY',photo,18.9,-1023,-491)
    t.color(t.blend(c,luminosity,.5 if m!=land else .39,41,461))
    f=t.noise(4,-816,-326,2,.6)
    nor=t.bump(n,.73,roughness,-417,41)
    nor=t.bump(f,.42,.096,-140,-182,nor)
    t.normal(t.bump(relief,.45,.091,131,-373,nor))
    t.finish(.9)
def finish_surfaces():
    for m,c in [(wet,('494a3b','747765','918f7b')),(conc,('89857d','b5b4ae','d5d5cd')),(deep,('636863','8b9190','b0b2ae')),(light,('a0a19d','c8c8c3','e7e3da')),(pavement,('767873','9d9c94','bdb8aa'))]:
        cast(m,*c)
    slope(grass,['765932','5b502d','3b4b25','20331b','44572b'],.067,.422)
    slope(earth,['856751','8a6647','7b6946','455125','594736'],.09,.41)
    slope(land,['50452e','3e4b28','293b21','394f29','566433'],.028,1.55)
    for m in [steel,strut,grille,ruby,red,zinc,ivory,roof,glass,window,panel,panel2]:
        t=Surface(m)
        marks=t.noise(1.38,-1200,428,3,.605,.32,(.85,1,.28))
        shade=t.ramp(marks,-802,455,(.24,'999992'),(.52,'e5e7ea'),(.75,'fffbf6'))
        tint=t.blend(tuple(m.diffuse_color),shade,.41,-415,433)
        t.color(t.blend(tint,t.ao(.73,-324,170),.37,120,456))
        r=t.bs.inputs['Roughness'].default_value
        t.wire(t.scalar('ADD',t.scalar('MULTIPLY',marks,.15,-428,0),max(.06,r-.083),0,0),t.bs.inputs['Roughness'])
        if m not in (window,glass,panel,panel2):
            t.normal(t.bump(t.noise(8,-636,-300,2,.5),.21,.006,-228,-326))
        if m in (red,ruby,window,glass):
            t.bs.inputs['Coat Weight'].default_value=.35
    # Small nicks on the painted mooring hardware and exposed safety rails.
    t=Surface(gold)
    flake=t.noise(42.,-1450,550,4,.61,.35)
    freckles=t.ramp(flake,-1181,535,(.17,'493521'),(.374,'e0bc53'),(.49,'f7b226'),(.71,'fdc335'))
    t.color(t.blend(freckles,t.ao(.23,-900,194),.45,-77,403))
    t.normal(t.bump(flake,.28,.003,-342,-103));t.finish(.439,.18)
    for m in [glass,window]:
        m.node_tree.nodes.get('Principled BSDF').inputs['Coat Roughness'].default_value=.113
def daylight(s):
    # HDRI disc centre is (2437, 1568) from lower left in 4096 x 2048.
    # Clip the tiny disc for importance sampling and replace with an aligned lamp.
    w=s.world;t=w.node_tree
    sun=next(o for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN')
    az=math.radians(241.5)  # orient the HDR sky and the lamp together
    a=math.radians(47.81);b=math.radians(-34.19)-az
    v=Vector((cos(b)*cos(a),sin(b)*cos(a),sin(a)))
    sun.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
    sun.data.angle=.022;sun.data.energy=4.69;sun.data.color=(1,.933,.817)
    def node(nt,x):
        n=t.nodes.new(nt);n.location=(x,140);return n
    uv=node('ShaderNodeTexCoord',-1190)
    rot=node('ShaderNodeMapping',-972);rot.inputs['Rotation'].default_value.z=az
    env=node('ShaderNodeTexEnvironment',-732)
    env.image=bitmap('kloofendal_48d_partly_cloudy_puresky_4k.hdr')
    clip=node('ShaderNodeVectorMath',-404);clip.operation='MINIMUM'
    clip.inputs[1].default_value=(6,6,6)
    bg=t.nodes.get('Background');bg.location=(-160,140)
    bg.inputs[1].default_value=1.31
    t.links.new(uv.outputs['Generated'],rot.inputs[0])
    t.links.new(rot.outputs[0],env.inputs[0])
    hue=node('ShaderNodeHueSaturation',-543);hue.location=(-643,-214)
    hue.inputs['Saturation'].default_value=1.156
    t.links.new(env.outputs[0],hue.inputs['Color'])
    cold=node('ShaderNodeVectorMath',-328);cold.operation='MULTIPLY';cold.location=(-369,-225)
    cold.inputs[1].default_value=(.913,1.003,1.049)
    t.links.new(hue.outputs[0],cold.inputs[0])
    t.links.new(cold.outputs[0],clip.inputs[0]);t.links.new(clip.outputs[0],bg.inputs[0])
    s.view_settings.look='AgX - Medium High Contrast'
    s.view_settings.exposure=.04
    # Mist is tied to actual ray distance; only remote landscape is significantly affected.
    s.view_layers[0].use_pass_mist=True
    w.mist_settings.start=966;w.mist_settings.depth=2920;w.mist_settings.falloff='LINEAR'
    s.use_nodes=True;t=s.node_tree;t.nodes.clear()
    layers=t.nodes.new('CompositorNodeRLayers');layers.location=(-553,130)
    out=t.nodes.new('CompositorNodeComposite');out.location=(296,71)
    fm=t.nodes.new('CompositorNodeMath');fm.operation='MULTIPLY';fm.inputs[1].default_value=.307;fm.location=(-283,-125)
    # Separate atmospheric haze over distant ground from the HDR sky.
    s.view_layers[0].use_pass_z=True
    keep=t.nodes.new('CompositorNodeMath');keep.operation='LESS_THAN';keep.inputs[1].default_value=13300
    keep.location=(-314,-325)
    t.links.new(layers.outputs['Depth'],keep.inputs[0])
    attenuate=t.nodes.new('CompositorNodeMath');attenuate.operation='MULTIPLY';attenuate.location=(-119,-219)
    t.links.new(keep.outputs[0],attenuate.inputs[0])
    t.links.new(layers.outputs['Mist'],attenuate.inputs[1])
    t.links.new(attenuate.outputs[0],fm.inputs[0])
    mix=t.nodes.new('CompositorNodeMixRGB');mix.location=(11,94);mix.inputs[2].default_value=(.383,.481,.619,1)
    t.links.new(fm.outputs[0],mix.inputs[0]);t.links.new(layers.outputs['Image'],mix.inputs[1]);t.links.new(mix.outputs[0],out.inputs[0])
