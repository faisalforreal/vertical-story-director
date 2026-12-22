"""Local rendering implementation for the extra_fx data. All coordinates are socket-relative."""
import json,math
from functools import lru_cache
from pathlib import Path
from random import Random
from math import sin,cos,tau,pi
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from parts import ink,lerp,smooth
from anime import spike
import titan
PRESETS=json.loads((Path(__file__).resolve().parents[1]/'assets/extra_fx.json').read_text())

def draw(d,e,origin,u,time):
    k=e['type'];rng=Random(e['seed']);T=time*e['speed']
    c,h=e['color'],e['color2'];r=e.get('radius',1);y=e.get('height',1)
    n=e.get('count',1);w=e.get('width',.035);grow=smooth(u*3)
    def arc(point,width,col,count=44):
        a=point(0)
        for j in range(1,count+1):
            b=point(j/count);d.link(a,b,width,col,-1.55);a=b
    def crystal(a,b,diam=.15):spike(d,a,b,diam,c,h)
    def glyph(center,R):
        x,Y,z=center
        arc(lambda v:(x+R*cos(tau*v),Y+R*sin(tau*v),z),w,h)
    with d.at(origin,size=e.get('size',1)*math.sqrt(e['force'])):
        if k in titan.KINGS:return titan.king(d,e,T,u)
        if k in ('demon_king','shadow_giant','mech_titan'):
            mech=k=='mech_titan';shade=k=='shadow_giant'
            lift=.171*sin(T*3) if shade else .045*sin(T*3)
            if shade:
                for j in range(19):
                    theta=j*2.4+T
                    a=(cos(theta)*.74,0,sin(theta)*.51)
                    crystal((0,1.67+lift,0),a,.344)
            else:
                for side in (-1,1):
                    d.link((.31*side,1.24,0),(.44*side,.17,.04),.384,ink)
                    d.box((.44*side,.16,.09),(.546,.317,.744),c)
            with d.at((0,1.47+lift,0),yaw=.15*sin(T*2)):
                d.box((0,0,0),(1.22,1.17,.69),c,.23 if mech else .66)
                d.box((0,.872,0),(.68,.68,.62),ink if not shade else c,.46)
                for side in (-1,1):
                    with d.at((.164*side,.89,.327),roll=.23*side):
                        d.box((0,0,0),(.272,.074,.05),h,.45,-1.8)
                    arm=(side*.753,.311,0)
                    d.box(arm,(.54,.51,.61),c,.25,.62)
                    wrist=(side*(1+.19*sin(T)),.14-.68*cos(4*u+side*.36),.627)
                    d.link(arm,wrist,.414 if mech else .253,ink)
                    d.ball(wrist,(.38,)*3,h,-1.45)
                    if not mech:
                        crystal((side*.216,1.01,0),(side*.66,1.75,-.275))
                        for j in range(3):
                            crystal(wrist,(wrist[0]+side*.13*j,wrist[1]-.52+j*.08,.95),.088)
                        if not shade:
                            for j in range(5):
                                tip=(side*(2.07-.16*j),1.32-.51*j+.16*sin(3*T),-.544)
                                crystal((side*.48,.31,-.173),tip,.24)
                    else:
                        for j in range(4):d.box((side*.393,j*.081,.362),(.21,.035,.046),h,.12,-1.42)
                d.star((0,.156,.388),.226,h)
        elif k=='spider_queen':
            d.ball((0,1.29,-.91),(1.46,1.435,1.84),c)
            d.ball((0,1,.142),(1.09,.83,.968),c)
            for side in (-1,1):
                for j in range(4):
                    z=.68-j*.58
                    knee=(side*(1.17+.21*sin(j)),1.49+.33*sin(j),z)
                    toe=(side*(1.67+.22*sin(j)),.27*max(0,sin(T*5+j*pi+side)),z*1.37)
                    d.link((0,1,z*.42),knee,.181,c);crystal(knee,toe,.131)
                    d.ball(knee,(.178,)*3,h,-1.4)
                    d.ball((side*(.093+.083*j),1.09+.038*j,.61-.021*j),(.117,)*3,h,-1.72)
                crystal((side*.235,.842,.471),(side*.14,.366,.863),.142)
        elif k=='throne':
            for j in range(4):d.box((0,.091+j*.173,.13),(2.73-j*.38,.183,1.62-.152*j),c)
            d.box((0,1.63,-.53),(1.47,2.14,.26),c)
            for side in (-1,1):
                d.box((side*.687,.84,.071),(.242,.661,1.172),c)
                for j in range(4):crystal((side*(.19+j*.243),1.52,-.56),(side*(.19+j*.33),3.52-j*.337,-.74),.172)
            d.star((0,2.11,-.321),.353,h)
        elif k=='binding_chains':
            for j in range(n):
                angle=tau*(j+.5)/n
                root=(r*cos(angle),y if j%2 else 0,r*sin(angle))
                end=lerp(root,(.2*cos(angle),y*.5,.2*sin(angle)),smooth(2.6*u*e['speed']))
                for i in range(20):
                    with d.at(lerp(root,end,i/20),yaw=-angle,roll=(-1)**i*.61):
                        d.box((0,0,0),(w*3.34,w*1.6,w),c,.79,.74)
                d.star(end,w*4,h)
        elif k=='phoenix_wings':
            for side in (-1,1):
                for j in range(n):
                    v=j/n;angle=1.12-1.84*v+.13*sin(5*T+v)
                    tip=(side*(.24+r*grow*cos(angle)*(1.21-.53*v)),y+grow*r*sin(angle),-.56-v*.52)
                    root=(side*.22,y,-.211)
                    if grow:
                        crystal(root,tip,w*(2.4-v))
                        d.link(root,tip,w*.49,h,-1.76)
                        d.star(tip,.055+.033*sin(j+T*4),h)
        elif k=='domain_eye':
            for s in (-1,1):
                arc(lambda v:((v*2-1)*r,y+r*grow*.43*sin(pi*v)*s,-1),w,c)
            if grow:
                d.ball((0,y,-1),(r*.61,r*.75*grow,.26),h,-1.55)
                d.ball((.15*sin(T),y,-.83),(r*.21,r*.64*grow,.12),ink)
        elif k in ('time_stop','halo_blades','black_hole'):
            if not grow:return
            Y=1.67 if k=='time_stop' else y
            with d.at((0,Y,-.76),roll=.23*sin(T)):
                R=r*grow
                glyph((0,0,0),R)
                if k=='time_stop':
                    for j in range(12):
                        with d.at(roll=j*pi/6):d.box((0,.921*R,0),(.047,.174,.044),c,.15,-1.6)
                    for q in (1.3,4.1):d.link((0,0,0),(R*cos(q+u)*.733,R*sin(q+u)*.733,0),.057,c,-1.63)
                    for j in range(n):
                        with d.at((rng.uniform(-r,r),rng.uniform(-1,y-1),rng.uniform(-1,1)),roll=j):
                            d.box((0,0,0),(w*.43,w*2,w*.44),h,.143,-1.23)
                elif k=='halo_blades':
                    for j in range(n):
                        with d.at(roll=tau*j/n+T):
                            crystal((0,R*.88,0),(0,1.63*R,0),w*1.47)
                            d.link((0,R,0),(0,1.61*R,0),w*.45,c,-1.58)
                else:
                    d.ball((0,0,0),(R*1.89,)*3,0x080315,-1)
                    for j in range(n):
                        v=(rng.random()+T*.66)%1;a=j*2.4+v*6
                        def disk(q):return (q*cos(a+q),q*.28*sin(a+q),q*.63*sin(a+q))
                        D=R*(3-2*v)
                        d.link(disk(D),disk(D+.31),w,c if j%3 else h,-1.54)
        elif k=='blood_moon':
            d.ball((0,y,-5),(2*r,2*r,.39),c,-1.3)
            for j in range(n):
                X=((rng.random()+.035*T)%1-.5)*10;Y=rng.uniform(y-2.6,y+1.4)
                for side in (-1,1):d.link((X,Y,-4),(X+side*.179,Y+.103*sin(j+T*8),-4),.034,ink)
        elif k=='rune_pillars':
            for j in range(n):
                th=pi+(j+.5)*pi/n
                with d.at((r*cos(th),0,r*sin(th)),yaw=-th-pi*.5):
                    d.box((0,y*.5,0),(.47,y,.47),c)
                    for level in (.12,y):d.box((0,level,0),(.65,.24,.64),c)
                    for v in (.23,.52,.81):
                        with d.at((0,y*v,.244),roll=pi/4):d.box((0,0,0),(.169,.169,.028),h,.07,-1.52)
        elif k=='lava_arena':
            for l in range(2):
                arc(lambda v:((r+.081*sin(v*74+T+l))*cos(v*tau),.051,(r+.081*cos(v*91+T+l))*sin(v*tau)),.109,c if l else h,72)
            for j in range(n):
                a=rng.random()*tau;v=(rng.random()+.55*T)%1
                d.star((r*cos(a),v*2.54,r*sin(a)),.09*(1-v),h)

@lru_cache(None)
def font(size):
    for path in ('C:/Windows/Fonts/arialbd.ttf','DejaVuSans-Bold.ttf'):
        try:return ImageFont.truetype(path,size)
        except OSError:pass
    return ImageFont.load_default()
def overlay(frame,hud,u):
    im=Image.fromarray(frame);pen=ImageDraw.Draw(im);W=im.width
    before,after=hud.get('hp',[1,1])
    for value,level,w in [(hud['name'],.137,.053),(hud.get('title',''),.193,.027)]:
        size=round(W*w)
        while size>9 and pen.textlength(value,font=font(size))>.87*W:size-=1
        pen.text((W/2,level*W),value,anchor='mm',font=font(size),fill='#fff6df',stroke_width=max(1,W//190),stroke_fill='#140c21')
    for fraction,color in [(1,'#150f26'),(before+(after-before)*smooth((u-.58)*3),'#f7ce86'),(before+(after-before)*smooth((u-.43)*6),'#'+hud.get('color','df2646'))]:
        if fraction>0:pen.rectangle((.124*W,.229*W,(.124+.752*fraction)*W,.253*W),fill=color)
    return np.array(im)
