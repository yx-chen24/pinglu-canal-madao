"""Titled engineering film and per-frame gauge from the same Blender 05 water model.
Existing original instrumental from the project repeats for two 90 s legs.
"""
import sys,json,subprocess as sp,hashlib
sys.dont_write_bytecode=True
from cycle_model import *
from passage_titles import head,timecode,color
from score_passage import probe,sha
D=R/'_cycle'
MEDIA=D/'Madao-cycle.mp4'
captions=[
'透视一线船闸，跟随两艘货船完成一次蓄水与回用',
'上游水位 62.10 米，下游水位 35.00 米',
'上游与闸室水面齐平，两扇人字门向门龛转动',
'下行船通过上闸首，驶入两道人字门之间',
'货船在闸室内停稳，此时水面仍与上游齐平',
'关好两端闸门，接下来透过底板看水往哪里走',
'闸室先给高位的一级池蓄水，船随水面下降',
'水路切到外侧的二级池，一级池停止接水',
'低位的三级池就在一级池下方，两个池有各自的通道',
'余水经中墩主廊道和下闸首，从下游格栅顶部排出',
'闸室降到 35.00 米，与下游齐平后开门',
'本次示例中，货船在闸内下降了 27.10 米',
'下行船通过下闸首，进入下游引航道',
'货船离开后，下闸门关闭，水仍留在三个池内',
'闸室与每个池分别连通，三个池之间没有串联放水',
'省略调度与等待，换看另一艘船从下游进入',
'下闸门重新打开，闸室仍保持下游水位',
'上行船驶向闸室，船首朝向上游',
'船减速停稳，等待闸室升水',
'两端闸门关闭后，先用低位池里的水',
'低位的三级池先回水，本段结束时闸室水位约 40.27 米',
'二级池接着回水，本段结束时闸室水位约 46.32 米',
'一级池最后回水，本段结束时闸室水位约 51.65 米',
'三个池回水后，最后约 10.45 米由上游补足',
'闸室回到 62.10 米，开启上闸门',
'货船向上游驶去，三个池也已回到起始水位',
'下行存水，上行回用，闸室完成一次升降循环',
'上行船离开，关闭上闸门',
'按本例库容计算，三个池共暂存并回用了约 19 万立方米水',
'沿着中墩的一侧，主廊道连接上、下闸首和闸室中部',
'两支横向进水廊道相距 12 米，侧面分组进水',
'水流在闸室中部垂直分流，再沿纵支廊道向两端输送',
'每个区段有两根出水支廊道，每根顶部设 12 个支孔',
'一线共 96 个支孔，孔长 5 米、宽 0.22 米，孔距 4.5 米',
'水从板下向两侧散开，裙梁底与闸底板之间留有 0.45 米净隙',
'每条省水池通道设置两扇工作阀，一用一备',
'每级池有两条通道，上翻后向池底逐渐扩大',
'四根横向廊道经格栅向上出水，消减水流能量']
assert len(captions)==len(SHOTS)
WHITE='F5F9FB';GOLD='FFD381';CYAN='65E6CF';MUTED='B2C9D6';DARK='051A2A'
def create():
    lines=[head.replace('一线下行过闸','地下输水与双向通航')]
    meta=[';FFMETADATA1','title=平陆运河 · 马道枢纽｜一闸水的去向']
    def send(a,b,text,layer):
        lines.append(f'Dialogue: {layer},{timecode(a)},{timecode(b)},Sans,,0,0,0,,{text}\n')
    def box(a,b,x,y,w,h,c,alpha=0,z=1):
        if min(w,h)<=0:return
        send(a,b,'{'+rf'\an7\pos({round(x)},{round(y)})\bord0\shad0\1c{color(c)}\1a&H{alpha:02X}&\p1'+'}'+
          f'm 0 0 l {round(w)} 0 {round(w)} {round(h)} 0 {round(h)}'+r'{\p0}',z)
    def text(a,b,x,y,s,n,c=WHITE,bold=False,anchor=4,numeric=False):
        tags=rf'\an{anchor}\pos({x},{y})\fs{n}\1c{color(c)}\b{int(bold)}'
        if numeric:tags+=r'\fnArial'
        send(a,b,'{'+tags+'}'+s,8)
    for i,(a,*_,name) in enumerate(SHOTS):
        b=SHOTS[i+1][0] if i+1<len(SHOTS) else END
        meta.extend(['[CHAPTER]','TIMEBASE=1/1000',f'START={round(a*1000)}',f'END={round(b*1000)}','title='+name])
        col=GOLD if a<90 else CYAN if a<180 else 'A0C7FF'
        section='下行' if a<90 else '上行' if a<180 else '构造'
        box(a,b,64,55,219+len(name)*41,82,DARK,18);box(a,b,64,55,6,82,col)
        text(a,b,96,95,section,34,col,True)
        text(a,b,180,96,f'{i+1:02d}',32,col,True,4,True)
        box(a,b,238,80,2,31,MUTED,120)
        text(a,b,266,95,name,43,WHITE,True)
        if not i:
            box(a,b,64,163,648,151,DARK,21)
            text(a,b,97,208,'平陆运河     /     船闸工程透视',34,CYAN)
            text(a,b,95,265,'一闸水的去向',64,WHITE,True)
        if a>=180:
            box(a,b,1405,55,452,82,DARK,30)
            text(a,b,1631,95,'结构示意   /   走线局部推定',32,MUTED,False,5)
        else:
            box(a,b,1460,55,397,82,DARK,25)
            text(a,b,1487,96,'闸室水位',34,WHITE)
            text(a,b,1826,96,'m',34,MUTED,False,6,True)
            if 35<=a<55 or 125<=a<145:
                for f in range(round(a*30),round(b*30)):
                    text(f/30,(f+1)/30,1779,96,f'{cs.levels(f/30)[0]:.2f}',49,col,True,6,True)
            else:text(a,b,1779,96,f'{cs.levels(a)[0]:.2f}',49,col,True,6,True)
        w=round(40*len(captions[i])+95)
        box(a,b,960-w//2,927,w,80,DARK,16)
        text(a,b,960,966,captions[i],44,WHITE,False,5)
        box(a,b,64,1032,1792,4,'254557')
        box(a,b,64,1032,1792*b/END,4,col)
        if a in (0,90,170):
            box(a,b,65,794,554,72,DARK,22)
            text(a,b,94,830,'示例水位   /   工况简化   /   时间压缩',32,MUTED)
    for start in (35,125):
        end=start+20.5;col=GOLD if start==35 else CYAN
        box(start,end,1370,187,487,652,DARK,10)
        text(start,end,1405,232,'同步横剖面',38,WHITE,True)
        text(start,end,1823,233,'示意水位   m',29,MUTED,False,6)
        box(start,end,1405,270,416,2,'34596A')
        # Diagram in common vertical datum. Chamber left, stacked I and III,
        # free-standing II to the right. Vertical magnification for legibility.
        y=lambda z:round(598-(z-25)*6.50)
        for j,(x,w,l,h) in enumerate([(1411,101,25,66.8),(1527,141,48.65,58.25),(1684,130,43.6,52.6),(1527,141,38.55,46.85)]):
            for edge in (x-5,x+w):box(start,end,edge,y(h),5,y(l)-y(h)+4,'ABC2CF')
            box(start,end,x-5,y(l),w+10,6,'ABC2CF')
        for x in [1559,1597,1635]:box(start,end,x,y(46.85),5,y(38.55)-y(46.85),'718B9A',0,4)
        text(start,end,1462,625,'闸室',31,MUTED,True,5)
        text(start,end,1597,352,'一级',30,MUTED,True,5)
        text(start,end,1749,390,'二级',30,MUTED,True,5)
        text(start,end,1597,541,'三级',30,MUTED,True,5)
        for j,x in enumerate((1470,1610,1750),1):
            text(start,end,x,679,['一级池','二级池','三级池'][j-1],31,TINT[j],True,5)
        box(start,end,1408,762,410,2,'34596A')
        text(start,end,1613,798,'金色箭头表示放水方向' if start==35 else '青色箭头表示充水方向',30,col,False,5)
        for f in range(start*30,round(end*30)):
            a=f/30;b=(f+1)/30;z=cs.levels(a);k=cs.process(a)[0]
            for j,(x,w,l) in enumerate([(1411,101,25),(1527,141,48.65),(1684,130,43.6),(1527,141,38.55)]):
                yy=y(z[j]);bar=col if j==k and k else TINT[j]
                box(a,b,x,yy,w,y(l)-yy,TINT[j],77,2)
                box(a,b,x,yy,w,4,bar,0,3)
                if j:
                    text(a,b,1330+140*j,722,f'{z[j]:.2f}',42,col if k==j else WHITE,True,5,True)
            for dx,off,w,h,c in [(0,-6,77,11,'E7F2F2'),(9,-17,59,10,'B7633F'),(46,-27,22,10,'D8E9EB')]:
                box(a,b,1423+dx,y(z[0])+off,w,h,c,0,5)
    (D/'cycle.ass').write_text(''.join(lines),'utf-8-sig')
    (D/'chapters.txt').write_text('\n'.join(meta)+'\n','utf8')
def encode():
    # Two 90-second original project cues and an editorial reprise during the technical details.
    score=R/'audio'/'Madao-score.wav'
    assert score.is_file()
    flt='[1:a]asplit=3[a][b][c];[c]atrim=start=45,asetpts=PTS-STARTPTS,afade=t=in:st=0:d=1.5[d];[a][b][d]concat=n=3:v=0:a=1,volume=-1.6dB[outa]'
    sp.run(['ffmpeg','-nostdin','-v','error','-xerror','-n','-i','engineering.mp4','-i',str(score),'-i','chapters.txt',
            '-filter_complex',flt,'-map','0:v:0','-map','[outa]','-map_metadata','2','-map_chapters','2',
            '-vf','ass=cycle.ass,fade=out:st=224.5:d=0.5','-c:v','h264_nvenc','-preset','p5','-rc','vbr','-cq','17','-b:v','0',
            '-pix_fmt','yuv420p','-colorspace','bt709','-c:a','aac','-b:a','224k','-movflags','+faststart',str(MEDIA)],cwd=D,check=True)
    info=probe(MEDIA)
    v,=[a for a in info['streams'] if a['codec_type']=='video']
    aud,=[a for a in info['streams'] if a['codec_type']=='audio']
    assert int(v['nb_frames'])==END*30 and v['width']==1920 and v['height']==1080
    assert abs(float(aud['duration'])-END)<.05 and len(info['chapters'])==len(SHOTS)
    sp.run(['ffmpeg','-v','error','-xerror','-i',str(MEDIA),'-map','0:v:0','-map','0:a:0','-f','null','-'],check=True)
    report=dict(filename=MEDIA.name,sha256=sha(MEDIA),duration=END,chapters=len(SHOTS),frames=END*30,full_decode=True,original_score_sha256=sha(score),
                method='05 透视模型同源网格、正交分镜、水位与时间轴。OpenGL 离屏渲染，添加同步剖面与中文字幕，复用项目配乐。')
    (D/'cycle_movie.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n','utf8')
    print(report,flush=True)
if __name__=='__main__':
    create()
    if '--preview' in sys.argv:
        # Keep the absolute film clock for the filter when decoding only one frame.
        for s in (2,37,42,52,109,132,142,202,212):
            sp.run(['ffmpeg','-v','error','-y','-ss',str(s),'-i','engineering.mp4','-frames:v','1','-vf',f'setpts=PTS+{s}/TB,ass=cycle.ass,scale=1120:-2','-q:v','2',f'sub{s}.jpg'],cwd=D,check=True)
    else:encode()
