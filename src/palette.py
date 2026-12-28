from form import *
conc=mat("清水混凝土 · 浅灰","d6d1c5",.85,0,.28,.021,"acaea8")
light=mat("浅灰色压顶","ebe8db",.68,0,.74,.014)
deep=mat("混凝土 · 阴面","9a9e9a",.85,0,.19,.019,"777e7c")
wet=mat("消落带 / 水迹","79827b",.91,0,.31,.024,"596661")
floor=mat("水底 · 浸没","456b69")
tarmac=mat("沥青面层","565e60",.85,0,.65,.012)
joint=mat("伸缩缝","686a67")
steel=mat("闸门 · 铅灰钢","394551",.37,.46)
strut=mat("钢肋 · 石板蓝","596a77",.4,.39)
dark=mat("硬橡胶 / 阴缝","1b252c")
red=mat("启闭机 · 橘红","e32015",.36,.25)
ruby=mat("门机 · 阴面","b42512",.43,.28)
gold=mat("黄黑警示 · 琥珀","ffbb23",.35,.21)
ivory=mat("门架 · 象牙白","f4f3e8",.48,.15)
zinc=mat("镀锌钢","b3c1c3",.37,.62)
mirror=mat("液压杆 · 镀铬","dce5ef",.18,.87)
glass=mat("建筑幕墙 · 蓝灰","284355",.16,.36)
window=mat("玻璃 · 天光","537582",.15,.35)
roof=mat("折板屋面 · 墨灰","3a4d62",.41,.24)
panel=mat("板阵 · 深蓝","2a537d",.22,.32)
panel2=mat("板阵 · 蓝","39669b",.22,.3)
hedge=mat("绿篱","507330",.84,0,.5,.16)
grass=mat("草坡","8a9e56",.97,0,.075,.32,"445f31")
earth=mat("开挖护坡","887558",.97,0,.093,.34,"5a6b3e")
rock=mat("岩面","968975",.98,0,.16,.24,"686054")
land=mat("山地","798e45",.94,0,.055,.27,"35522e")
# Base slots only. Site-dependent water shading is built after the hulls and walls.
aqua=mat("引航道 · 江绿","395445",.14)
pool=mat("省水池 · 碧青","3d5543",.09)
cutwater=mat("剖面 · 水体","36999d",.4)
deck_finish=mat('闸首与阀站 · 深灰铺装','444952',.81,0,.52,.008,'303643')
pavement=mat("检修通道","b4b4a6",.76,0,.32,.025)
grille=mat("格栅","747f84",.49,.55)
black=mat("沟槽","262f33")
signal=mat("通航信号 · 停","f82413",.22)
endwall=mat("剖面 · 基座","525857")
def rails(b,a,c,z,h=1.12,paint=zinc,pitch=2.6,rad=.042,mid=True):
    x,y=a;u,v=c;dist=hypot(x-u,y-v)
    if dist<.1:return
    steps=max(1,round(dist/pitch))
    for i in range(steps+1):
        p=x+(u-x)*i/steps;q=y+(v-y)*i/steps
        b.box(paint,(p,q,z+h*.5),(rad*2.3,rad*2.3,h))
    for t in ([.48,1.] if mid else [1.]):
        b.beam(paint,(x,y,z+h*t),(u,v,z+h*t),rad*2.15)
def lamp(b,x,y,z,sg=1,h=8.4):
    b.box(deep,(x,y,z+.2),(.68,.68,.42))
    b.tube(zinc,(x,y,z+.4),(x,y,z+h),.145,8,.082)
    b.beam(steel,(x,y,z+h-.36),(x,y+sg*1.65,z+h+.24),.135)
    b.box(steel,(x,y+sg*1.82,z+h+.23),(.55,1.25,.18))
    b.box(ivory,(x,y+sg*1.82,z+h+.12),(.48,1.1,.05))
def stripe(b,a,c,z,width=.14,dash=3,gap=4,m=ivory):
    v=Vector(c)-Vector(a);d=v.length;v.normalize()
    s=0
    while s<d-.01:
        p=Vector(a)+v*s;q=Vector(a)+v*min(d,s+dash)
        b.beam(m,(*p,z),(*q,z),width,.024)
        s+=dash+gap
def steps(b,a,c,z0,z1,wid):
    n=max(1,round(abs(z1-z0)/.185));delta=(Vector(c)-Vector(a))/n
    for j in range(n):
        p=Vector(a)+delta*j;q=p+delta; zz=z0+(z1-z0)*(j+.5)/n
        b.beam(light,(*p,zz),(*q,zz),wid,.22)
    q=Vector((-delta.y,delta.x)).normalized()*(wid/2-.10)
    for s in [-1,1]:
        u=Vector(a)+q*s;v=Vector(c)+q*s
        b.beam(zinc,(*u,z0+1),(*v,z1+1),.085)
        for i in range(0,n+1,7):
            p=u+delta*i;zz=z0+(z1-z0)*i/n
            b.box(zinc,(*p,zz+.5),(.084,.084,1.05))

