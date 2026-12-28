"""Generate editable Chinese overlays, chapter metadata and a silent HD movie.
Run after passage_movie.py with the same work folder. Requirements: FFmpeg with
libass and Microsoft YaHei. All input images are native Blender render frames.
"""
from pathlib import Path
import argparse,json,subprocess as sp,sys,os,hashlib
sys.dont_write_bytecode=True
from passage_timing import SHOTS,frame,FPS,END
from passage_water import levels
ROOT=Path(__file__).resolve().parents[1]
INK='08232E'
MINT='65E4D1'
WHITE='F6FAF9'
GREY='C9DCDD'
GOLD='FCE19A'
head="""[Script Info]
Title: 平陆运河 · 马道枢纽 ｜ 一线下行过闸
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
ScaledBorderAndShadow: yes
WrapStyle: 2
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sans,Microsoft YaHei,44,&H00FFFFFF,&H00FFFFFF,&H0013262E,&H802E190F,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
def timecode(v):
    # Boundaries are snapped to native frames, rounded down to centiseconds.
    cs=(frame(v)-1)*100//FPS
    return f'{cs//360000}:{cs//6000%60:02d}:{cs//100%60:02d}.{cs%100:02d}'
def color(s):
    return '&H'+s[4:6]+s[2:4]+s[:2]+'&'
def create(work):
    lines=[head]
    def send(a,b,content,layer=3):
        lines.append(f'Dialogue: {layer},{timecode(a)},{timecode(b)},Sans,,0,0,0,,{content}\n')
    def label(a,b,x,y,s,n,c=WHITE,bold=False,anchor=5,alpha=0,fx='',face=None):
        tags=rf'\an{anchor}\pos({x},{y})\fs{n}\1c{color(c)}\1a&H{alpha:02X}&\b{int(bold)}'
        if face:tags+='\\fn'+face
        send(a,b,'{'+tags+fx+'}'+str(s))
    def box(a,b,x,y,w,h,c,alpha=0,fx='',layer=1):
        tags=rf'\an7\pos({x},{y})\bord0\shad0\1c{color(c)}\1a&H{alpha:02X}&\p1'
        send(a,b,'{'+tags+fx+'}'+f'm 0 0 l {w} 0 {w} {h} 0 {h}'+r'{\p0}',layer)
    def header(a,b,idx,title):
        w=129+len(title)*35
        box(a,b,74,62,w,73,INK,39)
        box(a,b,74,62,6,73,MINT)
        label(a,b,119,98,f'{idx:02d}',36,MINT,True,face='Arial')
        box(a,b,158,84,2,29,GREY,110)
        label(a,b,180,98,title,40,WHITE,True,4)
    def caption(a,b,title,fade=True):
        w=round(43*len(title)+71)
        fx=r'\fad(200,210)' if fade else ''
        box(a,b,960-w//2,935,w,82,INK,40,fx)
        label(a,b,960,975,title,49,WHITE,False,fx=fx)
    def title_block(a,b,kicker,title,subtitle,w):
        fx=r'\fad(420,430)'
        box(a,b,78,79,w,263,INK,37,fx)
        box(a,b,78,79,7,263,MINT,0,fx)
        label(a,b,123,129,kicker,37,MINT,True,4,fx=fx)
        label(a,b,116,207,title,96,WHITE,True,4,fx=fx)
        label(a,b,124,292,subtitle,42,WHITE,False,4,fx=fx)
    title_block(.12,6.32,'平陆运河   /   一线船闸','马道枢纽','跟随一艘货船下行过闸',512)
    header(6.5,15.4,1,'上游待闸')
    caption(6.68,9.7,'货船在引航道减速，等待进闸')
    caption(10.04,15.18,'闸室水位与上游齐平，上闸门打开')
    header(15.4,29.3,2,'进闸停船')
    caption(16,19.58,'货船对准一线船闸，缓缓驶入')
    caption(24.85,29.15,'船尾越过闸门，货船在闸室内停稳')
    header(29.3,34.85,3,'关闭上闸门')
    caption(29.8,34.63,'两扇门叶合拢，隔开闸室和上游')
    header(34.85,38.4,4,'回收闸室水')
    caption(34.95,38.4,'闸室开始向一级池放水，船随水面下降',False)
    # Level readout follows the water control. Avoid placing text on the hull.
    for a,b in [(34.85,38.4),(50.65,55.35)]:
        box(a,b,1418,62,428,73,INK,30)
        label(a,b,1451,98,'闸室水位',37,GREY,False,4)
        for f in range(frame(a),frame(b)):
            t=(f-1)/FPS
            label(t,t+1/FPS,1815,98,f'{levels(t)[0]:.2f} m',45,MINT,True,6,face='Arial')
    # Section coordinates are projected from the dedicated cutaway camera.
    # Four independent callouts. Drawing only leader lines avoids suggesting
    # a direct pipe between the pools or a particular buried culvert alignment.
    a,b=38.4,50.65
    box(a,b,78,76,6,41,MINT)
    label(a,b,105,95,'一线船闸   /   横剖面',42,WHITE,True,4)
    label(a,b,1840,95,'示意水位    ·    单位   m',35,GREY,False,6)
    for t,end,active in [(a,40,1),(40,45,2),(45,50,3),(50,b,0)]:
        for i,(name,x,y) in enumerate([('闸室',489,148),('一级池',955,228),('二级池',1450,314),('三级池',956,719)]):
            highlight=i==active and i>0
            c=GOLD if highlight else (MINT if i==0 else WHITE)
            label(t,end,x,y,name,42,c,True)
            if i in (1,2,3):
                y1,y2=[(0,0),(y+90,397),(y+90,464),(574,y-33)][i]
                box(t,end,x-1,y1,3,y2-y1,c,30)
                box(t,end,x-5,(y2-4 if i!=3 else y1-4),11,10,c)
            for f in range(frame(t),frame(end)):
                st=(f-1)/FPS
                label(st,st+1/FPS,x,y+52,f'{levels(st)[i]:.2f}',48,c,True,face='Arial')
    # Keep the explanation in the clear strip below the cut.
    for t,end,index,title in [
        (a,40,1,'上层的一级池接水'),
        (40,45,2,'闸室继续放水，外侧的二级池水位上升'),
        (45,50,3,'下层的三级池接水，存下的水可供下一次升船使用'),
        (50,b,4,'剩余的水排向下游，货船继续下降')]:
        label(t,end,960,964,title,48)
        for j in range(4):
            box(t,end,804+j*80,1025,71,5,GOLD if j+1==index else GREY,0 if j+1==index else 156)
    header(50.65,55.35,5,'向下游泄水')
    caption(50.65,55.28,'剩余的水排向下游，货船继续下降',False)
    header(55.35,61.85,6,'开启下闸门')
    caption(55.58,61.55,'闸室与下游水位齐平，下闸门打开')
    header(61.85,74.35,7,'驶出闸室')
    caption(62.25,67.7,'货船起航，沿闸室中心线驶向下游')
    caption(69.55,74.25,'货船通过下闸首，驶入桥下航道')
    header(74.35,79.9,8,'进入下游')
    header(79.9,86.1,9,'关闭下闸门')
    caption(80.4,85.6,'船尾离开闸区，下闸门重新合拢')
    title_block(86.1,90,'马道枢纽   /   一线下行','过闸完成','本次演示水位落差 27.10 米',603)
    fx=r'\fad(300,370)'
    box(86.1,90,1212,936,630,76,INK,38,fx)
    label(86.1,90,1527,973,'三维原理演示   /   时间压缩，水位为示例',37,WHITE,False,fx=fx)
    (work/'passage.ass').write_text(''.join(lines),encoding='utf-8-sig')
    with (work/'chapters.ffmeta').open('w',encoding='utf8') as fp:
        fp.write(';FFMETADATA1\ntitle=平陆运河 · 马道枢纽一线下行过闸\ncomment=三维模型原理演示，水位为示例，时间经压缩。\n')
        for i,(t,name) in enumerate(SHOTS):
            end=frame(SHOTS[i+1][0])-1 if i+1<len(SHOTS) else END
            fp.write(f'[CHAPTER]\nTIMEBASE=1/{FPS}\nSTART={frame(t)-1}\nEND={end}\ntitle={name}\n')

def encode(work):
    first=work/'frames'/'lock_0001.jpg'
    jpg=work/'frames'/'lock_%04d.jpg'
    media=work/'Madao-passage.mp4'
    poster=work/'Madao-passage.jpg'
    assert first.is_file()
    for n in range(1,END+1):
        p=work/'frames'/f'lock_{n:04d}.jpg'
        if not p.is_file() or p.stat().st_size<15000:
            raise RuntimeError(str(p))
        with p.open('rb') as img:
            img.seek(-2,os.SEEK_END)
            if img.read(2)!=b'\xff\xd9':raise ValueError(str(p))
    # The Blender JPEGs are full-range JFIF. Convert once to limited Rec.709.
    grade='scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p'
    # The downstream gate is in the shade. Lift its dark panels without
    # changing the exposure of adjacent shots or the overlaid typography.
    for shot,gamma in [(10,1.075),(11,1.22)]:
        a=frame(SHOTS[shot-1][0])-1
        b=frame(SHOTS[shot][0])-2
        grade+=f",eq=gamma={gamma}:gamma_weight=0.85:enable='between(n,{a},{b})'"
    cuts=','.join(f'{(frame(t)-1)/FPS:.5f}' for t,_ in SHOTS)
    cmd=['ffmpeg','-loglevel','warning','-stats','-y','-framerate',str(FPS),'-start_number','1','-i',str(jpg),
         '-f','ffmetadata','-i','chapters.ffmeta','-map','0:v:0','-map_metadata','1','-map_chapters','1','-an',
         '-vf',grade+',ass=passage.ass,fade=t=in:s=0:n=12,fade=t=out:s=2680:n=19',
         '-frames:v',str(END),'-c:v','libx264','-threads','8','-crf','16','-preset','fast','-pix_fmt','yuv420p',
         '-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
         '-force_key_frames',cuts,'-movflags','+faststart',str(media)]
    sp.run(cmd,check=True,cwd=work)
    meta=json.loads(sp.check_output(['ffprobe','-loglevel','error','-of','json','-show_streams','-show_format','-show_chapters',str(media)]))
    streams=[s for s in meta['streams'] if s['codec_type']=='video']
    assert len(streams)==1
    v=streams[0]
    assert v['codec_name']=='h264' and int(v['nb_frames'])==END
    assert v['width']==1920 and v['height']==1080 and v['avg_frame_rate']=='30/1'
    assert abs(float(v['duration'])-90)<.001 and len(meta['chapters'])==len(SHOTS)
    sp.run(['ffmpeg','-loglevel','error','-xerror','-i',str(media),'-map','0:v','-f','null','-'],check=True)
    sp.run(['ffmpeg','-loglevel','error','-ss','1.80','-i',str(media),'-frames:v','1','-q:v','2','-y',str(poster)],check=True)
    report={'passed':True,'full_decode':True,'file':media.name,'sha256':hashlib.sha256(media.read_bytes()).hexdigest(),
            'bytes':media.stat().st_size,'video':{k:v[k] for k in ('codec_name','pix_fmt','width','height','nb_frames','avg_frame_rate','duration')},
            'audio':False,'chapters':[q['tags']['title'] for q in meta['chapters']]}
    (work/'passage_movie.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n','utf8')
    print('VERIFIED',media,report['video'])
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--work',default='_通航制作')
    p.add_argument('--titles-only',action='store_true')
    args=p.parse_args()
    work=ROOT/args.work
    work.mkdir(exist_ok=True,parents=True)
    create(work)
    if not args.titles_only:encode(work)
if __name__=='__main__':main()
