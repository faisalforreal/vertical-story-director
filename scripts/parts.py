"""Reusable geometric components. Commands are local transforms, never scene-specific code."""
from math import sin,cos,pi,sqrt,atan2
from contextlib import contextmanager
from random import Random
from functools import lru_cache

ink=0x201a32
ivory=0xfff1cc
gold=0xffba42
cyan=0x58fff7
def smooth(v):
    x=max(0,min(1,v))
    return x*x*(3-2*x)
def lerp(a,b,u):
    return tuple(x+(y-x)*u for x,y in zip(a,b))
class Draw:
    def __init__(self):self.ops=[];self.stack=[];self.joints={}
    @contextmanager
    def at(self,p=(0,0,0),yaw=0,pitch=0,roll=0,size=1):
        self.ops.extend((1,*p,yaw,pitch,roll,size))
        self.stack.append((p,yaw,pitch,roll,size))
        yield
        self.stack.pop()
        self.ops.append(2)
    def box(self,p,d,c,r=.22,m=0):self.ops.extend((3,*p,*d,c,r,m))
    def ball(self,p,d,c,m=0):self.box(p,d,c,1,m)
    def link(self,p,q,w,c,m=0):self.ops.extend((4,*p,*q,w,c,m))
    def arc(self,p,q,r,w,c):self.ops.extend((5,*p,*q,*r,w,c))
    def facet(self,a,b,c,color):self.ops.extend((8,*a,*b,*c,color))
    def star(self,p,w,c):self.ops.extend((6,*p,w,c))
    def hand(self,p,c):self.ops.extend((7,*p,c))

PROPS='crystal lantern key gift sword flower wand coin book heart star planet cup shield cake axe hammer staff compass potion scroll torch parcel'.split()
def prop(d,name,c=gold,t=0):
    b=d.box
    if name in ('axe','hammer','torch','staff'):
        b((0,.12,0),(.067,.89,.067),0x583340)
        for h in [-.24,.29]:b((0,h,0),(.085,.056,.085),gold)
        if name=='axe':
            with d.at((.111,.435,0),roll=.785):b((0,0,0),(.273,.273,.078),c,.24,.68)
        if name=='hammer':
            b((0,.46,0),(.465,.273,.206),ink,.22,.58)
            for i in [-1,1]:b((i*.204,.46,0),(.078,.29,.212),c,.24,.71)
        if name=='torch':
            for j in range(5):d.ball((.056*sin(t*9-j),.53+j*.056,0),(.175-j*.033,.166,.116),gold if j%2 else 0xff5622,-1.6)
        if name=='staff':
            d.ball((0,.64,0),(.211,)*3,c,-1.5);d.star((0,.64,.11),.133,ivory)
    elif name=='potion':
        d.ball((0,0,0),(.27,.304,.27),c,-1.2)
        b((0,.165,0),(.098,.12,.098),ivory);b((0,.236,0),(.123,.072,.123),0x98492c)
    elif name=='scroll':
        b((0,0,0),(.332,.411,.049),ivory)
        for i in [-1,1]:b((0,i*.203,0),(.405,.071,.072),gold,.77)
        d.star((0,0,.038),.098,c)
    elif name=='compass':
        d.ball((0,0,0),(.35,.35,.088),gold,.65)
        d.ball((0,0,.042),(.29,.29,.054),ink)
        with d.at(roll=.5):b((0,0,.078),(.038,.254,.038),c)
    elif name=='parcel':
        b((0,0,0),(.41,.29,.32),0xb8713e);b((0,0,0),(.035,.306,.334),ivory)
        b((0,0,.164),(.406,.037,.013),ivory)
    elif name=='crystal':
        for a in [-.45,0,.45]:
            with d.at(roll=a):b((0,.11,0),(.115,.42,.12),c,.12,-1.35)
    elif name=='lantern':
        b((0,0,0),(.25,.34,.25),c,.32,-1.55)
        for i in [-1,1]:
            b((0,i*.18,0),(.29,.05,.29),ink)
            for j in [-1,1]:b((i*.12,0,j*.12),(.025,.32,.025),ink)
        d.arc((-.09,.2,0),(0,.44,0),(.09,.2,0),.032,gold)
    elif name in ('wand','sword'):
        b((0,.18,0),(.06,.73,.06),ink)
        if name=='wand':d.star((0,.59,0),.2,c)
        else:
            b((0,.12,0),(.38,.065,.11),gold)
            b((0,.51,0),(.13,.78,.058),c,.18,.8)
    elif name=='flower':
        b((0,.13,0),(.033,.42,.03),0x399957)
        for k in range(7):
            a=k*.898
            d.ball((.114*cos(a),.36+.114*sin(a),0),(.135,.136,.085),c)
        d.ball((0,.36,.048),(.12,.12,.08),gold)
    elif name=='key':
        b((0,0,0),(.065,.36,.06),gold)
        for i in range(2):b((.06,-.17+i*.09,0),(.13,.047,.06),gold)
        for i in range(12):
            a=i*pi/6;d.link((.105*cos(a),.23+.105*sin(a),0),(.105*cos(a+.53),.23+.105*sin(a+.53),0),.052,gold)
    elif name=='heart':
        for i in [-1,1]:
            with d.at((.066*i,0,0),roll=-i*.72):b((0,0,0),(.233,.376,.135),c,.99,-1.18)
    elif name=='planet':
        d.ball((0,0,0),(.45,)*3,c)
        with d.at(roll=.38):
            for j in range(28):
                a=j*pi/14;d.link((.35*sin(a),0,.35*cos(a)),(.35*sin(a+.23),0,.35*cos(a+.23)),.03,ivory)
    elif name in ('shield','coin'):
        s=1 if name=='coin' else 2.4
        with d.at(size=s):
            d.ball((0,0,0),(.39,.39,.089),gold,.75)
            d.ball((0,0,.024),(.33,.33,.08),c,.6)
            d.star((0,0,.071),.124,ivory)
    elif name=='star':d.star((0,0,0),.293,c)
    elif name=='book':
        b((0,0,0),(.34,.43,.1),c)
        b((-.143,0,.051),(.042,.435,.04),gold)
        d.star((.02,0,.053),.105,gold)
    elif name=='cup':
        b((0,0,0),(.235,.25,.23),ivory,.6)
        d.arc((.08,.075,0),(.326,.03,0),(.088,-.084,0),.05,ivory)
        b((0,.125,0),(.179,.012,.17),0x703832)
    elif name=='cake':
        b((0,0,0),(.56,.265,.48),c,.47)
        b((0,.135,0),(.58,.067,.49),ivory,.55)
        for i in [-1,0,1]:
            b((.115*i,.23,0),(.03,.15,.03),gold)
            d.ball((.115*i,.34,0),(.05,.103+.016*sin(19*t+i),.05),gold,-2)
    elif name=='gift':
        b((0,0,0),(.419,.38,.378),c)
        b((0,0,0),(.075,.407,.392),gold)
        b((0,.109,0),(.43,.068,.39),gold)
        for i in [-1,1]:d.ball((i*.063,.223,0),(.157,.112,.1),gold)

# sky, zenith, ground, paving, accent
WORLDS={
 'temple':(0xeab66b,0x4e1942,0x6c5155,1,0xffae3c),
 'rift':(0x554583,0x090c30,0x2c234e,1,0x63faff),
 'grove':(0x448f89,0x13214c,0x1d4351,0,0x5bffd1),
 'arena':(0xf59b66,0x573850,0x805744,2,0xff4a39),
 'forest':(0x99d7c5,0x125f79,0x356456,0,0x76ffe0),
 'snow':(0xffcc99,0x747ccc,0xaabfda,0,0xb6faff),
 'desert':(0xffbd62,0x8c3664,0xcc8050,0,0xffdb81),
 'harbor':(0xff9068,0x443473,0x855452,2,0xffba53),
 'station':(0x383075,0x060b29,0x2b3558,1,0x58eaff),
 'city':(0xeb477c,0x241851,0x30213f,1,0xff539f),
 'castle':(0xffac77,0x362556,0x635275,1,0xffba55),
 'bakery':(0xf7ad80,0x975146,0x8d5146,2,0xffce7d),
 'lab':(0x578ac3,0x142458,0x344060,1,0x49edff),
 'meadow':(0xfeefb2,0x3a9ddd,0x689746,0,0xffcd56)}
# Preserve the original preset index order for offline catalogs.
for _name in ('temple','rift','grove','arena'):
    WORLDS[_name]=WORLDS.pop(_name)
@lru_cache(32)
def terrain(world,seed):
    d=Draw();r=Random(seed);b=d.box;c=WORLDS[world][-1]
    if world in ('temple','rift','grove','arena'):
        for j in range(25):
            x=(j-12)*.78;z=r.uniform(-10,-6)
            if world=='grove':
                h=r.uniform(.85,4.2)
                b((x,h*.5,z),(.24,h,.24),0x214645,.89)
                d.ball((x,h,z),(1.41,.79,1.42),0x207e83)
                for i in [-1,0,1]:d.ball((x+.39*i,h-.18,z+.58),(.104,)*3,c,-1.45)
            elif world=='rift':
                with d.at((x,-.48,z),roll=r.uniform(-.48,.48),size=r.uniform(2,9)):prop(d,'crystal',r.choice([0x622c89,0x2d4473,0x3c8c97]))
            elif world=='arena':
                for level in range(5):
                    b((x,level*.58,z-level*.41),(.81,.57,1),0x663238)
                    b((x,level*.58+.23,z-level*.41+.52),(.81,.066,.088),c,.15,-1.2)
        for j in range(-3,4):
            x=j*2.58
            if world=='temple':
                for k in range(9):b((x,k*.52,-5.55),(.78,.514,.78),0x5e4352,.15)
                for k in [0,3.95]:b((x,k,-5.55),(1.02,.24,1.02),gold)
                b((x,4.48,-5.55),(2.6,.462,1.24),0x782f3d)
                b((x+.81,2.94,-5.59),(.688,2.63,.069),0xc62b29)
                d.star((x+.81,2.7,-5.51),.287,c)
            if world in ('temple','arena'):
                with d.at((x+1.17,.79,-3.7),size=2.53):prop(d,'torch',c)
            if world=='rift':
                for k in range(28):d.star((x+r.random()*2,r.random()*7,-8),.014+r.random()*.024,ivory)
        return d.ops
    if world in ('forest','snow','desert','harbor','meadow'):
        d.ball((-3,4,-11),(2,2,2),0xffdc95,-1.25)
        for k in range(15):
            x=r.uniform(-14,14);h=r.uniform(2,6)
            d.ball((x,.13,-12),(6,h,5),0x606390 if world!='desert' else 0xba5854)
        for i in range(23):
            x=r.uniform(-10,10);z=r.uniform(-9,-4);s=r.uniform(.58,1.4)
            if world in ('meadow','harbor') and abs(x)<4:continue
            with d.at((x,0,z),size=s):
                if world in ('forest','meadow','snow'):
                    b((0,1.48,0),(.42,3.1,.42),0x4b3340,.54)
                    for j in range(4):
                        w=2.18-j*.4
                        b((0,1.81+j*.61,0),(w,1.33,w),[0x134857,0x196268,0x298671,0x4bac71][j],.82)
                        if world=='snow':b((0,2.1+j*.61,0),(w+.06,1.03,w+.06),0xedfaff,.85)
                elif world=='desert':
                    b((0,.9,0),(.33,1.89,.33),0x348377,.9)
                    for j in [-1,1]:
                        b((j*.21,.78,0),(.52,.22,.23),0x348377,.55)
                        b((j*.44,1,0),(.224,.67+j*.19,.22),0x469678,.8)
        if world=='harbor':
            b((0,.02,-7),(30,.04,8),0x236984)
            for j in range(8):
                x=j*1.65-5.7
                b((x,.49,-2.95),(.25,1,.25),0x492d39)
                b((x,1,-2.95),(.26,.12,.26),c,.2,-1)
                d.arc((x,1,-2.95),(x+.82,.32,-2.95),(x+1.65,1,-2.95),.068,0xae7251)
            for x in (-3,1.5,5):
                b((x,.35,-6),(2,.51,.87),0x762e41,.75)
                b((x,1.58,-6),(.075,3,.075),ink)
                for j in range(9):b((x+.08*(9-j),.8+j*.24,-6),(.146*(9-j),.241,.078),ivory,.05)
        else:
            for j in range(90):
                x=r.uniform(-5,5);z=r.uniform(-4,1)
                if abs(x)<2.4 and z>-1.6:continue
                if world in ('desert','snow'):d.ball((x,0,z),(.42,.31,.26),0xe4b785 if world=='desert' else ivory)
                else:
                    with d.at((x,0,z),size=r.uniform(.31,.8)):prop(d,'flower',r.choice([0xf25580,ivory,gold]))
    elif world in ('bakery','lab'):
        for j in range(-3,4):
            x=j*1.65
            b((x,2,-4),(1.64,5,.2),0x803947 if world=='bakery' else 0x283263)
            for h in (.55,1.54,2.53,3.52):
                b((x,h,-3.65),(1.66,.096,.61),ink)
                b((x,h-.048,-3.34),(1.64,.025,.021),c,.1,-1.4)
                for k in range(3):
                    with d.at((x+.48*(k-1),h+.226,-3.6),size=.76):
                        prop(d,r.choice(['cake','cup','gift'] if world=='bakery' else ['planet','crystal','book']),r.choice([c,0xeb5670,0x66ffaf]))
            if j%2==0:
                b((x,4,-1.85),(.05,1.7,.05),ink)
                with d.at((x,3.16,-1.85),size=1.6):prop(d,'lantern',c)
    else:
        for j in range(-8,9):
            x=j*1.62;z=r.uniform(-10,-6);h=r.uniform(3,9)
            if world=='station':
                for k in range(9):d.star((x+r.random(),r.uniform(.4,7),-9),r.uniform(.012,.045),ivory)
                if j==1:
                    with d.at((2,3,-8),size=6):prop(d,'planet',0x976ddd)
                continue
            b((x,h/2,z),(1.57,h,1.8),r.choice([0x30345b,0x40274c,0x4e466f]),.06)
            for k in range(int(h/.8)):
                for l in [-1,1]:
                    b((x+l*.31,.4+k*.8,z+.922),(.24,.49,.069),r.choice([c,ink,0xffad46]),.22,-1.12)
            if world=='castle':
                for k in range(5):b((x,h+k*.32,z),(2-.32*k,.4,2-.32*k),0x962f50,.12)
            else:b((x+.72,h/2,z+.93),(.06,h,.057),cyan,.12,-1.36)
        for j in range(-2,3):
            x=j*2.9
            b((x,2,-4.65),(.41,4.1,.41),ink)
            b((x,2,-4.42),(.127,3.86,.045),c,.12,-1.5)
            b((x,4,-4.65),(3,.31,.5),ink)
            if world=='castle':
                b((x,2.7,-4.31),(.91,1.84,.1),0x91204d)
                d.star((x,2.7,-4.234),.38,gold)
        if world=='station':
            for x in [-2.8,-2.6,2.6,2.8]:b((x,.01,0),(.06,.02,9),cyan,.14,-1.34)
    return d.ops
