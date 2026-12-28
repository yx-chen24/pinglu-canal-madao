"""Walkways, abutments, concrete joints & wear. Details derived visually, not survey data."""
from palette import *
from locks import *
def apron_details():
    b=batch('07 引航与泄水建筑','上游坝顶防护与横向检修道')
    for u in (-201.44,-187.56):
        for a in (-1,1):
            b.box(steel,(u,65.39*a,74.1),(.32,.29,1.2))
    g=batch('02 三级省水池','池壁湿痕与检修梯')
    for s in (-1,1):
        for x in (-201.57,-187.47):
            rails(b,(x,65.35*s),(x,168.25*s),73.5,1.13,steel,2.02)
            b.beam(deep,(x,65.33*s,73.54),(x,168.27*s,73.54),.39,.14)
        b.block(pavement,-200.6,-188.2,65.7*s,168.3*s,73.50,73.551)
        # The outside stair tower stands on the crest near station 93.
        # The maintenance road passes on its inner side, with a clear lane.
        def lane(y):
            u=max(0.,min(1.,(y-113.)/43.))
            t=u*u*(3-2*u)
            return -191.347-2.452*t,2.315-.414*t
        for v in (65.7,168.3):
            if s==1 and v>160:
                rails(b,(-201.57,v),(-195.81,v),73.58,1.13,steel)
                rails(b,(-191.85,v),(-187.47,v),73.58,1.13,steel)
            else:rails(b,(-201.57,s*v),(-187.47,s*v),73.58,1.13,steel)
        for k in range(102):
            y=66+k
            u,w=lane(y);v,l=lane(y+1)
            b.xy(tarmac,[(u-w,y*s),(v-l,(y+1)*s),(v+l,(y+1)*s),(u+w,y*s)],73.55,73.594)
            for hand in (-1,1):
                t1=u+(w-.16)*hand;t2=v+(l-.16)*hand
                b.beam(ivory,(t1,s*y,73.603),(t2,s*(y+1),73.603),.111,.018)
                x1=u+hand*(w+.16);x2=v+hand*(l+.16)
                b.beam(steel if k%2 else light,(x1,y*s,73.738),(x2,(y+1)*s,73.738),.328,.347)
        for j in range(12):
            k=s*(66+9*j)
            b.box(deep,(-187.008,k,65.81),(.048,.083,15.36))
            b.box(deep,(-202.012,k,70.09),(.056,.082,6.82))
            b.box(joint,(-194.5,k,73.561),(14.12,.04,.021))
            if j%3==0:lamp(b,-200.43,k,73.524,1,7.3)
        for i in range(4):
            z=59.71+3.44*i
            b.box(deep,(-186.99,143*s,z),(.035,56.89,.045))
        # Wet band at the exposed outer face of each half of the superposed basin.
        z=50.6 if s<0 else 47.4
        for a,m in enumerate((wet,deep)):
            g.box(m,(0,s*114.512,z+.25+.38*a),(282,.039,.46 if a==0 else .28))
        for xx in range(-138,139,12):
            g.box(deep,(xx,s*114.522,(58.25+z)/2),(.088,.071,58.25-z))
        for xx in (-113,-42,42,113):
            for k in (-1,1):
                g.box(zinc,(xx+k*.37,s*114.85,52.2),(.09,.081,13.96))
                for z1 in range(47,59,2):g.box(steel,(xx+k*.37,s*114.64,z1),(.10,.41,.107))
            for j in range(37):g.box(zinc,(xx,s*114.85,46.12+.33*j),(.81,.085,.069))
        # Downstream face of the high and low chamber piers.
        h=batch('01 双线船闸/下闸首 55 m','下游墩面分缝与排水孔')
        for lo,hi,top in ((0,20,66.8),(54,114.5,66.8),(114.5,172,53.6)):
            h.box(light,(196.05,s*(lo+hi)/2,top-.095),(.17,hi-lo,.19))
            for n in range(1,math.ceil((hi-lo)/8)):
                yy=s*(lo+8*n)
                h.box(joint,(196.014,yy,(37+top)/2),(.04,.094,top-37))
                for z1 in (44.,50.):
                    h.tube(steel,(196,yy+1,z1),(196.14,yy+1,z1),.16,10)
                    h.tube(black,(196.14,yy+1,z1),(196.16,yy+1,z1),.115,10)
