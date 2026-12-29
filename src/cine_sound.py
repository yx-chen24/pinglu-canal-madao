"""06 双向过闸的环境声。仅混合 audio/source/cine 的五条既有素材。
从 Blender 文件逐帧读取相机、船速、水位和闸门启闭角度。时间线起点为第 1 帧。
生成需系统 Python 3.9+、NumPy、SciPy、ffmpeg 和 Blender 4.5。示例
python src/cine_sound.py --blender blender
已交付的文件需要显式指定 --replace 才能重新生成。
"""
from pathlib import Path
import json
import sys
import subprocess as sp
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT/'_cine/sound'
SOURCE=ROOT/'audio/source/cine'
FPS=30
RATE=48000
STEP=RATE//FPS
FRAMES=5400
SAMPLES=STEP*FRAMES


def snapshot(dest):
    """Read scalar curves directly, without 5,400 mesh dependency evaluations."""
    import bpy
    sc=next(s for s in bpy.data.scenes if s.name.startswith('06 '))
    assert (sc.frame_start,sc.frame_end,sc.render.fps,sc.render.fps_base)==(1,FRAMES,FPS,1)
    frames=range(1,FRAMES+1)
    def curve(o,path='location',idx=0):
        a=o.animation_data
        bag=a.action.layers[0].strips[0].channelbag(a.action_slot)
        fc=bag.fcurves.find(path,index=idx)
        assert fc,(o.name,path,idx)
        return fc
    def values(fc):return np.array([fc.evaluate(f) for f in frames])
    cam=sc.camera
    assert cam.parent is None and cam.rotation_mode=='QUATERNION'
    out={'cam':np.column_stack([values(curve(cam,idx=j)) for j in range(3)]),
         'rot':np.column_stack([values(curve(cam,'rotation_quaternion',j)) for j in range(4)])}
    def obj(tag):return next(o for o in sc.objects if o.get(tag))
    wake=obj('cycle_wake')
    out['ship_x']=values(curve(wake))
    out['speed']=values(curve(wake,idx=2))
    out['direction']=np.cos(values(curve(wake,'rotation_euler',2)))
    out['level']=values(curve(obj('passage_level'),idx=2))
    for side in ('up','down'):
        leaf=next(o for o in sc.objects if o.get('passage_leaf')==side+'_left')
        fc=curve(leaf,'rotation_euler',2)
        rad=values(fc)
        out[side]=abs(rad)/max(abs(rad))
        out[side+'_frames']=np.array([round(k.co.x)-1 for k in fc.keyframe_points])
        out[side+'_xyz']=np.array((leaf.location.x,37.,63. if side=='up' else 36.))
    np.savez(dest,**out)
    print('06 AUDIO CURVES',out['up_frames'],out['down_frames'],out['level'].min(),out['level'].max())


if '--snapshot' in sys.argv:
    snapshot(sys.argv[-1])
    # Blender embeds Python, SciPy is only needed for the offline mix.
else:
    from scipy.io import wavfile
    from scipy import signal
    from scipy.ndimage import gaussian_filter1d, maximum_filter1d


def db(x):return 20*np.log10(np.maximum(x,1.e-9))
def lin(x):return 10.**(x/20.)
def samples(t):return round(t*RATE)


def source(name,first,last,hi,lo,ratio=(1,1)):
    rate,x=wavfile.read(SOURCE/(name+'.wav'))
    assert rate==RATE and x.dtype==np.int16 and x.shape[1]==2
    y=x[samples(first):samples(last)].astype('f')/32768.
    if ratio!=(1,1):y=signal.resample_poly(y,*ratio,axis=0)
    return signal.sosfiltfilt(signal.butter(3,(hi,lo),btype='bandpass',fs=rate,output='sos'),
                              y,axis=0).astype('f')


def contour(y,db_max,ratio=2.5,block=480):
    """Reduce individual water transients with a stereo-linked gain envelope."""
    pk=np.maximum.reduceat(abs(y).max(axis=1),np.arange(0,len(y),block))
    over=db(maximum_filter1d(pk,7))-db_max
    reduction=gaussian_filter1d(np.maximum(over,0.)*(1.-1./ratio),1.6)
    gain=np.interp(np.arange(len(y)),np.arange(len(pk))*block+block/2,lin(-reduction))
    return y*gain.astype('f')[:,None]


def norm(x):
    return x/np.sqrt(np.mean(x*x))


def loop(x,fade,phase):
    """Join both ends with an equal-power crossfade and repeat that period."""
    n=samples(fade)
    assert 2*n<len(x)
    t=np.linspace(0.,np.pi/2,n,dtype='f')[:,None]
    seam=x[-n:]*np.cos(t)+x[:n]*np.sin(t)
    # The repeat point is an unedited pair of adjacent samples of the source.
    period=np.concatenate((seam,x[n:-n]))
    return np.roll(norm(period),-samples(phase),axis=0)


def envelope(samples_by_frame,sigma=.14):
    x=gaussian_filter1d(np.broadcast_to(samples_by_frame,(FRAMES,)),sigma*FPS,mode='nearest')
    return np.interp(np.arange(SAMPLES,dtype='i'),np.arange(FRAMES)*STEP,x).astype('f')


def mix(d):
    m=np.zeros((SAMPLES,2),'f')
    cam=d['cam']
    cut=(cam[:,0]>6000)
    q=d['rot']/np.linalg.norm(d['rot'],axis=1)[:,None]
    w,x,y,z=q.T
    right=np.stack((1-2*(y*y+z*z),2*(x*y+z*w),2*(x*z-y*w)),axis=1)
    def place(pos,reference):
        v=pos-cam
        r=np.sqrt((v*v).sum(axis=1))
        p=np.clip((v*right).sum(axis=1)/r,-.62,.62)
        return np.minimum(1.15,(reference/r)**1.05),np.where(cut,0.,p)
    def add(x,volume,pan=0.,smooth=.14):
        for c in range(2):
            gain=envelope(volume*np.sqrt(1.+(2*c-1)*pan),smooth)
            for a in range(0,SAMPLES,len(x)):
                seg=m[a:a+len(x),c]
                seg+=x[:len(seg),c]*gain[a:a+len(seg)]
    def hull(offset):
        station=d['ship_x']+offset*d['direction']
        return np.column_stack((station,np.full(FRAMES,37.),d['level']+2))
    ship,pan=place(hull(-29),125.)
    stern,spray_pan=place(hull(-46.),115.)
    motion=np.clip(d['speed'],0.,1.)
    far=np.clip((cam[:,2]-120)/280.,0.,1.)
    # A continuous exterior bed. The off-site cross section hears less birdsong.
    birds=loop(contour(source('bank',.13,17.89,110,14500),-46.),2.87,4.3)
    add(birds,lin(-31.3)*(1.-.33*far)*np.where(cut,.36,1.))
    # Remove inaudible lows, then bring out the harmonics for laptop speakers.
    eng=source('diesel',2.08,13.47,49,2500)
    body=signal.sosfiltfilt(signal.butter(2,145,'highpass',output='sos',fs=RATE),eng,axis=0)
    eng=norm((eng+3.7*body).astype('f'))
    add(loop(eng,1.96,3.6),lin(-24.8)*np.where(cut,.065,ship)*(.23+.77*motion**.67),pan,.23)
    # The outlying large splash at 12 s would recur conspicuously in every loop.
    # Use only the sustained bubbles, at different rates for each source.
    def wash(speed,phase):
        return loop(contour(source('churn',.45,11.32,100,10900,speed),-21.),2.15,phase)
    add(wash((1,1),.5),lin(-26.1)*(.065+.935*motion**.78)*stern,spray_pan)
    # Water level changes in four steps on each leg. Soften at the switchovers
    # so water can keep flowing audibly as one valve closes and another opens.
    speed=abs(np.gradient(d['level']))
    active=np.zeros(FRAMES)
    for start in (35,125):
        for sec in range(start,start+20,5):
            i=slice(sec*FPS,(sec+5)*FPS)
            active[i]=(speed[i]/speed[i].max())**.53
    close,_=place(hull(0.),108.)
    chamber=active*np.where(cut,.89,close)
    add(wash((5,4),4.2),lin(-25.6)*chamber,pan*.25,.28)
    motor=loop(source('pump',.31,6.25,80,3600,(6,5)),1.7,1.05)
    add(motor,lin(-35.2)*chamber,-.1,.36)
    # A single isolated latch. First and last samples are zero, the onset
    # is tied to the keyframe down to the sample. Small wall reflections
    # come only from delayed copies of that same strike.
    def clink(frame,finish,closing,pan):
        a,b,hit=(.885,1.193,.969) if finish else (1.68,2.42,1.748)
        rate=(10,9) if closing else (1,1)
        y=source('gate',a,b,81,9700,rate)
        y[:samples(.045)]*=np.sin(np.linspace(0,np.pi/2,samples(.045)))[:,None]**2
        n=samples(.079 if finish else .24)
        y[-n:]*=np.cos(np.linspace(0,np.pi/2,n))[:,None]**2
        y*=lin((-10.8 if finish else -15.2)-(0 if closing else 1.6))/abs(y).max()
        i=frame*STEP-samples((hit-a)*rate[0]/rate[1])
        for delay,gain in ((0.,1.),(.071,.17),(.132,.104),(.229,.053)):
            j=i+samples(delay)
            m[j:j+len(y)]+=y*gain*np.sqrt([1-pan,1+pan])
            y=y[:,::-1]
    for side in ('up','down'):
        dist,place_pan=place(d[side+'_xyz'],78.)
        velocity=np.abs(np.gradient(d[side]))
        swings=np.zeros(FRAMES)
        for event,(a,b) in enumerate(d[side+'_frames'].reshape(-1,2)):
            swings[a:b+1]=(velocity[a:b+1]/velocity[a:b+1].max())**.58
            clink(a,False,event%2,place_pan[a]*.64)
            clink(b,True,event%2,place_pan[b-1]*.64)
        add(np.roll(motor,samples(2.31),axis=0),lin(-31.8)*swings*dist,place_pan,.084)
        add(wash((9,8),6.39),lin(-27.4)*swings*dist,place_pan,.21)
    for head,sec in ((True,1.2),(False,2.35)):
        n=samples(sec)
        win=np.sin(np.linspace(0,np.pi/2,n))**2
        if head:m[:n]*=win[:,None]
        else:m[-n:]*=win[::-1,None]
    return m


def measure(path):
    # EBU R128, oversampled true peak, one summary per complete encoded file.
    import re
    report=sp.run(['ffmpeg','-hide_banner','-nostdin','-nostats','-i',str(path),
                   '-af','ebur128=peak=true:framelog=verbose','-f','null','-'],
                   check=True,capture_output=True).stderr.decode(errors='replace')
    return tuple(float(re.findall(pattern,report)[-1]) for pattern in
                 (r'I:\s+(-?[0-9.]+) LUFS',r'Peak:\s+(-?[0-9.]+) dBFS',r'LRA:\s+(-?[0-9.]+) LU'))


def master(d,replace):
    files=[ROOT/('audio/Madao-ambience.'+ext) for ext in ('wav','mp3')]
    if not replace and any(p.exists() for p in files):raise FileExistsError(files)
    wav,mp3=[WORK/p.name for p in files]
    m=mix(d)
    wavfile.write(wav,RATE,m)
    raw=measure(wav)
    print('RAW LUFS TP LRA',raw,flush=True)
    # Very short linked look-ahead, affecting only otherwise excessive peaks.
    m*=lin(-19.1-raw[0])
    block=96
    peak=np.max(abs(m).reshape(-1,block,2),axis=(1,2))
    release=maximum_filter1d(peak,13)
    control=gaussian_filter1d(np.maximum(0.,db(release)+2.74),2.)
    gain=np.interp(np.arange(SAMPLES,dtype='i'),np.arange(len(control))*block+block//2,lin(-control))
    m*=gain.astype('f')[:,None]
    assert np.isfinite(m).all() and abs(m).max()<1.
    wavfile.write(wav,RATE,np.rint(m*32767).astype('int16'))
    sp.run(['ffmpeg','-nostdin','-v','error','-y','-i',str(wav),'-c:a','libmp3lame',
            '-b:a','256k','-metadata','title=马道枢纽 · 双向通航环境声',str(mp3)],check=True)
    qa={p.name:measure(p) for p in (wav,mp3)}
    print('MASTER LUFS TP LRA',qa,flush=True)
    (WORK/'checks.json').write_text(json.dumps(qa,indent=2))
    for loud,tp,_ in qa.values():assert -20.<=loud<=-18. and tp < -1.
    import shutil
    for src,dst in zip((wav,mp3),files):shutil.copyfile(src,dst)


if __name__=='__main__' and '--snapshot' not in sys.argv:
    import argparse
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--blender',default='blender')
    ap.add_argument('--scene',type=Path,default=ROOT/'output/Madao.blend')
    ap.add_argument('--replace',action='store_true')
    args=ap.parse_args()
    WORK.mkdir(exist_ok=True,parents=True)
    path=WORK/'snapshot.npz'
    sp.run([args.blender,'--factory-startup','-b',str(args.scene),'--disable-autoexec',
            '--python-exit-code','1','-P',str(Path(__file__).resolve()),'--','--snapshot',str(path)],check=True)
    with np.load(path) as data:
        master(dict(data),args.replace)
