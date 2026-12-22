"""Compile shot descriptions to independent, seekable frames."""
from players import *
from array import array
import math,re,titan,kinetics,vfx,score,encounters
CAMERAS={'wide':(1.05,5.6,.13),'low':(1.08,3.98,-.19),'high':(.74,5.6,.91),
 'close':(1.56,1.64,.018),'eyes':(1.65,1.16,0),'medium':(1.28,2.87,.048),
 'push':(1.34,3.43,.04),'orbit':(1.05,4.86,.17),'track':(1.04,3.87,.12),
 'feet':(.28,1.83,.03),'hands':(.98,1.85,.13),'pull':(1.1,3.54,.12)}
FX='beam sparks dust snow confetti ring lightning impact rain fireflies magic'.split()
SOUNDS='pulse bell swish sweep rattle slam strike gust rise ping burst foot air latch'.split()
VOICES='Kore Puck Iapetus Algenib Aoede Charon Fenrir Leda Orus Zephyr Gacrux Achird'.split()
def check(value,why):
    if not value:raise ValueError(why)
def bounded(value,lo,hi):
    return type(value) in (int,float) and math.isfinite(value) and lo<=value<=hi
def controls(part,tag):
    pose=part.get('pose',{})
    check(isinstance(pose,dict) and not set(pose)-{'left','right','lean','roll','nod','turn','sink','blink'},tag+'unknown pose control')
    for k,val in pose.items():
        if k in ('left','right'):check(isinstance(val,list) and len(val)==3 and all(bounded(v,-1.5,1.5) for v in val),tag+'invalid hand position')
        elif k=='blink':check(type(val)==bool,tag+'blink is boolean')
        else:check(bounded(val,0,.23) if k=='sink' else bounded(val,-70,70),tag+'pose outside limits')
    for key,lo,hi in [('gaze',-1,1),('propSize',.05,5),('yaw',-360,360)]:
        if key in part:check(bounded(part[key],lo,hi),tag+f'{key} must be numeric in [{lo}, {hi}]')
def rgb(c):
    check(isinstance(c,str) and re.fullmatch('[0-9A-Fa-f]{6}',c),'Expected six hex digits')
    return int(c,16)
def point(value):
    check(len(value) in [2,3] and all(math.isfinite(v) and abs(v)<=25 for v in value),'Expected [x,z] or [x,y,z]')
    return tuple(value) if len(value)==3 else (value[0],0,value[1])

def sequence(actor,duration,tag):
    """Return normalized boundaries for a string action or a weighted list."""
    act=actor.get('do','idle')
    if isinstance(act,str):return [(0,1,actor)]
    check(isinstance(act,list) and act and len(act)<=duration//3,tag+'bad action sequence')
    parts=[{'do':v} if isinstance(v,str) else v for v in act]
    weights=[v.get('weight',1) for v in parts]
    check(all(bounded(w,.00001,1e6) for w in weights),tag+'invalid weight')
    result=[];start=0
    for part,w in zip(parts,weights):
        end=start+w/sum(weights)
        check((end-start)*(duration-1)>=1,tag+'sub-action is shorter than one frame')
        controls(part,tag)
        check(set(part)<=set('do weight mood hold propSize gaze tint settled pose'.split()) and part.get('do') in ACTIONS,tag+'invalid sub-action')
        if 'tint' in part:part={**part,'tint':rgb(part['tint'])}
        if 'hold' in part:check(part['hold'] in [None,*PROPS],tag+'unknown held prop')
        if 'mood' in part:check(part['mood'] in MOODS,tag+'unknown emotion')
        result.append((start,end,{**actor,**part}));start=end
    return result
def substitute(value,bindings):
    if isinstance(value,str) and value.startswith('$'):
        check(value[1:] in bindings,'Missing block parameter '+value)
        return bindings[value[1:]]
    if isinstance(value,list):return [substitute(v,bindings) for v in value]
    if isinstance(value,dict):return {substitute(k,bindings):substitute(v,bindings) for k,v in value.items()}
    return value

def expand(doc,library=None):
    """Short form and full shots share one compiler."""
    check(sum(k in doc for k in ('shots','storyBeats','battle'))==1,'Use exactly one sequence mode')
    doc=dict(score.plan(encounters.plan(doc)))
    check(bounded(doc.get('masterGain',1),0,1),'masterGain must be between 0 and 1')
    check(bounded(doc.get('bpm',168),1,600),'Invalid bpm')
    doc['cast']={k:rig.resolve(s) for k,s in doc['cast'].items()}
    blocks={**(library or {}),**doc.get('blocks',{})}
    groups=[]
    for item in doc['shots']:
        if isinstance(item,dict) and 'use' in item:
            check(item['use'] in blocks,'Unknown block '+item['use'])
            groups.extend(substitute(blocks[item['use']],item))
        else:groups.append(item)
    shots=[];location=doc.get('world','forest')
    for item in groups:
        if isinstance(item,list):
            check(2<=len(item)<=7,'Use [actor, action, mood, line, camera, seconds, prop]')
            name,action,mood,line,cam,seconds,hold=item+([None]*(7-len(item)))
            actor=dict(do=action,mood=mood or 'calm')
            if hold:actor['hold']=hold
            item={'actors':{name:actor},'cam':cam or ('medium' if line else 'wide')}
            if seconds:item['sec']=seconds
            if line:item.update(say=line,speaker=name)
            if item['cam'] not in ('wide','high','pull','orbit'):item['focus']=name
        else:
            item=dict(item)
            if 'actors' not in item and item.get('speaker') in doc['cast'] and not item.get('offscreen'):
                item['actors']={item['speaker']:'talk'}
        location=item.get('world',location)
        if location in doc.get('sets',{}):
            setting=doc['sets'][location]
            item={**setting,**item,'world':setting['world'],
                  'props':setting.get('props',[])+item.get('props',[]),
                  'fx':setting.get('fx',[])+item.get('fx',[])}
        else:item['world']=location
        if 'beats' in item:
            check('sec' not in item,'Use either sec or beats')
            item['sec']=item['beats']*60/doc.get('bpm',168)
        shots.append(item)
    doc['shots']=shots
    doc.pop('sets',None)
    return doc

def compile_story(doc):
    cast=doc['cast']; frames=0; slots=[]; lines=[]; voices={}; positions={}
    check(doc['shots'] and cast,'Need shots and cast')
    for j,(name,s) in enumerate(cast.items()):
        check(s['type'] in LOOKS,name+' has unknown type')
        controls(s,name+' ')
        check(isinstance(s.get('adult',False),bool),name+' adult must be boolean')
        positions[name]=point(s.get('at',[(j-(len(cast)-1)/2)*1.32,0]))
        for key in ['skin','hair','coat','accent','rage']:
            if key in s:rgb(s[key])
        check(outfit(s)[4] in {v.split()[-1] for v in PRESETS.values()},'Unknown style')
        for key in ['size','head','build']:check(.35<=s.get(key,1)<=(24 if key=='size' and s.get('boss') else 2.6),'Bad proportions')
        check(s.get('mood','calm') in MOODS,'Unknown mood')
    world=doc.get('world','forest')
    prior={}
    for i,shot in enumerate(doc['shots']):
        tag=f'Shot {i+1}: '
        if shot.get('world',world)!=world:prior={}
        world=shot.get('world',world);check(world in WORLDS,tag+'unknown world')
        speaker=shot.get('speaker')
        cam=shot.get('cam','medium' if speaker else 'wide')
        check(shot.get('move') in [None,*vfx.MOVES] and bounded(shot.get('power',1),0,2),tag+'invalid camera move or power')
        check(shot.get('crowdType',LOOKS[0]) in LOOKS,tag+'unknown crowd type')
        check(cam in CAMERAS,tag+'unknown camera')
        for key in ('roll','angle'):check(bounded(shot.get(key,0),-360,360),tag+'invalid '+key)
        check(type(shot.get('seed',7))==int,tag+'seed must be an integer')
        duration=round(30*shot.get('sec',max(1.5,.37*len(shot.get('say','').split())+.4)))
        check(9<=duration<=900,tag+'use 0.3 to 30 seconds per shot')
        check(.45<=shot.get('zoom',1)<=2 and 0<=shot.get('delay',0)*30<duration-4,tag+'invalid zoom or dialogue delay')
        check(shot.get('crowdAction','idle') in ACTIONS,tag+'unknown crowd action')
        check(0<=shot.get('music',doc.get('music',.22))<=1,tag+'music must be between 0 and 1')
        score.cues(shot,duration)
        players={}
        for name,a in shot.get('actors',{}).items():
            check(name in cast,tag+'unknown actor '+name)
            a={'do':a} if isinstance(a,str) else a.copy()
            controls(a,tag)
            check(bounded(a.get('force',1),.1,3) and bounded(a.get('height',1),.2,4),tag+'invalid force or height')
            if cast[name].get('boss'):
                check(a.get('phase',1) in [1,2] and a.get('side',-1) in [-1,1],tag+'bad phase or side')
                check(a.get('do','idle') in ['idle',*rig.beasts.MOVES],tag+'unknown monster action')
                if 'target' in a:point(a['target'])
            else:check(isinstance(a.get('do'),list) or a.get('do','idle') in ACTIONS,tag+'unknown action')
            check(a.get('mood','calm') in MOODS,tag+'unknown mood')
            check(a.get('hold') in [None,*PROPS],tag+'unknown prop')
            if 'tint' in a:a['tint']=rgb(a['tint'])
            start=point(a.get('at',positions[name]));end=point(a.get('to',start))
            if start!=end and 'do' not in a:a['do']='walk'
            dx,dz=end[0]-start[0],end[2]-start[2]
            a['_delta']=(dx,dz)
            if 'yaw' not in a and 'yaw' not in cast[name]:
                a['yaw']=min(76,max(-76,math.degrees(atan2(dx,dz)))) if dx or dz else min(30,max(-30,-start[0]*21))
            if 'steps' not in a:a['steps']=max(1,round(duration/30*(2 if a.get('do')=='run' else 1.1)),math.ceil(math.hypot(dx,dz)/cast[name].get('size',1)/1.18))
            check(type(a['steps'])==int and 1<=a['steps']<=120,tag+'invalid steps')
            a.setdefault('settled',prior.get(name)==a.get('do'))
            if isinstance(a.get('do'),list):
                check(start==end,tag+'move across the set in a separate walk/run shot')
                a['_parts']=sequence(a,duration,tag)
            players[name]=(a,start,end);positions[name]=end
        prior={name:a['do'] for name,(a,_,_) in players.items() if 'do' in a}
        caption=shot.get('caption',shot.get('say',''))
        check(isinstance(caption,str) and len(caption.split())<=duration//3 and all(len(w)<32 for w in caption.split()),tag+'caption too long')
        if 'say' in shot:
            check(speaker in cast or speaker=='narrator',tag+'missing speaker')
            check(speaker in players or shot.get('offscreen') or speaker=='narrator',tag+'speaker absent')
            check(shot['say'].strip(),tag+'empty dialogue')
            spec=cast.get(speaker,doc.get('narrator',{}))
            voice=voices.get(speaker) or spec.get('voice') or next((v for v in VOICES if v not in voices.values() and v not in [s.get('voice') for s in cast.values()]),None)
            check(voice,tag+'assign an unused Gemini voice')
            if speaker not in voices:
                check(voice.lower() not in [v.lower() for v in voices.values()],tag+'duplicate voice')
                voices[speaker]=voice
            lines.append((i,speaker,voices[speaker],spec.get('direction','clear conversational storyteller'),shot['say'],shot.get('delivery','Natural and expressive.')))
        focus=shot.get('focus',speaker if speaker in players and cam not in ('wide','orbit','high','pull') else None)
        if focus is not None:check(focus in players,tag+'focus absent')
        check(type(shot.get('crowd',0))==int and 0<=shot.get('crowd',0)<=30,tag+'crowd out of range')
        check(shot.get('crowdMood','calm') in MOODS and bounded(shot.get('reactAt',0),0,duration/30),tag+'invalid crowd mood or cue')
        for key in ('sky','zenith','floor'):
            if key in shot:rgb(shot[key])
        for ob in shot.get('props',[]):
            check(ob['type'] in PROPS,tag+'unknown prop')
            check(bounded(ob.get('size',1),.01,20) and all(bounded(ob.get(k,0),-100,100) for k in ('spin','arc')),tag+'invalid prop controls')
            point(ob['at']);point(ob.get('to',ob['at']));rgb(ob.get('color','ffbe43'))
        fx=[]
        generated=list(kinetics.triggers(players,duration)) if shot.get('react',doc.get('react',False)) else []
        for item in list(shot.get('fx',[]))+generated:
            e={'type':item} if isinstance(item,str) else item.copy()
            check(e['type'] in FX or e['type'] in vfx.PRESETS,tag+'unknown fx')
            if e['type'] in vfx.PRESETS:
                e=vfx.configure(e)
                e['color2']=rgb(e['color2'])
            if e['type']=='trail':check(isinstance(e.get('from'),str),tag+'trail requires actor')
            for key,endpoint in [('bone','from'),('targetBone','to')]:
                if key in e:check(e[key] in kinetics.JOINTS and isinstance(e.get(endpoint),str),tag+'invalid socket')
            for k in ['from','to']:
                if k in e:
                    if isinstance(e[k],str):check(e[k] in players,tag+'effect actor absent')
                    else:point(e[k])
            for joint,ref in [('bone','from'),('targetBone','to')]:
                if e.get(joint) in ('core','tail'):check(cast[e[ref]].get('boss'),tag+'requires monster socket')
            e['color']=rgb(e.get('color','5bfaff'))
            e['start']=round(30*e.get('at',0))
            e['length']=round(30*e.get('sec',.18 if e['type']=='impact' else duration/30-e.get('at',0)))
            check(0<=e['start']<duration and e['length']>0,tag+'effect outside shot')
            fx.append(e)
        for mark in shot.get('sounds',[]):
            check(2<=len(mark)<=4 and mark[1] in SOUNDS and 0<=mark[0]<duration/30 and (len(mark)<3 or 0<=mark[2]<=2) and (len(mark)<4 or -1<=mark[3]<=1),tag+'invalid sound')
        if 'titan' in shot:
            check(shot['titan'] in titan.MODES,tag+'invalid titan camera')
            check(any(cast[n].get('boss') for n in players) or any(e['type'] in titan.HEIGHTS for e in fx),tag+'missing titan')
        if 'hud' in shot:
            hud=shot['hud']
            check(isinstance(hud,dict) and set(hud)<={'name','hp','title','color'},tag+'bad hud fields')
            for key,limit in [('name',20),('title',36)]:
                value=hud.get(key,'')
                check(isinstance(value,str) and int(key=='name')<=len(value)<=limit,tag+'invalid HUD '+key)
            rgb(hud.get('color','df2646'))
            hp=hud.get('hp',[1,1])
            check(isinstance(hp,list) and len(hp)==2 and all(bounded(x,0,1) for x in hp),tag+'invalid hp')
        if 'aim' in shot:point(shot['aim'])
        slots.append(dict(index=i,shot=shot,start=frames,n=duration,world=world,cam=cam,focus=focus,actors=players,fx=fx))
        frames+=duration
    check(30<=frames<=30*300,'Use 1 to 300 seconds total')
    return slots,lines,frames

def effect(d,e,positions,u,t):
    def resolve(q):
        if isinstance(q,str):
            x,y,z,s=positions[q];return (x,y+s*1.12,z+.53*s)
        return point(q)
    a=resolve(e.get('from',[0,1,0]));b=resolve(e.get('to',[0,2,0]))
    k=e['type'];c=e['color'];r=Random(178)
    if k in ('beam','lightning'):
        b=lerp(a,b,smooth(u*5));w=.019+sin(pi*u)*.051
        d.link(a,b,w,c,-1.65)
        for j in range(3):
            prev=a
            for i in range(1,19):
                v=i/18;theta=v*15+22*t+2.09*j
                x,y,z=lerp(a,b,v)
                scale=sin(pi*v)*(.15 if k=='beam' else .32)
                p=(x+scale*sin(theta),y+scale*(cos(theta) if k=='beam' else sin(i*101+int(t*18))),z+scale*cos(theta))
                d.link(prev,p,w*.32,c if j else ivory,-1.81);prev=p
        d.star(b,.29,c)
    if k=='ring':
        for j in range(44):
            def edge(h):return (a[0]+cos(h)*u*3,a[1]+.045,a[2]+sin(h)*u*3)
            d.link(edge(j*pi/22),edge((j+1)*pi/22),.063*(1-u)+.005,c,-1.4)
    if k in ('impact','beam','lightning','ring'):return
    for j in range(65):
        x,y,z=r.uniform(-4,4),r.random(),r.uniform(-2.6,1.36)
        theta=j*2.4
        if k in ('rain','snow','confetti','fireflies'):
            fy=(y-t*(.07 if k=='snow' else 1.42 if k=='rain' else .245))%1
            p=(x+.24*sin(theta+3*t),fy*5,z)
            if k=='rain':d.link(p,(p[0]+.06,p[1]+.23,z),.008,c,-1.03)
            elif k=='confetti':
                with d.at(p,roll=theta+8*t):d.box((0,0,0),(.041,.108,.018),[gold,cyan,0xff4259,0x84db57][j%4])
            else:d.ball(p,(.027,)*3,ivory if k=='snow' else gold,-1.55)
        else:
            h=u*(.41+2.67*y)
            p=(a[0]+h*cos(theta),a[1]+(u*(1-u)*y*3 if k!='magic' else h),a[2]+h*sin(theta))
            if k=='dust':d.ball(p,(.18*(1-u)+.02,)*3,0xa97d64)
            else:d.star(p,.006+.062*(1-u),gold if j%2 else c)

def build(doc,slot,f,mouth):
    sh=slot['shot'];u=f/(slot['n']-1);frame=slot['start']+f;t=frame/30
    world=slot['world'];d=Draw();positions={};cast=doc['cast']
    for name,(a,start,end) in slot['actors'].items():
        positions[name]=(*kinetics.pivot(slot,name,f),cast[name].get('size',1))
    focus=slot['focus'];cam=slot['cam']
    x,y,z,s=positions.get(focus,(0,0,0,1))
    h,dist,pitch=CAMERAS[cam]
    adult_focus=cast.get(focus,{}).get('adult',False)
    if adult_focus:
        h,dist={'close':(2.57,1.23),'eyes':(2.665,.742),'medium':(2.13,2.48),
                'hands':(1.58,1.47),'track':(1.53,3.59),'push':(2.29,3.37),
                'low':(1.63,3.72),'feet':(.33,1.48)}.get(cam,(1.54,dist))
    elif not focus and any(cast[name].get('adult') for name in positions):h+=.51
    aim=point(sh.get('aim',[x,y+h*s,z+(.24*s if cam in ('close','eyes','hands') else 0)]))
    if adult_focus and 'aim' not in sh and cam in ('close','eyes','hands'):
        anchor=kinetics.joints(slot,cast,focus,f)['hand' if cam=='hands' else 'head']
        aim=(anchor[0],anchor[1]-(.092*s if cam=='close' else 0),anchor[2]-.061*s)
    if cam in ('wide','high','orbit','pull') and not focus and positions:
        dist=max(dist,max(abs(q[0]-aim[0])*2.9+q[3]*2.11 for q in positions.values()))
    yaw=sh.get('angle',0)*pi/180+(.87*(smooth(u)-.5) if cam=='orbit' else 0)
    dist*=s*(1-(.47 if cam=='push' else -.95 if cam=='pull' else .055)*smooth(u))/sh.get('zoom',1)
    if sh.get('followHeight') and focus and not (adult_focus and cam in ('close','eyes','hands') and 'aim' not in sh):
        aa,phase=rig.local(slot['actors'][focus][0],u)
        aim=(aim[0],aim[1]+rig.altitude(aa,phase)*.71,aim[2])
    active=[(e,(f-e['start'])/e['length']) for e in slot['fx'] if e['start']<=f<e['start']+e['length']]
    shake=sum((1-v)*.067 for e,v in active if e['type']=='impact')
    camera=[*aim,yaw+shake*sin(f*3),pitch+shake*cos(f*2),dist,1.13,sh.get('roll',0)*pi/180+shake]
    if sh.get('move'):
        vel=tuple((x-y)*30 for x,y in zip((x,y,z),kinetics.pivot(slot,focus,max(0,f-1)))) if focus else (0,0,0)
        vfx.move(camera,sh['move'],u,t,sh.get('power',1),vel)
    if 'titan' in sh:titan.camera(camera,sh['titan'],slot,cast,positions,u)
    shadows=[(px,0,pz,.55*sc**2) for px,py,pz,sc in positions.values()]
    light=[0,1,0,0,0,1,0,0]
    for e,v in active:
        if e['type'] in ('beam','lightning','magic','sparks','ring'):
            pos=e.get('from',[0,1,0]);pos=point(pos) if not isinstance(pos,str) else (positions[pos][0],1,positions[pos][2])
            off=4 if e['type']=='sparks' else 0
            light[off:off+4]=[*pos,1.6*sin(pi*v)]
    if 'titan' in sh:titan.horizon(d,sh.get('seed',7))
    else:d.ops.extend(terrain(world,sh.get('seed',7)))
    count=sh.get('crowd',0)
    for j in range(count):
        q=(j%10-(min(count,10)-1)*.5)*.93
        delay=round(30*sh.get('reactAt',0))+(j%5 if 'reactAt' in sh else 0)
        response={'do':sh.get('crowdAction','idle'),'mood':sh.get('crowdMood','calm')} if f>=delay else {}
        person(d,{'type':sh.get('crowdType',LOOKS[(j*7+2)%len(LOOKS)]),'size':.7},response,(q,0,-2.35-j//10*.98),t+j,max(0,f-delay)/max(1,slot['n']-1-delay),0,j)
    for j,(name,(a,start,end)) in enumerate(slot['actors'].items()):
        v=u
        if '_parts' in a:
            lo,hi,part=next((p for p in a['_parts'] if u<p[1]),a['_parts'][-1])
            a=part;v=min(1,(u-lo)/(hi-lo))
        if name==sh.get('speaker'):
            a={**a,'mouthKey':score.pose(sh,f)}
        person(d,cast[name],a,positions[name][:3],t,v,mouth if name==sh.get('speaker') else 0,j)
    for ob in sh.get('props',[]):
        p=point(ob['at']);v=smooth(u);x,y,z=lerp(p,point(ob.get('to',p)),v)
        with d.at((x,y+ob.get('arc',0)*4*u*(1-u),z),yaw=t*ob.get('spin',0),size=ob.get('size',1)):
            prop(d,ob['type'],rgb(ob.get('color','ffbe43')),t)
    kinetics.emit(d,slot,cast,positions,f,active,light,t,effect)
    palette=[rgb(sh[k]) if k in sh else col for k,col in zip(('sky','zenith','floor'),WORLDS[world])]
    return array('f',[frame,*camera,*palette,WORLDS[world][3],*light,len(shadows),*(q for p in shadows for q in p),*d.ops,0])
