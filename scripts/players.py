"""Shared transform rig, emotion controls and action curves."""
import math
from parts import *
import ensemble as rig
import anime,adult
MOODS='calm happy sad angry scared shocked sleepy smug crying focused'.split()+rig.FACES
ACTIONS='idle walk run sneak jump dash wave cheer cry point talk bow sit kneel sleep fall recoil punch kick cast throw catch offer hug dance spin nod shake stomp block lift reach'.split()+rig.EXTRA
LOOKS='pilot witch ranger prince robot cat knight baker scholar pirate farmer medic alien explorer fox'.split()
# skin, hair, cloth, accent, silhouette
PRESETS=dict(zip(LOOKS,[
 'ba6543 311e39 dc5626 87eaff goggles','f4aa86 592b6a 512077 eab1ff hat',
 '8b4838 2e2441 12745f ffaf30 hood','ffc49a b74937 354baa ffca41 crown',
 '5b718e 193045 27405c 4bffe9 visor','ffc46d 803737 903c59 ffc556 ears',
 'aa6141 432545 474979 ffaf37 helm','974734 371831 f7bc63 fff1cc toque',
 'ebae73 502946 853659 9be6fa glasses','b26a47 252139 992540 ffd671 patch',
 'e49962 893127 226b95 ffd775 brim','703d32 26243a eceef7 ee364f cap',
 '85d5a6 19685b 4a3079 e3ff65 antenna','feab6d 5c3240 c27a32 59fcff bob',
 'ed8546 5b2132 263459 ffebca ears']))
def outfit(spec):
    skin,hair,cloth,trim,style=PRESETS[spec['type']].split()
    return [int(spec.get(k,v),16) for k,v in zip(['skin','hair','coat','accent'],[skin,hair,cloth,trim])]+[spec.get('style',style)]
def head(d,look,mood,t,mouth,gaze,blink,key=None):
    skin,hair,coat,c,style=look
    mouth={'rest':0,'open':1,'round':.57,'wide':.5,'teeth':.17}.get(key,mouth)
    special=mood
    mood={'furious':'angry','terrified':'scared','hopeful':'happy','skeptical':'smug','relieved':'happy','wink':'smug','determined':'focused','stunned':'shocked'}.get(mood,mood)
    b=d.box
    b((0,0,0),(.858,.76,.688),skin,.43)
    if style in ('visor','helm'):b((0,.015,.296),(.84,.416,.154),ink,.52,.5)
    for i in [-1,1]:
        d.ball((i*.421,-.06,.02),(.137,.207,.128),skin)
        if style not in ('visor','helm'):
            d.ball((i*.235,-.103,.339),(.134,.044,.018),0xe87961)
        with d.at((i*.169,.028,.378 if style in ('visor','helm') else .35)):
            tilt={'angry':.074,'focused':.053,'sad':-.056,'scared':-.065,'crying':-.065}.get(mood,0)
            if special=='furious':tilt=.106
            if special=='skeptical':tilt=-.062*i
            br=.13+(.041*i if mood=='smug' else 0)
            d.arc((-.11,br-i*tilt,.013),(0,br+.041,.013),(.11,br+i*tilt,.013),.04,hair if style not in ('helm','visor') else c)
            if blink or (special=='wink' and i<0) or (mood in ('sleepy','crying','happy') and special!='hopeful'):
                sign=1 if mood=='happy' else -1
                d.arc((-.095,0,.016),(0,sign*.101,.019),(.095,0,.016),.031,ink if style not in ('helm','visor') else c)
            elif style=='patch' and i<0:b((0,0,.025),(.238,.188,.045),ink,.9)
            elif style in ('visor','helm'):b((0,0,.011),(.217,.055+mouth*.054,.025),c,.54,-1.55)
            else:
                h=.227 if mood in ('shocked','scared') else .105 if mood in ('smug','focused') else .18
                d.ball((0,0,.002),(.218,h,.028),ink)
                d.ball((0,0,.01),(.206,h-.018,.026),0xfff8e6,-1)
                if special=='hopeful':d.ball((.064,.037,.032),(.04,.04,.024),ivory,-1.5)
                if special=='stunned':d.star((0,0,.061),.09,gold)
                a=.035*gaze
                d.ball((a,-.004,.025),(.055 if special=="terrified" else .095,h*(.46 if special=="terrified" else .78),.021),ink,-1)
                d.ball((a+.02,.015,.038),(.031,.031,.012),ivory,-1.45)
            if mood in ('crying','scared'):d.ball((i*.074,-.108-.13*((t*1.8+i*.12)%1),.029),(.049,.088,.031),cyan,-1)
            if style in ('goggles','glasses'):
                for j in range(18):
                    a=j*pi/9
                    d.link((.144*cos(a),.125*sin(a),.05),(.144*cos(a+.35),.125*sin(a+.35),.05),.024,c,.71)
    if style not in ('visor','helm'):
        if mouth>.085 or (mood=='shocked' and key!='rest'):
            h=.049+.109*mouth
            width={'round':.097,'wide':.25,'teeth':.205}.get(key,.17+.036*mouth)
            b((0,-.168,.349),(width,h,.022),ink,.96,-1)
            b((0,-.168+.28*h,.362),(.126 if key is None else width*.69,(.57 if key=="teeth" else .22)*h,.01),ivory,.7)
            d.ball((0,-.168-.25*h,.362),(.089,h*.32,.01),0xe75861)
        else:
            q=.081 if mood in ('angry','scared','sad','crying') else -.09 if mood in ('happy','smug') else -.02
            d.arc((-.106,-.174,.35),(0,-.174+q,.353),(.106,-.142 if mood=='smug' else -.174,.35),.027,ink)
    if style in ('visor','helm','hood'):
        b((0,.31,-.017),(.94,.29,.827),coat,.42,.55)
        for i in [-1,1]:b((i*.411,.028,-.04),(.16,.605,.742),coat,.46,.51)
        if style=='helm':
            for i in [-1,1]:d.link((i*.36,.276,.01),(i*.56,.653,-.08),.127,c,.54)
            d.star((0,.31,.414),.11,c)
        elif style=='visor':b((0,.331,.4),(.596,.036,.03),c,.4,-1.4)
    else:
        b((0,.301,-.042),(.91,.31,.792),hair,.55)
        for k in range(6):
            with d.at((k*.132-.335,.277+.034*sin(k),.291),roll=-.35+.073*k):
                b((0,0,0),(.196,.27+.045*cos(k),.175),hair,.93)
        for i in [-1,1]:
            b((i*.399,.134,.081),(.121,.604 if style in ('hat','bob') else .312,.45),hair,.75)
        if style=='ears':
            for i in [-1,1]:
                with d.at((i*.315,.471,0),roll=.785):b((0,0,0),(.312,.312,.168),skin);b((0,0,.079),(.194,.194,.023),0xff938a)
        if style=='antenna':
            for i in [-1,1]:
                d.link((i*.17,.38,0),(i*.265,.635,0),.043,hair)
                d.ball((i*.265,.635,0),(.136,)*3,c,-1.31)
        if style in ('hat','brim','cap','toque','crown'):
            b((0,.435,0),(.965,.157,.87),c,.33)
            if style=='crown':
                for k in range(-2,3):
                    with d.at((k*.182,.554,.341),roll=.785):b((0,0,0),(.175,.175,.135),c,.15,.45)
            elif style=='toque':
                for i in [-1,0,1]:d.ball((i*.31,.58,0),(.51,.421,.752),ivory)
            elif style=='cap':b((0,.418,.449),(.81,.056,.341),coat)
            else:
                b((0,.388,0),(1.354,.078,1.15),c,.7)
                for i in range(6 if style=='hat' else 2):
                    b((-.034*i,.52+.094*i,0),(.838-.116*i,.188,.78-.11*i),coat,.57)

def step_target(u,steps,side):
    # Stagger feet half a cycle apart. Hold a fixed world target through stance.
    offset=.5 if side==1 else 0
    phase=u*steps+offset
    k=math.floor(phase)
    local=phase-k
    def anchor(j):
        if j<=0:return 0
        if j>=steps:return 1
        return (j+.25-offset)/steps
    start=anchor(k)
    end=anchor(k+1)
    if local<.5:return min(start,1),0
    swing=2*local-1
    return min(1,start+(end-start)*smooth(swing)),sin(pi*swing)

def person(d,spec,a,pos,t,u,mouth,idx):
    if spec.get('boss'):return rig.beasts.beast(d,spec,a,pos,t,u,mouth)
    look=outfit(spec);skin,hair,coat,c,style=look
    act=a.get('do','idle');mood=a.get('mood',spec.get('mood','calm'))
    if act=='cry':mood='crying'
    if act=='sleep':mood='sleepy'
    tall=spec.get('adult',False)
    s=spec.get('size',1);w=spec.get('build',1)
    yaw=a.get('yaw',spec.get('yaw',0))*pi/180
    p=sin(pi*u);snap=smooth((u-.18)/.21)*(1-smooth((u-.53)/.39))
    pose={**spec.get('pose',{}),**a.get('pose',{})}
    raw=act
    act={'sprint':'run','long_jump':'jump','vault':'jump','skid':'block','guard':'block','parry':'block','haul':'hug','kneel_reach':'kneel','lunge':'punch','uppercut':'punch','whirlwind':'spin','brace':'block','stagger':'recoil','salute':'idle','dodge':'idle','land':'idle'}.get(act,act)
    stride=act in ('walk','run','sneak')
    cycle=a.get('steps',2)*2*pi*u
    beat=sin(13*t+idx);move=sin(cycle) if stride else 0
    lift=rig.altitude(a,u)
    force=a.get('force',1)
    hit=snap if act in ('punch','kick','throw','cast','dash') else 0
    down=(1 if a.get('settled') else smooth(u*2)) if act in ('sit','kneel','sleep','fall') else 0
    bob=.017*sin(4*t+idx)+.051*abs(move)+(.094*abs(beat) if act in ('dance','cheer') else 0)
    crouch=.29*down+.101*(act in ('sneak','block'))+.092*(act=='jump')*(1-p)
    lean={'bow':.79*p,'run':.23,'sneak':.38,'recoil':-.45*snap,'sleep':.42,'fall':-1.33*down,'dash':.44*p}.get(act,.17*hit)
    if raw in ('vault','long_jump'):
        crouch+=.209*(sin(pi*min(1,u/.15))+sin(pi*max(0,(u-.81)/.19)))
        lean+=.45*p if raw=='vault' else .19*p
    if raw in ('brace','land','skid','guard'):crouch+=.177*sin(pi*min(1,u*1.61))*min(force,1.35)
    if raw=='skid':lean=-.36*p
    if raw=='sprint':lean=.37
    if raw=='stagger':lean=-.52*snap
    sway=.18*beat if act=='dance' else .09*move
    if raw=='dodge':sway+=.52*p
    if raw=='whirlwind':sway-=.23*p
    if raw=='sprint':sway+=.063*move
    weaponRoll=-.15
    melee=raw in rig.melee.MOVES
    if melee:
        sink,pitch,roll,right,left,weaponRoll=rig.melee.pose(raw,u)
        crouch+=sink;lean+=pitch;sway+=roll
    if pose:
        crouch+=pose.get('sink',0)
        lean+=math.radians(pose.get('lean',0));sway+=math.radians(pose.get('roll',0))
    with d.at((pos[0],lift+pos[1],pos[2]),yaw=yaw+(2*pi*smooth(u) if act=='spin' else 0),size=s):
        hip=(1.46 if tall else .617)+bob-crouch*(1.46 if tall else 1)
        for i in [-1,1]:
            swing=move*i
            x=i*(.218 if tall else .175)*w;z=.067*i+.35*down;y=.124
            if stride:
                target,raiseFoot=step_target(u,a.get('steps',2),i)
                dx,dz=a.get('_delta',(0,0))
                x+=(target-u)*(dx*cos(yaw)-dz*sin(yaw))/s
                z+=(target-u)*(dz*cos(yaw)+dx*sin(yaw))/s
                y+=raiseFoot*(.225 if act=='run' else .124)
            if act=='kick' and i==1:y+=.72*hit;z+=.573*hit
            if act=='stomp' and i==1:y+=.38*min(1,u*6)*(1-smooth((u-.23)*7))
            if raw=='skystrike':y+=.31*rig.melee.jump(u)*(i==1);z+=i*.29*rig.melee.jump(u)
            if raw=='low_slide':z+=i*.38*p
            if act=='jump':y+=.146*p*(i==1);z+=i*.239*p
            knee=((x+i*.165*w)/2,(hip+y)*.5,.11+z*.49+down*.239)
            ankle=(x,y,z)
            d.joints['foot' if i==1 else 'backfoot']=rig.transformed(d.stack,(ankle[0],y-.1235,z+.044))
            if tall:
                adult.legs(d,i,hip,ankle,w,coat,c,spec.get('signature'))
                continue
            d.link((i*.16*w,hip,0),knee,.235,ink)
            d.link(knee,ankle,.214,ink)
            d.box((ankle[0],y,z+.044),(.291,.221,.388),hair,.43)
            d.box((ankle[0],y-.088,z+.044),(.301,.071,.401),ink)
            d.box((ankle[0],y+.081,z+.044),(.299,.064,.379),c)
        with d.at((0,hip,0),yaw=-.15*move-.19*hit,pitch=lean,roll=sway):
            if tall:adult.tunic(d,spec,w,coat,c,skin,t,move)
            else:
                d.box((0,.315,0),(.68*w,.704,.478),coat,.34)
                d.box((0,.084,0),(.693*w,.104,.491),ink)
                d.box((0,.096,.25),(.154,.095,.04),gold,.18,.48)
                for j in range(3):d.ball((0,.231+j*.109,.243),(.052,)*3,c,.44)
                d.box((0,.63,0),(.77*w,.154,.594),c,.55)
                if spec.get('cape',style in ('hood','crown','hat','helm')):
                    for j in range(1,8):
                        v=j/7;now=(.083*sin(t*5-v*3)*v,.62-v*(.79-.38*abs(move)), -.26-v*(.19+.094*sin(t*6-j*.5)+.39*abs(move)))
                        d.box(now,(.735*w+.15*v,.185,.084),c if j==7 else coat)
                rig.uniform(d,spec.get('signature'),c,t,w)
            nod=.229*sin(2*pi*u) if act=='nod' else -.139*hit
            turn=.386*sin(4*pi*u) if act=='shake' else -.27*yaw
            if pose:nod+=math.radians(pose.get('nod',0));turn+=math.radians(pose.get('turn',0))
            with d.at((0,1.205 if tall else 1.047,.02),yaw=turn,pitch=nod-.56*lean+.034*sin(t*5)+.041*mouth,roll=-sway*.7+.102*(mood=='sad'),size=spec.get('head',1)*(.568 if tall else 1)):
                d.joints['head']=rig.transformed(d.stack,(0,0,.36))
                rig.crown(d,spec.get('signature'),hair,c,t)
                blink=pose.get('blink',((t+idx*.62)%3.37<.106))
                if spec.get('signature') and spec.get('anime',True):
                    anime.face(d,spec,look,mood,t,mouth,a.get('gaze',0),blink,a.get('mouthKey'))
                else:head(d,look,mood,t,mouth,a.get('gaze',0),blink,a.get("mouthKey"))
            for i in [-1,1]:
                shoulder=(i*.332*w,.528,0)
                hand=(i*.439*w,.018+.073*abs(move),.129-.408*move*i)
                if act in ('wave','cheer','dance','lift') and (i==1 or act!='wave'):
                    hand=(i*(.511+.185*beat),1.088+.133*cos(t*12),.261)
                if act in ('offer','catch','hug','block','cry','cast','reach','talk'):
                    hand=(i*(.28 if act!='hug' else .463),.482+.454*(act in ('cry','block'))+.086*beat*(act=='talk'),.535+.13*hit)
                if i==1 and act in ('throw','point','punch'):
                    hand=(.39+.288*(act=='point'),.524+.395*(1-hit)*(act=='throw'),.147+.536*(hit if act!='point' else .65))
                if i==1 and a.get('hold') and act in ('idle','cheer','wave','catch','offer','bow'):
                    hand=(.418,.255+.036*beat,.51 if act in ('catch','offer') else .383)
                if raw=='salute' and i==1:hand=(.386,1.248,.39)
                if raw=='uppercut' and i==1:hand=(.295,.12+1.13*snap,.55)
                if raw=='parry':hand=(i*.192+.327*sin(2*pi*u),.77,.49)
                if raw=='guard':hand=(i*.247,.861,.45)
                if raw=='whirlwind':hand=(i*.987,.526,.12)
                if raw=='kneel_reach':hand=(i*.265,.247,.648)
                if raw=='haul':hand=(i*.335,.09+.69*smooth(u),.54)
                if raw=='vault':hand=(i*.361,.046-.16*p,.511)
                if melee:hand=right if i==1 else left
                if tall:
                    shoulder=(i*.372*w,.719,0)
                    hx,hy,hz=hand
                    hand=(hx*1.115,hy*1.14-.103+min(.186,abs(hz)*.24),hz*1.13)
                    if stride:hand=(i*.465*w,.108+.19*abs(move),.1-.574*move*i)
                    if raw=='salute' and i==1:hand=(.259,1.239,.222)
                    if raw=='guard':hand=(i*.325,.476+.158*i,.469)
                    if raw=='brace':hand=(i*.268,.62,.57)
                hand=pose.get('right' if i==1 else 'left',hand)
                d.joints['hand' if i==1 else 'left']=rig.transformed(d.stack,hand)
                if tall:adult.arm(d,i,shoulder,hand,skin,coat,c,w,spec.get('signature'))
                else:
                    elbow=lerp(shoulder,hand,.51)
                    elbow=(elbow[0]+i*.104,elbow[1]-.076,elbow[2]-.115)
                    d.link(shoulder,elbow,.212,coat)
                    d.link(elbow,hand,.175,coat)
                    d.link(lerp(elbow,hand,.6),lerp(elbow,hand,.83),.191,c)
                    d.hand(hand,skin)
                if i==1 and a.get('hold') and (act!='throw' or u<.38):
                    with d.at((hand[0],hand[1]+.143,hand[2]+.06),roll=weaponRoll,size=a.get('propSize',.84)):prop(d,a['hold'],a.get('tint',c),t)
