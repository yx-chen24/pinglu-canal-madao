"""Interpretive settlement on the left bank. All coordinates local, measured in m."""
from palette import *

def settlement(zfunc):
    path = '12 左岸村落 · 示意'
    rng = random.Random(788)
    R, pick = rng.uniform, rng.choice
    sand = mat('村道 · 沾土水泥','AEA58E',.92,0,.54,.025,'857D6A')
    clay = mat('民居 · 陶瓦','A5523E',.77,0,1.17,.037,'723934')
    ochre = mat('民居 · 暖黄墙','DAB883',.86,0,.57,.014,'B19069')
    brick = mat('民居 · 清水砖','BF7653',.84,0,1.34,.028,'8C5B4B')
    blue = mat('民居 · 彩钢','397EA1',.49,.29,.61,.016,'23577E')
    sage = mat('民居 · 褪色雨棚','7D9B97',.51,.23)
    citrus=[[],[],[]]
    roads = batch(path,'村道 · 巷口与两侧路肩')
    base = batch(path,'错台地基 · 宅前铺地')
    walls = batch(path,'民房 · 墙体与门廊')
    caps = batch(path,'瓦面、平屋顶及雨棚')
    win = batch(path,'外窗、阳台与空调')
    mech = batch(path,'水塔、顶层梯间与通风机')
    site = batch(path,'下游管理区 · 办公、车道与院落')

    from valley import surface_z
    def return_face(b,mat0,a,c,depth=1.52):
        a1=(a[0],a[1],min(a[2],surface_z(a[0],a[1]))-depth)
        c1=(c[0],c[1],min(c[2],surface_z(c[0],c[1]))-depth)
        b.add(mat0,[a,c,c1,a1],[(0,1,2),(0,2,3)])
    def end_face(b,mat0,row):
        for a,c in zip(row,row[1:]):
            return_face(b,mat0,a,c)

    def strip(points, width, material, lift=.23, shoulder=.33):
        # Join adjacent lane segments on their bisectors to leave no triangular gaps.
        slices=[]
        for i,((u,v),(a,b)) in enumerate(zip(points,points[1:])):
            dx,dy=a-u,b-v
            n=math.ceil(hypot(dx,dy)/2.2)
            slices.extend([(u+dx*j/n,v+dy*j/n) for j in range(n)])
        slices.append(points[-1])
        rows=[]
        for i,(u,v) in enumerate(slices):
            p=slices[max(0,i-1)];q=slices[min(len(slices)-1,i+1)]
            d=hypot(q[0]-p[0],q[1]-p[1])
            xx,yy=(p[1]-q[1])/d,(q[0]-p[0])/d
            row=[]
            for k in [-width/2-shoulder,-width/2,0,width/2,width/2+shoulder]:
                x,y=u+k*xx,v+k*yy
                rise=lift if abs(k)<=width/2 else lift-.31
                row.append((x,y,surface_z(x,y)+rise))
            rows.append(row)
        end_face(roads,sand,rows[0])
        end_face(roads,sand,rows[-1][::-1])
        for l,r in zip(rows,rows[1:]):
            return_face(roads,sand,l[0],r[0])
            return_face(roads,sand,r[-1],l[-1])
            for k in range(4):
                roads.add(material if k in (1,2) else sand,
                          [l[k],r[k],r[k+1],l[k+1]],[(0,1,2),(2,3,0)])

    strip([(12,326),(36,313),(58,307),(91,310),(113,314),(143,310),
           (158,308),(181,312),(196,313),(205.5,313)],5.9,tarmac,.255,.71)
    for line in [
        [(30,316),(35,337),(52,343),(80,339),(104,338),(130,342),(150,342),(174,336),(188,334)],
        [(79,339),(81,323),(83,310),(77,289),(69,278),(64,269)],
        [(130,342),(134,326),(132,311),(128,292),(119,276)],
        [(174,336),(171,311),(181,290),(172,276)],
        [(32,286),(60,284),(77,289),(108,289),(128,292),(150,285),(181,290),(196,295)],
        [(88,339),(92,352),(108,365),(138,362)],
        [(50,343),(52,358),(49,369)],
        [(109,314),(102,305),(93,289)],
        [(36,313),(37,297),(47,285)]]:
        strip(line,3.32,sand,.196)
    # The service yard has its own short entry and a U-shaped internal drive.
    def artery(points,bridge=False):
        # Surface, verge and markings share the same vertices. Use the bridge
        # tangent and datum at the joint before transitioning back to the terrain.
        samples=[]
        for (ax,ay),(bx,by) in zip(points,points[1:]):
            n=math.ceil(hypot(bx-ax,by-ay)/2.)
            samples.extend((ax+(bx-ax)*i/n,ay+(by-ay)*i/n) for i in range(n))
        samples.append(points[-1])
        previous=None
        for i,(u,v) in enumerate(samples):
            a,b=samples[max(0,i-1)],samples[min(len(samples)-1,i+1)]
            d=hypot(b[0]-a[0],b[1]-a[1])
            nx,ny=(a[1]-b[1])/d,(b[0]-a[0])/d
            if bridge:
                w=3.18+1.57*max(0.,1.-(v-324)/36)
            else:
                w=3.74-.23*min(1,max(0,(u-455)/46))
            def point(k,raise_by=0):
                x,y=u+k*nx,v+k*ny
                h=zfunc(x,y)+.335
                if bridge:
                    mix=min(1,(v-324)/12)
                    h=mix*h+(1-mix)*(70.4965+.0174*(v-324))
                elif u>483:
                    fac=min(1.,(u-483.)/18.)
                    h=(1-fac)*h+fac*(65.785-.05*abs(k)/3.51)
                return x,y,h+raise_by
            section=[point(k,lift) for k,lift in [(-w-.64,-.46),(-w,0),(-w*.55,0),
                     (0,0),(w*.55,0),(w,0),(w+.64,-.46)]]
            if i==0 or i==len(samples)-1:end_face(roads,sand,section)
            if previous:
                return_face(roads,sand,previous[0],section[0])
                return_face(roads,sand,section[-1],previous[-1])
                for j in range(6):
                    roads.add(sand if j in (0,5) else tarmac,
                        [previous[j],section[j],section[j+1],previous[j+1]],[(0,1,2),(2,3,0)])
                if i%4<2 and (i>=3 or bridge):
                    roads.beam(gold,previous[3],section[3],.113,.051)
                for k in (1,5):
                    if i>3 or bridge:roads.beam(ivory,previous[k],section[k],.125,.045)
            previous=section
    artery([(209,324),(209,337),(207,350),(203,358),(196,367),(186,376),(181,385),
            (179,400),(173,414),(172,428),(175,444),(182,457),(193,465),(206,479),
            (212,491),(212,504),(209,513),(204,519),(195,523),(184,523),(177,517),
            (174,507),(175,494),(181,479),(192,465)],True)
    artery([(213.2,313),(228,313),(248,310),(270,305),(289,297),(316,291),
            (341,290),(369,294),(396,297),(425,295),(451,289),(473,290),(493,297),(501,297)])
    for line in [
        [(187,334),(209,335),(226,339),(236,353),(232,368),(216,380),(184,381)],
        [(108,365),(147,363),(171,366),(197,365)],
        [(147,364),(146,379),(135,397),(136,413),(145,429),(143,448),(130,472)],
        [(135,398),(151,400),(178,401),(196,407),(225,404),(245,394)],
        [(111,438),(144,434),(174,437),(199,433),(226,438),(256,433)],
        [(125,482),(149,470),(179,457)],
        [(165,462),(156,489),(153,514),(177,517)],
        [(207,336),(216,381),(216,404),(226,439),(216,460),(204,476)],
        [(211,505),(232,491),(247,475),(258,475)],
        [(273,269),(301,276),(320,290),(340,309),(356,321)],
        [(380,269),(396,297),(418,318),(462,321),(473,290)]]:
        strip(line,3.54,sand,.19)
    strip([(516,301),(565,300),(595,303),(601,315)],5.2,tarmac,.231)

    strip([(510,301),(510,325),(531,330),(581,331),(603,326),(601,315)],3.68,pavement,.20)

    def plant(x,y,r):
        # Small trees sit on the terrace, never on the slope of the cut.
        from valley import surface_z
        if 215<x<500 and y<268:return
        if 213<x<272 and y<283:return  # open sight to the return wall from the bridgehead
        h=surface_z(x,y)
        if abs(h-surface_z(x+1,y+1))>1.24:return
        if abs(h-surface_z(x-1,y-1))>1.24:return
        if any(math.hypot(a-x,b-y)<radius+1.05 for pool in citrus for a,b,_,radius in pool):return
        citrus[int((sin(x*.2+y*.17)+1.)*1.495)].append((x,y,h-.12,.288*r))

    def house(x,y,w,d,theta,stories,face=-1,office=False):
        # Local -Y is always the front. Slight level differences remain visible in plinths.
        a=math.radians(theta)+(pi if face>0 else 0)
        c,s=cos(a),sin(a)
        def pos(u,v,z):
            return (x+c*u-s*v,y+s*u+c*v,z)
        def block(b,m,u,v,z,L,W,H):
            b.box(m,pos(u,v,z),(L,W,H),a)
        def pole(b,m,u,v,z1,z2,r):
            b.tube(m,pos(u,v,z1),pos(u,v,z2),r,10)
        def line(b,m,pt,pt2,w,h=None):
            b.beam(m,pos(*pt),pos(*pt2),w,h)
        def elev(u,v):return zfunc(*pos(u,v,0)[:2])
        l=w/2
        q=d/2
        survey=[elev(u,v) for u in (-l-.4,0,l+.4) for v in (-q-.54,0,q+.54)]
        z=max(survey)+.175
        bottom=min(survey)-.79
        block(base,deep,0,0,(z+bottom)/2,w+1.,d+.99,z-bottom)
        block(base,pavement,0,0,z-.035,w+1.22,d+1.18,.16)
        paving = 4.8 if office else R(2.0,3.34)
        # A short driveway drops towards the natural terrain.
        for i in range(4):
            u1,u2=-l+i*w/4,-l+(i+1)*w/4
            v=-q-paving
            za,zb=elev(u1,v)+.19,elev(u2,v)+.19
            base.add(pavement,[pos(u1,v,za),pos(u2,v,zb),pos(u2,-q-.48,z),pos(u1,-q-.48,z)],
                     [(0,1,2),(0,2,3)])
            if i in (0,3):
                u,ha=(u1,za) if i==0 else (u2,zb)
                base.add(deep,[pos(u,v,ha),pos(u,-q-.48,z),pos(u,-q-.48,bottom),pos(u,v,min(ha,bottom)-.1)],
                         [(0,1,2),(2,3,0)])

        floorh=3.94 if office else R(3.17,3.52)
        top=z+floorh*stories
        glazing=pick([glass,glass,window,roof])
        plaster=ivory if office else pick([ivory,ivory,light,light,conc,ochre,ochre,brick])
        trim=light if plaster in (brick,ochre,conc) else pick([pavement,ivory,deep])
        b=site if office else walls
        block(b,plaster,0,0,(z+top)/2,w,d,top-z)
        block(b,trim,0,0,z+.23,w+.12,d+.12,.46)
        bays=round(w/3.33)
        for k in range(stories):
            h=z+k*floorh
            for t in (-1,1):
                # A terrace or front gallery faces the lane.
                for j in range(bays):
                    u=w*((j+.5)/bays-.5)
                    if j==bays//2 and t<0 and not k:
                        block(win,steel,u,-q-.08,h+1.32,2.21,.16,2.64)
                        for e in (-1,1):
                            block(win,glazing,u+e*.51,-q-.19,h+1.65,.9,.082,1.57)
                        continue
                    a1=2.61 if office else min(w/bays-.53,1.73)
                    block(win,glazing,u,t*(q+.056),h+1.91,a1,.118,1.88 if office else 1.50)
                    block(win,zinc,u,t*(q+.129),h+1.91,.063,.046,1.88 if office else 1.50)
                    if t<0:
                        block(win,trim,u,t*(q+.144),h+(.92 if office else 1.08),a1+.19,.35,.127)
                for j in (-1,1):
                    block(win,glazing,t*(l+.048),j*q*.48,h+1.81,.106,1.53,1.47)
                if rng.random()<.58:
                    v=R(-1.,1.)
                    block(win,ivory,t*(l+.27),v,h+1.51,.56,1.02,.68)
                    block(win,grille,t*(l+.568),v,h+1.51,.064,.78,.51)
            block(b,trim,0,0,h+floorh-.114,w+.29,d+.27,.207)
            if k and (office or rng.random()<.38):
                L=w-.54 if office else w*.61
                block(b,light,0,-q-.58,h,L,1.31,.20)
                block(win,window,0,-q-1.16,h+.5,L,.078,.78)
                block(win,ivory,0,-q-1.16,h+.96,L,.082,.10)
                for u in (-L*.48,0,L*.48):
                    block(win,ivory,u,-q-1.16,h+.46,.1,.112,.86)
        # Shaded shopfront or canopy over the entrance.
        canopy=pick([blue,roof,sage,clay]) if not office else glass
        width=w*.86 if rng.random()<.58 else w*.46
        block(caps,canopy,0,-q-1.11,z+2.87,width,2.36,.146)
        for t in (-1,1):
            u=t*(width/2-.18)
            pole(caps,zinc,u,-q-2.02,min(elev(u,-q-2.02),z)-.5,z+2.83,.069)
        if not office and rng.random()<.41:
            # Ridge tile and projecting gables.
            rise=R(1.22,2.18)
            tile=pick([clay,clay,clay,roof,steel,blue])
            tri=[pos(-l,v,h) for v,h in [(-q,top),(q,top),(0.,top+rise)]]
            caps.segment(plaster,tri,[pos(l,v,h) for v,h in [(-q,top),(q,top),(0.,top+rise)]])
            for t in (-1,1):
                line(caps,tile,(0,t*(q+.45),top-.05),(0,0,top+rise+.105),w+.91,.238)
                for i in range(13):
                    u=(i-6)*(w+.4)/12
                    line(caps,tile,(u,t*(q+.45),top+.08),(u,0,top+rise+.235),.064,.072)
            block(caps,tile,0,0,top+rise+.258,w+1.18,.29,.231)
        else:
            block(caps,pavement,0,0,top+.063,w+.59,d+.59,.166)
            for t in (-1,1):
                block(caps,plaster,t*l,0,top+.39,.147,d,.605)
                block(caps,plaster,0,t*q,top+.39,w+.12,.147,.605)
            block(mech,plaster,-l+1.83,q-1.68,top+1.27,3.21,2.96,2.39)
            block(mech,pick([roof,light,sage]),-l+1.83,q-1.68,top+2.51,3.62,3.37,.15)
            block(mech,steel,-l+1.85,q-3.20,top+1.18,1.02,.13,2.07)
            if not office:
                u,v=l-1.45,q-1.55
                block(mech,deep,u,v,top+.4,1.78,1.72,.53)
                pole(mech,zinc,u,v,top+.66,top+2.62,.723)
                for h in (.72,1.65,2.56):
                    pole(mech,grille,u,v,top+h,top+h+.067,.751)
                pole(mech,zinc,u,v,top+2.60,top+2.76,.291)
                line(mech,zinc,(u,v,top+.9),(l+.18,v,top+.9),.102)
                line(mech,zinc,(l+.18,v,top+.9),(l+.18,v,z+.1),.102)
            else:
                for k in range(5):
                    u=3.82*(k-2)
                    block(mech,zinc,u,-2.78,top+.7,2.38,1.63,1.14)
                    pole(mech,steel,u,-2.78,top+1.27,top+1.38,.63)
                    for j in range(5):
                        block(mech,zinc,u+.24*(j-2),-2.78,top+1.42,.044,1.12,.063)
                for k in range(9):
                    block(mech,panel2,(k-4)*2.27,2.85,top+.54,2.17,4.41,.115)

    # House lots laid out around four irregular lanes. Each entry is a local
    # footprint and an orientation, independent of any actual property boundary.
    lots = [
        (25,304,9,8,-24,2,1),(46,302,9,8,-10,3,1),(61,298,12,9,-4,3,1),
        (72,299,7,11,1,2,1),(91,301,8,8,16,4,1),(115.3,302,10.8,10,-8,3,1),
        (125,300,6,9,-11,2,1),(142,300,10,9,-13,2,1),(155,298,12,10,-3,4,1),
        (168,299,9,9,11,3,1),(188,304,12,8,6,2,1),
        (47,275,10,8,10,2,1),(59,276,8,8,13,3,1),(83,279,9,9,1,2,1),
        (95,280,11,8,-6,2,1),(110,278,10,10,11,2,1),
        (136,280,9,10,-15,3,1),(147,276,9,7,-13,2,1),(163,277,10,8,12,2,1),
        (22,334,10,8,-28,2,-1),(48,324,10,11,-11,2,-1),(60,319,10,9,-10,3,-1),
        (71,320,9,11,4,4,-1),(92,323,11,10,-6,3,-1),(106,325,12,10,10,3,-1),
        (120,326,10,9,-9,2,-1),(145,321,11,10,-8,4,-1),(158,318,9,9,-10,3,-1),
        (182,324,12,9,8,3,-1),
        (40,352,9,9,15,2,-1),(60,352,10,8,-7,3,-1),(73,349,12,9,-17,2,-1),
        (103,349,10,9,13,3,-1),(117,352,12,9,8,2,-1),(138,355,11,10,-7,2,-1),
        (159,350,10,9,-12,3,-1),(170,348,9,10,-9,2,-1),(185,343,10,8,-10,2,-1)]
    for lot in lots:house(*lot)

    for x,y in [(17,314),(30,324),(43,293),(57,332),(75,330),(93,332),(117,337),
                (146,333),(163,331),(186,287),(32,277),(100,268),(166,267),(82,357),
                (61,364),(127,354),(153,364),(184,351),(194,327),(151,293),(11,338)]:
        for j in range(rng.choice([1,2,3,4])):
            a=2.39*j+.68
            plant(x+cos(a)*j*1.64,y+sin(a)*j*1.64,R(1.6,3.15))
    house(531,316,31,14,-2,3,-1,True)
    house(580,317,33,13,2,2,-1,True)
    for x in (548,557,566,575,584,593):
        for y in (291,295):
            plant(x,y,R(1.64,2.42))
    for x in (517,527,537,547,561,571,581,591):
        plant(x,334,R(1.5,2.40))
    for x in (512,545,567,599):
        lamp(site,x,305,zfunc(x,305),-1,6.6)

    # Rural clusters bend with the side roads. Long gaps between groups are
    # retained for kitchen gardens and trees rather than additional rows.
    northern = [
        (190,358,9,9,7,3,1),(221,353,11,10,-19,2,-1),(221,365,8,7,-22,3,1),
        (242,372,9,11,51,3,-1),(238,385,12,8,-20,2,1),(229,394,9,8,-9,2,1),
        (206,392,10,10,-10,3,-1),(192,393,10,9,12,2,1),
        (121,376,11,9,-4,3,-1),(133,377,9,11,12,4,-1),(156,376,9,10,6,2,-1),
        (171,375,12,9,11,3,-1),(151,390,10,9,16,3,1),(163,389,10,10,4,4,1),
        (123,390,9,9,36,2,1),(154,412,13,10,8,2,-1),(161,424,10,10,-15,3,1),
        (126,415,10,12,-22,2,1),(132,424,8,7,-12,2,1),(115,428,12,9,-14,3,1),
        (185,416,10,9,4,4,-1),(196,420,9,11,1,3,1),(209,423,11,9,-10,3,1),
        (234,415,10,10,5,2,-1),(249,420,11,11,-13,2,1),
        (129,445,11,8,-12,2,-1),(119,455,10,10,-8,2,-1),(153,445,10,8,22,3,-1),
        (162,453,10,8,10,3,1),(190,449,10,11,-17,4,-1),(204,446,12,10,21,3,-1),
        (228,452,9,8,25,2,1),(239,446,10,9,-18,2,-1),
        (134,488,9,10,-15,2,-1),(146,482,8,9,-25,3,-1),(171,472,8,9,-16,2,-1),
        (146,502,8,12,7,3,1),(131,510,12,9,0,2,1),(164,504,9,10,13,3,1),
        (193,483,12,9,24,2,1),(191,500,12,10,-6,4,1),(193,513,8,8,-9,2,-1),
        (224,474,12,11,-11,2,-1),(239,467,10,8,18,3,1),(233,506,13,11,-23,3,-1),
        (246,492,10,8,-24,2,-1),(221,515,8,9,-14,2,-1),
        (235,302,11,8,-5,3,1),(254,299,10,9,-11,2,1),(269,317,11,9,-12,2,-1),
        (298,308,11,10,-18,2,-1),(369,305,12,9,11,2,-1),(387,307,9,9,8,2,-1)]
    for lot in northern:house(*lot)

    crop = batch(path,'坡脚菜畦与田埂')
    greens = [mat('作物 %d'%i,v,.92,0,.81,.109,'52603A')
              for i,v in enumerate(('7A8A3B','9E994F','849337','70864B'))]
    def field(x,y,w,d,a):
        m=pick(greens)
        def pt(i,j,h):
            u,v=(i-.5)*w,(j-.5)*d
            p,q=x+cos(a)*u-sin(a)*v,y+sin(a)*u+cos(a)*v
            return (p,q,surface_z(p,q)+h)
        nx,ny=max(3,int(w/1.45)),max(3,int(d/1.7))
        for j in range(ny):
            for i in range(nx):
                for l,r,h0,h1,ma in [(0,.18,.08,.34,m),(.18,.83,.34,.35,m),
                                      (.83,1,.35,.08,sand)]:
                    pts=[pt(i/nx,(j+l)/ny,h0),pt((i+1)/nx,(j+l)/ny,h0),
                         pt((i+1)/nx,(j+r)/ny,h1),pt(i/nx,(j+r)/ny,h1)]
                    crop.add(ma,pts,[(0,1,2),(2,3,0)])
                    if i==0:return_face(crop,earth,pts[3],pts[0])
                    if i==nx-1:return_face(crop,earth,pts[1],pts[2])
                    if j==0 and l==0:return_face(crop,earth,pts[0],pts[1])
                    if j==ny-1 and r==1:return_face(crop,earth,pts[2],pts[3])
    for item in [(255,362,19,24,.16),(257,391,14,18,-.21),(247,519,22,12,-.24),
                 (245,284,23,13,-.09),(273,286,17,14,.13),(300,285,16,8,-.1),
                 (337,271,30,17,-.22),(366,270,22,18,.22),(406,270,20,26,-.1),
                 (432,266,23,20,-.1),(462,268,28,19,.03),(485,315,19,14,.09),
                 (350,302,14,9,.1),(365,317,21,10,-.08),(397,319,14,11,-.11)]:
        field(*item)
    for u,v in [(114,403),(133,463),(111,484),(151,519),(159,401),(178,362),(200,378),
                (212,413),(245,401),(204,459),(221,429),(217,486),(160,491),(242,344),
                (258,450),(252,330),(227,324),(266,382),(268,407),(253,488),(268,495),
                (269,523),(269,467),(266,421),(122,524),(116,468),(126,498),(163,434),
                (235,278),(228,289),(277,279),(310,310),(328,313),(354,277),(377,317),
                (412,308),(420,280),(439,307),(463,305),(454,324),(497,275),(480,262),
                (342,284),(398,283),(320,279),(286,315),(241,324),(268,339)]:
        for i in range(rng.randint(4,9)):
            angle=i*2.397
            r=R(.72,2.3)*math.sqrt(i)*1.66
            plant(u+cos(angle)*r,v+sin(angle)*r,R(1.8,3.57))
    for u,v in [(215,329),(208,359),(184,398),(174,448),(243,305),(283,295),
                (326,286),(378,290),(430,289),(480,287)]:
        lamp(site,u,v,zfunc(u,v),1,6.8)


    from groves import scatter,broadleaf
    for j,trees in enumerate(citrus):
        scatter(10+j,trees,broadleaf((1,3,5)[j],near=True),'左岸宅旁果树 %s'%(j+1))

