"""马道一线。影片秒 → 有效水位、闸首开度和交换水量。仅用于演示。"""
from math import isfinite
from passage_water import _exchange,_chamber,_pool,_pool_z,levels as down,UP,DN,RESIDUAL,FLOORS
from passage_timing import weight,ship_x

def ascent():
    h,*p=down(90)
    states=[(h,*p)]
    for i in (2,1,0):
        h,p[i]=_exchange(h,p[i],i,False)
        states.append((h,*p))
    states.append((UP,*p))
    return tuple(states)
ASC=ascent()
EVENTS=((35,1),(40,2),(45,3),(50,4),(125,3),(130,2),(135,1),(140,5))
def levels(t):
    if not isfinite(t):raise ValueError(t)
    if t<=125:return down(t)
    if t>=145:return ASC[-1]
    i=int((t-125)//5)
    h,*p=ASC[i]
    new=h+(ASC[i+1][0]-h)*weight((t-125-i*5)/5)
    if i<3:
        k=2-i
        p[k]=_pool_z(k,_pool(k,p[k])-(_chamber(new)-_chamber(h)))
    return (new,*p)

def process(t):
    for a,k in EVENTS:
        if a<=t<a+5:return k,(t-a)/5
    return 0,0.
def valve(t,k):
    active,u=process(t)
    return weight(min(u/.19,(1-u)/.10)) if k==active else 0.
def gates(t):
    s=t if t<=90 else 180-t
    return (weight((s-10)/5)-weight((s-29.5)/5),weight((s-55.5)/6)-weight((s-80)/6))
def vessel(t):
    return ship_x(t if t<=90 else 180-t)
def stored(t):
    return sum(_pool(i,v)-_pool(i,ASC[-1][i+1]) for i,v in enumerate(levels(t)[1:]))
def verify():
    worst=0
    for f in range(5401):
        t=f/30
        z=levels(t); h,*p=z
        assert p[0]>p[1]>p[2] and p[2]<46.85 and DN<=h<=UP
        up,dn=gates(t)
        if up:assert abs(h-UP)<1e-6
        if dn:assert abs(h-DN)<1e-6
        k,_=process(t)
        if k: assert not up and not dn
        if 0<k<4:
            assert (h-p[k-1])*(1 if t<90 else -1)>=RESIDUAL-1e-7
            a=35 if t<90 else 125
            worst=max(worst,abs(_chamber(h)-_chamber(levels(a)[0])+stored(t)-stored(a)))
        assert sum(valve(t,i)>0 for i in range(1,6))<=1
    assert max(abs(x-y) for x,y in zip(levels(0),levels(180)))<1e-7 and worst<1e-5
    return dict(frames=5400,cycle_closed=True,max_exchange_error_m3=worst,vol_m3=stored(55),stages={t:levels(t) for t in [35,40,45,50,55,125,130,135,140,145]})
if __name__=='__main__': print(verify())
