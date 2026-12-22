"""Socket sampling for seeks, physical cues and shot choreography."""
import math
from players import person,rig
from parts import *
import vfx,combat_fx,bosspack
vfx.PRESETS.update(bosspack.PRESETS)
vfx.PRESETS.update(combat_fx.PRESETS)
from functools import lru_cache
vfx.PRESETS.update({
    'ejecta':dict(color='b59074',color2='efbb52',count=20,radius=1.65,speed=1,width=.113,seed=7,sound='rattle'),
    'trail':dict(color='52fff7',color2='fffaba',count=2,radius=.1,speed=1,width=.048,seed=2,sound='swish'),
    'ink_wipe':dict(color='1b1029',color2='ffffff',seed=1,sound='sweep')})
JOINTS='root hand left foot backfoot head core tail'.split()
def pivot(slot,name,f):
    a,p,q=slot['actors'][name]
    u=min(1,max(0,f/(slot['n']-1)))
    return rig.motion(a,p,q,u)
def joints(slot,cast,name,f):
    f=max(0,min(slot['n']-1,f))
    a,_,_=slot['actors'][name];u=f/(slot['n']-1)
    action,phase=rig.local(a,u)
    root=pivot(slot,name,f)
    d=Draw()
    person(d,cast[name],action,root,(slot['start']+f)/30,phase,0,list(slot['actors']).index(name))
    return {**d.joints,'root':(root[0],root[1]+rig.altitude(action,phase),root[2])}
def emit(d,slot,cast,positions,f,active,light,t,legacy):
    @lru_cache(None)
    def sample(name,j):return joints(slot,cast,name,j)
    def socket(name,j,bone):
        return sample(name,j)[bone]
    for e,v in active:
        kind=e['type']
        if kind=='ink_wipe':continue
        actor=e.get('from',[0,0,0])
        if kind not in vfx.PRESETS:
            if 'bone' in e:e={**e,'from':socket(actor,f,e['bone'])}
            if 'targetBone' in e:e={**e,'to':socket(e['to'],f,e['targetBone'])}
            legacy(d,e,positions,v,t)
            continue
        bone=e.get('bone','hand' if kind=='trail' else 'root')
        fixed=kind in ('ground_cracks','shockwave','ejecta','sigil','sword_rain')
        j=e['start'] if fixed else f
        if isinstance(actor,str):
            a=socket(actor,j,bone)
            velocity=tuple((x-y)*30 for x,y in zip(a,socket(actor,j-1,bone)))
        else:
            a=tuple(actor) if len(actor)==3 else (actor[0],0,actor[1]);velocity=(0,0,0)
        if fixed:a=(a[0],0,a[2])
        if kind in bosspack.PRESETS:
            bosspack.draw(d,e,a,v,t)
            continue
        if kind in combat_fx.PRESETS:
            b=e.get('to',[a[0],0,a[2]+3])
            if isinstance(b,str):b=socket(b,f,e.get('targetBone','root'))
            if len(b)==2:b=(b[0],0,b[1])
            combat_fx.draw(d,e,a,b,v,(f-e['start'])/30)
        elif kind=='trail':
            for strand in range(e['count']):
                prev=a
                for lag in range(1,min(13,f-e['start']+1)):
                    p=socket(actor,f-lag,bone)
                    q=(p[0],p[1]+strand*e['radius']*sin(lag*.32+e['speed']*t*6),p[2])
                    speed=min(1,math.dist(prev,q)*18)
                    if speed>.02:d.link(prev,q,e['width']*speed*(1-lag/13)*sqrt(e['force']),e['color'] if strand%2==0 else e['color2'],-1.6)
                    prev=q
        else:vfx.draw(d,e,a,v,(f-e['start'])/30,velocity)
        off=4 if e['color']>>16>(e['color']&255) else 0
        intensity=min(1.45,.76*e['force']*sin(pi*v))
        if intensity>light[off+3]:light[off:off+4]=[a[0],a[1]+(.5 if bone=='root' else 0),a[2],intensity]

def triggers(players,n):
    for name,(base,p,q) in players.items():
        for lo,hi,a in base.get('_parts',[(0,1,base)]):
            act=a.get('do');fo=a.get('force',1)
            def event(kind,phase,bone):
                return dict(type=kind,at=min(n-1,round((lo+phase*(hi-lo))*(n-1)))/30,**{'from':name},bone=bone,force=fo)
            if act in ('sprint','vault','long_jump','uppercut','whirlwind','lunge'):
                yield event('trail',0,'hand')
            if act in ('stomp','land','vault','long_jump','jump'):
                phase={'stomp':.38,'jump':.95,'land':.06}.get(act,.81)
                for kind in ('shockwave','ejecta'):yield event(kind,phase,'foot')
                if fo>1.2:yield event('ground_cracks',phase,'foot')
            if act in ('uppercut','lunge','parry'):
                yield event('speed_burst',.34,'root')
