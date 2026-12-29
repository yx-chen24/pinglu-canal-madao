"""Mix an original 90-second instrumental cue with the rendered Ma Dao animation.
Run with Python 3.11+ and FFmpeg/ffprobe. Existing deliverables are never replaced.
"""
import hashlib
import json
from pathlib import Path
import subprocess as sp

ROOT = Path(__file__).resolve().parents[1]
SILENT = ROOT / 'output/Madao-passage.mp4'
SOURCE = ROOT / 'audio/source/canal-score.wav'
WAV = ROOT / 'audio/Madao-score.wav'
MP3 = ROOT / 'audio/Madao-score.mp3'
FILM = ROOT / 'output/Madao-passage-music.mp4'
CHECKS = ROOT / 'references/核验/passage_music.json'

def probe(p):
    return json.loads(sp.check_output(['ffprobe', '-v', 'error', '-show_format',
        '-show_streams', '-show_chapters', '-of', 'json', str(p)]))

def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def video_hash(p):
    return sp.check_output(['ffmpeg', '-v', 'error', '-nostdin', '-i', str(p), '-map',
            '0:v:0', '-c:v', 'copy', '-f', 'hash', '-hash', 'sha256', '-'], text=True).strip()

def ff(*args):
    sp.run(['ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-n', *map(str, args)], check=True)

def one(meta, kind):
    stream, = (s for s in meta['streams'] if s['codec_type'] == kind)
    return stream

def music():
    for p in (WAV, MP3, FILM, CHECKS):
        if p.exists():
            raise FileExistsError(p)
    data = probe(SILENT)
    assert abs(float(data['format']['duration'])-90) < .001
    assert len(data['chapters']) == 16 and not any(s['codec_type']=='audio' for s in data['streams'])
    assert abs(float(probe(SOURCE)['format']['duration'])-90) < .001
    # Apply a fixed, measured gain. Keep the quieter middle and the natural decay.
    ff('-i', SOURCE, '-map', '0:a:0', '-af', 'volume=4.7dB,afade=t=in:d=0.08,afade=t=out:st=89:d=1',
       '-c:a', 'pcm_s16le', '-ar', 48000, '-ac', 2, WAV)
    ff('-i', WAV, '-codec:a', 'libmp3lame', '-q:a', 2, '-metadata', 'title=马道枢纽 · 随水而行',
       '-metadata', 'comment=原创器乐配乐 · Sound', MP3)
    mux(WAV, FILM, '轻音乐', 'zxx')
    result = verify(FILM, data)
    for p in (WAV, MP3):
        ff('-i', p, '-map', '0:a:0', '-f', 'null', '-')
        assert abs(float(probe(p)['format']['duration'])-90) < .065
    result.update(source_music='Sound · 原创器乐配乐，按影片分镜制作',
                  source_music_sha256=sha(SOURCE), score_wav_sha256=sha(WAV), score_mp3_sha256=sha(MP3))
    CHECKS.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', 'utf8')

def mux(track, output, name, language):
    ff('-i', SILENT, '-i', track, '-map', '0:v:0', '-map', '1:a:0', '-map_chapters', 0,
       '-map_metadata', 0, '-c:v', 'copy', '-c:a', 'aac', '-ar', 48000, '-ac', 2, '-b:a', '256k',
       '-metadata', 'title=平陆运河 · 马道枢纽一线下行过闸（'+name+'版）',
       '-metadata:s:a:0', 'language='+language, '-metadata:s:a:0', 'handler_name='+name,
       '-disposition:a:0', 'default', '-movflags', '+faststart', output)

def verify(p, original):
    data = probe(p)
    a = one(data, 'audio')
    v = one(data, 'video')
    assert all(abs(float(s['duration'])-90)<.002 for s in [data['format'],a,v])
    assert abs(float(a['start_time'])) < .001 and abs(float(v['start_time'])) < .001
    assert a['codec_name']=='aac' and a['sample_rate']=='48000' and a['channels']==2
    assert (v['codec_name'],v['width'],v['height'],v['avg_frame_rate'],v['nb_frames'])==('h264',1920,1080,'30/1','2700')
    def chapters(d):
        return [(x['start_time'],x['end_time'],x['tags']['title']) for x in d['chapters']]
    assert chapters(data)==chapters(original)
    vh = video_hash(p)
    assert video_hash(SILENT)==vh
    ff('-threads', 6, '-i', p, '-map', '0:v:0', '-map', '0:a:0', '-f', 'null', '-')
    analysis=sp.run(['ffmpeg','-nostdin','-nostats','-hide_banner','-i',str(p),'-map','0:a:0',
                     '-af','loudnorm=I=-17.5:LRA=11:TP=-1.5:print_format=json','-f','null','-'],
                    check=True,stderr=sp.PIPE).stderr.decode('utf8',errors='replace')
    metrics=json.loads(analysis[analysis.rindex('{'):analysis.rindex('}')+1])
    assert float(metrics['input_tp']) < -1 and -21 < float(metrics['input_i']) < -13
    result=dict(file=p.name,sha256=sha(p),seconds=90,frames=2700,chapters=len(chapters(data)),chapters_match=True,
        video_stream_unchanged=True,video_hash=vh,full_decode=True,audio='AAC stereo 48 kHz',
        lufs=float(metrics['input_i']),true_peak_dbtp=float(metrics['input_tp']),range_lu=float(metrics['input_lra']))
    print(json.dumps(result,ensure_ascii=False),flush=True)
    return result

if __name__=='__main__':
    music()
