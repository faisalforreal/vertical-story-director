"""Combat particles, evaluated directly on the moving rig instead of screen space."""
from math import sin,cos,tau,pi,sqrt
from random import Random
from parts import lerp,smooth
def preset(color,sound,radius,count,width):
    return dict(color=color,color2='fff6cb',count=count,radius=radius,width=width,speed=1,seed=13,sound=sound)
PRESETS={
    'danger_zone':preset('ff2749','rise',1.2,8,.027),
    'dragon_fire':preset('ff561b','burst',.68,48,.117),
    'blade_arc':preset('53f5ff','swish',1.1,25,.074),
    'shatter':preset('ffa434','strike',1.8,33,.07),
    'weak_point':preset('fc3171','ping',.75,5,.028),
    'fault_line':preset('ff5e16','rattle',1.6,12,.111)}
AIMED=('dragon_fire','fault_line')

def draw(d,e,a,b,u,t):
    rng=Random(e['seed'])
    k=e['type']; c=e['color']; hot=e['color2']; n=e['count']
    size=sqrt(e['force']);r=e['radius']*size;w=e['width']*size
    t*=e['speed'];fade=smooth(u*10)*smooth(8-8*u)
    def glow(p,q,width,col=c):
        if width>.0005:d.link(p,q,width,col,-1.76)
    x,y,z=a
    if k=='danger_zone':
        def disk(theta,R):return x+R*cos(theta),.054,z+R*sin(theta)
        for j in range(64):
            h=tau*j/64
            for R,col in [(r,c),(r*(1-u),hot)]:
                glow(disk(h,R),disk(h+tau/64,R),w*fade,col)
        for j in range(n):
            h=j*tau/n+t
            for s in (-1,1):glow(disk(h,.78*r),disk(h+s*.1,r),w*fade)
    elif k=='weak_point':
        for j in range(n):
            h=j*tau/n+t*2
            tip=(x+r*.76*cos(h),y+r*.76*sin(h),z+.16)
            for s in (-1,1):
                glow(tip,(x+r*cos(h+s*.19),y+r*sin(h+s*.19),z+.15),fade*w,hot if j%2 else c)
    elif k=='blade_arc':
        def edge(v,R):
            h=pi*(.94-1.47*v+.55*u)
            return (x+R*cos(h),y+R*sin(h),z+.22+R*.5*cos(h))
        for j in range(n):
            v=j/n;v2=(j+1)/n
            thick=sin(pi*v)*fade
            p=edge(v,r);q=edge(v2,r)
            glow(p,q,w*thick,hot)
            glow(edge(v,r*1.11),edge(v2,r*1.11),w*.4*thick)
            if thick>.02:d.facet(p,q,edge(v2,r-3*w*thick),c)
    elif k=='dragon_fire':
        head=lerp(a,b,smooth(u*4))
        glow(a,head,w*fade,hot)
        for j in range(n):
            h=rng.random()*tau+5*t
            v=(rng.random()+t*1.91)%1
            def stream(f):
                X,Y,Z=lerp(a,head,f);R=f*r*fade*(.64+.34*sin(j))
                return (X+R*cos(h+4*f),Y+R*sin(h+4*f),Z+R*sin(h))
            glow(stream(v),stream(min(1,v+.136)),w*fade*(.41+v),c if j%4 else hot)
        d.star(head,fade*r*.85,hot)
    elif k=='fault_line':
        prev=(x,.065,z)
        for j in range(n):
            f=(j+1)/n;X,_,Z=lerp(a,b,f)
            p=(X+r*rng.uniform(-.14,.14),.062,Z)
            age=u-f*.69
            if age>0:
                H=r*max(0,sin(pi*min(1,age*3)))*rng.uniform(.65,1.4)
                glow(prev,p,w*fade*.6,hot)
                if H>.01:
                    tip=(X+.12,H,Z-.1)
                    d.facet((X-w*2,0,Z),tip,(X+w*2,0,Z),c)
                    glow(p,tip,w*.56,hot)
            prev=p
    elif k=='shatter':
        for j in range(n):
            h=tau*rng.random()+.19*t;L=r*rng.uniform(.46,1.4)
            def path(v):
                return (x+L*cos(h)*v,y+L*(sin(h)*v+.58*v-1.09*v*v),z+L*v*sin(j))
            p=path(u);q=path(max(0,u-.22))
            if p[1]>=0:
                d.facet(p,q,(q[0]+w*cos(j),q[1]+w*sin(j),q[2]),c)
                glow(p,q,w*.43*(1-u),hot if j%3 else c)
