import os,sys,subprocess as sp,time
from pathlib import Path
import cv2 as cv,numpy as np
from PIL import Image,ImageDraw,ImageFont
if __name__=='__main__':os.chdir(Path(__file__).parent)
cv.setNumThreads(3)
def pictures(frames,W):
    H=W*16//9
    proc=sp.Popen(['./square.exe',str(W),*map(str,frames)],stdout=sp.PIPE)
    for f in frames:
        data=proc.stdout.read(W*H*4)
        if len(data)!=W*H*4:raise RuntimeError((f,proc.poll()))
        img=np.frombuffer(data,'u1').reshape(H,W,4)
        yield f,img
    assert proc.wait()==0
def sheet(frames,name='test.jpg',n=5,W=360,raw=False,tw=216):
    rows=[]
    for f,img in pictures(frames,W):
        pic=img[:,:,:3] if raw else finish(f,img)
        pic=cv.resize(pic,(tw,tw*16//9),interpolation=cv.INTER_AREA)
        cv.putText(pic,str(f),(6,19),0,.54,(0,0,0),3,cv.LINE_AA)
        cv.putText(pic,str(f),(6,19),0,.54,(255,255,255),1,cv.LINE_AA)
        rows.append(pic)
    while len(rows)%n:rows.append(rows[-1]*0)
    cv.imwrite(name,np.vstack([np.hstack(rows[j:j+n]) for j in range(0,len(rows),n)])[:,:,::-1])
keys=[0,76,99,143,169,211,235,249,273,308,372,420,450,485,505,526,558,568,583,610,639,665,704,740,754,780,800,816,828,837,847,856,865,875,892]
if __name__=='__main__' and 'raw' in sys.argv:sheet(keys,raw=True)
from functools import lru_cache
# Frame out is exclusive. Text is composed at the delivery size.
import json
cues=[c for x in json.loads(Path('story.json').read_text(encoding='utf8'))['lines'] for c in x['captions']] if __name__=='__main__' else []
@lru_cache(None)
def card(text):
    caps=text.isupper()
    size=70 if caps else 66
    while True:
        font=ImageFont.truetype('C:/Windows/Fonts/'+('georgiab.ttf' if caps else 'georgiaz.ttf'),size)
        w=max(font.getlength(s) for s in text.split('|'))
        if w<601:break
        size-=2
    lines=text.split('|')
    image=Image.new('RGBA',(round(w)+42,len(lines)*size+34))
    draw=ImageDraw.Draw(image)
    for j,line in enumerate(lines):
        x=(image.width-font.getlength(line))*.5
        for shift,outline,edge in [(6,7,'#170e24'),(0,5,'#21142b')]:
            fg='#ffdf79' if caps else '#fffae8'
            if line in ('TOOK HIS.','SHADOW.'):fg='#81ffff'
            if line=='IF YOU BLINK':
                draw.text((x,j*size+9+shift),'IF YOU ',font=font,fill='#fff8e4',stroke_width=outline,stroke_fill=edge)
                x1=x+font.getlength('IF YOU ')
                draw.text((x1,j*size+9+shift),'BLINK',font=font,fill=fg,stroke_width=outline,stroke_fill=edge)
            else:draw.text((x,j*size+9+shift),line,font=font,fill=fg,stroke_width=outline,stroke_fill=edge)
    return np.array(image)
def title(f,p):
    for a,b,txt in cues:
        if a<=f<b:
            c=card(txt)
            s=np.interp(f-a,[0,2,5],[.91,1.082 if txt in ('IF YOU BLINK','TOOK HIS.') else 1.032,1]) if a else 1
            s*=p.shape[1]/720
            c=cv.resize(c,None,fx=s,fy=s,interpolation=cv.INTER_AREA if s<1 else cv.INTER_CUBIC)
            h,w=c.shape[:2]
            x=(p.shape[1]-w)//2;y=round(p.shape[0]*(.762 if a<840 else .749)-.5*h)
            roi=p[y:y+h,x:x+w]
            alpha=c[:,:,3:].astype('f')/255
            roi[:]=roi*(1-alpha)+alpha*c[:,:,:3]
@lru_cache(None)
def screen(W):
    H=W*16//9
    y,x=np.mgrid[:H,:W].astype('f')
    vignette=1.032-.155*((x/W-.5)**2*2.35+(y/H-.47)**2*2.72)
    dots=30*np.sin(x*(720/W)*.722)*np.sin(y*(720/W)*.722)
    return cv.merge([vignette]*3),dots
def lines(f,p,punch):
    h,w=p.shape[:2]
    r=np.random.default_rng(333+f//2)
    for j in range(151 if punch else 55):
        a=r.uniform(-3.14,3.14)
        start=r.uniform(.221,.642) if punch else r.uniform(.44,.81)
        def xy(d,ang):return (int(.5*w+w*d*np.cos(ang)),int(.484*h+w*d*np.sin(ang)))
        c=(12,10,18) if punch and j%3 else (255,255,255)
        b=r.uniform(.001,.022 if punch else .009)
        cv.fillConvexPoly(p,np.array([xy(start,a),xy(1.4,a-b),xy(1.4,a+b)],np.int32),c,cv.LINE_AA)
def haze(f,p):
    h,w=p.shape[:2];s=w/720
    if 246<=f<270:
        u=(f-246)/24
        for j in range(11):
            a=j*.571
            x=int(w*(.49+.83*u*np.cos(a)))
            y=int(h*(.622+.11*u*np.sin(a)-.12*u*u))
            cv.circle(p,(x,y),int((.05+.072*u)*w),tuple(c*(1-u) for c in (117,78,63)),-1)
    if 579<=f<722:
        u=np.interp(f,[579,616,659,660,722],[0,1,.54,1,0])
        for j in range(25):
            y=int(h*(.72+.214*np.sin(16*j)-.002*(f-620)))
            x=int(w*((j*.671+f*.006)%1.6-.3))
            cv.circle(p,(x,y),int(w*(.081+.049*np.cos(j*17))),tuple(c*u for c in (45,33,35)),-1)
def finish(f,img):
    H,W=img.shape[:2];s=W/720
    if f>=898:return np.zeros((H,W,3),'u1')
    vig,dots=screen(W)
    p=cv.cvtColor(img,cv.COLOR_RGBA2RGB)
    if 555<=f<564:
        gray=cv.cvtColor(p,cv.COLOR_RGB2GRAY)
        ink=np.where(gray>132+dots,243,11).astype('u1')
        p=cv.cvtColor(ink,cv.COLOR_GRAY2RGB)
        lines(f,p,True)
        if f==560:p=255-p
        return p
    # Shallow focus on isolated reactions. Keep multi-character staging readable.
    if 86<=f<225 or 343<=f<418 or 493<=f<555 or 735<=f<795 or 660<=f<735:
        small=cv.resize(p,(W//4,H//4),interpolation=3)
        blurred=cv.resize(cv.GaussianBlur(small,(11,11),1.8),(W,H))
        m=img[:,:,3].astype('f')*(.95/255)
        p=cv.blendLinear(p,blurred,1-m,m)
    if 145<f<156:
        p=cv.blur(p,(max(1,int(65*s*np.sin((f-145)*np.pi/11))),1))
    down=cv.resize(p,(W//5,H//5),interpolation=3)
    r,g,b=cv.split(down)
    # Bright amber and blue edge light. Keep whites in skin tones out of the glow pass.
    gl=cv.max(cv.subtract(g,177),cv.subtract(cv.max(r,b),220))
    light=cv.multiply(down,cv.merge([gl]*3),scale=.006)
    mini=cv.GaussianBlur(light,(11,11),2.1)
    broad=cv.resize(light,(W//16,H//16),interpolation=3)
    haze(f,broad)
    broad=cv.resize(cv.GaussianBlur(broad,(15,15),3.25),(W//5,H//5))
    glow=cv.addWeighted(mini,.48,broad,.52,0)
    p=cv.addWeighted(p,1.06,cv.resize(glow,(W,H)),.78,-12)
    p=cv.multiply(p,vig,dtype=cv.CV_8U)
    if 564<=f<582 or 522<=f<528:
        q=p.copy();lines(f,q,False)
        p=cv.addWeighted(q,.46,p,.54,0)
    if 522<=f<=534:
        strength=np.interp(f,[522,525,534],[.82,.27,0])
        y=round(H*.473)
        q=p.copy()
        cv.line(q,(0,y),(W,y),(149,255,255),max(1,round(4*s)),cv.LINE_AA)
        p=cv.addWeighted(p,1-strength,q,strength,0)
    title(f,p)
    return p
def movie():
    W=720
    command=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280','-r','30','-i','-','-i','master.wav','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','fast','-crf','16','-threads','4','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','224k','-movflags','+faststart','reel.mp4']
    proc=sp.Popen(command,stdin=sp.PIPE)
    start=time.time()
    for f,img in pictures(range(900),W):
        p=finish(f,img)
        proc.stdin.write(p.tobytes())
        if f%90==0:print(f,round(time.time()-start,1),flush=True)
    proc.stdin.close()
    assert proc.wait()==0
if __name__=='__main__':
    if 'test' in sys.argv:sheet(keys)
    if 'movie' in sys.argv:movie()





