"""Local drawing adapter for the Claude preset data and force-aware studio effects."""
from math import sin,cos,tau,pi,sqrt
import json,combat_fx
from random import Random
from pathlib import Path
from parts import lerp,smooth
PRESETS=json.loads((Path(__file__).resolve().parents[1]/'assets/effect_presets.json').read_text())
MOVES='crash_zoom whip spin rise top_drop dutch handheld chase scale_reveal rack_in'.split()
LIMITS={'size':(.3,24),'radius':(.1,6),'height':(.1,10),'speed':(0,8),'width':(.005,.3),'seed':(0,9999),'count':(1,80),'force':(.1,3)}
def configure(e):
    params=PRESETS[e['type']]
    unknown=e.keys()-params.keys()-{'type','at','sec','from','force','bone'}
    if e['type'] in combat_fx.AIMED:unknown-= {'to','targetBone'}
    if unknown or 'sound' in e:raise ValueError(f'Unsupported preset parameters {unknown}')
    e={**params,'force':1,**e}
    for k,(lo,hi) in LIMITS.items():
        if k not in e:continue
        if type(e[k]) not in (float,int) or not lo<=e[k]<=hi or (k in ('count','seed') and type(e[k])!=int):raise ValueError('Invalid '+k)
    return e

def move(camera,kind,u,t,k,velocity):
    v=smooth(u);rush=1-smooth(u*4)
    if kind=='crash_zoom':camera[5]*=1+.86*rush*k
    elif kind=='whip':camera[3]+=.93*k*rush
    elif kind=='spin':camera[3]+=2.25*k*(v-.5)
    elif kind=='rise':camera[4]+=k*(.78*v-.18)
    elif kind=='top_drop':
        camera[4]+=k*(1-smooth(u*1.65))
        camera[5]*=1+.53*k*(1-v)
    elif kind=='dutch':camera[7]+=k*(.23-.11*v)
    elif kind=='handheld':
        camera[3]+=.018*k*sin(11*t);camera[4]+=.013*k*cos(t*15)
    elif kind=='chase':
        camera[0]+=max(-.43,min(.43,velocity[0]*.115))*k
        camera[7]-=.038*k*sin(pi*u)*velocity[0]
    elif kind=='scale_reveal':
        camera[5]*=1+1.35*v*k;camera[4]+=(v*.66-.28)*k
    elif kind=='rack_in':
        camera[5]*=1+.57*k*(1-v);camera[6]*=1+.23*k*(1-v)
    camera[4]=max(-.32,min(1.48,camera[4]))
    if camera[1]+camera[5]*sin(camera[4])<.08:camera[4]=0

def draw(d,e,a,u,time,velocity=(0,0,0)):
    k=e['type'];r=Random(e['seed']);n=e['count'];primary=e['color'];accent=e['color2']
    F=e['force'];R=e['radius']*sqrt(F);H=e.get('height',1);T=time*e['speed']
    w=e['width']*sqrt(F);fade=smooth(u*6)*smooth((1-u)*6)
    def pos(x,y,z):return (a[0]+x,a[1]+y,a[2]+z)
    def radial(angle,radius,y=.046):return pos(radius*cos(angle),y,radius*sin(angle))
    def line(p,q,size,color):
        if size>.0006:d.link(p,q,size,color,-1.64)
    def curve(fn,N,size,color):
        if size<=.0006:return
        prev=fn(0)
        for i in range(1,N+1):
            point=fn(i/N);line(prev,point,size,color);prev=point
    def ring(rad,y,size,color):
        curve(lambda v:radial(tau*v,rad,y),36,size,color)
    if k=='sigil':
        R*=smooth(u*3);w*=fade;n=max(3,min(n,12))
        ring(R,.05,w,primary);ring(.82*R,.05,w*.47,primary)
    if k=='shield_dome':
        R*=smooth(4*u);w*=fade
        for i in range(3):ring(R*cos(i*.45),.05+1.6*R*H*sin(i*.45),w,accent)
    if k=='energy_orb':
        size=R*smooth(u*1.9)
        if size>.001:
            d.ball(pos(0,H,.45),(size,)*3,primary,-1.5)
            d.ball(pos(0,H,.45+.33*size),(size*.53,)*3,accent,-2)
    if k=='portal':
        R*=fade
        curve(lambda x:pos(.8*R*cos(tau*x),H+R*sin(tau*x),-.61),42,w*1.5,accent)
    if k=='shockwave':
        for j in range(32):
            v=min(1,u*2);s=.094*(1-v)+.008
            if v<1:d.ball(radial(j*2.4,R*v*r.uniform(.4,1),F*v*(1-v)*r.uniform(.4,2)),(s,)*3,0x988267)
    if k=='sky_pillar':
        R*=fade;line(pos(0,0,-.32),pos(0,H,-.32),R*.29,accent)
        for j in range(3):ring(R*(1+(T+j/3)%1*2.5),.05,w*fade,primary)
    for i in range(n):
        h=tau*i/n;c=accent if i%3==0 else primary
        if k=='aura_flame':
            v=(T*r.uniform(.65,1.27)+r.random())%1
            def flame(s):
                q=v+.31*s
                return radial(h+.29*sin(11*q+i),R*(1-.53*q),q*H)
            curve(flame,6,w*fade*(1-.6*v),c)
        elif k=='aura_spiral':
            def spiral(s):
                q=s*smooth(u*3)
                return radial(h+T*5+q*9,R*(1-.36*q),.08+q*H)
            curve(spiral,38,w*fade,primary)
            for j in range(5):d.star(spiral(j/5),.001+w*1.32*fade,accent)
        elif k=='aura_rings':
            v=(i/n+T*.8)%1;ring(R*(1-.35*v),v*H,w*fade*sin(pi*v),c)
        elif k=='shockwave':
            v=u*e['speed']*1.5-.18*i
            if 0<v<1:ring(R*(1-(1-v)**3),.048,w*(1-v),c)
        elif k=='ground_cracks':
            prev=pos(0,.031,0)
            for j in range(1,9):
                p=radial(h+r.uniform(-.27,.27),R*j/8,.033)
                if j/8<=smooth(3*u*e['speed']):
                    d.link(prev,p,w*(1-j*.098),0x24162e)
                    line(prev,(p[0],.052+p[1],p[2]),w*.49*(1-j*.1),accent if j<4 else primary)
                prev=p
        elif k=='lightning_dome':
            g=Random(e['seed']*101+i+1009*int(T*13))
            end=radial(h,R*g.uniform(.13,.84),R*g.uniform(.56,1.2))
            def fork(q):
                p=lerp(radial(h+.43,R),end,q)
                return tuple(z+sin(pi*q)*g.uniform(-.24,.24) for z in p)
            curve(fork,9,w*fade,c)
        elif k=='energy_orb':
            v=(r.random()+1.55*T)%1;dy=r.uniform(-.94,.94)
            def ray(q):return pos(q*cos(h),H+dy*q,.45+q*.64*sin(h))
            line(ray(size+1.27*(1-v)),ray(size+.65*(1-v)),w*v*fade,c)
        elif k=='sky_pillar':
            line(radial(h+2*T,R),radial(h+.43+2*T,R,H),w*fade,c)
        elif k=='debris_rise':
            s=r.uniform(.43,1.11)*w
            p=radial(h,R*r.uniform(.52,1),H*smooth(u*e['speed'])*r.uniform(.19,1)+.08*sin(i+4*T))
            with d.at(p,roll=T*3+i,yaw=T+i):d.box((0,0,0),(s,s*.61,s*.88),primary)
            if i%5==0:d.star(p,.056,accent)
        elif k=='speed_burst':
            def tip(q):return pos(cos(h)*q*R*.65,H+sin(h)*q*R,.35)
            v=.08*sin(T*21+i);line(tip(r.uniform(.42,.71)+v),tip(1+v),w*fade,c)
        elif k=='shield_dome':
            curve(lambda q:radial(h*.5+.7*T,R*cos(q*pi),.04+H*1.6*R*sin(q*pi)),22,w,primary)
        elif k=='meteor':
            p=pos(r.uniform(-2,2) if i else 0,.1,r.uniform(-1,1) if i else 0)
            v=u*e['speed']*1.6-i*.07
            if 0<v<1:
                def comet(q):return lerp((p[0]+2.6,p[1]+H,p[2]-1),p,max(0,q)**2)
                d.ball(comet(v),(R,)*3,primary,-1.16)
                for k2 in range(7):
                    h2=2.4*k2
                    center=comet(v)
                    d.ball((center[0]+R*.32*sin(h2),center[1]+R*.34*cos(h2),center[2]+R*.32),(R*.24,)*3,accent,-1.35)
                for j in range(8):line(comet(v-.026*j),comet(v-.026*(j+1)),w*(1-j*.12),primary)
            elif 1<=v<1.4:
                q=(v-1)*2.5
                for j in range(16):
                    d.star((p[0]+q*1.6*cos(j*2.4),p[1]+3*q*(1-q),p[2]+q*1.6*sin(j*2.4)),.134*(1-q),accent)
        elif k=='portal':
            def vortex(q):
                theta=h+5*q-4*T;v=R*(.18+.82*q)
                return pos(.8*v*cos(theta),H+v*sin(theta),-.62)
            curve(vortex,27,w,c)
        elif k=='sword_rain':
            v=min(1,u*1.8*e['speed']-r.random()*.59)
            if v>0:
                with d.at(radial(h,R*r.uniform(.74,1.24),.38+H*(1-v*v))):
                    d.box((0,0,0),(w,.78,w*.47),primary,.15,-1.5)
                    d.box((0,.41,0),(w*5,.063,w),accent)
                    d.box((0,.56,0),(w,.29,w),0x271838)
        elif k=='sigil':
            line(radial(h+T,.82*R),radial(h+T+pi-.29,.82*R),w*.7,accent)
            d.star(radial(h+T,R,.11),.001+.1*fade,accent)
        elif k=='ejecta':
            age=u*e['length']/30*e['speed'];speed=r.uniform(1.7,5.3)*F
            y=age*(speed+max(0,-velocity[1])*.22-4.91*age)
            if y<=0:continue
            p=pos(age*(R*cos(h)+velocity[0]*.22),y,age*(R*sin(h)+velocity[2]*.22))
            with d.at(p,roll=i+age*speed*2):d.box((0,0,0),(w,w*.67,w),c)
