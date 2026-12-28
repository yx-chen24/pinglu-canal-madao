"""Run Blender in the background for each shot. Existing frames can be resumed."""
from pathlib import Path
import os,sys,subprocess as sp
sys.dont_write_bytecode=True
from passage_timing import SHOTS,frame,END
root=Path(__file__).resolve().parents[1]
def main():
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('blender')
    p.add_argument('--source',default='output/Madao.blend')
    p.add_argument('--work',default='_通航制作')
    p.add_argument('--first',type=int,default=1)
    p.add_argument('--last',type=int,default=len(SHOTS))
    args=p.parse_args()
    work=root/args.work
    work.mkdir(exist_ok=True,parents=True)
    frames=work/'frames'
    frames.mkdir(exist_ok=True)
    for i,(first,title) in enumerate(SHOTS,1):
        if not args.first<=i<=args.last:continue
        start=frame(first)
        stop=frame(SHOTS[i][0])-1 if i<len(SHOTS) else END
        print('START',i,start,stop,title,flush=True)
        flags=['--section'] if i==9 else ([] if i==1 else ['--frustum'])
        samples=6 if i in (1,2,4,14,16) else (4 if i==9 else 5)
        cmd=[args.blender,'--factory-startup','--disable-autoexec','-b','--python-exit-code','1','-P','src/render_passage.py','--',args.source,str(frames),'1920',str(samples),str(start),str(stop),'1','--resume']+flags
        with (work/f'part{i:02d}.log').open('wb') as out:
            sp.run(cmd,stdout=out,stderr=sp.STDOUT,check=True,cwd=root)
        assert all((frames/f'lock_{f:04d}.jpg').stat().st_size>16000 for f in range(start,stop+1))
        print('FINISHED',i,stop,flush=True)
if __name__=='__main__':main()
