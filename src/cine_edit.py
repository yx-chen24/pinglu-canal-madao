"""Thirty seconds in ten cuts. Frames are 30fps source, first frame is 1."""
from pathlib import Path
import sys
BASE=Path(__file__).resolve().parents[1]
CUTS=[(41,''),(196,''),(369,''),(792,'测量组'),(1566,'消落带'),(2265,''),(2906,''),(4559,''),(4837,''),(5308,'')]
def render(sc,folder,step):
    import bpy
    from mathutils import Vector
    main=sc.camera
    sc.frame_step=step;sc.render.use_overwrite=False;sc.render.use_placeholder=False
    for n,(f,name) in enumerate(CUTS):
        cam=main if not name else next(o for o in sc.objects if o.type=='CAMERA' and o.get('特写')==name)
        sc.camera=cam
        if name=='测量组':
            pt=Vector((-57.817,17.589,67.985))
            for a,loc in [(f,(-50.3,23.83,69.37)),(f+90,(-49.0,21.63,69.07))]:
                cam.location=loc;cam.rotation_euler=(pt-cam.location).to_track_quat('-Z','Y').to_euler()
                for k in ['location','rotation_euler']:cam.keyframe_insert(data_path=k,frame=a)
        if name=='消落带':
            pt=Vector((16.,20.16,39.2))
            for a,loc in [(f,(83.6,27.27,42.25)),(f+90,(79.85,26.3,39.32))]:
                cam.location=loc;cam.rotation_euler=(pt-cam.location).to_track_quat('-Z','Y').to_euler()
                for k in ['location','rotation_euler']:cam.keyframe_insert(data_path=k,frame=a)
        sc.frame_start=f;sc.frame_end=f+90
        sc.render.filepath=str(folder/f's{n}_')
        print('CUT',n,f,flush=True)
        bpy.ops.render.render(scene=sc.name,animation=True)
    sc.camera=main


# Reconstruct the preview from Cycles renders. Do not interpolate across cuts.
def finish(folder,wait):
    import numpy as np
    import subprocess as sp,time,wave,json,hashlib
    from PIL import Image
    folder=Path(folder).resolve();tmp=folder.parent/'edit'
    tmp.mkdir(exist_ok=True,parents=True)
    def run(*a,data=None):
        sp.run(['ffmpeg','-v','error','-nostdin','-y',*map(str,a)],cwd=tmp,check=True,input=data)
    def check(f):
        cmd=['ffprobe','-v','error','-count_frames','-show_entries',
             'stream=codec_type,codec_name,width,height,r_frame_rate,nb_read_frames,sample_rate,channels,duration','-of','json',str(f)]
        return json.loads(sp.check_output(cmd))['streams']
    def save_wav(f,samples):
        with wave.open(str(f),'wb') as a:
            a.setparams((2,2,48000,0,'NONE','not compressed'))
            a.writeframes(samples.astype('<i2').tobytes())
    with wave.open(str(BASE/'audio'/'Madao-ambience.wav'),'rb') as a:
        assert a.getnchannels()==2 and a.getframerate()==48000 and a.getsampwidth()==2
        track=np.frombuffer(a.readframes(a.getnframes()),'<i2').reshape(-1,2)
    mix=np.zeros((30*48000,2),np.float32)
    pieces=[];tests=[]
    for j,(f,detail) in enumerate(CUTS):
        fs=[folder/f's{j}_{i:04d}.jpg' for i in range(f,f+91,3)]
        until=time.monotonic()+420
        while not fs[-1].exists():
            if not wait or time.monotonic()>until:raise RuntimeError('Waiting for '+str(fs[-1]))
            time.sleep(3)
        time.sleep(.25)
        hashes=set()
        for p in fs:
            with Image.open(p) as im:
                assert im.size==(1280,720)
                im.verify()
            hashes.add(hashlib.sha256(p.read_bytes()).digest())
        assert len(hashes)==31
        # Use exact source samples at the centre of each cut, with 72 ms
        # equal-power handles on both sides. Fade the outside edges only.
        pad=3456;half=144000;interval=(f-1)*1600
        i0=-pad if j else 0;i1=half+pad if j<9 else half
        pos=np.arange(i0,i1)
        signal=track[interval+pos].astype('f')
        gain=np.ones(len(pos))
        if j:gain*=np.sin(np.clip((pos+pad)/(2*pad),0.,1.)*np.pi/2.)
        else:gain*=np.sin(np.clip(pos/21333.,0.,1.)*np.pi/2.)
        if j<9:gain*=np.sin(np.clip((half+pad-pos)/(2*pad),0.,1.)*np.pi/2.)
        else:gain*=np.sin(np.clip((half-1-pos)/32768.,0.,1.)*np.pi/2.)
        mix[j*half+pos]+=signal*gain[:,None]
        name='clip%02d.mp4'%j;pieces.append("file '"+name+"'")
        fx=('scale=1280:720:in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,'
            'format=yuv420p,tpad=stop_mode=clone:stop_duration=0.4,'
            'minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:me=epzs:vsbmc=1:mb_size=16:scd=none')
        if not j:fx+=',fade=t=in:st=0:d=0.40'
        if j==9:fx+=',fade=t=out:st=2.29:d=0.68'
        dest=tmp/name
        if not dest.is_file() or int(check(dest)[0]['nb_read_frames'])!=90 or min(dest.stat().st_mtime-p.stat().st_mtime for p in fs)<0:
            run('-f','image2pipe','-framerate','10','-vcodec','mjpeg','-i','pipe:0','-vf',fx,
                '-frames:v',90,'-an','-c:v','libx264','-crf',15,'-preset','fast','-threads',4,
                '-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',name,data=b''.join(p.read_bytes() for p in fs))
        stats=check(dest)
        assert int(stats[0]['nb_read_frames'])==90
        tests.append(dict(scene_frame=f,detail=detail,rendered=len(hashes),seconds=3))
        print('EDITED',j,flush=True)
    assert np.max(np.abs(mix))<32767
    save_wav(tmp/'preview.wav',np.rint(mix))
    (tmp/'sequence.txt').write_text(chr(10).join(pieces)+chr(10),encoding='utf8')
    dest=tmp/'Madao-cinema.mp4'
    run('-f','concat','-safe',0,'-i','sequence.txt','-i','preview.wav','-map','0:v:0','-map','1:a:0',
        '-c:v','copy','-c:a','aac','-b:a','224k','-movflags','+faststart','-metadata',
        'title=平陆运河 · 马道枢纽 | 晨雾至夜航',dest)
    run('-xerror','-i',dest,'-map','0','-f','null','-')
    v,a=check(dest)
    assert int(v['nb_read_frames'])==900 and v['r_frame_rate']=='30/1'
    assert abs(float(a['duration'])-30)<.025 and abs(float(v['duration'])-30)<.002
    assert int(a['sample_rate'])==48000 and a['channels']==2
    (tmp/'cine_movie.json').write_text(json.dumps(dict(sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),
        video=v,audio=a,cuts=tests,interpolation='Cycles 10 fps → optical flow 30 fps within each shot',
        passed=True),ensure_ascii=False,indent=2),encoding='utf8')
    print('FILM OK',v,a)

if __name__=='__main__':
    finish(BASE/'_cine/takes','--wait' in sys.argv)
