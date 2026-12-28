from waterworks import *
from valley import P,cut,mix,ground,hardscape
from groves import woodland
from village import settlement
G=extent
OUT=610

def _right_outlet():
    """Right bank (negative Y). The wall, water and lined hillside are separate.
    Cross-sections estimated between the bridge and the 325 m berthing reach.
    """
    path='07 引航与泄水建筑/下游引航道'
    b=batch(path,'右岸回水带 · 斜护面与坡脚平台')
    t=batch(path,'右岸回水带 · 排水沟和沉降缝')
    net=mat('右岸局部绿网','308971',.9,0,.32,.02,'155844')
    ochre=mat('翼墙近水处 · 氧化痕','b37c4c',.83,0,1.22,.025,'583c29')
    def row(x):
        yf=cut(x,-1)[0]
        high=max(39.50,ground(x,-yf))
        q=(x-196)/177
        # Downstream berth starts at x=373. Same 1:1.04 profile there.
        toe=79.25+(87-79.25)*(2*q-q*q)
        lip=toe+14
        shoulder=lip+4.
        lane=max(0.,yf-shoulder)
        def pt(k,t):return (x,-(shoulder+lane*k),39.5+(high-39.5)*t)
        def base(t):return (x,-(toe+14*t),26+13.5*t)
        return [base(0.),base(.637),base(.691),base(1.),pt(0.,0.),pt(.205,.195),
                pt(.243,.195),pt(.494,.467),pt(.557,.467),pt(.91,.993),pt(1.,1.)]
    prev=None
    xs=[*range(196,373,2),373]
    def face(obj,m,u,v,r,k):
        obj.add(m,[u,v,r,k],[(0,1,2),(0,2,3)])
    for x in xs:
        cur=row(x)
        if prev:
            paints=[deep,wet,light,pavement,grass,conc,grass,conc,grass,grass]
            # Mesh only over selected freshly cut panels. The sloped toe stays light.
            if 216<x<=292:
                paints[4]=net if x<=270 else grass
                paints[6]=net if x<=250 or 258<x<=284 else grass
                paints[8]=net if 224<x<=262 else grass
            if x<=216:
                paints[4:]=[conc,deep,conc,deep,conc,pavement]
            for i,m in enumerate(paints):
                face(b,m,prev[i],prev[i+1],cur[i+1],cur[i])
            for i in (3,4,5,7):
                if i>3 and x>354:continue
                t.beam(light if i%2 else deep,prev[i],cur[i],.32 if i>4 else .19,.16)
            for i in (5,7):
                if x<358:
                    a=Vector(prev[i]).lerp(Vector(prev[i+1]),.55)+Z*.04
                    c=Vector(cur[i]).lerp(Vector(cur[i+1]),.55)+Z*.04
                    t.beam(deep,a,c,.23,.088)
            if x%8==0:
                t.beam(deep,cur[1],cur[3],.062,.074)
                t.beam(joint,cur[3],cur[4],.061,.05)
            if x in (220,248,286,318,350):
                for i in range(4,10):
                    a,c=Vector(cur[i]),Vector(cur[i+1])
                    t.beam(light,a+Z*.058,c+Z*.058,.98,.145)
                    t.beam(deep,a+Z*.141,c+Z*.141,.38,.058)
            if x<218 and x%4==0:
                t.beam(ochre,cur[2],cur[3],.86,.04)
        if x in (196,373):
            for u,v in zip(cur,cur[1:]):
                pts=[u,v,(x,v[1],22.),(x,u[1],22.)]
                b.add(deep,pts if x>196 else pts[::-1],[(0,1,2),(0,2,3)])
        prev=cur
    # Narrow service strip above the toe cap downstream of the transition.
    for x in range(373,740,3):
        xx=min(x+3,740)
        a,c=cut(x,-1)[0],cut(xx,-1)[0]
        face(b,grass,(x,-104.,39.455),(x,-max(105,a),39.455),
             (xx,-max(105,c),39.455),(xx,-104.,39.455))

def terrain():
    b=batch(P,'地基与坡脚')
    b.block(endwall,-G,G,-OUT,OUT,-5,8.5)
    b.block(earth,-G,-204,-OUT,OUT,8.5,22.05)
    b.block(earth,196,G,-OUT,OUT,8.5,22.05)
    for bank in [-1,1]: b.block(earth,-204,196,bank*60,bank*OUT,8.5,22.05)
    b.block(earth,-G,-333,-242,242,22,47.5)
    b.block(earth,-333,-204,-242,242,22,36.75)
    for bank in [-1,1]:b.block(earth,-333,-204,bank*21,bank*242,36.75,47.5)
    b.block(earth,-204,196,61,219,22,23.38)
    b.block(earth,-204,196,-183,-61,22,23.38)
    # Graded strips along the sides of the discharge cut
    for x0 in [-204,196]:
        up=x0<0;d=-1 if up else 1;h=66.8 if up else 39.5
        if up:
            pts=[(-198,208),(-258,194),(-360,147),(-440,131),(-540,103)]
            for (xa,va),(xb,vb) in zip(pts,pts[1:]):
                b.xy(pavement,[(xa,va),(xb,vb),(xb,vb+5),(xa,va+5)],23,h-.12)
        else:
            # The opposite bank uses a shared sloping mesh in tailwater.py.
            continue
        b.block(earth,d*537,d*G,100,107,22,h-.38)
    for s in [-1,1]:
        b.block(grass,-202,196,s*172,s*218,19,52.55) if s<0 else b.block(grass,-204,196,209,220,19,61.5)
        b.block(pavement,-204,196,s*173,s*177,52.55,52.76) if s<0 else b.block(pavement,-204,196,209,219,61.51,61.9)
        b.block(rock,-204,196,s*172,s*178,22,49)
        # bridge abutments
        y0=251 if s==1 else -181
        b.block(conc,200,218,y0,y0+6*s,24,68.89)
        b.block(conc,202,216,y0+6*s,y0+(25 if s<0 else 7)*s,29,68.92)
        if s<0:
            # The apron follows the bend from station -206. A full rectangular
            # continuation would cut across the new inner shoulder and bend.
            b.block(tarmac,203,215,y0,y0-25,68.91,69.)
            for x in (204.68,213.32):b.block(ivory,x-.075,x+.075,y0,y0-25,69.,69.025)
            for x in (203.42,214.58):
                b.block(light,x-.4,x+.4,y0,y0-24.6,68.91,69.16)
                rails(b,(x,y0),(x,y0-24.6),69.16,paint=zinc)
        else:
            b.block(tarmac,203,215,y0,y0+7,68.91,68.98)
            for x in (203.46,214.54):
                b.block(light,x-.39,x+.39,y0,y0+6.46,68.91,69.16)
                rails(b,(x,y0),(x,y0+6.46),69.16,paint=zinc)
    hardscape()
    _right_outlet()
    woodland(cut,ground)
    settlement(ground)
    # The upper right island is solid. The downstream wall has water on both
    # faces to its junction with the trestle. Keep the land fill outside it.
    for i in range(0,G-204,4):
        x=-204-i;w=min(4,G-abs(x))
        width=cut(x-.1,-1)[0]
        top=mix(164,116,(i-33)/72) if i<105 else mix(116,103,(i-105)/72)
        near=min(top,104) if i>=177 else top
        if width>near:b.block(grass,x,x-w,-width-.8,-near+2,20,66.61)
    b.block(grass,-204,-252,-177.8,-132.5,20,66.59)
    b.block(pavement,-204,-219,-177,-79,66.60,66.82)
    b.block(conc,-204,-237,208,218,19,66.6)
    # rocky embankment supporting the closed banks below the three concrete aprons
    for s in [-1,1]:
        b.block(deep,-187,193,s*62,s*172,20,33.69)



