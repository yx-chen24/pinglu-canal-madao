"""Decode every frame. Flag blackouts, freezes and large changes between camera cuts."""
import sys,subprocess as sp,json,hashlib
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True
from passage_timing import frame,SHOTS,END
root=Path(__file__).resolve().parents[1]
movie=Path(sys.argv[1]) if len(sys.argv)>1 else root/'output/Madao-passage.mp4'
metadata=movie.parent/'passage_movie.json' if len(sys.argv)>1 else root/'references/核验/passage_movie.json'
if movie.name=='Madao-cycle.mp4':
    from cycle_model import SHOTS as timeline,END as seconds
    SHOTS=[(s[0],s[-1]) for s in timeline]
    END=seconds*30
    metadata=(root/'references'/'核验' if movie.parent.resolve()==root/'output' else movie.parent)/'cycle_movie.json'
result=json.loads(metadata.read_text('utf8'))
assert result['sha256']==hashlib.sha256(movie.read_bytes()).hexdigest()
meta=json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_chapters',str(movie)]))
assert len(meta['chapters'])==len(SHOTS)
cuts={frame(t) for t,name in SHOTS[1:]}
for ch,(t,title) in zip(meta['chapters'],SHOTS):
    assert abs(float(ch['start_time'])-(frame(t)-1)/30)<.002
    assert ch['tags']['title']==title
raw=sp.check_output(['ffmpeg','-nostdin','-loglevel','error','-xerror','-threads','5','-i',str(movie),
                     '-vf','scale=192:108:flags=area,format=gray','-pix_fmt','gray','-f','rawvideo','-'])
frames=np.frombuffer(raw,dtype=np.uint8).reshape((-1,108,192))
assert len(frames)==END
means=frames.mean(axis=(1,2))
diff=np.empty(END)
diff[0]=0
for n in range(1,END,80):
    b=min(n+80,END)
    diff[n:b]=np.abs(frames[n:b].astype('int16')-frames[n-1:b-1]).mean(axis=(1,2))
steady=[i for i in range(15,END-22) if i+1 not in cuts]
jumps=sorted(steady,key=lambda k:-diff[k])[:5]
first=int(np.argmin(means[14:-22]))+14
last=int(np.argmax(means[14:-22]))+14
frozen=0
streak=0
for d in diff[1:]:
    streak=streak+1 if d<.001 else 0
    frozen=max(frozen,streak)
result['decode_check']={'gray_thumbnail_size':[192,108],
        'frames':len(frames),'black_or_white_frames_except_fades':int(np.sum((means[14:-22]<9)|(means[14:-22]>246))),
        'chapter_timing_ok':True,'longest_static_run_frames':frozen,
        'largest_noncut_changes':[[int(i+1),round(float(diff[i]),3)] for i in jumps],
        'cut_changes':{str(i):round(float(diff[i-1]),3) for i in sorted(cuts)},
        'brightness_range_except_fades':[round(float(means[k]),2) for k in (first,last)]}
print(json.dumps(result['decode_check'],ensure_ascii=False))
assert result['decode_check']['black_or_white_frames_except_fades']==0 and frozen<12
assert max(diff[i] for i in steady)<30
metadata.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n','utf8')
