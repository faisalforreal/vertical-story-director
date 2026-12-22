"""Beat cards, voice fitting, phrase boundaries and manual alignment overrides."""
import math,wave,json
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d

CARDS={
 'establish':('wide','idle','calm',4),'pursuit':('track','sprint','determined',4),
 'alarm':('push','recoil','terrified',3),'decision':('close','nod','determined',3),
 'vault':('low','vault','focused',4),'clash':('wide','lunge','furious',3),
 'protect':('low','brace','focused',4),'aftermath':('high','kneel','sad',4),
 'question':('medium','talk','skeptical',4),'answer':('close','nod','calm',3),
 'return':('pull','wave','relieved',5),'reveal':('wide','idle','stunned',5), 'rescue':('medium','haul','determined',4), 'giant':('low','stomp','angry',5)}
def plan(doc):
    if 'storyBeats' not in doc:return doc
    doc=dict(doc)
    if 'shots' in doc:raise ValueError('Choose shots or storyBeats')
    doc['shots']=shots=[]
    for card in doc.pop('storyBeats'):
        item=dict(card)
        if 'beat' not in item:
            shots.append(item);continue
        kind=item.pop('beat');name=item.pop('who')
        camera,act,mood,units=CARDS[kind]
        actor=dict(do=act,mood=mood)
        actor.update(item.pop('pose',{}))
        actors={name:actor,**item.pop('with',{})}
        shot={'cam':camera,'actors':actors,**item}
        if 'sec' not in shot and 'beats' not in shot:
            speech=len(shot.get('say','').split())*.36+.38
            shot['beats']=max(units,math.ceil(speech*doc.get('bpm',168)/60))
        if 'say' in shot:shot.setdefault('speaker',name)
        if kind=='pursuit':shot.setdefault('move','chase')
        if kind in ('reveal','giant'):shot.setdefault('move','scale_reveal')
        if kind=='giant':
            shot.setdefault('power',.47)
            shot.setdefault('react',True)
            shot.setdefault('crowd',6)
            shot.setdefault('crowdAction','recoil')
            shot.setdefault('reactAt',.38*shot.get('sec',shot.get('beats',5)*60/doc.get('bpm',168)))
        if kind in ('vault','pursuit','clash'):shot.setdefault('react',True)
        if shot['cam'] not in ('wide','high','orbit','pull'):shot.setdefault('focus',name)
        shots.append(shot)
    return doc

def fit(doc,lines,out):
    # Keep roles and shot order fixed. Extend, never compress an existing shot.
    for idx,(i,*_) in enumerate(lines):
        sh=doc['shots'][i]
        if not sh.get('fitVoice',doc.get('fitVoice',False)):continue
        with wave.open(str(out/f'{idx}.wav'),'rb') as w:
            sec=w.getnframes()/w.getframerate()+sh.get('delay',0)+.13
        ticks=round(doc.get('bpm',168),4)/60
        if sh.get('snapVoice',False):sec=math.ceil(sec*ticks)/ticks
        sh['sec']=max(sec,sh.get('sec',1.5))

def breaks(env,start,stop,k):
    cuts=[start]
    for j in range(1,k):
        at=start+round(j*(stop-start)/k)
        pad=min(5,(stop-start)//(3*k))
        best=min(range(max(cuts[-1]+1,at-pad),min(stop,at+pad+1)),key=lambda f:env[f]+.007*abs(at-f))
        cuts.append(best)
    return cuts+[stop]

def cues(sh,n):
    for key in ('subtitles','mouthKeys'):
        prev=-1
        for a,b,value in sh.get(key,[]):
            if not (0<=a<b and a>=prev and round(30*b)<=n and round(30*a)<round(30*b)):raise ValueError('Bad '+key+' time')
            if key=='mouthKeys' and value not in ('rest','open','round','wide','teeth'):raise ValueError('Unknown mouth pose')
            if key=='subtitles' and (not isinstance(value,str) or not value or len(value)>44 or value.count('|')>1):raise ValueError('Invalid caption')
            prev=b
def pose(sh,f):
    return next((key for lo,hi,key in sh.get('mouthKeys',[]) if round(lo*30)<=f<round(hi*30)),None)
