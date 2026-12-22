"""Story-independent director. Run python studio.py --help."""
import argparse,json,sys,shutil,struct,subprocess as sp,os,tempfile,wave
from pathlib import Path
from functools import lru_cache
import numpy as np
import cv2 as cv
from scipy import signal,ndimage
from timeline import *
import film

ROOT=Path(__file__).resolve().parent.parent
LIB=ROOT/'assets'
def run(args,**kw):
    return sp.run(args,check=True,**kw)
def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def save(path,data):
    path.write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf8')
def speech(out,lines,args):
    cast={};texts=[]
    for i,name,voice,direction,text,cue in lines:
        cast[name]=[voice,direction]
        texts.append(dict(role=list(cast).index(name),text=text,delivery=cue))
    save(out/'story.json',dict(cast=list(cast.values()),lines=texts))
    if args.takes:
        for j in range(len(lines)):
            src=args.takes/f'{j}.wav'
            if src.is_file() and not (out/f'{j}.wav').exists():shutil.copyfile(src,out/src.name)
    if not args.captions:
        library=read(LIB/'story.json')
        shots=read(out/'episode.json')['shots']
        for j,(i,name,voice,_,text,_) in enumerate(lines):
            index=shots[i].get('sampleTake')
            if index is None or (out/f'{j}.wav').exists():continue
            check(type(index)==int and 0<=index<len(library['lines']),'Unknown sampleTake')
            line=library['lines'][index]
            check(line['text']==text and library['cast'][line['role']][0]==voice,'sampleTake must match line and voice')
            shutil.copyfile(LIB/'takes'/f'{index}.wav',out/f'{j}.wav')
    if args.gemini:
        run([sys.executable,ROOT/'scripts/voices.py',out])
    if not args.captions:
        check(all((out/f'{j}.wav').exists() for j in range(len(lines))),'Missing dialogue. Use --gemini, --takes DIR or --captions.')
def mix(out,doc,slots,lines,n,args):
    R=48000;N=n*1600
    result=np.zeros((N,2),np.float32);duck=np.ones(n);env=np.zeros(n)
    subs=[];nums={v[0]:i for i,v in enumerate(lines)}
    @lru_cache(None)
    def pcm(path):
        return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(path),'-ar','48000','-ac','1','-f','f32le','-']),'<f').copy()
    def hit(frame,kind,gain=.21,pan=0):
        src=pcm(args.bank/'effects'/f'{kind}.wav')
        a=frame*1600;x=src[:N-a]
        result[a:a+len(x)]+=x[:,None]*[gain*(1-pan),gain*(1+pan)]
    for slot in slots:
        sh=slot['shot'];f=slot['start'];end=f+slot['n'];i=slot['index']
        start=f+round(sh.get('delay',0)*30);stop=end
        duck[f:end]=sh.get('music',doc.get('music',.22))
        if i in nums and not args.captions:
            path=out/f'{nums[i]}.wav'
            x=pcm(path)
            nz=np.flatnonzero(abs(x)>max(.0005,.012*abs(x).max()))
            check(len(nz)>0,f'Silent recording {path.name}')
            x=x[max(0,nz[0]-1050):nz[-1]+2100]
            limit=(end-start)*1600-800;rate=max(1,len(x)/limit)
            check(rate<=1.65,f'Shot {i+1} speech too long. Increase sec or shorten dialogue. Reuse takes via --takes.')
            if rate>1:
                x=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-f','f32le','-ar','48000','-i','-','-af',f'atempo={rate}','-f','f32le','-'],input=x.tobytes()),'<f')
            if len(x)>limit:x=signal.resample(x,limit)
            x=.56*np.tanh(x*.263/max(.0001,np.sqrt(np.mean(x*x))))
            fade=min(220,len(x)//2);x[:fade]*=np.linspace(0,1,fade);x[-fade:]*=np.linspace(1,0,fade)
            a=start*1600;result[a:a+len(x)]+=x[:,None]
            stop=start+math.ceil(len(x)/1600)
            env[start:stop]=np.sqrt(np.mean(np.pad(x,(0,(stop-start)*1600-len(x))).reshape(-1,1600)**2,axis=1))
            duck[start:stop]*=.27
            print('Speech',nums[i],sh['speaker'],round(rate,2),'x')
        caption=sh.get('caption',sh.get('say',''))
        if sh.get('subtitles'):
            subs.extend((f+round(a*30),f+round(b*30),text) for a,b,text in sh['subtitles'])
        elif caption:
            words=caption.split();k=(len(words)+2)//3
            stop=min(end,max(stop,start+12*k))
            cuts=score.breaks(env,start,stop,k) if sh.get('syncCaptions',doc.get('syncCaptions',False)) and stop-start>=k*3 else [start+j*(stop-start)//k for j in range(k+1)]
            for j in range(k):
                text=' '.join(words[j*len(words)//k:(j+1)*len(words)//k])
                subs.append((cuts[j],cuts[j+1],text))
        if sh.get('foley',True):
            for base,p,q in slot['actors'].values():
              for lo,hi,a in base.get('_parts',[(0,1,base)]):
                offset=f+int(lo*slot['n']);span=max(1,int((hi-lo)*slot['n']))
                act=a.get('do');pan=min(.65,max(-.65,p[0]*.24))
                if act in ('walk','run','sneak','sprint'):
                    for j in range(2*a['steps']):hit(offset+int(j*span/(2*a['steps'])),'foot',.079 if act=='sneak' else .17,pan)
                if act in ('punch','kick','stomp','fall','throw','dash','spin','jump','catch','cast'):
                    hit(offset+int(span*(.96 if act=='jump' else .38)),'slam' if act in ('stomp','fall','jump') else 'swish',.22,pan)
            for e in slot['fx']:
                cue={'beam':'burst','lightning':'strike','magic':'ping','impact':'slam','ring':'pulse','confetti':'bell','sparks':'rattle'}.get(e['type'])
                cue=e.get('sound',cue)
                if cue:
                    start=e['start']
                    if e['type']=='meteor':
                        hit(f+start,'sweep',.19)
                        start+=round(e['length']/max(.001,1.6*e['speed']))
                    if start<slot['n']:hit(f+start,cue,min(.54,.27*e.get('force',1)))
        for mark in sh.get('sounds',[]):hit(f+int(mark[0]*30),*mark[1:])
    if duck.max()>0:
        with wave.open(str(args.bank/'aura_stone/beat-variation.wav')) as w:
            check((w.getnchannels(),w.getframerate(),w.getsampwidth())==(2,48000,2),'Beat must be 48k stereo PCM16')
            bed=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)/32768.
        loop=bed[:round(6*4*60/168*R)]
        result+=np.resize(loop,result.shape)*ndimage.gaussian_filter1d(duck,1.2).repeat(1600)[:,None]
    result=.86*np.tanh(result*(1.36 if lines and not args.captions else 2.1))
    result*=doc.get('masterGain',1)
    result[-5600:]*=np.linspace(1,0,5600)[:,None]
    with wave.open(str(out/'master.wav'),'wb') as w:
        w.setparams((2,2,R,0,'NONE',''));w.writeframes((result*32767).astype('<i2').tobytes())
    film.cues=subs
    save(out/'captions.json',subs)
    return np.clip(ndimage.gaussian_filter1d(env,.54)*4.48,0,1)

def finish(raw,slot,f):
    h,w=raw.shape[:2];p=raw[:,:,:3].copy()
    vig,dots=film.screen(w)
    active={e['type']:f-e['start'] for e in slot['fx'] if e['start']<=f<e['start']+e['length']}
    if 'impact' in active:
        gray=cv.cvtColor(p,cv.COLOR_RGB2GRAY)
        p=cv.cvtColor(np.where(gray>126+dots,243,10).astype('u1'),cv.COLOR_GRAY2RGB)
        film.lines(f,p,True)
        if active['impact']==2:p=255-p
    else:
        if slot['cam'] in ('close','eyes','medium','push','hands'):
            blur=cv.resize(cv.GaussianBlur(cv.resize(p,(w//4,h//4)),(9,9),1.65),(w,h))
            a=raw[:,:,3].astype('f')/255
            p=cv.blendLinear(p,blur,1-a,a)
        small=cv.resize(p,(w//5,h//5),interpolation=cv.INTER_AREA)
        mask=np.clip((small.max(axis=2).astype('f')-191)*.009,0,.54)
        small=(small*mask[:,:,None]).astype('u1')
        glow=cv.resize(cv.GaussianBlur(small,(13,13),2.85),(w,h))
        p=cv.multiply(cv.addWeighted(p,1.015,glow,.65,-5),vig,dtype=cv.CV_8U)
        if any(k in active for k in ['beam','lightning']):
            q=p.copy();film.lines(f,q,False);p=cv.addWeighted(q,.32,p,.68,0)
    if 'ink_wipe' in active:
        e=next(v for v in slot['fx'] if v['type']=='ink_wipe' and v['start']<=f<v['start']+v['length'])
        q=(f-e['start'])/e['length']
        y,x=np.ogrid[:h,:w]
        dist=np.abs(x/w+.14*y/h+.049*np.sin(.08*y+e['seed'])-(2.1*q-.45))
        p[dist<.36]=[(e['color']>>b)&255 for b in (16,8,0)]
        p[(dist>.33)&(dist<.345)]=[(e['color2']>>b)&255 for b in (16,8,0)]
    if 'hud' in slot['shot']:p=kinetics.bosspack.overlay(p,slot['shot']['hud'],f/(slot['n']-1))
    film.title(slot['start']+f,p)
    return p

def frames(doc,slots,env,w,exe,preview):
    for slot in slots:
        n=slot['n'];indices=sorted(set([0,n//2,n-1]+[e['start'] for e in slot['fx']])) if preview else range(n)
        with tempfile.TemporaryDirectory() as tmp:
            file=Path(tmp)/'frame.bin'
            with file.open('wb') as dst:
                for f in indices:
                    arr=build(doc,slot,f,env[slot['start']+f])
                    dst.write(struct.pack('<I',len(arr)));arr.tofile(dst)
            with sp.Popen([exe,file,str(w)],stdout=sp.PIPE) as process:
                for f in indices:
                    raw=process.stdout.read(w*(w*16//9)*4)
                    check(len(raw)==w*(w*16//9)*4,'Renderer stopped')
                    yield finish(np.frombuffer(raw,'u1').reshape(-1,w,4),slot,f)
                check(process.wait()==0,'Renderer failed')
        print('Shot',slot['index']+1,'/',len(slots),flush=True)

def sheet(out,images):
    thumbs=[]
    for j,pic in images:
        a=cv.resize(pic,(180,320),interpolation=cv.INTER_AREA)
        cv.putText(a,str(j),(6,17),0,.47,(0,0,0),3)
        cv.putText(a,str(j),(6,17),0,.47,(255,255,255),1)
        thumbs.append(a)
    while len(thumbs)%5:thumbs.append(thumbs[-1]*0)
    check(cv.imwrite(str(out),np.vstack([np.hstack(thumbs[k:k+5]) for k in range(0,len(thumbs),5)])[:,:,::-1]),'Sheet failed')

def verify(out,slots,n):
    path=out/'reel.mp4'
    info=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',path]))
    v,a=info['streams']
    check(int(v['nb_frames'])==n and v['avg_frame_rate']=='30/1' and int(a['channels'])==2 and abs(float(a['duration'])-n/30)<.06,'Stream mismatch')
    meter=run(['ffmpeg','-xerror','-nostats','-i',path,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True)
    summary=meter.stderr.split('Summary:')[-1];print(summary)
    times={s['start']+k for s in slots for k in [0,s['n']//2,s['n']-1]+[e['start'] for e in s['fx']]}
    video=cv.VideoCapture(str(path));pics=[];dark=[]
    for j in range(n):
        ok,frame=video.read();check(ok,'Decode failed')
        if frame.mean()<4:dark.append(j)
        if j in times:pics.append((j,cv.resize(frame,(180,320),interpolation=cv.INTER_AREA)[:,:,::-1]))
    video.release()
    sheet(out/'Review.jpg',pics)
    save(out/'review.json',dict(frames=n,seconds=n/30,nearBlack=dark,audio=summary,shots=[s['start'] for s in slots]))
    check(not dark,'Unexpected black frames, inspect review.json')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('story',help='example name or path to JSON')
    p.add_argument('out',type=Path,nargs='?')
    p.add_argument('--check',action='store_true')
    p.add_argument('--preview',action='store_true')
    p.add_argument('--gemini',action='store_true')
    p.add_argument('--takes',type=Path)
    p.add_argument('--captions',action='store_true',help='Explicitly skip speech')
    p.add_argument('--bank',type=Path,default=LIB/'bank')
    p.add_argument('--draft',action='store_true',help='360x640 test movie')
    args=p.parse_args()
    doc=expand(read(Path(args.story) if args.story.endswith('.json') else LIB/'examples'/(args.story+'.json')),read(LIB/'blocks.json'))
    slots,lines,n=compile_story(doc)
    print(doc['title'],n,'frames,',round(n/30,2),'seconds,',len(lines),'takes',flush=True)
    if args.check:return
    check(args.out,'Supply an output folder')
    check(not args.captions or not (args.gemini or args.takes),'Choose captions or speech')
    out=args.out.resolve()
    check(not out.is_relative_to(ROOT),'Write outside the skill')
    out.mkdir(parents=True,exist_ok=True)
    if any(out.iterdir()):
        check((out/'episode.json').exists() and read(out/'episode.json')==doc and not (out/'reel.mp4').exists(),'Choose a fresh output folder')
    save(out/'episode.json',doc)
    for tool in ('ffmpeg','ffprobe','g++'):check(shutil.which(tool),'Missing '+tool)
    if args.preview and not (args.gemini or args.takes) and not all('sampleTake' in doc['shots'][i] for i,*_ in lines):args.captions=True
    speech(out,lines,args)
    if not args.captions:
        score.fit(doc,lines,out)
        slots,lines,n=compile_story(doc)
    save(out/'timing.json',[dict(shot=s['index'],frame=s['start'],frames=s['n'],camera=s['cam'],fx=[[e['type'],e['start']+s['start']] for e in s['fx']]) for s in slots])
    env=mix(out,doc,slots,lines,n,args)
    np.savetxt(out/'mouth.txt',env,fmt='%.5f')
    w=360 if args.preview or args.draft else 720
    with tempfile.TemporaryDirectory() as tmp:
        exe=Path(tmp)/'stage.exe'
        run(['g++','-std=c++17','-O2','-ffast-math','-Wno-narrowing','-fopenmp',ROOT/'scripts/stage.cpp','-o',exe])
        it=frames(doc,slots,env,w,exe,args.preview)
        if args.preview:
            sheet(out/'Preview.jpg',enumerate(it));print(out/'Preview.jpg');return
        path=out/'rendering.mp4'
        with sp.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{w*16//9}','-r','30','-i','-','-i',out/'master.wav','-c:v','libx264','-threads','4','-preset','fast','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-b:a','224k','-movflags','+faststart',path],stdin=sp.PIPE) as enc:
            for pic in it:enc.stdin.write(pic.tobytes())
            enc.stdin.close();check(enc.wait()==0,'Encode failed')
        path.replace(out/'reel.mp4')
    verify(out,slots,n);print(out/'reel.mp4')
if __name__=='__main__':main()
