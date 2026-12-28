"""Branching crowns and clustered leaf sprays, seeded variant meshes on terrain-conforming instancers."""
from palette import *
from random import Random
rng=Random(1783);U=rng.uniform
trunk=mat('树皮 · 湿褐','54473a',.89)
leaves=[mat('叶簇 · %02d'%i,c,.89) for i,c in enumerate(['112f21','1f3821','36482b','2d532c','335939','4d652e','516935','68783e','819347','827839'])]
def broadleaf(k,young=False,near=False):
    # Foreground trees are separate prototypes. Local randomness leaves the
    # distribution of the low-detail forest further up the valley unchanged.
    detail=near or young
    R=Random(54171+k+int(young)*74).uniform
    b=Batch()
    top=(6.7,8.3,9.2,6.45,6.2,8.8)[k];bias=[0,2,1,0,1,2][k]
    width=(1.1,.92,.81,1.21,.93,.98)[k]
    lean=U(-.42,.42)
    b.tube(trunk,(0,0,-1.6),(0,0,top*.78),.186,8,.074)
    for j in range(11):
        a=j*2.399+U(-.19,.19)
        l=width*U(1.26,2.86)*(1-.5*(j/11)**3)
        u=Vector((l*cos(a)+lean*j/10,l*sin(a),top*(.42+j*.045)+U(-.38,.45)))
        b.tube(trunk,(0,0,top*(.28+j*.029)),u,.079,5,.025)
        r=U(1.27,1.96)*width**.38
        core=[];faces=[]
        for h in [-.66,-.08,.48]:
            for i in range(7):
                t=i*.8976+h*.75
                L=r*U(.64,1.23)*(1-.43*abs(h))
                core.append(tuple(u+Vector((L*cos(t),L*sin(t),h*r*U(.78,1.32)))))
        core.extend([tuple(u-Z*r*.88),tuple(u+Z*r*1.14)])
        for i in range(7):
            n=(i+1)%7
            faces.extend([(i,21,n),(i,n,n+7),(n+7,i+7,i),(i+7,n+7,n+14),(n+14,i+14,i+7),(i+14,n+14,22)])
        if detail:
            # Keep a smaller, shaded core inside a porous ring of twigs.
            core=[tuple(u+.46*(Vector(pt)-u)) for pt in core]
        b.add(leaves[bias+(1 if j>3 else 0)],core,faces)
        # Dense, broken edge on outer canopy. Each branchlet has four small tilted leaf sprays.
        for i in range(29):
            t=U(0,2*pi);el=U(-.48,1.35)
            v=Vector((cos(t)*cos(el),sin(t)*cos(el),sin(el)))
            w=Vector((-sin(t),cos(t),0))
            c=u+v*r*U(.70,1.09)
            hue=min(9,max(1,round(bias+2+el*1.86+U(-1.4,1.88))))
            poly=[];ff=[]
            for f in range(4):
                p=c+v*U(-.08,.32)+w*U(-.28,.28)+Z*U(-.22,.24)
                e=v*U(.21,.48)+Z*U(-.16,.18);h=w*U(.13,.34)+Z*U(-.17,.17)
                l=len(poly)
                poly.extend([tuple(p-e),tuple(p-h),tuple(p+e),tuple(p+h),tuple(p+.095*Z)])
                ff.extend([(l,l+1,l+4),(l+1,l+2,l+4),(l+2,l+3,l+4),(l+3,l,l+4)])
            if not detail:b.add(leaves[hue],poly,ff)
        if not detail:continue
        # Tapered branchlets carrying sprays of small folded leaves. A matte,
        # two-tone underside softens the skyline at the bridge abutment.
        for i in range(103):
            t=i*2.39996+R(-.32,.32)
            el=R(-.74,1.41)
            v=Vector((cos(t)*cos(el),sin(t)*cos(el),sin(el)))
            w=Vector((-sin(t),cos(t),0))
            axis=w.cross(v)
            root=u+v*r*R(.25,.54)
            far=u+v*r*R(.65,1.23)+Z*R(-.07,.18)
            b.tube(trunk,root,far,.014,4,.004)
            hue=min(9,max(1,round(bias+2+el*2.25+R(-1.82,1.7))))
            poly=[];ff=[]
            for m in range(13):
                alpha=2.4*m+.5
                hv=w*cos(alpha)+axis*sin(alpha)
                direction=(hv*R(.55,.94)+v*R(.13,.83)+Z*R(-.51,.22)).normalized()
                side=direction.cross(Z+v*.24).normalized()
                p=root.lerp(far,.29+.71*m/12)
                e=direction*R(.16,.34)
                h=side*R(.041,.106)
                bend=Z*R(.013,.058)
                center=p+e*.47
                off=len(poly)
                poly.extend((tuple(p),tuple(center+h),tuple(p+e-bend),
                             tuple(center-h),tuple(center+bend*.47)))
                ff.extend([(off,off+1,off+4),(off+1,off+2,off+4),
                           (off+2,off+3,off+4),(off+3,off,off+4)])
            b.add(leaves[hue],poly,ff)
    if young:
        b.v=[(.76*x,.74*y,.84*z+1.11 if z>0 else z) for x,y,z in b.v]
        for i,v in enumerate(b.ids):
            if v>=1:b.ids[i]=min(len(b.ms)-1,v+2)
        # Vary the crown colour without changing material index order.
        b.ms={mat('分隔岛树冠 · '+str(i),c,.82) if i else m:i
              for i,(m,c) in enumerate(zip(b.ms,['493e23','364322','454f1e','516324','606d26','4d5a29',
                                                     '747d31','6f7a34','425223','748138','5a6c2b']))}
    me=bpy.data.meshes.new('林木原型 %d'%k);me.from_pydata(b.v,[],b.f)
    for m in b.ms:me.materials.append(m)
    me.polygons.foreach_set('material_index',b.ids);me.update()
    o=bpy.data.objects.new('常绿阔叶 · 原型 %d'%k,me)
    return o
def scatter(gid,positions,variant,tag):
    if not positions:return
    points=bpy.data.meshes.new('布点 '+tag)
    points.from_pydata([tuple(v[:3]) for v in positions],[],[])
    a=points.attributes.new('size','FLOAT','POINT');a.data.foreach_set('value',[v[3] for v in positions])
    a=points.attributes.new('yaw','FLOAT','POINT');a.data.foreach_set('value',[U(0,6.28) for v in positions]);points.update()
    obj=bpy.data.objects.new(tag+' · %s 株'%len(positions),points)
    coll('11 植被与绿化/冠层实例').objects.link(obj)
    obj['count']=len(positions);obj['version']='Madao'
    tree=bpy.data.node_groups.new(tag+' · 枝叶分布','GeometryNodeTree')
    for where in ['INPUT','OUTPUT']:tree.interface.new_socket(name='Geometry',in_out=where,socket_type='NodeSocketGeometry')
    def node(t,x,y):
        n=tree.nodes.new(t);n.location=(x,y);return n
    f=node('NodeGroupInput',-550,212);g=node('NodeGroupOutput',408,118);link=tree.links.new
    info=node('GeometryNodeObjectInfo',-455,0);info.inputs['Object'].default_value=variant
    info.inputs['As Instance'].default_value=True
    inst=node('GeometryNodeInstanceOnPoints',91,200)
    link(info.outputs['Geometry'],inst.inputs['Instance'])
    link(f.outputs['Geometry'],inst.inputs['Points'])
    for i,name in enumerate(['size','yaw']):
        a=node('GeometryNodeInputNamedAttribute',-565+242*i,-254);a.data_type='FLOAT';a.inputs['Name'].default_value=name
        if not i:link(a.outputs['Attribute'],inst.inputs['Scale'])
        else:
            c=node('ShaderNodeCombineXYZ',-92,-225);link(a.outputs['Attribute'],c.inputs['Z']);link(c.outputs['Vector'],inst.inputs['Rotation'])
    link(inst.outputs['Instances'],g.inputs['Geometry'])
    mod=obj.modifiers.new('林冠实例','NODES');mod.node_group=tree
    return obj
def woodland(cut,ground):
    from valley import axis,smooth,clear_route,limit_cut,drain_stations,drain_x,surface_z
    ground=surface_z
    crops=[[] for _ in range(6)]
    # Overlapping elliptical sampling domains. No fixed rectangle separates
    # close and distant trees. Test the bank relative to the actual canal bend.
    def stand(x,y,mode):
        if not (-3130<x<3350 and -2910<y<2910):return
        centre=axis(x)
        s=1 if y>centre else -1
        d=abs(y-centre)-cut(x,s)[0]
        if d<33:return
        if not clear_route(x,y,s,8):return
        q=hypot((x+180)/1520,y/970)
        # Patches of open ground, dark hollows and wider upland crowns.
        edge=(13*sin(.026*x+.013*y)+8*cos(.042*y-.011*x)+6*sin(.073*x+.025*y))
        setback=max(40,limit_cut(x,s)*.92+edge)
        if d<setback:return
        if mode==0:
            density=1-smooth((q-.66)/.58)
        else:
            density=(.23+.77*smooth((q-.53)/.66))*(1-smooth((q-1.46)/.79))
        density*=smooth((d-setback+9.)/27.)
        stand_type=.27*sin(.013*x-.022*y)+.19*sin(.038*x+.017*y)+.14*cos(.024*x+.065*y)
        if U(0,1)>density*min(.99,.825+stand_type):return
        # Gradual woodland fringe around the built plots. The constructed
        # clearances themselves remain hard exclusions even on steep banks.
        if s>0 and -550<x<720 and 213<y<650:
            if not clear_route(x,y,s,U(9.,38.)):return
            if x<10 and x>-110 and 216<y<400 and U(0,1)<.23:return
        z=ground(x,y)
        if d<140 and z < (66.78 if x<-204 else 39.45):return
        hue=.92*sin(x*.021+y*.028)+.61*cos(x*.053-y*.015)
        c=min(5,max(0,int(2.58+hue+U(-2.16,2.56))))
        u=smooth((d-setback)/68.)
        size=(.65+u*.49+smooth((q-.53)/1.18)*.46)*U(.79,1.45)
        if mode==1:size*=1.22
        crops[c].append((x,y,z-.43-.34*q,size))
    # Small groups instead of a square tiling or independent isolated dots.
    # Secondary trees counter the overly even, orchard-like spacing.
    for n,rx,ry,count in ((0,1950,1250,125000),(1,3200,2050,84500)):
        for _ in range(count):
            a=U(0,2*pi);r=sqrt(U(0,1))
            x=-180+rx*r*cos(a);y=ry*r*sin(a)
            stand(x,y,n)
    # Low forest and field margins on the hills past the 260 m arch.
    # Set back from both bank toes, keeping the bend continuous from the road.
    for i in range(22900):
        x=U(1580,4900)
        y=axis(x)+rng.choice((-1,1))*U(0,693.)
        s=1 if y>axis(x) else -1
        if abs(y-axis(x))<cut(x,s)[0]+U(38.,98.):continue
        if not clear_route(x,y,s,14) or ground(x,y)<42:continue
        if cos(y*.023+x*.012)+sin(.02*x-y*.014)<-.61:continue
        crops[rng.choice((0,1,3))].append((x,y,ground(x,y)-.88,U(1.25,2.18)))
    for s in (-1,1):
        # No procession of mature roadside trees is visible in the trial
        # navigation or December overview. Leave the marked toe and crest
        # clear. Irregular scrub stands only beyond the two engineered heads.
        for x0 in ((-1050,-945,710,923) if s<0 else (-990,-848,662,843)):
            for _ in range(9):
                x=x0+U(-13,13)
                y=axis(x)+s*(cut(x,s)[0]+U(9.25,10.4))
                if not clear_route(x,y,s,2.4):continue
                crops[1].append((x,y,ground(x,y)-.16,U(.087,.218)))
        # Low shrubs fill groups of adjacent slope cells without obscuring
        # drainage centre lines. Eroded blocks deliberately remain open.
        for i in range(13320):
            x=U(-1100,1030);d=U(13,136)
            if any(abs(x-v)<29 and abs(x-drain_x(v,s,d))<1.2 for v in drain_stations(s)):continue
            if s>0 and 195<x<465 and d<26:continue
            if (d-11)%21>15.5 or (d-11)%21<1.7:continue
            if d>limit_cut(x,s)+8:continue
            y=axis(x)+s*(cut(x,s)[0]+d)
            if not clear_route(x,y,s,3.):continue
            if sin(x*.049+y*.076)+cos(y*.125+x*.015)+.42*cos(x*.14-y*.055)<.07:continue
            crops[rng.choice((1,4,4,5))].append((x,y,ground(x,y)-.18,U(.051,.148)))
        # Upstream banks planted inside the curved apron and guide walls.
        if s>0:
            for i in range(327):
                q=U(10,165)
                xx=-204-q
                inner=57+q*29/177
                outer=86.05+80.86*(1-(q/177)**2.23)**.72
                f=U(.069,.91)
                y=inner+(outer-inner)*f
                if f<.43 or (f<.63 and .59*sin(q*.15-y*.12)+.35*cos(q*.162+y*.22)<.48):continue
                if q<32 and y>151:continue
                h=66.736+(62.79-66.736)*f
                crops[rng.choice((3,4,5))].append((xx,y,h-.18,U(.22,.53)))
            continue
        for i in range(123):
            x=U(-339,-226);q=-204-x
            y=s*(60.4+q*.164+U(3.2,15.2))
            if q<26:continue
            crops[5].append((x,y,66.55,U(.13,.26)))
    # Regular rows of staked saplings along the upper training wall.
    b=batch('11 植被与绿化','上游主导航墙 · 树木支撑')
    upper=[]
    for s in (-1,1):
        for i in range(18):
            q=14+8.47*i
            if s<0 and i<1:continue
            x=-204-q
            inner=57+q*29/177
            outer=86.05+80.86*(1.-(q/177)**2.23)**.72
            for j in range(2 if s>0 and q<145 else 1):
                r=4.35+j*10.15+U(-.32,.32)
                y=s*(inner+r)
                h=66.736-(3.946*r/(outer-inner) if s>0 else 0.)
                upper.append((x,y,h-.08,U(.36,.52)))
                for k in range(3):
                    a=2*pi*k/3
                    b.tube(trunk,(x+.71*cos(a),y+.71*sin(a),h-.21),(x+.08*cos(a),y+.08*sin(a),h+1.36),.03,6)
                b.tube(dark,(x,y,h+1.28),(x,y,h+1.39),.121,8)
    scatter(7,upper,broadleaf(3,True),'上游引航道 · 护坡幼树')
    from tailwater import trees
    scatter(6,[(x,y,39.95,h) for x,y,h in trees()],broadleaf(5,True),'分隔岛 · 幼树')
    for i,points in enumerate(crops):scatter(i,points,broadleaf(i),'常绿阔叶 %d'%(i+1))
    print('Forest points:',sum(len(c) for c in crops))

