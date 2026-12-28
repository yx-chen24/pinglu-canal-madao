"""Visible details of the emergency sluice and left-bank service road.
Plan, order and height of landings are approximate where no drawing is available.
"""
from palette import *

def crest(path,base,cx,cy):
    c=batch(path,'单孔门机 · 滑轮、吊梁、吊钩与机柜',.011)
    b=batch(path,'单孔门机 · 爬梯、栏杆与检修平台')
    m=batch(path,'坝顶 · 机房入口、路缘与可伸缩门')
    def point(x,y,h):return (cx+x,cy+y,base+h)
    def box(k,p,d):c.box(k,point(*p),d)
    def rod(k,p,q,r):b.tube(k,point(*p),point(*q),r,9)
    def line(k,p,q,w,h=None):b.beam(k,point(*p),point(*q),w,h)
    for s in (-1,1):
        # Travelling bogies, buffer springs, a visible hoisting assembly.
        u=s*4.34
        for d in (-1,1):
            y=d*2.51
            box(red,(u,y,1.29),(1.05,2.04,.15))
            for off in (-.515,.515):
                a=point(u+s*.444,y+off,.862)
                c.tube(ruby,a,point(u+s*.52,y+off,.862),.238,12)
                c.tube(grille,point(u+s*.521,y+off,.862),point(u+s*.554,y+off,.862),.112,12)
            rod(steel,(u,3.71*d,1.134),(u,4.01*d,1.134),.124)
            rod(black,(u,4.01*d,1.134),(u,4.255*d,1.134),.19)
            box(gold,(u,y+d*1.14,.731),(.641,.11,.713))
            for j in range(3):
                line(steel,(u-.31, y+d*1.209,.414+.218*j),(u+.31,y+d*1.209,.591+.218*j),.057,.086)
            box(ruby,(u*.966,y,6.94),(1.01,1.057,.12))
            for h in (1.81,3.91,6.96):
                box(ruby,(u*.974,y,h),(.844,.901,.115))
        y=s*1.549
        for x in (-.614,-.367,-.12,.12,.367,.614):
            for offset in (-.387,.387):
                rod(dark,(x,y+offset,4.65),(x,y+offset,8.17),.023)
            a=point(x-.107,y,4.78);d=point(x+.107,y,4.78)
            c.tube(gold,a,d,.391,24)
            c.tube(ruby,point(x-.117,y,4.78),point(x+.117,y,4.78),.255,18)
        for k in (-1,1):
            box(red,(k*.79,y,4.66),(.122,1.1,1.123))
            c.tube(zinc,point(k*.85,y,4.78),point(k*.904,y,4.78),.145,12)
        box(ruby,(0,y,4.24),(1.92,1.305,.36))
        rod(steel,(0,y,3.74),(0,y,4.12),.132)
        for j in range(13):
            def hook(t):return (.243*sin(t),y,3.58+.243*cos(t))
            rod(dark,hook(j*.361),hook((j+1)*.361),.078)
    box(red,(0,0,4.19),(1.26,4.66,.34))
    box(ruby,(0,0,4.579),(.477,4.35,.64))
    for j in range(7):
        box(gold,(-.291,-1.439+j*.48,4.55),(.136,.126,.531))
    # Walk-up stair below the house. The caged vertical access is on the
    # outer face. Small landing, hoop, treads and handrails are separate.
    for j in range(2):
        d=1-2*j
        x=-3.46+.815*j;h=1.54+j*3.49
        for k in (-1,1):
            a=x+k*.345
            line(red,(a,-2.25*d,h),(a,2.25*d,h+3.49),.116,.175)
            line(gold,(a,-2.25*d,h+1.),(a,2.25*d,h+4.49),.045)
            for i in range(6):
                y=d*(-2.25+i*.9);z=h+3.49*i/5
                rod(gold,(a,y,z),(a,y,z+1.),.023)
        for i in range(17):
            box(ruby,(x,d*(-2.25+4.5*(i+.5)/17),h+3.49*(i+1)/17),(.713,.296,.087))
        box(red,(-3.05,2.616*d,h+3.475),(1.942,.779,.15))
        for k in (0.,.495):
            line(gold,(-3.96,2.971*d,h+3.97+k),(-2.11,2.971*d,h+3.97+k),.061)
        for u in (-3.97,-3.159,-2.135):
            rod(gold,(u,2.965*d,h+3.51),(u,2.965*d,h+4.51),.033)
    for side in (-1,1):
        rod(gold,(-3.944,2.507+side*.292,8.51),(-3.944,2.507+side*.292,12.981),.038)
    for k in range(15):
        rod(gold,(-3.944,2.214,8.694+k*.298),(-3.944,2.80,8.694+k*.298),.029)
    for k in range(4):
        h=9.373+k*.983
        def ring(t):return (-3.95-.532*sin(t),2.507+.398*cos(t),h)
        for i in range(10):rod(gold,ring(i*pi/10),ring((i+1)*pi/10),.023)
    for k in (2,5,8):
        u,v,_=ring(k*pi/10)
        rod(gold,(u,v,9.37),(u,v,12.325),.021)
    for x,y,h in [(-2.33,2.51,15.08),(-2.79,1.96,14.01),(2.188,-1.55,14.66)]:
        box(zinc,(x,y,12.27),(.249,.244,.112))
        rod(steel,(x,y,12.32),(x,y,h),.027)
        rod(zinc,(x,y,h-.7),(x,y,h+.3),.014)
    # Ribbed exterior skins and metal hood above the cabin windows.
    for k in range(-19,20):
        for s in (-1,1):
            box(red,(3.788*s,k*.178,11.384),(.035,.019,.988))
            box(ruby,(k*.194,3.423*s,8.951),(.031,.027,.773))
    box(red,(3.65,1.744,4.77),(.69,1.864,1.724))
    box(window,(3.65,2.698,5.055),(.588,.057,.736))
    for v in (-1,1):
        line(red,(3.65,1.74+v*.76,5.63),(3.65,1.74+v*.76,7.25),.108)
    for i in range(14):
        box(zinc,(3.188,1.1+i*.107,4.394),(.035,.049,.51))
    # A continuous approach meets the control hut and descends onto the dam.
    m.block(conc,-196.4,-191.4,164.2,218.7,70.2,73.43)
    m.block(tarmac,-195.69,-191.92,167.94,218.37,73.43,73.532)
    m.block(tarmac,-193.96,-187.37,208.01,217.82,73.49,73.532)
    for x in (-195.48,-192.14):
        m.box(ivory,(x,193.26,73.544),(.089,50.08,.014))
    for y in (170,208.29,217.56):
        m.box(joint,(-193.79,y,73.548),(3.83,.073,.019))
    for z in (73.92,74.69):
        m.beam(steel,(-190.89,212.59,z),(-190.89,216.92,z),.06)
    # Retractable entrance screen pushed to the two shoulders.
    for sign in (-1,1):
        x=-193.83+sign*2.95
        for j in range(6):
            v=x-j*sign*.163
            m.box(steel,(v,216.917,74.26),(.078,.285,1.479))
            for k in (-1,1):
                a=216.917+.091*k
                m.beam(black,(v,a,73.716),(v-.165*sign,a,74.688),.04)
                m.beam(black,(v,a,74.688),(v-.165*sign,a,73.716),.037)
                m.tube(dark,(v,a,73.652),(v,a+.068*k,73.652),.105,10)
        m.box(black,(x-sign*.94,216.917,74.313),(.224,.414,1.57))
        m.box(signal,(x-sign*.94,217.133,74.661),(.176,.034,.394))
    for j in (-1,0,1):
        m.box(steel,(-176.477,213.65+2.03*j,76.13),(.118,1.63,1.796))
        m.box(panel,(-176.549,213.65+2.03*j,76.13),(.033,1.48,1.68))
        m.box(light,(-176.56,213.65+2.03*j,75.27),(.155,1.59,.086))
        m.box(strut,(-176.576,213.65+2.03*j,76.13),(.035,.061,1.658))
    m.box(window,(-172.8,217.009,76.07),(1.45,.113,1.88))
    for x in (-176.023,-169.57):
        m.tube(grille,(x,217.039,73.565),(x,217.039,78.192),.064,9)

