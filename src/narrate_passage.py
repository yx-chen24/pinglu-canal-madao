"""Mix the approved Mandarin narration and instrumental with the original silent film.
The edit list refers to local recordings. Run after score_passage.py with NumPy and FFmpeg.
"""
import sys
sys.dont_write_bytecode=True
import json, wave, math
from functools import lru_cache
from pathlib import Path
import numpy as np
from score_passage import ROOT, SILENT, WAV, probe, ff, sha, verify, mux

SR=48000
N=90*SR
SOURCES=ROOT/'audio'/'source'
OUTPUT=ROOT/'audio'
FILM=ROOT/'output'/'Madao-passage-narrated.mp4'
REPORT=ROOT/'references'/'核验'/'passage_narrated.json'

# Time in the animation, text, and clean excerpts from each take.
# Excerpts use (take, in, out, gain dB, speed ratio). A number alone adds a pause.
LINES=[
    (1.04,'一艘货船，正驶近平陆运河的马道枢纽。',[
        (1,.18,2.68),('1b',2.7,5.35)]),
    (6.58,'下游的水面，比这里低了二十多米。',[
        (1,5.53,9.64)]),
    (11.65,'两道闸门之间的这片水域，叫作闸室。',[
        ('2b',.14,4.73)]),
    (17.43,'闸室里的水面和上游一样高。',[
        ('2b',6.984,10.21)]),
    (27.68,'货船停稳，身后的闸门缓缓合拢。',[
        (1,.801,1.38,-1),.018,('2b',11.59,12.35,1,.964),.47,
        ('2b',12.516,13.258),.038,('2b',13.901,16.14)]),
    (34.85,'闸室开始放水，船随水面下降。',[
        (3,.13,1.84),.085,(1,1.005,1.37,-.8),.025,('3b',2.682,3.98,2.7)]),
    (38.94,'看，右边有三个水池。',[
        ('3b',4.295,6.091,2),.03,('3b',6.404,6.635,3,.89),.015,
        (1,1.0,1.069,.1),('4b',13.142,13.62,-3,1.12)]),
    (44.17,'上行时，刚才存下来的水，还能流回闸室。',[
        ('4b',12.51,13.695),.23,('4b',9.05,11.37),.18,('4b',13.85,15.84)]),
    (50.76,'剩下的水排向下游。',[(4,.118,2.85)]),
    (54.02,'等闸门两侧的水面齐平，下闸门才会打开。',[(4,3.004,8.4)]),
    (71.50,'穿过交通桥，驶入下游航道。',[(5,1.115,4.947)]),
    (80.72,'按照片中的示例水位，货船下降了二十七点一米。',[
        ('5b',10.52,11.762,-.8),(5,11.335,12.52),.23,(1,.802,1.43),.023,(5,14.342,17.21)])
]

def read(p):
    with wave.open(str(p),'rb') as f:
        assert f.getframerate()==SR and f.getsampwidth()==2
        return np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').reshape(-1,f.getnchannels()).astype(np.float32)/32768.

@lru_cache(maxsize=10)
def take(key):
    return read(SOURCES/f'guide-{key}.wav').mean(axis=1)

def piece(entry):
    if type(entry) in (int,float):return np.zeros(round(SR*entry),np.float32)
    key,a,b,*settings=entry
    gain=settings[0] if settings else 0.
    speed=settings[1] if len(settings)>1 else 1.
    x=take(key)[round(a*SR):round(b*SR)].copy()
    if speed!=1.:
        x=np.interp(np.arange(0,len(x)-1,speed),np.arange(len(x)),x).astype(np.float32)
    m=min(int(.006*SR),len(x)//2)
    edge=np.sin(np.linspace(0,np.pi*.5,m))**2
    x[:m]*=edge
    x[-m:]*=edge[::-1]
    return x*10**(gain/20)

def write(p,x):
    if p.exists(): raise FileExistsError(p)
    with wave.open(str(p),'wb') as f:
        f.setparams((1 if x.ndim==1 else x.shape[1],2,SR,0,'NONE','not compressed'))
        f.writeframes((np.clip(x,-1,.99996)*32768).round().astype('<i2').tobytes())

def mix():
    voice=np.zeros(N,dtype=np.float32)
    clock=np.arange(9001)*.01
    atten=np.zeros_like(clock)
    cues=[]
    for start,caption,edit in LINES:
        x=np.concatenate([piece(e) for e in edit])
        # Match dialogue level across cuts using the voiced parts only.
        rms2=(x[:len(x)//960*960].reshape(-1,960)**2).mean(axis=1)
        power=rms2[rms2>10**(-44/10)].mean()
        db=-18.5-10*math.log10(power)
        y=x*10**(db/20)
        i=round(start*SR); j=i+len(y)
        assert j<=N and not np.any(voice[i:j])
        voice[i:j]=y
        # Smoothly leave space for speech. Short pauses stay at the same level.
        end=j/SR
        fadein=np.clip((clock-start+.59)/.57,0,1)
        fadeout=np.clip((end+1.01-clock)/1.05,0,1)
        atten=np.maximum(atten,np.sin(.5*np.pi*np.minimum(fadein,fadeout))**2)
        cues.append([round(start,3),round(end,3),caption])
    music=read(WAV)
    assert music.shape==(N,2)
    envelope=np.interp(np.arange(N)/SR,clock,-2.9-10.3*atten).astype(np.float32)
    music*=10**(envelope[:,None]/20)
    y=music+voice[:,None]
    # Soft-limit isolated plosives without raising room tone.
    absval=np.abs(y)
    shaped=np.where(absval>.60,.60+.19*np.tanh((absval-.6)/.19),absval)
    return np.copysign(shaped,y),cues

def save_subtitles(cues):
    def stamp(t):
        total,ms=divmod(round(t*1000),1000)
        minutes,seconds=divmod(total,60)
        return f'00:{minutes:02d}:{seconds:02d},{ms:03d}'
    with (OUTPUT/'Madao-narration.srt').open('x',encoding='utf-8-sig') as f:
        for i,(a,b,text) in enumerate(cues,1):
            f.write(f'{i}\n{stamp(a)} --> {stamp(b)}\n{text}\n\n')

if __name__=='__main__':
    if '--review' in sys.argv:
        out=OUTPUT/'review'
        out.mkdir(exist_ok=True)
        title='trial'+sys.argv[-1]
    else:
        out=OUTPUT
        title='Madao-narrated'
    y,cues=mix()
    audio=out/(title+'.wav')
    write(audio,y)
    if '--review' in sys.argv:
        print('Preview',len(cues),float(np.max(abs(y))))
    else:
        mp3=out/(title+'.mp3')
        ff('-i',audio,'-codec:a','libmp3lame','-q:a',2,'-metadata','title=平陆运河 · 马道枢纽下行过闸（普通话讲解）',mp3)
        ff('-i',mp3,'-map','0:a:0','-f','null','-')
        assert abs(float(probe(mp3)['format']['duration'])-90)<.065
        mux(audio,FILM,'普通话女声解说配乐','zho')
        result=verify(FILM,probe(SILENT))
        save_subtitles(cues)
        result.update(audio_source='Sound 原创器乐配乐与合成普通话女声，按镜头剪辑混音',
                      wav_sha256=sha(audio),mp3_sha256=sha(mp3),cues=cues)
        REPORT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n','utf8')
