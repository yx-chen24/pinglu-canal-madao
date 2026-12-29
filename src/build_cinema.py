"""Extend an ungraded 06. blender -b Madao.blend -P src/build_cinema.py -- _cine/test.blend [--mute]"""
from pathlib import Path
import bpy,sys,json
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'src'))
from cine_finish import walls,weather,lighting,details
import cine_water,cine_ops,cine_banks

def attach_cinema(with_sound=True):
    sc=next(s for s in bpy.data.scenes if s.name.startswith('06 '))
    assert '时段' not in sc
    main=bpy.context.window.scene
    bpy.context.window.scene=sc;sc.frame_set(1)
    info={}
    info['green']=cine_banks.apply(sc)
    cine_water.apply(sc)
    cine_ops.apply(sc)
    info['walls']=walls(sc)
    weather(sc)
    details(sc)
    info['practical']=lighting(sc)
    print('CINE',info,flush=True)
    if with_sound:
        se=sc.sequence_editor_create()
        assert not list(se.strips)
        path=root/'audio/Madao-ambience.wav'
        strip=se.strips.new_sound('马道 · 船机、岸边与输水',str(path),channel=1,frame_start=1)
        sc.render.use_sequencer=False
        sc.sync_mode='NONE'
        snd=strip.sound
        if hasattr(snd,'pack'):snd.pack()
        else:bpy.ops.file.pack_all()
        snd.filepath='//../audio/Madao-ambience.wav'
        print('PACK',snd.packed_file.size,strip.frame_final_duration,flush=True)
        assert snd.packed_file and strip.frame_final_duration==5400
    sc.frame_set(1)
    sc['写实']='光色随片中时间演变。灯具、人物和车辆为演示性布置，水面采用程序纹理。'
    if with_sound:sc['环境声']='Sound 合成素材。发动机随船速、开闭声随闸门、换水声随水位阶段。'
    sc['片场参数']=json.dumps(info,ensure_ascii=False,default=str)
    bpy.context.window.scene=main
    return sc

if __name__=="__main__":
    a=sys.argv[sys.argv.index('--')+1:]
    out=(root/a[0]).resolve()
    assert out!=Path(bpy.data.filepath).resolve()
    out.parent.mkdir(exist_ok=True,parents=True)
    attach_cinema('--mute' not in a)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
