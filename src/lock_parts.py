"""Detail geometry for the lock. X points downstream. Section sizes not printed on
the paper are graphical estimates from fig. 2, not fabrication dimensions."""
from palette import *


def conduits(P, path, L, s, B, sec, stage=None):
    """Chamfered longitudinal voids. The transverse collector behind the cut
    face illustrates continuity, not the actual valve sequencing or station."""
    b=batch(path,'底板及闸底纵支廊道',.025)
    def prism(g,pts,x1=-L,x2=L,material=conc):
        g.yz(material,[(s*y,h) for y,h in pts],x1,x2)
    def slab(g,a,c,h,k,mat=conc):
        # Only reserve the exposed 0.65 m wall leaf. The submerged profile and
        # the independent cutaway retain all original coordinates.
        if stage is not None and g is B and c==20 and k>stage+.016 and h<66.18:
            if h<stage+.016: g.block(mat,-L,L,s*a,s*c,h,stage+.016)
            h=max(h,stage+.016)
            c=19.35
        g.block(mat,-L,L,s*a,s*c,h,k)
    # Fig. 2 pool risers and walls. Underside at 8.00 and 36.55 after
    # Wang et al., 2026, fig. 1. The support batter is adapted to this section.
    prism(b,[(54,8),(59.1,8),(75.5,36.55),(84,36.55),
             (84,38.55),(60,38.55),(60,59.6),(62,63.5),
             (62,66.8),(54,66.8)] + ([] if stage is None else
             [(54,66.18),(54.65,66.18),(54.65,stage+.016),(54,stage+.016)]))
    slab(b,84,114.5,36.55,38.55)
    def web(g,a,c,h0,h1,intervals,low,high):
        # Void between successive walls extends across the chamber.
        if low>h0: slab(g,a,c,h0,low)
        if high<h1: slab(g,a,c,high,h1)
        first=-L
        for centre,width in intervals:
            g.block(conc,first,centre-width/2,s*a,s*c,low,high)
            first=centre+width/2
        g.block(conc,first,L,s*a,s*c,low,high)
    def toes(g,a,c,h,corner=.27):
        for q,d in ((a,1),(c,-1)):
            prism(g,[(q,h),(q+d*corner,h),(q,h+corner)])
    # The two 6.6 m wide main conduits in each half of the central pier
    # are visually separated from the dry service shafts above them.
    slab(B,0,20,8,13,deep)
    slab(B,0,.72,13,57.92)
    for a,c in ((7.32,8.98),(15.58,20)):
        web(B,a,c,13,23.1,[(0,6)],13,21)
    for a,c in ((.72,7.32),(8.98,15.58)):
        slab(B,a,c,22.5,23.1)
        toes(B,a,c,13)
    for a,c in ((7.32,8.98),(15.58,20)): slab(B,a,c,23.1,57.92)
    for a,c in ((.72,7.32),(8.98,15.58)):
        for h in (24.7,56.65):
            slab(B,a,c,h,h+.19,deep)
        cab=batch(P,'闸墙竖井检修平台与爬梯')
        for dx in (-.4,.4):
            cab.box(zinc,(L-2+dx,s*(a+.38),40.79),(.10,.09,31.6))
        for j in range(81):
            cab.box(zinc,(L-2,s*(a+.38),25.1+.389*j),(.89,.079,.067))
        for h in (25.,40.,56.4):
            cab.box(strut,(L-2,s*(a+.68),h), (1.9,1.36,.2))
    slab(B,0,20,57.92,58.57)
    for a,c in ((0,.63),(7.64,8.61),(15.64,20)): slab(B,a,c,58.57,66.18)
    for a,c in ((.63,7.64),(8.61,15.64)): slab(B,a,c,62.09,62.51,deep)
    slab(B,0,20,66.18,66.8)
    # Xia et al. 2026, table 1: one 6 x 9.5 longitudinal branch;
    # outlets on both quarter-width lines, each 5 x 5.5.
    slab(b,20,54,8,13,deep)
    web(b,20,26,13,22.5,[(0,6)],13,17)
    # The central low feeder passes below a short diaphragm at x=0.
    # Four groups divide each of the paired lateral outlets.
    cross=[(0,4.5)] if sec else [(-70.5,5.4),(70.5,5.4)]
    for a,c in ((26,31),(43,48)):
        if a==26:
            web(b,a,c,13,17,[(0,6)],13,17)
        else:
            slab(b,a,c,13,17)
        toes(b,a,c,17)
    # Keep the centre feeder and the two flanking collectors connected
    # only at the illustrated bifurcation stations. Position is estimated.
    if sec:
        web(b,31,34,13,22.5,[(0,6)],13,21.2)
    else:
        web(b,31,34,13,17,[(0,6)],13,17)
        web(b,31,34,17,22.5,cross,17,21.7)
    web(b,40,43,13,22.5,cross,17,21.7)
    slab(b,48,54,13,22.5)
    toes(b,34,40,13)
    for a,c in ((20,26),(31,43),(48,54)):
        slab(b,a,c,22.5,25)
    # 4 zones x 12 slots x 2 branches per chamber. Centres along X
    # are diagrammatic. Slots are real apertures in the cover slab.
    cap=batch(path,'四区段出水孔与消能盖板',.024)
    for c in (28.5,45.5):
        starts=(-105.75,-35.25,35.25,105.75)
        xx=[u+(i-5.5)*4.5 for u in starts for i in range(12)]
        if sec:
            # A representative slice through one bank of openings.
            xx=[(i-3.5)*4.5 for i in range(8)]
        start=-L
        for x in xx:
            b.block(conc,start,x-.11,s*(c-2.5),s*(c+2.5),22.5,25.)
            start=x+.11
        b.block(conc,start,L,s*(c-2.5),s*(c+2.5),22.5,25.)
        # Each slot has its own transverse cover. Plate and skirt levels
        # follow the paper, the footprint follows the close-up in CCTV-6.
        from cycle_model import Part,cover,HEX,ICE
        tile=Part(3,'支孔盖板')
        for x in xx:cover(tile,x,s*c)
        for mat,keep in ((conc,True),(deep,False)):
            ids={};verts=[];faces=[]
            for face,col in zip(tile.f,tile.c):
                if (col==HEX(ICE))!=keep:continue
                for i in face:
                    if i not in ids:ids[i]=len(verts);verts.append(tile.v[i])
                faces.append(tuple(ids[i] for i in face))
            cap.add(mat,verts,faces)
    for yy,sg in ((20,1),(54,-1)):
        prism(b,[(yy,25),(yy+sg,25),(yy,26.8)])
    if sec:
        # Colour coding for five cross sections, no assumed free surface. Each polygon
        # has a chamfered lower edge matching its concrete trough.
        tint=batch(path,'过水廊道 · 断面着色')
        for a,c,h in ((.72,7.32,13),(8.98,15.58,13),
                      (26,31,17),(34,40,13),(43,48,17)):
            prism(tint,[(a,h+.27),(a+.27,h),(c-.27,h),(c,h+.27),(c,22.50),(a,22.50)],L-.39,L-.035,cutwater)



def frame_heights(z0,z1):
    """gates_madao.png, left leaf, x=513: top-down beam centres near
    y=217,255,293,338,379,417,450,484,514,544,569,594,618. Fractions
    below allow for perspective. The tall lower gate is a different design.
    """
    frac=((0,.064,.13,.20,.275,.35,.432,.514,.607,.706,.816,.91,1)
          if z0>40 else tuple(j/18 for j in range(19)))
    return tuple(z0+.21+(z1-z0-.42)*f for f in frac)


def gate_detail(path,t,pt,L,z0,z1,heights,bays):
    """Downstream frame, bolted gussets, lifting lugs and supported gangway."""
    nr=len(heights)-1
    g=batch(path,'门叶节点与装配板 · '+str(t),.013)
    a=batch(path,'销轴与高强螺栓 · '+str(t))
    uframe=batch(path,'检修走道桁架 · '+str(t),.015)
    def pin(u,v,z,r=.058):
        a.tube(dark,pt(u,v,z),pt(u,v+.028,z),r*1.34,8)
        a.tube(zinc,pt(u,v+.028,z),pt(u,v+.10,z),r,6)
    for frac in bays[1:-1]:
        u=.16+(L-.32)*frac
        for j in range(nr+1):
            h=heights[j]
            # Sloped haunches soften each recessed opening on the back face.
            for d in (-1,1):
                if j!=nr:
                    g.beam(strut,pt(u+d*.105,.79,h+.38),pt(u+d*.42,.79,h+.115),.35,.13)
            if z0<40 and j%3==0:
                g.beam(grille,pt(u-.21,1.104,h),pt(u+.21,1.104,h),.062,.39)
                for d in (-1,1):
                    pin(u+d*.126,1.134,h,.052)
    for h in (() if z0>40 else [z0+.86,(z0+z1)/2,z1-.86]):
        for u in (1.4,L-1.4):
            g.beam(steel,pt(u-.93,1.16,h),pt(u+.93,1.16,h),.24,1.19)
            g.beam(grille,pt(u-.96,1.35,h),pt(u+.96,1.35,h),.15,1.13)
            for d in (-1,1):
                for k in range(6): pin(u-.72+.29*k,1.425,h+d*.392,.072)
    # Truss supports run down to the cap beam and follow each gate leaf.
    for v in (-.84,.84):
        uframe.beam(steel,pt(.12,v,z1+.10),pt(L-.44,v,z1+.10),.17,.19)
        uframe.beam(grille,pt(.12,v,66.47),pt(L-.44,v,66.47),.21,.22)
        for i in range(10):
            x1=.12+i*(L-.56)/10; x2=.12+(i+1)*(L-.56)/10
            uframe.beam(zinc,pt(x1,v,z1+.16),pt(x1,v,66.4),.115,.115)
            uframe.beam(grille,pt(x1,v,66.4 if i%2 else z1+.15),
                        pt(x2,v,z1+.15 if i%2 else 66.4),.13,.125)
            if i%2==0:
                uframe.beam(grille,pt(x1,-.82,66.47),pt(x1,.82,66.47),.145,.18)
        uframe.beam(gold,pt(.16,v,66.73),pt(L-.5,v,66.73),.074,.16)
    for i in range(1,14):
        u=.11+i*(L-.75)/14
        a.beam(steel,pt(u,-.82,66.70),pt(u,.82,66.70),.032,.018)
    for u in (3.15,L-3.15):
        g.beam(steel,pt(u-.48,0,65.2),pt(u+.48,0,65.2),.92,.19)
        for v in (-.19,.19):
            g.beam(gold,pt(u-.24,v,65.46),pt(u+.24,v,65.46),.116,.55)
        a.tube(steel,pt(u,-.39,65.54),pt(u,.39,65.54),.13,10)

def chamber_face(path,y,t,stage,L):
    """Visible facing only. The concealed part, section and deck datum stay intact.

    The chamber photograph shows a broad concrete band, dark coping, flush
    vertical runners, ladder recesses and deep mooring wells. Their local
    dimensions and module pitch are illustrative. Positive local depth points
    away from the water into the wall.
    """
    wall=batch(path,'消落带、施工缝及壁龛')
    metal=batch(path,'浮式系船柱与检修梯')
    rail=batch(path,'闸墙 · 镶嵌护舷与轨道')
    def v(d): return y-t*d
    def cell(b,paint,x0,x1,d0,d1,h0,h1):
        b.block(paint,x0,x1,v(d0),v(d1),h0,h1)
    # Inset interior is behind the original wall face, not projected into
    # the 34 m lock opening. Solid cap spans the service openings.
    bottom=stage+.016
    top=66.18
    cell(wall,light,-L,L,-.083,.60,66.80,66.98)
    for h0,h1,m in ((25,34,deep),(34,37,wet),(37,bottom,wet)):
        cell(wall,m,-L,L,-.043,0,h0,h1)
    cell(wall,deep,-L,L,-.026,0,top,66.796)
    openings=[]
    for i in range(17):
        x=16.5*(i-8)
        openings.append((x-.74,x+.74,'well'))
        if i%3==0: openings.append((x+1.49,x+2.51,'ladder'))
        if i!=16: openings.append((x+8.04,x+8.46,'runner'))

    def panel_segment(lo,hi):
        if hi<=lo: return
        # Chamfered reveals along both jambs of each rectangular recess.
        corners=[(lo,v(.65)),(lo,v(.085)),(lo+.068,v(0)),
                 (hi-.068,v(0)),(hi,v(.085)),(hi,v(.65))]
        for z0,z1,m in ((bottom,min(41.6,top),wet),(41.6,59.95,conc),
                        (59.95,65.92,deep),(65.92,top,strut)):
            h=max(bottom,z0)
            if z1>h+.001: wall.xy(m,corners,h,z1)
        cell(wall,grille,lo+.05,hi-.05,-.019,0,65.90,65.98)
        if hi-lo>3:
            # Offset the contraction joint from the guide shoes.
            q=(lo+hi)/2
            cell(wall,joint,q-.017,q+.017,-.009,0,bottom,65.89)
            for h in (60.12,65.72):
                cell(rail,grille,q-.055,q+.055,-.023,-.009,h,h+.094)
    lo=-L
    for x0,x1,kind in sorted(openings):
        panel_segment(lo,x0)
        u=(x0+x1)/2
        lo=x1
        cell(wall,black,x0,x1,.628,.65,bottom,top)
        # Cover the shoulder inside the guide well with a recessed water surface.
        cell(wall,aqua,x0+.002,x1-.002,0,.627,stage-.01,bottom+.004)
        if kind=='runner':
            # Recessed steel shoe, resilient fender and expansion breaks.
            cell(rail,strut,x0+.012,x1-.012,.14,.625,bottom,top)
            count=max(1,round((top-bottom)/5.4))
            for i in range(count):
                h=bottom+i*(top-bottom)/count
                k=h+(top-bottom)/count-.037
                cell(rail,dark,x0+.086,x1-.086,-.044,.14,h,k)
                for sign in (-1,1):
                    a=u+sign*.167
                    cell(rail,grille,a-.033,a+.033,.019,.14,h,k)
            continue
        if kind=='ladder':
            # Recess the ladder and its cleats so a hull cannot catch them.
            for j in (-1,1):
                a=u+.301*j
                cell(metal,zinc,a-.032,a+.032,.13,.201,bottom,top)
                for i in range(int((top-bottom)/2.4)+1):
                    h=bottom+.027+i*2.4
                    if h+.08<top:cell(metal,steel,a-.059,a+.059,.201,.628,h,h+.08)
            for i in range(int((top-bottom-.12)/.325)):
                h=top-.22-.325*i
                cell(metal,zinc,u-.27,u+.27,.14,.19,h-.026,h+.026)
            cell(metal,deep,x0,x1,.21,.628,top-.14,top)
            continue
        # Mooring well. C-shaped rails fixed to the jamb, wheels and a
        # two-level mooring carriage at the selected lock water stage.
        for j in (-1,1):
            a=u+.606*j
            cell(rail,steel,a-.084,a+.084,.235,.621,bottom,top)
            cell(rail,grille,a-.104,a+.104,.094,.235,bottom,top)
            cell(rail,zinc,a-.045,a+.045,.059,.094,bottom,top)
            for k in range(int((top-bottom-.1)/2.92)+1):
                h=bottom+.066+2.92*k
                cell(rail,steel,a-.12,a+.12,.017,.059,h-.057,h+.057)
            for h in (stage+.36,stage+2.70):
                metal.tube(grille,(u+.417*j,v(.31),h),
                           (u+.563*j,v(.31),h),.159,8)
        cell(metal,steel,u-.433,u+.433,.158,.58,bottom,stage+3.02)
        for h in (stage+1.27,stage+2.70):
            cell(metal,strut,u-.46,u+.46,.002,.158,h-.303,h+.305)
            cell(metal,steel,u-.27,u+.27,-.211,.002,h-.113,h+.12)
            metal.tube(gold,(u,v(-.174),h-.124),(u,v(-.174),h+.136),.132,24)
            metal.tube(gold,(u-.358,v(-.174),h+.133),(u+.358,v(-.174),h+.133),.091,24)
            for side in (-1,1):
                # Steel backing plate, fasteners and flared ends of the horn.
                metal.tube(gold,(u+.318*side,v(-.174),h+.133),(u+.365*side,v(-.174),h+.133),.091,24,.115)
                metal.tube(gold,(u+.365*side,v(-.174),h+.133),(u+.387*side,v(-.174),h+.133),.115,24,.104)
                metal.tube(strut,(u+.198*side,v(-.174),h-.083),(u+.118*side,v(-.174),h+.082),.038,10)
                for level in (-1,1):
                    x=u+side*.359;zz=h+level*.197
                    metal.tube(dark,(x,v(.01),zz),(x,v(-.017),zz),.046,12)
                    metal.tube(zinc,(x,v(-.017),zz),(x,v(-.05),zz),.032,6)
        # The existing numbered sign mesh remains at local depth -0.268.
        cell(metal,strut,u-.575,u+.575,-.186,.057,64.836,65.864)
        cell(metal,panel,u-.515,u+.515,-.25,-.186,64.89,65.81)
        cell(metal,grille,u-.615,u+.615,.098,.597,66.032,66.16)
        cell(metal,steel,u-.739,u+.739,-.02,.65,66.977,67.016)
        for j in (-1,1):
            a=u+.415*j
            cell(metal,zinc,a-.111,a+.111,.35,.41,67.016,67.043)
    panel_segment(lo,L)

def operating_gear(path,t,pt,L,z0,z1,heights,bays,axis_y,x):
    """Local reconstruction from gates_madao.png, downstream view.
    Stiffener radii and sizes of the pin seats, clamps and joints are estimates.
    """
    nr=len(heights)-1
    rim=batch(path,'角隅补板与翼缘 · '+str(t))
    ties=batch(path,'斜拉杆压板与接头 · '+str(t))
    walk=batch(path,'检修桥面、栏杆与托架 · '+str(t))
    axle=batch(path,'顶枢座与端轴 · '+str(t))
    # Clip the four corners of the downstream frame openings. The flat
    # run-outs taper to the principal webs and repeat on both gate leaves.
    for frac in bays[1:-1]:
        u=.16+(L-.32)*frac
        for j in range(nr):
            a,b=heights[j:j+2]
            for h,k in ((a,1),(b,-1)):
                for d in (1,-1):
                    # Each corner is a single closed, shallow plate.
                    idx=j if k==1 else j+1
                    margin=.099 if z0>40 and 4<=idx<nr else .16
                    corners=[(u+d*p,h+k*(q+margin)) for p,q in
                             ((.145,0),(.328,0),(.201,.067),(.145,.201))]
                    rim.profile(grille,[pt(i,.968,v) for i,v in corners],
                                pt(u,1.028,h)-pt(u,.968,h))
    # The deep bays have narrow lightening holes in their rear webs. Form
    # their rounded ends from the web profiles so they admit light sideways.
    for p1,p2 in zip(bays,bays[1:]):
        if p2-p1 < .1: continue
        for frac in (.32,.68):
            u=.16+(L-.32)*(p1+frac*(p2-p1))
            for j in range(nr):
                h0=heights[j]+.085
                h1=heights[j+1]-.085
                if h1<34.7:
                    rim.beam(strut,pt(u,-.795,(h1+h0)*.5),pt(u,.26,(h1+h0)*.5),.068,h1-h0)
                    continue
                # Two individually closed cheeks bound the slot. Split at
                # its axis so the curved top and bottom remain contiguous.
                for side in (-1,1):
                    y0=-.247
                    outer=-.795 if side<0 else .35
                    edge=[(outer,h0),(outer,h1),(y0,h1),(y0,h1-.16)]
                    for k in (1,2,3):
                        theta=k*pi/6
                        edge.append((y0+side*.202*sin(theta),h1-.362+.202*cos(theta)))
                    for k in (3,2,1,0):
                        theta=k*pi/6
                        edge.append((y0+side*.202*sin(theta),h0+.362-.202*cos(theta)))
                    edge.append((y0,h0))
                    rim.profile(strut,[pt(u-.037,v,h) for v,h in edge],pt(u+.037,0,h0)-pt(u-.037,0,h0))
    # Each of the three diagonal bars ends in a raked clamp, not a flat
    # horizontal cap. Pairs of shoe bolts pass through a separate cheek.
    levels=[] if z0>40 else [z0+.70,(z0+z1)/2,z1-.8]
    if z0>40:
        # The anchorage centre sits inboard of the two narrow end bays.
        # End saddles and rod positions share the same local reference.
        f=batch(path,'加劲肋与背拉杆 · '+str(t),.024)
        inset=2.94
        for k in (-1,1):
            lo=z0+1.02
            hi=z1-.94
            start=lo if k>0 else hi
            span=L-2*inset
            length=hypot(span,hi-lo)
            du=span/length
            dh=(hi-lo)*k/length
            v=1.192 if k>0 else 1.401
            def point(a,b,d=0):
                return pt(inset+a*du-b*dh,v+d,start+a*dh+b*du)
            for gap in (-.337,0,.337):
                f.beam(grille,point(0,gap),point(length,gap),.132,.171)
            # Recessed rectangular end pads visible behind each raked saddle.
            for w,sign in ((0,1),(length,-1)):
                h=start+w*dh
                u=inset+w*du
                ties.beam(grille,pt(u-1.16,1.064,h),pt(u+1.16,1.064,h),.086,1.72)
                seat=(1.075-v)*.5
                ties.beam(strut,point(w,-.65,seat),point(w,.65,seat),v-1.075,.364)
                ties.beam(grille,point(w,-.621,.106),point(w,.621,.106),.175,.278)
                for gap in (-.337,0,.337):
                    ties.tube(steel,point(w+sign*.09,gap),point(w-sign*.31,gap),.106,10)
                    ties.tube(zinc,point(w-sign*.27,gap),point(w-sign*.36,gap),.13,6)
                    ties.tube(grille,point(w-sign*.36,gap),point(w-sign*.417,gap),.085,8)
        # Only a small central connection is apparent at the crossing.
        h=(lo+hi)/2
        ties.beam(grille,pt(L/2-.79,1.102,h),pt(L/2+.79,1.102,h),.12,.23)
    for low,high in zip(levels,levels[1:]):
        for end in (-1,1):
            for lower in (True,False):
                u=1.45 if end<0 else L-1.45
                h=low if lower else high
                v=1.55
                slope=end*(1 if lower else -1)
                # Use a local direction normal to the diagonal in elevation.
                def loc(a,b,d):
                    return pt(u+a*.762-end*b*.647,v+d,
                              h+slope*a*.647+(1 if lower else -1)*b*.762)
                ties.beam(grille,loc(-.9,.12,.0),loc(.9,.12,.0),.15,.41)
                ties.beam(steel,loc(-.95,.4,-.07),loc(.95,.4,-.07),.22,.15)
                for a in (-.58,0,.58):
                    ties.tube(steel,loc(a,-.33,0),loc(a,.14,0),.116,9)
                    ties.tube(zinc,loc(a,-.29,0),loc(a,-.16,0),.162,6)
                    ties.tube(dark,loc(a,.11,.058),loc(a,.11,.103),.098,9)
                    ties.tube(zinc,loc(a,.11,.103),loc(a,.11,.16),.069,6)
        # Keep the diagonal bundles strapped to one another at mid-depth.
        for n in (-1,1):
            c=(low+high)*.5
            u=.5*L+n*2.3
            k=2.3*(high-low)/(L-2.90)
            for dy in (-1,1):
                h=c+n*dy*k
                v=1.35 if dy==1 else 1.53
                a=pt(u-.51,v,h+.37*dy)
                b=pt(u+.51,v,h-.37*dy)
                ties.beam(grille,a,b,.066,.173)
                for w in (.17,.83):
                    at=a.lerp(b,w)
                    ties.tube(zinc,at,at+(pt(u,.131,h)-pt(u,0,h)),.048,6)
    # The bent handrails sit above the deck. The pivot end is left open
    # for the hydraulic linkage and the landing is clear above the ladder.
    for v in (-.895,.895):
        start=3.39 if v>0 else .66
        stop=L-(.81 if v>0 and t==1 and z0>40 else .12)
        for h,r in ((67.08,.019),(67.46,.019),(67.86,.038)):
            walk.tube(zinc,pt(start,v,h),pt(stop,v,h),r,8)
        for i in range(13):
            u=start+(stop-start)*i/12
            walk.beam(steel,pt(u,v,66.71),pt(u,v,67.875),.064,.061)
            walk.beam(grille,pt(u-.067,v,66.72),pt(u+.067,v,66.72),.139,.052)
    # Paired low cable runs, support brackets and tread cover seams.
    for h in (65.54,65.74):
        walk.tube(steel,pt(.71,-.69,h),pt(L-.42,-.69,h),.044,7)
    for i in range(10):
        u=.12+i*(L-.56)/10
        walk.beam(grille,pt(u,-.86,65.61),pt(u,-.55,65.61),.086,.088)
        for v in (-.735,.735):
            walk.beam(zinc,pt(u-.16,v,66.706),pt(u+.16,v,66.706),.11,.022)
        # Rectangular end plates bolted at the base of the truss.
        walk.beam(steel,pt(u-.15,.947,65.29),pt(u+.15,.947,65.29),.059,.31)
        for dh in (-.076,.076):
            walk.tube(zinc,pt(u,.98,65.29+dh),pt(u,1.026,65.29+dh),.046,6)
    # Single flight immediately beside the mitre. Both rails on one leaf.
    # The jamb-side flight sits just inboard of the recess.
    for u in ((.53,L-(.31 if z0>40 else .396)) if t==1 else (.53,)):
        reach=1.46 if z0>40 else 1.83
        landing=z0>40 and u>L/2
        rail_top=66.89 if landing else 66.49
        for j in (-1,1):
            side=u+.225*j
            walk.beam(zinc,pt(side,reach,z0+.24),pt(side,reach,rail_top),.054)
            if landing:
                walk.beam(zinc,pt(side,reach,rail_top),pt(side,.856,rail_top),.054)
                walk.beam(zinc,pt(side,.856,rail_top),pt(side,.856,66.67),.054)
        for j in range(int((66.52-z0)/.34)):
            walk.beam(grille,pt(u-.224,reach,z0+.32+j*.34),pt(u+.224,reach,z0+.32+j*.34),.042)
        for i in range(int((66.5-z0)/2.52)+1):
            h=z0+.16+i*2.52
            walk.beam(steel,pt(u,1.037,h),pt(u,reach-.034,h),.081)
            walk.beam(steel,pt(u-.272,reach-.036,h),pt(u+.272,reach-.036,h),.077,.092)
    # Exposed trunnion collar, bolted ring, keeper and wing brackets.
    for low,high,r,paint in ((66.815,66.923,1.014,steel),(66.923,67.017,.891,strut),
                             (67.129,67.21,.576,dark),(67.21,67.28,.46,zinc)):
        axle.tube(paint,pt(0,0,low),pt(0,0,high),r,24)
    for i in range(16):
        theta=(i+.5)*pi/8
        q=pt(.817*cos(theta),.817*sin(theta),67.016)
        axle.tube(steel,q,q+Z*.065,.063,6)
    for d in (-1,1):
        axle.beam(steel,pt(0,d*.51,66.966),pt(-1.37,d*1.26,66.966),.44,.26)
        axle.beam(grille,pt(-1.37,d*1.26,66.96),pt(-2.00,d*1.26,66.96),.67,.32)
        for i in (-1,1):
            p=pt(-1.65+i*.184,d*1.26,67.118)
            axle.tube(zinc,p,p+Z*.092,.108,6)
    # Black-and-white diamond on the striped staff beside the red gauge.
    # Recreate only the visible shapes, without guessing any lettering.
    u=x+5.39; v=axis_y+t*16.946
    low=z1-(5.97 if z0>40 else 5.63)
    for z in (low+.08,low+1.66,low+3.2):
        axle.box(steel,(u,v+t*.028,z),(.098,.035,.071))
    for j in range(10):
        # Diagonal paint bands visible on the wall-mounted staff.
        a=low+.332*j
        b=a+.332
        axle.xz(black if j%2 else ivory,[(u-.066,a-.071),(u+.066,a+.071),
                (u+.066,b+.071),(u-.066,b-.071)],v-t*.032,v+t*.032)
    h=low+3.78
    axle.xz(black,[(u-.506,h),(u,h+.58),(u+.506,h),(u,h-.58)],v-t*.043,v+t*.037)
    for d in (-1,1):
        axle.xz(ivory,[(u-.39,h+d*.068),(u,h+d*.49),(u+.39,h+d*.068)],
                v-t*.051,v-t*.044)
