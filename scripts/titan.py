"""Frame enormous adversaries in Y-up coordinates."""
from math import sin,cos,hypot,atan2
from parts import lerp,smooth,ink,gold,ivory
from anime import spike

MODES=('standoff','circle','look_up','reveal')
KINGS=('colossus_king','skeleton_king')
HEIGHTS=dict(demon_king=3.2,shadow_giant=2.8,mech_titan=2.7,spider_queen=1.98,**dict.fromkeys(KINGS,3.31))

def camera(cam,mode,slot,cast,pos,u):
    heights=[(2.45*p[3],p) for name,p in pos.items() if cast[name].get('boss')]
    for e in slot['fx']:
        if e['type'] in HEIGHTS:
            loc=e.get('from',[0,0])
            if isinstance(loc,str):loc=pos[loc]
            elif len(loc)==2:loc=(loc[0],0,loc[1])
            heights.append((e['size']*HEIGHTS[e['type']]*e['force']**.5,loc))
    if not heights:raise ValueError('A titan camera requires a boss or giant effect')
    H,target=max(heights,key=lambda pair:pair[0])
    X,Y,Z=target[:3]
    hero=next((p for key,p in pos.items() if not cast[key].get('boss')),(X,0,Z+H*.46,1))
    side=1 if hero[0]<=X else -1
    near=(hero[0]+side*1.3,1.04,hero[2]+5.7)
    D=max(H*1.22,hero[2]-Z+7)
    angle=side*(.075+(.44*(smooth(u)-.5) if mode=='circle' else 0))
    far=(X+sin(angle)*D,2.3,Z+D*cos(angle))
    if mode=='look_up':
        eye=near
        look=(X,Y+H*(.48+.16*smooth(u)),Z)
    else:
        travel=smooth((u-.08)/.86) if mode=='reveal' else 1
        eye=lerp(near,far,travel)
        look=lerp((hero[0],2.24,hero[2]-2),(X,Y+H*.485,Z),travel)
    dx,dy,dz=(a-b for a,b in zip(eye,look))
    cam[:7]=[*look,atan2(dx,dz),atan2(dy,hypot(dx,dz)),hypot(dx,dy,dz),1.1]

def king(d,e,t,u):
    bone=e['type']=='skeleton_king'
    plate,fire=e['color'],e['color2']
    skin=0xe2d4c2 if bone else 0xa76e55
    metal=0xb8996b if bone else 0xefad48
    cloth=0x26173e if bone else 0x8d142b
    for i in (-1,1):
        d.link((i*.231,1.3,0),(i*.378,.144,0),.37,plate,.57)
        d.box((i*.37,.136,.134),(.467,.268,.687),metal,.19,.57)
        for j in range(5):
            d.link((i*j*.131,2.05,-.31),(i*j*.318,.075,-.75+.12*sin(3*t+j)),.34,cloth)
    with d.at((0,1.23+.037*sin(t*3),0),yaw=.09*sin(t*2)):
        d.box((0,.451,0),(.961,1.153,.592),plate,.21,.51)
        d.box((0,.047,0),(1.014,.182,.624),metal,.11,.64)
        for i in (-1,1):
            d.link((i*.457,.883,.252),(0,.522,.363),.085,metal,.68)
            for j in range(3):
                d.box((i*(.591+j*.073),.925-j*.097,0),(.491,.176,.783),metal if j%2==0 else plate,.34,.58)
            for j in range(3):
                spike(d,(i*(.464+j*.12),.927,0),(i*(.524+j*.174),1.262-.06*j,-.097),.104,metal,ivory)
            hand=(i*.896,.165+.188*sin(t*2+i),.447)
            d.link((i*.652,.876,0),hand,.286,plate)
            d.ball(hand,(.32,)*3,metal,.5)
            if i==1:
                with d.at(hand,roll=.08+.33*sin(u*3.14159)):
                    d.box((0,.027,0),(.097,.675,.102),ink)
                    d.box((0,-.184,0),(.781,.094,.174),metal)
                    spike(d,(0,-.214,0),(0,-1.47,0),.186,ivory,plate)
                    d.link((0,-.214,.116),(0,-1.36,0),.038,fire,-1.68)
        d.star((0,.52,.401),.184,fire)
        with d.at((0,1.283,.032),pitch=.1+.176*smooth(u)):
            d.box((0,0,0),(.656,.612,.592),skin,.49)
            for i in (-1,1):
                with d.at((i*.146,.049,.298),roll=i*.24):
                    d.box((0,0,0),(.26,.157,.044),ink,.61)
                    d.box((0,0,.024),(.148,.049,.022),fire,.5,-1.76)
            for j in range(-2,3):
                if bone:d.box((j*.077,-.205,.283),(.045,.143,.044),ink)
                else:spike(d,(j*.105,-.12,.266),(j*.144,-.662+.121*abs(j),.353),.11,ivory,metal)
                spike(d,(.137*j,.317,.237),(.181*j,.805-.109*abs(j),.226),.117,metal,gold)
            d.box((0,.342,0),(.756,.168,.671),metal,.11,.61)
            d.star((0,.389,.364),.112,fire)


def horizon(d,seed):
    # Keep ordinary set walls out of long shots. Distant peaks and stars give scale.
    from random import Random
    rng=Random(seed)
    for j in range(34):
        x=j*4-65;z=rng.uniform(-54,-45)
        top=(x+2,rng.uniform(4,16),z)
        d.facet((x-10,0,z),top,(x,0,z+2),0x242141)
        d.facet((x,0,z+2),top,(x+11,0,z),0x39294e)
    for j in range(90):
        d.star((rng.uniform(-52,52),rng.uniform(13,78),-56),rng.uniform(.04,.22),0xb2beff)
