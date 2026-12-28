"""Fixed, twin-span maintenance bridge with transverse orange travelling hoist.
Photo-based reconstruction. Local +X faces the chamber. Units are metres.
"""
from palette import *


def gantry(x, y, z, label):
    """Place supports on the lock deck at Z=z and locate only the trolley at Y=y."""
    pieces = []

    def part(name, mobile=False):
        b = batch('04 门式启闭机/' + label, label + ' · ' + name, 0)
        pieces.append((b, len(b.v), y if mobile else 0.))
        return b

    tower = part('桁架端塔、固定墩柱与支座')
    bridge = part('双排箱梁与轨道')
    access = part('检修走道与端塔爬梯')
    carriage = part('行走台车与轮组', True)
    winch = part('卷扬机与滑轮组', True)
    cabin = part('橘红机房与操纵室', True)
    arm = part('悬臂与钢索吊具', True)

    # Local X remains chamber-facing. The old caller supplies a location
    # near the outer beam. The paired beams straddle each white service hut.
    # Gauge and tower positions estimated from nov2 / nov3, not shop drawings.
    origin = x + (15. if x<0 else -14.)
    gauge = 31.
    rail_x = gauge/2
    for side in (-1,1):
        u=side*rail_x
        # Intermediate bearings sit on existing piers clear of both channels.
        for p in (-58.,-15.,15.,58.):
            tower.box(deep,(u,p,.2),(3.68,3.59,.4))
            tower.box(conc,(u,p,6.47),(2.21,2.30,12.37))
            tower.box(light,(u,p,13.08),(3.85,3.7,1.36))
            tower.box(strut,(u,p,13.87),(2.23,2.5,.24))
            tower.box(steel,(u,p,14.04),(2.11,2.38,.18))
            for a in (-1,1):
                tower.beam(conc,(u,p+a*1.03,11.93),(u,p+a*1.6,12.67),2.19,.52)
        for sign in (-1,1):
            p=sign*93.
            base=(73.50-z) if x<0 and side<0 else 0.
            top=13.72
            bays=2 if base else 4
            tower.box(conc,(u,p,base+.155),(4.86,4.41,.31))
            tower.box(light,(u,p,top+.146),(4.8,4.3,.31))
            tower.box(steel,(u,p,14.055),(2.6,2.74,.16))
            for a in (-1,1):
                for c in (-1,1):
                    q,r=u+a*1.96,p+c*1.64
                    tower.box(light,(q,r,(top+base+.3)/2),(.34,.34,top-base-.3))
                    tower.box(steel,(q,r,base+.35),(.59,.58,.12))
            for j in range(bays):
                h=base+.40+(top-base-.40)*j/bays
                t=base+.40+(top-base-.40)*(j+1)/bays
                for a in (-1,1):
                    q,r=u+a*1.96,p+a*1.64
                    tower.box(light,(u,r,h),(4.2,.25,.29))
                    tower.box(light,(q,p,h),(.25,3.32,.29))
                    tower.beam(light,(q,p-1.62*a,h),(q,p+1.62*a,t),.153,.185)
                # A pair of return stairs is visible within the rectangular
                # pier frame. The old diagonal X across the front was opaque.
                for k in (0,1):
                    d=1 if k==0 else -1
                    dz=(t-h)/2.
                    z0=h+k*dz
                    y0=p-.645*d
                    x0=u-d*1.15
                    x1=u+d*1.15
                    for side0 in (-1.,1.):
                        u0=y0+side0*.467
                        access.beam(grille,(x0,u0,z0),(x1,u0,z0+dz),.119,.156)
                        access.beam(steel,(x0,u0,z0+.93),(x1,u0,z0+dz+.93),.054)
                        for m0 in (0.,.51,1.):
                            access.box(steel,(x0+(x1-x0)*m0,u0,z0+.464+m0*dz),(.054,.051,.958))
                    for j0 in range(9):
                        access.box(zinc,(x0+(x1-x0)*(j0+.5)/9,y0,z0+dz*(j0+1)/9),(.273,.969,.086))
                    access.box(light,(u+d*1.54,p,z0+dz-.06),(.84,2.386,.155))
            # Climb the outboard face, past the cap and into the end landing.
            v=95.47*sign
            for a in (-1,1):
                access.box(steel,(u+.39*a,v,(base+17.81)/2),(.064,.075,17.81-base))
                for j in range(bays+1):
                    h=base+.4+(top-base-.4)*j/bays
                    access.box(steel,(u+.39*a,95.04*sign,h),(.08,.94,.076))
            for j in range(round((16.8-base)/.31)):
                access.box(steel,(u,v,base+.35+.31*j),(.78,.05,.052))
            access.box(grille,(u,sign*94.62,16.84),(4.45,1.23,.17))
            for a in (-1,1):
                rails(access,(u+.47*a,sign*95.17),(u+2.2*a,sign*95.17),16.92,1.04,steel,1.5,.031)
                access.beam(steel,(u+a*1.94,p,14.),(u+a*1.94,94.94*sign,16.80),.17)

    # Local dimensions before applying the upper-head pier extension below.
    for side in (-1, 1):
        u = rail_x*side
        bridge.box(strut if side<0 else grille, (u, 0, 15.57), (1.46, 188., 2.61))
        bridge.box(strut, (u, 0, 14.2), (1.74, 188.1, .17))
        bridge.box(zinc, (u, 0, 16.93), (1.75, 188.1, .14))
        bridge.box(steel, (u, 0, 17.077), (.25, 187.95, .156))
        bridge.box(mirror, (u, 0, 17.18), (.17, 187.95, .06))
        for p in range(-90, 91, 10):
            for d in (-1, 1):
                bridge.box(grille, (u+d*.738, p, 15.56), (.065, .42, 2.55))
                for h in range(6):
                    bridge.box(zinc, (u+d*.78, p-.1, 14.52+.41*h), (.062, .10, .1))
                    bridge.box(zinc, (u+d*.78, p+.1, 14.52+.41*h), (.062, .10, .1))
        for p in (-93.34, 93.34):
            bridge.box(steel, (u, p, 17.45), (1., .67, .75))
            bridge.box(gold, (u, p, 17.88), (1.04, .73, .12))
            bridge.box(dark, (u, p*.9935, 17.52), (.52, .27, .44))
        access.box(strut, (side*16.85, 0, 16.85), (1.17, 188., .15))
        for p in range(-92, 93, 4):
            access.beam(zinc, (side*16.19, p, 15.83), (side*17.39, p, 16.79), .09, .135)
        rails(access, (17.35*side, -93.88), (17.35*side, 93.88), 16.9, 1.09, steel, 2.38, .033)
        access.box(zinc, (17.35*side, 0, 17.01), (.07, 188., .17))
        # A cable tray hung from the inside of the primary beam.
        access.box(steel, (14.69*side, 0, 16.02), (.26, 186., .17))
        for p in range(-91, 92, 7):
            access.box(grille, (14.70*side, p, 16.27), (.22, .13, .63))

    # Wheel bogies on the transverse rails carry a bright-red, open-frame trolley.
    # Keep the hoist house on the inner rail and extend the two red
    # travelling girders out to the opposite wheel trucks.
    offset=rail_x-7.15
    for d in (-1, 1):
        truck_x=d*rail_x-offset
        for side in (-1, 1):
            u, v = truck_x, side*5.62
            for n in (-.63, .63):
                carriage.tube(dark, (u-.2, v+n, 17.575), (u+.2, v+n, 17.575), .365, 12)
                carriage.tube(zinc, (u+.21*d, v+n, 17.575), (u+.29*d, v+n, 17.575), .214, 10)
            carriage.box(ruby, (u, v, 17.97), (1.21, 3., .49))
            carriage.box(red, (u, v, 18.19), (1.34, 2.75, .28))
            carriage.box(steel, (u-.72*d, v, 17.89), (.39, 1.36, .49))
            carriage.box(black, (u, v+side*1.56, 17.96), (.6, .25, .36))
        carriage.box(red, (truck_x, 0, 18.52), (1.42, 15.02, .65))
        carriage.box(red, (-offset, 6.2*d, 18.75), (31.96, 1.03, .99))
        carriage.box(ruby, (-offset, 3.14*d, 18.87), (31.92, .59, .92))
        carriage.box(red, (-offset, 6.2*d, 19.29), (32.02, 1.09, .15))
        carriage.box(grille, (-offset, 7.17*d, 19.04), (32.56, .94, .16))
        rails(carriage, (-24.57, d*7.55), (7.87, d*7.55), 19.12, 1.03, red, 1.8, .034)
        carriage.box(ruby, (truck_x+.23*d, 0, 19.06), (1.31, 14.77, .32))
        rails(carriage, (truck_x+.76*d, -7.54), (truck_x+.76*d, 7.54), 19.17, 1.03, red, 1.78, .035)
        for t in range(-22, 7, 2):
            carriage.box(ruby, (t, 6.7*d, 18.81), (.15, .22, .83))
        # Four lifting lines and the reeved tackle. The spreader is stowed
        # beneath the trolley, above the underside of the bridge.
        for n in (-1, 1):
            u, v = 3.46*n, 4.57*d
            winch.box(ruby, (u, v, 19.34), (3.8, 3.74, .33))
            winch.tube(steel, (u-1.56, v, 20.27), (u+1.56, v, 20.27), .73, 14)
            for t in range(-4, 5):
                winch.tube(strut, (u+.29*t-.035, v, 20.27), (u+.29*t+.035, v, 20.27), .758, 12)
            for t in (-1, 1):
                winch.tube(red, (u+t*1.5, v, 20.27), (u+t*1.64, v, 20.27), .93, 12)
                winch.box(red, (u+t*1.67, v, 19.87), (.29, 1.76, 1.12))
                for q in (-1, 1):
                    a = (u+t*.55, v+q*.68, 20.25)
                    b = (u+t*.55, v+q*.4, 15.26)
                    arm.tube(steel, a, b, .044, 6)
                arm.tube(strut, (u+t*.55-.12, v, 15.24), (u+t*.55+.12, v, 15.24), .43, 12)
                arm.box(ruby, (u+t*.77, v, 15.03), (.135, .95, 1.15))
            arm.box(red, (u, v, 14.57), (2.09, 1.41, .48))
            arm.box(gold, (u, v, 14.3), (1.92, 1.18, .15))
        arm.box(red, (0, d*4.57, 14.67), (7.03, .45, .49))
        arm.box(ruby, (d*3.46, 0, 14.79), (.61, 9.35, .51))

    # Chamber-facing cantilever and high rectangular machinery cabin. The
    # broad red windowed silhouette stays below the height of a luffing crane.
    for d in (-1, 1):
        arm.beam(red, (-5.44, 6.04*d, 19.14), (.38, 6.04*d, 23.12), .61, .92)
        arm.beam(ruby, (6.37, 6.04*d, 19.18), (9.29, 6.04*d, 23.17), .61, .88)
        arm.beam(red, (1.47, 6.04*d, 19.18), (1.47, 6.04*d, 23.16), .65, .66)
        arm.beam(red, (5.18, 6.04*d, 19.18), (5.18, 6.04*d, 23.16), .65, .66)
        arm.box(red, (4.52, 6.04*d, 23.11), (10.52, .81, .81))
        arm.tube(strut, (-.32, 6.04*d-.52, 22.98), (-.32, 6.04*d+.52, 22.98), .34, 12)
        arm.tube(steel, (7.47, 6.04*d, 19.2), (9.42, 6.04*d, 22.99), .154, 10)
        arm.box(ruby, (1.23, 3.09*d, 22.97), (4.57, .55, .45))
        for u in (-5.49, -1.12, 4.54):
            cabin.box(red, (u, 2.54*d, 20.05), (1.67, 1.88, 1.86))
            cabin.box(ruby, (u, 2.54*d, 21.04), (1.81, 2.0, .14))
            for j in range(6):
                cabin.box(steel, (u-.85, 2.54*d, 19.55+.182*j), (.076, 1.44, .088))
    for a in (-23.7,-18.1,-12.5,-7.15):
        carriage.box(red,(a,0,18.94),(.55,12.41,.61))
    for d in (-1,1):
        carriage.box(red,(-15.50,d*4.68,19.305),(16.7,3.11,.20))
    carriage.box(ruby, (0, 0, 19.04), (14.16, 5.82, .43))
    cabin.box(ruby, (4.49, 0, 23.42), (10.19, 13.17, .44))
    cabin.box(red, (4.48, 0, 25.54), (8.56, 12.55, 3.94))
    cabin.box(ruby, (4.48, 0, 27.58), (8.89, 12.91, .25))
    cabin.box(red, (4.48, 0, 27.79), (8.98, 13., .18))
    # Six dark openings, centred between the seven frame uprights, are
    # resolved on the chamber side in both pool_madao and chamber_madao.
    # The reverse face seen from the approaches is a continuous red panel.
    front_lights = tuple(1.99*(i-2.5) for i in range(6))
    for d in (-1, 1):
        for v in (front_lights if d>0 else ()):
            u = 4.48+4.285*d
            cabin.box(ruby, (u, v, 25.7), (.14, 1.17, 1.35))
            cabin.box(ivory, (u+.083*d, v, 25.7), (.079, 1.02, 1.19))
            cabin.box(glass, (u+.13*d, v, 25.7), (.055, .89, 1.07))
            cabin.box(zinc, (u+.173*d, v, 25.98), (.047, .91, .04))
        for i in range(3):
            cabin.box(ruby, (1.45+2.41*i, 6.28*d, 25.51), (1.61, .12, 1.65))
            for j in range(6):
                cabin.box(strut, (1.45+2.41*i, 6.36*d, 24.94+.22*j), (1.49, .11, .103))
        cabin.box(red, (4.46, d*6.92, 23.51), (10.08, .99, .24))
        rails(cabin, (-.51, d*7.36), (9.39, d*7.36), 23.63, 1.05, zinc, 2.1, .026)
        rails(cabin, (4.49+4.98*d, -7.29), (4.49+4.98*d, 7.29), 23.63, 1.05, zinc, 2., .029)
        cabin.tube(black, (8.31, d*5.89, 27.84), (8.31, d*5.89, 28.21), .16, 10)
        cabin.tube(gold, (8.31, d*5.89, 28.2), (8.31, d*5.89, 28.56), .13, 10)
        for u in (5.95, 6.64):
            cabin.box(gold, (u, 6.86*d, 21.94), (.081, .07, 5.66))
        for j in range(14):
            cabin.box(zinc, (6.295, 6.86*d, 19.47+.305*j), (.77, .08, .062))

    # The red cabin sits on a working platform. A parapet flashing,
    # stiffeners, corner lamps and service doors provide close range references.
    fit = part('机房 · 钢板咬合缝、檐沟与门套', True)
    power = part('卷扬驱动 · 联轴器与检修电缆', True)
    fixed = part('主梁 · 导轨扣板和侧向电缆吊架')
    for d in (-1,1):
        fit.box(ruby,(4.48,d*6.45,27.89),(9.08,.132,.184))
        fit.box(ruby,(4.48+d*4.46,0,27.89),(.12,12.83,.184))
        for j in range(13):
            fit.box(red,(4.48,d*(.23+.473*j),27.898),(8.79,.053,.044))
        for j in (-3,-2,-1,0,1,2,3):
            fit.box(ruby,(4.48+j*1.36,d*6.31,26.93),(.073,.089,.92))
        for j in range(-3,4):
            t=j*1.99
            fit.box(ruby,(4.48+d*4.294,t,25.56),(.101,.086,3.83))
        for v in (front_lights if d>0 else ()):
            fit.box(ruby,(4.48+4.415*d,v,26.43),(.405,1.39,.076))
            fit.box(zinc,(4.48+4.437*d,v,25.54),(.047,.041,.813))
        u=7.93
        fit.box(ruby,(u,6.332*d,24.826),(1.21,.089,2.39))
        fit.box(red,(u,6.395*d,24.826),(1.04,.049,2.26))
        fit.box(glass,(u,6.431*d,25.286),(.70,.045,.81))
        fit.box(zinc,(u-.30,6.485*d,24.622),(.24,.087,.045))
        for a in (-1,1):
            fit.box(strut,(u+.458,6.448*d,24.804+a*.79),(.11,.119,.22))
            fit.box(ruby,(4.46+a*4.03,d*6.42,27.29),(.36,.41,.345))
            fit.box(ivory,(4.46+a*4.03,d*6.654,27.27),(.28,.061,.237))
        for q in (-1,1):
            u,v=q*3.46,4.57*d
            power.tube(steel,(u+q*1.76,v,20.29),(u+q*2.84,v,20.29),.29,10)
            power.tube(zinc,(u+q*1.95,v,20.29),(u+q*2.14,v,20.29),.386,12)
            power.box(ruby,(u+q*2.61,v,19.75),(.86,1.27,1.21))
            for k in range(6):
                power.box(red,(u+q*2.62,v+.62*d,19.49+.139*k),(.683,.074,.053))
            power.box(strut,(u+q*2.62,v,20.44),(.88,1.28,.15))
            # Reinforced plate gussets on the lower frame.
            if q==1:fit.box(ruby,(5.18,d*6.407,19.91),(.86,.103,1.15))
            for j in (q,):
                for h in range(4):
                    fit.tube(zinc,(5.18+.22*j,d*6.45,19.55+.229*h),
                              (5.18+.22*j,d*6.52,19.55+.229*h),.044,6)
            a0=u+q*2.64
            p0=(a0,v,20.47)
            for j in range(1,11):
                f=j*.1
                p1=(a0+(-.95 if q>0 else 2.62)*f,v+1.40*d*f,20.47+(2.50 if q>0 else .01)*f-.74*sin(pi*f))
                power.tube(dark,p0,p1,.055,6)
                p0=p1
            power.beam(ruby,p0,(p0[0],6.04*d,p0[2]+.07),.171)
        u=d*rail_x
        for j in range(-61,62):
            for side in (-1,1):
                fixed.box(grille,(u+side*.20,j*1.5,17.052),(.185,.22,.098))
                fixed.box(zinc,(u+side*.22,j*1.5,17.123),(.086,.095,.057))
        for j in range(-91,92,6):
            fixed.box(grille,(u+d*.796,j,15.215),(.189,.141,.57))
        fixed.tube(steel,(u+d*.883,-91,15.2),(u+d*.883,91,15.2),.082,8)
        for j in (-91,91):
            fixed.tube(steel,(u+d*.883,j,15.2),(u+d*.883,j,16.81),.082,8)

    # Outside fascia visible in W. A separate inward-facing board is
    # visible from the service road above the sluice in photos 10, 16–17.
    panel=part('外侧梁面 · 红色标牌')
    halfwidth=52.8 if x>0 else 49.1
    panel.box(ruby,(-16.52,0,16.17),(.155,2*halfwidth,2.73))
    for i in range(-10,11):
        panel.box(steel,(-16.32,halfwidth*.096*i,15.91),(.26,.095,2.76))
    if x>0:
        # Eight positions are visible in W. The second half here labels
        # the project; the lettering is a graphic approximation, not a
        # verified transcription of the original sign.
        from detail import mesh_text,to_mesh
        fp=next((p for p in (os.getenv('MADAO_FONT',''),'C:/Windows/Fonts/simhei.ttf',
                             'C:/Windows/Fonts/msyh.ttc') if os.path.isfile(p)),None)
        if fp:
            f=bpy.data.fonts.load(fp);text=[]
            color=mat('外侧梁面 · 黄字示意','ffce64',.67,.019)
            bs=color.node_tree.nodes.get('Principled BSDF')
            bs.inputs['Emission Color'].default_value=linear('ffcf74')
            bs.inputs['Emission Strength'].default_value=.22
            for j,letter in enumerate('世纪工程平陆运河'):
                text.append(mesh_text(coll('04 门式启闭机/'+label),letter,
                    (origin+16.627,(j-3.5)*9.45+(4.2 if j>=4 else -4.2),z+16.17),
                    Vector((1,0,0)).to_track_quat('Z','Y'),2.673,color,f,.021))
            to_mesh(text)
            if not f.users:bpy.data.fonts.remove(f)
            scene['下闸首外侧标牌']='依 W 的八字布局，以“世纪工程 平陆运河”示意。原字未逐一核实。'
    if x<0:
        for i in range(-10,11):
            panel.box(steel,(16.72,halfwidth*.098*i,15.98),(.14,.164,3.332))
        panel.box(ruby,(17.56,0,16.22),(.166,98.2,3.771))
        for h in (14.28,18.14):
            panel.box(steel,(17.57,0,h),(.226,98.31,.103))
        from detail import mesh_text,to_mesh
        fp=next((p for p in (os.getenv('MADAO_FONT',''),'C:/Windows/Fonts/simhei.ttf',
                         'C:/Windows/Fonts/msyh.ttc') if os.path.isfile(p)),None)
        if fp:
            f=bpy.data.fonts.load(fp);text=[]
            glyph=mat('门机 · 暖黄色字','ffca53',.67,.019)
            for j,letter in enumerate('热烈庆祝平陆运河通航'):
                text.append(mesh_text(coll('04 门式启闭机/'+label),letter,
                                      (origin+17.664,(j-4.5)*7.486,z+16.22+.9),
                                      Vector((1,0,0)).to_track_quat('Z','Y'),3.056,glyph,f,.016))
            to_mesh(text)
            if not f.users:bpy.data.fonts.remove(f)
    # Rotate rather than mirror to preserve the outward normals. The fixed
    # bridge is always centred on Y=0, only the moving assemblies take y.
    direction = -1 if x > 0 else 1
    # An inferred +0.90 m at the upper head gives 81.815 m under the flange,
    # or 18.215 m over design high water 63.60. Not a surveyed girder elevation.
    extension=.9 if x<0 else 0.
    for b, start, centre in pieces:
        b.v[start:] = [(origin+direction*(i+(offset if b in (carriage,winch,cabin,arm,fit,power) else 0.)),
                        centre+direction*j, z+k+extension*min(1.,max(0.,(k-6.7)/5.5)))
                       for i, j, k in b.v[start:]]
