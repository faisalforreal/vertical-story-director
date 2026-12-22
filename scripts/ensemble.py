"""Canonical costume pieces and rig motion in actor-local space."""
import json,beasts,melee
from pathlib import Path
from parts import *
LEADS=json.loads((Path(__file__).resolve().parents[1]/'assets/leads.json').read_text())
EXTRA='sprint vault long_jump land skid lunge uppercut parry dodge stagger haul brace salute guard kneel_reach whirlwind'.split()+list(melee.MOVES)
FACES='furious terrified hopeful skeptical relieved wink determined stunned'.split()
def resolve(value):
    value={'type':value} if isinstance(value,str) else dict(value)
    who=value.pop('lead',value.get('type'))
    if value.get('boss',who) in beasts.BESTIARY:return beasts.resolve(value)
    if 'boss' in value:raise ValueError('Unknown boss')
    if who not in LEADS:return value
    if value.get('type')==who:value.pop('type')
    return {**LEADS[who],**value}

def crown(d,tag,hair,c,t):
    b=d.box
    if not tag:return
    # Hair cap and nape wrap to the rear rather than facing the camera.
    b((0,.04,-.287),(.88,.65,.244),hair,.59)
    if tag=='comet':
        for j in range(5):
            with d.at((-.29+.145*j,.381,-.03),roll=-.55):
                b((0,0,0),(.23,.34+.16*sin(j*.78),.721),hair,.82)
        b((0,.235,-.008),(.95,.083,.842),c,.5)
        d.star((-.31,.246,.438),.102,0xff5626)
        for j in range(5):
            d.ball((.36+.05*j,.42+.103*sin(j)-.019*j*j,-.24-.084*j+.038*sin(t*6-j)),(.34-j*.043,)*3,hair)
        d.ball((.372,.47,-.195),(.31,.16,.24),c)
    elif tag=='frost':
        for i in (-1,1):
            with d.at((i*.356,.574,-.05),roll=i*.24):
                for j in range(5):
                    b((0,j*.052,0),(.288-.054*j,.078,.183),hair,.34)
                b((0,.048,.094),(.132,.142,.024),c)
            b((i*.42,-.032,.054),(.118,.29,.38),hair,.75)
        d.star((.314,.23,.381),.077,c)
    elif tag=='moon':
        for i in (-1,1):
            d.ball((i*.368,.383,-.177),(.435,)*3,hair)
            d.ball((i*.46,.46,-.115),(.173,)*3,c)
            b((i*.423,-.19,.091),(.099,.245,.123),gold,.62,.41)
        with d.at((-.212,.346,.381),roll=-.45):
            b((0,0,0),(.326,.063,.035),gold)
            d.star((-.114,.028,.028),.083,c)
    elif tag=='forge':
        for i in (-1,1):
            b((i*.493,.057,0),(.15,.386,.411),0xaa5630,.46,.76)
            b((i*.566,.081,.023),(.031,.258,.24),c,.52,-1.1)
            d.link((i*.468,.22,-.12),(i*.586,.493,-.126),.098,gold,.64)
        b((0,.414,-.013),(.193,.11,.85),0xcb6c32,.31,.56)
        d.star((0,.329,.437),.102,c)

def uniform(d,tag,c,t,w):
    b=d.box
    if tag=='comet':
        d.link((-.29,.61,.26),(.27,.14,.26),.088,ink)
        b((.235,.176,.276),(.236,.21,.104),0x80342d)
        for i in range(6):
            b((-.29-i*.118,.603+.096*sin(6*t-i*.8),-.285-.087*i),(.174,.147,.054),c)
    if tag=='frost':
        for j in range(7):
            v=j/6
            d.ball((-.15-.617*v,.084-.21*sin(pi*v)+.21*v+.064*sin(t*4+v*3),-.348-.213*v),(.294,)*3,ivory if j>=5 else 0x355486)
        b((0,.543,.181),(.75,.175,.303),ivory,.8)
    if tag=='moon':
        for i in (-1,1):d.link((i*.269,.56,.262),(0,.204,.281),.05,gold)
        d.star((0,.34,.302),.125,c)
    if tag=='forge':
        for i in (-1,1):
            b((i*.45,.481,0),(.326,.339,.625),0xb95d33,.46,.7)
            b((i*.456,.5,.317),(.236,.062,.04),c)
        d.ball((0,.37,.271),(.362,.362,.107),ink,.6)
        d.ball((0,.37,.332),(.224,.224,.041),c,-1.56)
        d.star((0,.37,.362),.108,ivory)

def altitude(a,u):
    act=a.get('do')
    if act=='skystrike':return melee.jump(u)*a.get('height',2.3)
    if act=='jump':return .85*4*u*(1-u)
    if act not in ('vault','long_jump'):return 0
    v=max(0,min(1,(u-.15)/.66))
    return 4*v*(1-v)*a.get('height',1.18)
def motion(a,start,end,u):
    act=a.get('do')
    v=u if act in ('walk','run','sneak','sprint') else smooth(u)
    if act in ('vault','long_jump'):v=max(0,min(1,(u-.15)/.66))
    if act=='skystrike':v=smooth((u-.1)/.77)
    if act=='skid':v=1-(1-u)**3
    if act=='lunge':v=smooth((u-.16)/.32)
    if act=='dodge':v=smooth((u-.05)/.39)
    return lerp(start,end,v)
def local(a,u):
    if '_parts' not in a:return a,u
    lo,hi,part=next((p for p in a['_parts'] if u<p[1]),a['_parts'][-1])
    return part,min(1,(u-lo)/(hi-lo))

def transformed(stack,p):
    x,y,z=p
    for origin,yaw,pitch,roll,size in reversed(stack):
        x,y=x*cos(roll)-y*sin(roll),x*sin(roll)+y*cos(roll)
        y,z=y*cos(pitch)-z*sin(pitch),y*sin(pitch)+z*cos(pitch)
        x,z=x*cos(yaw)+z*sin(yaw),z*cos(yaw)-x*sin(yaw)
        x,y,z=origin[0]+size*x,origin[1]+size*y,origin[2]+size*z
    return (x,y,z)
