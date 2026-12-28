"""End galleries facing the independent basins. External, inferred from photos.
No claim is made about continuity of unseen hydraulic galleries or reinforcement.
"""
from palette import *

def recess(wall,path,a,b,s,up):
    # Keep the masonry curb and a continuous sill. The previous single wall
    # hid an open gallery behind round supports at each end of the pool.
    pts=batch(path,'端部架空廊 · 圆柱、盖梁与底座',.033)
    metal=batch(path,'端部架空廊 · 检查通道与开口栏杆')
    st=batch(path,'池侧折返梯 · 立柱、梁与梯段')
    d=-1 if up else 1
    start=141.
    last=168.84 if up else 183.65
    def p(t,v,h):return d*t,s*v,h
    def span(k,m,x1,x2,y1,y2,z1,z2):
        k.block(m,d*x1,d*x2,s*y1,s*y2,z1,z2)
    wall.block(conc,a,b,s*54,s*106.05,12,66.8)
    wall.block(conc,a,b,s*106.05,s*114.5,12,51.49)
    span(wall,conc,141,max(abs(a),abs(b)),106.05,114.5,64.93,66.8)
    span(wall,conc,141,143.31,106.05,114.5,51.49,64.93)
    span(wall,conc,last-6.,max(abs(a),abs(b)),106.05,114.5,51.49,64.93)
    span(pts,light,143.31,last-6,106.05,114.5,51.49,52.13)
    span(pts,deep,143.31,last-6,112.47,114.5,64.49,64.93)
    n=6 if up else 7
    for j in range(n):
        t=145.58+(last-8.28-145.58)*j/(n-1)
        pts.tube(conc,p(t,113.27,52.22),p(t,113.27,64.59),.78,20)
        pts.tube(light,p(t,113.27,52.13),p(t,113.27,52.78),1.023,20,.78)
        pts.tube(light,p(t,113.27,63.84),p(t,113.27,64.65),.78,20,1.066)
        span(pts,deep,t-1.069,t+1.069,112.17,114.335,52.12,52.32)
        span(pts,deep,t-.178,t+.178,106.025,106.412,52.12,65.23)
        for z in (55.73,59.56,63.39):
            pts.tube(deep,p(t,113.27,z),p(t,113.27,z+.038),.789,16)
        if j<n-1:
            bay=t+.5*(last-8.28-145.58)/(n-1)
            span(pts,steel,bay-1.16,bay+1.16,106.08,106.22,54.63,63.97)
            for k in range(18):
                span(metal,strut,bay-1.145,bay+1.145,106.22,106.282,54.8+.5*k,54.88+.5*k)
    for v in (107.38,110.88):
        metal.tube(grille,p(143.22,v,64.394),p(last-5.99,v,64.394),.145,12)
        for t in range(145,int(last)-6,4):
            span(metal,zinc,t-.072,t+.072,v-.2,v+.2,64.11,64.984)
    # The landing is outside the chamber. The return flights and their
    # support frames remain separate from the pool's 1,302 counted supports.
    for t in (134.31,140.93):
        for y in (109.05,112.85):
            span(st,light,t-.199,t+.199,y-.186,y+.186,48.65,67.151)
            span(st,deep,t-.36,t+.36,y-.36,y+.36,48.65,49.07)
    for i in range(5):
        z=49.94+4.21*i
        for y in (109.05,112.85):span(st,light,134.18,141.08,y-.122,y+.122,z-.31,z)
        for x in (134.31,140.93):span(st,light,x-.14,x+.14,109.,113.,z-.29,z)
        if i<1:continue
        for t in (134.925,140.275):
            span(st,light,t-.763,t+.763,109.05,112.85,z-.158,z)
            h=1 if t>137 else -1
            rails(metal,p(t+h*.631,109.1,z)[:2],p(t+h*.631,112.84,z)[:2],z,1.015,steel,1.3,.029)
        if i==4:continue
        for j in (0,1):
            h=1 if j==0 else -1
            y=109.992+j*1.784
            z1=z+j*2.105
            x1=137.59-h*1.971;x2=137.59+h*1.971
            steps(st,p(x1,y,0)[:2],p(x2,y,0)[:2],z1,z1+2.105,1.473)
            for off in (-.669,.669):st.beam(steel,p(x1,y+off,z1-.12),p(x2,y+off,z1+1.995),.137,.147)
            if j==0:span(st,light,139.546,141.08,109.06,112.85,z1+1.91,z1+2.105)
    # Top landing at 66.80. Keep the return flight open below the landing,
    # with the through run on its chamber side.
    span(st,light,135.26,141.15,108.99,109.78,66.55,66.80)
    for y in (109.11,112.92):
        rails(metal,p(134.25,y,0)[:2],p(141.02,y,0)[:2],66.8,1.07,steel,1.74,.032)

