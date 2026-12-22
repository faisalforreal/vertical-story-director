"""Edit the supplied PCM in memory. All timing uses frames on the picture clock."""
import os, subprocess as sp, wave
import numpy as np
from scipy import signal,ndimage
from pathlib import Path
os.chdir(Path(__file__).parent)
R=48000
rng=np.random.default_rng(47)
t=np.arange(R*30)/R
def read(path):
    with wave.open(str(path)) as w:
        x=np.frombuffer(w.readframes(10**7),'<i2').astype(float)/32768
        return x.reshape(-1,2) if w.getnchannels()==2 else x
def fade(x,n=240):
    n=min(n,len(x)//2)
    y=np.linspace(0,1,n)
    x[:n]*=y
    x[-n:]*=y[::-1]
    return x
def norm(x,amp=1):return x*amp/np.max(abs(x))
speech=t*0
duck=t*0+1
mouth=np.zeros((900,3))
import json
timings=[(line['role']-1,line['start'],line['end']) for line in json.loads(Path('story.json').read_text(encoding='utf8'))['lines']]
for i,(actor,start,end) in enumerate(timings):
    raw=sp.check_output(['ffmpeg','-v','error','-i',f'{i}.wav','-ac','1','-ar','48000','-f','f32le','-'])
    x=np.frombuffer(raw,'<f')
    active=np.flatnonzero(abs(x)>.012*abs(x).max())
    x=x[max(0,active[0]-1200):active[-1]+2400]
    budget=(end-start)*1600
    # Shorten only the quiet middle of long pauses before speeding up speech.
    level=np.max(abs(x[:len(x)//480*480].reshape(-1,480)),axis=1)
    quiet=level<level.max()*.017
    edges=np.flatnonzero(np.diff(np.r_[False,quiet,False].astype(int))).reshape(-1,2)
    for lo,hi in sorted(edges,key=lambda pair:-pair[0]):
        cut=min((hi-lo-12)*480,len(x)-budget)
        if cut<=0:continue
        pos=(lo+6)*480
        blend=np.linspace(0,1,240)
        join=x[pos-240:pos]*(1-blend)+x[pos+cut-240:pos+cut]*blend
        x=np.concatenate([x[:pos-240],join,x[pos+cut:]]).astype('<f')
    rate=max(1,len(x)/(budget-800))
    if rate>1:
        x=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-f','f32le','-ar','48000','-i','-','-af',f'atempo={rate}','-f','f32le','-'],input=x.tobytes()),'<f')
    if len(x)>budget:x=signal.resample(x,budget)
    x=fade(.54*np.tanh(x*.29/np.sqrt(np.mean(x*x))))
    a=start*1600;b=a+len(x)
    speech[a:b]+=x
    duck[max(0,a-4000):b]=.24
    tmp=t*0;tmp[a:b]=x
    env=np.sqrt(np.mean(tmp.reshape(900,-1)**2,axis=1))
    if actor>=0:mouth[:,actor]+=ndimage.gaussian_filter1d(np.clip((env-.018)/.206,0,1),.47)
    if actor==2:
        for j in [2340,4320,6840]:speech[a+j:b+j]+=.077*x
    print(i,start,round(b/1600,1),round(rate,2),''.join('._oO'[min(3,int(v*17))] for v in env[start:end]))
np.savetxt('lips.txt',mouth,fmt='%.5f')
bank=Path('bank')
beat=read(bank/'aura_stone/beat-variation.wav')
bar=240/168
music=np.zeros((len(t),2))
for f,end,offset in [(0,343,0),(418,493,2),(555,812,0),(878,898,2)]:
    a=f*1600;b=end*1600
    y=np.vstack([beat[:round(6*bar*R)],beat])[round(offset*bar*R):][:b-a]
    music[a:b]=y*np.interp(t[a:b],[a/R,a/R+.006,b/R-.055,b/R],[0,.43,.43,0])[:,None]
music*=ndimage.gaussian_filter1d(duck[::480],6).repeat(480)[:,None]
fx=music*0
def put(f,x,amp,pan=0):
    a=round(1600*f);x=fade(norm(x[:len(t)-a],amp),90)
    fx[a:a+len(x)]+=x[:,None]*[1-pan,1+pan]
def sample(f,n,g,p=0,rate=1):
    x=read(bank/'effects'/(n+'.wav'))
    put(f,signal.resample(x,int(len(x)/rate)),g,p)
for cue in [(0,'pulse',.20),(42,'bell',.08,-.3),(84,'swish',.12),(146,'sweep',.17,.14),(227,'rattle',.12),(238,'sweep',.22),(246,'slam',.46),(246,'strike',.31),(249,'rattle',.14),(269,'gust',.18),(303,'swish',.11),(418,'strike',.21),(437,'slam',.19),(452,'rise',.13),(467,'bell',.11),(517,'swish',.13),(522,'ping',.20),(539,'sweep',.28,0,.63),(555,'burst',.35),(555,'slam',.49),(563,'gust',.31),(571,'strike',.35,.19),(578,'rattle',.14),(592,'foot',.24,.2),(605,'rattle',.15,-.24),(616,'foot',.24),(632,'slam',.22),(657,'air',.09),(670,'latch',.09),(753,'ping',.12,0,1.5),(810,'swish',.105),(826,'gust',.12),(878,'pulse',.22)]:
    sample(*cue)
for f,amp in [(0,.24),(246,.47),(418,.23),(437,.24),(555,.54),(570,.36),(632,.26),(878,.45)]:
    u=np.arange(42000)/R
    put(f,np.sin(2*np.pi*(46*u-6*u*u-1.9*np.exp(-25*u)))*np.exp(-4*u),amp)
for f in [522,753,878]:
    u=np.arange(22000)/R
    put(f,(np.sin(2*np.pi*1320*u)+.55*np.sin(2*np.pi*1980*u))*np.exp(-9*u),.12)
u=np.arange(R*2)/R
put(89,np.sin(2*np.pi*(910*u+95*u*u)+2*np.sin(64*u))*np.sin(np.pi*u/2),.023)
for f in range(839,878,8):sample(f,'foot',.135,(858-f)*-.016,1.24+(f%3)*.1)
for f in [246,570,592,616]:
    for j in range(13):
        u=np.arange(4100)/R
        put(f+rng.uniform(1,15),np.sin(6.283*rng.uniform(600,4700)*u)*np.exp(-68*u),rng.uniform(.022,.084),rng.uniform(-.5,.5))
wind=signal.sosfilt(signal.butter(3,[115,700],fs=R,btype='band',output='sos'),rng.normal(size=len(t)))
out=.78*np.tanh((music+fx+(speech+norm(wind,.012))[:,None])*1.21)
out*=np.interp(t,[0,29.83,29.93,30],[1,1,0,0])[:,None]
with wave.open('master.wav','wb') as w:
    w.setparams((2,2,R,0,'NONE',''));w.writeframes((32767*out).astype('<i2').tobytes())



