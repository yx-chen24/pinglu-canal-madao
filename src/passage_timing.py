"""马道枢纽下行演示。世界单位米，银幕时间秒，首帧为 1。"""
from math import pi,cos,sin
FPS=30
END=2700
def frame(t):return round(t*FPS)+1
TIMES={k:(frame(a),frame(b)) for k,a,b in (
    ('up_open',10,15),('up_close',29.5,34.5),
    ('down_open',55.5,61.5),('down_close',80,86))}
def weight(t):
    f=min(1.,max(0.,t))
    return f*f*(3-2*f)
def cruise(t,start,stop,duration_in,duration_out):
    """Trapezoidal velocity profile with cosine shoulders and zero acceleration at joins."""
    length=stop-start
    q=t-start
    if q<=0:return 0.
    if q>=length:return 1.
    a=duration_in;b=duration_out
    distance=length-.5*(a+b)
    def ramp(x,width):return (x-width/pi*sin(pi*x/width))*.5
    if a and q<a:return ramp(q,a)/distance
    if b and q>length-b:return 1-ramp(length-q,b)/distance
    return (q-.5*a)/distance
def ship_x(t):
    return -515.+217.*cruise(t,0,9.7,0.,3.6)+298.*cruise(t,15.3,29.,3.1,4.4)+630.*cruise(t,62.,90.,4.6,0.)
def wash(t):
    # Delayed decay after the vessel slows. Travel time is condensed for the film.
    speed=(ship_x(t+.09)-ship_x(max(0,t-.09)))/(.18 if t>=.09 else .09+t)
    if t<.09:speed=27.4
    tail=(ship_x(t)-ship_x(t-1.25))/1.25
    return min(1.,max(0.,.72*speed/26+.28*max(speed,tail)/26))
# Cuts happen between distinct keyframes, so the camera never flies through a wall.
SHOTS=[
 (0.,'01　接近马道'),(6.5,'02　上游待闸'),(9.8,'03　上闸首开启'),
 (15.4,'04　驶近门槛'),(19.8,'05　通过上闸首'),(24.7,'06　闸内停稳'),
 (29.3,'07　关闭上闸门'),(34.85,'08　船随水降'),(38.4,'09　省水池横剖'),
 (50.65,'10　向下游泄水'),(55.35,'11　下闸首开启'),(61.85,'12　出闸起航'),
 (68.5,'13　通过下闸首'),(74.35,'14　穿过交通桥'),(79.9,'15　关闭下闸门'),(86.1,'16　下游回望')]
def current(t):
    k=max(i for i,q in enumerate(SHOTS) if frame(q[0])<=frame(t))
    a=SHOTS[k][0];b=SHOTS[k+1][0] if k+1<len(SHOTS) else 90.
    f=(t-a)/(b-a)
    return k+1,min(1.,max(0.,f))
def lens(t,h):
    k,f=current(t)
    x=ship_x(t)
    def blend(a,b):
        return tuple(v+(w-v)*f for v,w in zip(a,b))
    if k==1:return blend((-855,-274,386),(-570,-144,245)),(x*.59,30,54),37.
    if k==2:return (x-114,-38+25*f,120-10*f),(x+27,37,68),32.
    if k==3:return (-92+18*f,27+18*f,123-18*f),(-169,37,63),38.
    if k==4:return (x+107,108+9*f,144-21*f),(x+8,37,67),39.
    if k==5:return (-181+60*f,-52-19*f,229-29*f),(-179+69*f,37,61),34.
    if k==6:return (x+117,5-18*f,106-14*f),(x+4,37,67),34.
    if k==7:return (-103-12*f,41+5*f,100-12*f),(-168,37,63),36.
    if k==8:return (74-20*f,-26+8*f,116-7*f),(3,37,h+2),30.
    # Independent physical cross-section, outside the valley and behind all main views.
    if k==9:return (8143,86,1099.),(7100,86,1042.),186.
    if k==10:return (100-14*f,29+8*f,62-6*f),(3,38,h+5.1),34.
    if k==11:return (97+6*f,35,64-7*f),(176,37,50),32.
    if k==12:return (x-116,47,87-8*f),(x+8,37,43),31.
    if k==13:return (160+40*f,-12-8*f,240-36*f),(145+70*f,38,46),39.
    if k==14:return (x+131,78+31*f,102+16*f),(x-7,37,41),35.
    if k==15:return (241+18*f,37+6*f,51-4*f),(175,37,50),35.
    return blend((904.,322.,365.),(1270.,473.,566.)),blend((294.,36.,47.),(154.,30.,53.)),36.

