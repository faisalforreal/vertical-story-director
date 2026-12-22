"""Build one episode in a dedicated output folder. No installs or implicit network calls."""
import argparse, json, os, re, shutil, subprocess, sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
ASSETS=HERE.parent/'assets'
def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))
BASE=load(ASSETS/'story.json')
def check(ok,why):
    if not ok:raise SystemExit(why)

def validate(s):
    check(isinstance(s['title'],str) and s['title'].strip(),'Name the episode')
    check(len(s['cast'])==4 and len({v.lower() for v,_ in s['cast']})==4,'Use four different voices')
    check(len(s['lines'])==11,'Keep the 11 performance slots')
    check(.88<=s['cameraZoom']<=1.12,'cameraZoom must be 0.88 to 1.12')
    check(s['colors'].keys()==BASE['colors'].keys() and all(re.fullmatch('[a-fA-F0-9]{6}',v) for v in s['colors'].values()),'Use the template palette and six hex digits per color')
    last=cap=0
    for i,(x,b) in enumerate(zip(s['lines'],BASE['lines'])):
        start,end=x['start'],x['end']
        check(x['role']==b['role'] and x['text'].strip() and x['delivery'].strip(),f'Line {i}: keep the role and provide text and delivery')
        check(type(start)==type(end)==int and last<=start<end<=898 and end-start>=10,f'Line {i}: invalid or overlapping frames')
        last=end
        if not x.get('captions'):
            words=x['text'].split()
            count=(len(words)+2)//3
            x['captions']=[[start+j*(end-start)//count,start+(j+1)*(end-start)//count,' '.join(words[j*len(words)//count:(j+1)*len(words)//count])] for j in range(count)]
        for a,z,t in x['captions']:
            check(type(a)==type(z)==int and cap<=a<z<=898 and z-a>=7 and start-5<=a<end and z<=end+8 and t.strip() and len(t)<=48 and t.count('|')<=1 and '\n' not in t,f'Line {i}: check caption lengths and frame ranges')
            cap=z
        clean=lambda t:re.sub(r'[^a-z0-9]','',t.lower())
        check(clean(x['text'])==clean(' '.join(c[2] for c in x['captions'])),f'Line {i}: stale captions. Delete captions for that line to auto-split.')

def same_take(s,i):
    x,b=s['lines'][i],BASE['lines'][i]
    return all(x[k]==b[k] for k in ('role','text','delivery')) and s['cast'][x['role']]==BASE['cast'][b['role']]

def run():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('out',type=Path)
    p.add_argument('--story',type=Path,default=ASSETS/'story.json')
    p.add_argument('--takes',type=Path,help='Folder with numbered WAV files for changed lines')
    p.add_argument('--new',action='store_true',help='Write an editable JSON template to OUT and stop')
    p.add_argument('--bank',type=Path,default=ASSETS/'bank')
    p.add_argument('--gemini',action='store_true',help='Generate missing speech using Gemini')
    p.add_argument('--preview',action='store_true',help='Stop after contact tests and 35 preview frames')
    p.add_argument('--check',action='store_true',help='Validate without a render or API call')
    args=p.parse_args()
    if args.new:
        check(args.out.suffix.lower()=='.json','Use --new episode.json')
        for line in BASE['lines']:line.pop('captions')
        with args.out.open('x',encoding='utf8') as out:json.dump(BASE,out,indent=2,ensure_ascii=False)
        return
    s=load(args.story)
    validate(s)
    for tool in ('g++','ffmpeg','ffprobe'):
        check(shutil.which(tool),f'Missing {tool}')
    import numpy, scipy, cv2, PIL.ImageFont
    for font in ['georgiab.ttf','georgiaz.ttf']:
        PIL.ImageFont.truetype('C:/Windows/Fonts/'+font,60)
    import wave
    for f in (ASSETS/'bank').rglob('*.wav'):
        path=args.bank/f.relative_to(ASSETS/'bank')
        check(path.is_file(),f'Missing bank file {f.name}')
        with wave.open(str(path)) as w:
            stereo=f.name=='beat-variation.wav'
            check(w.getnchannels()==1+stereo and w.getsampwidth()==2 and w.getframerate()==48000 and w.getnframes()>(411428 if stereo else 0),f'Invalid bank format {path}')
    missing=[i for i in range(11) if not same_take(s,i)]
    print(s['title'],'| changed speech slots',missing,flush=True)
    if args.check:return
    out=args.out.resolve()
    check(not out.is_relative_to(HERE.parent),'Choose an output folder outside the skill')
    out.mkdir(parents=True,exist_ok=True)
    manifest=out/'story.json'
    if any(out.iterdir()):
        check(manifest.is_file() and load(manifest)==s and not (out/'reel.mp4').exists(),'Use a fresh folder for a changed story or another render')
    manifest.write_text(json.dumps(s,indent=2,ensure_ascii=False),encoding='utf8')
    for name in ['voices.py','contacts.py','mix.py','film.py','review.py']:
        shutil.copyfile(HERE/name,out/name)
    for f in (ASSETS/'bank').rglob('*.wav'):
        dest=out/'bank'/f.relative_to(ASSETS/'bank')
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(args.bank/f.relative_to(ASSETS/'bank'),dest)
    for i in range(11):
        if i not in missing:shutil.copyfile(ASSETS/f'takes/{i}.wav',out/f'{i}.wav')
        elif args.takes and (args.takes/f'{i}.wav').exists():
            shutil.copyfile(args.takes/f'{i}.wav',out/f'{i}.wav')
    need=[i for i in missing if not (out/f'{i}.wav').exists()]
    check(not need or args.gemini,f'Provide numbered WAVs {need} in {out} or authorize --gemini')
    cpp=(HERE/'square.cpp').read_text(encoding='utf8')
    palette={'0x'+v:'0x'+s['colors'][k] for k,v in BASE['colors'].items()}
    cpp=re.sub(r'0x[0-9a-f]{6}\b',lambda m:palette.get(m[0],m[0]),cpp)
    cpp=cpp.replace('L=W*lens;',f"L=W*lens*{float(s['cameraZoom'])};")
    (out/'square.cpp').write_text(cpp,encoding='utf8')
    def step(*args):
        env=os.environ.copy()
        if 'voices.py' not in args:env.pop('GEMINI_API_KEY',None)
        subprocess.run(args,cwd=out,check=True,env=env)
    step('g++','-std=c++17','-O2','-ffast-math','-Wno-narrowing','-fopenmp','square.cpp','-o','square.exe')
    if need:step(sys.executable,'voices.py')
    step(sys.executable,'mix.py')
    step(sys.executable,'contacts.py')
    step(sys.executable,'film.py','test' if args.preview else 'movie')
    if not args.preview:step(sys.executable,'review.py')
    print(out/('test.jpg' if args.preview else 'reel.mp4'))

if __name__=='__main__':run()
