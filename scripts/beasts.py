"""Giant rigs in local Y-up space. The jaw, core, claws and tail expose combat sockets."""
from parts import *
from anime import spike
from pathlib import Path
import json
BESTIARY=json.loads((Path(__file__).resolve().parents[1]/'assets/bosses.json').read_text())
MOVES='bellow windup crush sweep breathe staggered enrage crumble pounce stagger_back'.split()

def resolve(spec):
    name=spec.get('boss',spec.get('type'))
    rig,body,plate,fire,size=BESTIARY[name]
    return {**dict(type='robot',skin=body,coat=plate,accent=fire,size=size),**spec,'type':'robot','boss':name,'bodyPlan':rig}

def local_point(stack,p):
    for origin,yaw,pitch,roll,size in stack:
        x,y,z=[(v-o)/size for v,o in zip(p,origin)]
        x,z=x*cos(yaw)-z*sin(yaw),x*sin(yaw)+z*cos(yaw)
        y,z=y*cos(pitch)+z*sin(pitch),z*cos(pitch)-y*sin(pitch)
        p=(x*cos(roll)+y*sin(roll),-x*sin(roll)+y*cos(roll),z)
    return p

def beast(d,s,a,pos,t,u,mouth):
    from ensemble import transformed
    plan=s['bodyPlan'];act=a.get('do','idle')
    base,armor,fire=[int(s[k],16) for k in ('skin','coat','accent')]
    rage=act=='enrage' or a.get('phase',1)==2
    if rage:fire=int(s.get('rage','ff245f'),16)
    def joint(tag,p):d.joints[tag]=transformed(d.stack,p)
    def barb(p,q,r=.087):spike(d,p,q,r,armor,gold if rage else ivory)
    def plate(p,dims,c=armor):d.box(p,dims,c,.39,.45)
    def vein(p,q,w=.022):d.link(p,q,w,fire,-1.55)
    def dot(p,r):d.ball(p,(r,)*3,fire,-1.46)
    tremor=sin(3.8*t)*.025
    release=smooth((u-.31)/.21)*(1-smooth((u-.65)/.35))
    tele=sin(pi*min(1,u/.49))
    pain=sin(pi*u)**.48 if act in ('staggered','stagger_back') else 0
    if act=='stagger_back':
        pain=smooth((u-.39)/.13)*(1-smooth((u-.6)/.4))
        pos=(pos[0],pos[1],pos[2]-.17*s['size']*pain)
    slam=release if act=='crush' else 0
    fall=smooth((u-.16)/.72) if act=='crumble' else 0
    roar=release if act in ('bellow','breathe','enrage') else 0
    reach=(smooth(u/.46) if act=='windup' else tele if act=='crush' else 0)
    if act=='crush' and a.get('raised'):reach=1-smooth((u-.27)/.21)
    sweep=sin(pi*u)*cos(pi*u)*2 if act=='sweep' else 0
    jaw=.04+.26*roar+.079*mouth+.012*sin(t*5)
    sway=sin(t*1.7)*.059+.49*sweep
    pitch=.32*slam-.17*reach-.29*pain+.62*fall
    height=.81+tremor-.17*slam-.55*fall
    many=plan in ('wyrm','hydra');bug=plan=='mantis';stone=plan=='golem'
    def skull(i,origin,scale):
        with d.at(origin,yaw=-i*.32+.06*sin(4*t+i),pitch=-roar*.133,roll=.19*i-.19*pain,size=scale):
            plate((0,.027,0),(.665,.48,.545),base)
            for side in [-1,1]:
                x=side*.168
                with d.at((x,.04,.277),roll=.38*side):
                    plate((0,.055,0),(.332,.113,.151))
                    d.ball((0,-.036,.049),(.226,.076,.061),fire,-1.84)
                    d.box((0,-.035,.078),(.025,.065,.009),ink)
                barb((x,.205,0),(x*2.51,.49+.064*side,-.227),.142)
                barb((side*.289,-.062,.007),(side*.53,-.217,-.06))
                if bug:d.link((x,.203,0),(side*.398,.556,.212),.023,fire,-1.24)
            d.star((0,.18,.281),.081,fire)
            if not stone:
                plate((0,-.091,.316),(.344,.14,.298))
                for j in range(5):barb(((j-2)*.066,-.146,.435),((j-2)*.066,-.224-.043*(j%2),.435),.036)
                with d.at((0,-.14,.118),pitch=jaw*1.92):
                    plate((0,-.082,.145),(.348,.086,.356),base)
                    d.box((0,-.036,.162),(.245,.023,.25),fire,.33,-1.59)
            else:
                for j in range(-2,3):vein((j*.064,-.103,.287),(j*.064,-.19,.287))
            if not i:joint('head',(0,-.155,.468 if not stone else .31))
    if act=='pounce':pos=(pos[0],pos[1]+sin(pi*u)*s['size']*.6,pos[2])
    with d.at(pos,yaw=a.get('yaw',s.get('yaw',0))*pi/180,size=s['size']):
        for side in [-1,1]:
            foot=(side*.356,.113,.113*side)
            joint('foot' if side==1 else 'backfoot',(foot[0],0,foot[2]))
            if not many:
                for z in ([-.28,.03,.34] if bug else [foot[2]]):
                    knee=(side*(.73 if bug else .386),.51,z+.095)
                    end=(side*(.617 if bug else .36),.099,z)
                    d.link((side*.219,height,0),knee,.153 if bug else .337,base)
                    d.link(knee,end,.104 if bug else .257,armor)
                    plate(end,(.188 if bug else .401,.194,.253 if bug else .472))
                    if not bug:
                        for j in (-1,0,1):barb((end[0]+.111*j,.127,z+.17),(end[0]+.128*j,.027,z+.37),.066)
        if many:
            for j in range(24):
                h=j*.49
                d.ball((.59*sin(h),.134+j*.012,.409*cos(h)),(.465,.304,.454),armor if j%4==0 else base)
        prev=(0,height,-.19)
        for j in range(1,16):
            v=j/15
            tip=(v*(.94*sin(2*t-v*2)+sweep*1.1),.19+.61*(1-v)+.34*v**3,-.27-v*1.14+1.95*abs(sweep)*v)
            d.link(prev,tip,.277-.21*v,base)
            if j%2:barb(tip,(tip[0],tip[1]+.2,tip[2]-.09),.067)
            prev=tip
        joint('tail',prev)
        with d.at((0,height,0),yaw=sway,pitch=pitch,roll=pain*.18):
            plate((0,.265,0),(.84 if not stone else 1.04,.886,.58),base)
            for j in range(3):
                plate((0,.062+j*.16,.268),(.54+j*.116,.148,.156))
            with d.at((0,.39,.388),roll=.785):
                plate((0,0,0),(.281,.281,.119),ink)
                d.box((0,0,.076),(.185,.185,.071),fire,.16,-1.57)
                d.star((0,0,.122),.108,ivory)
                joint('core',(0,0,.14))
            for side in (-1,1):
                shoulder=(side*.46,.508,0)
                plate(shoulder,(.48,.374,.576))
                for j in range(3):barb((side*(.39+j*.129),.61,.012),(side*(.51+j*.196),.949-.076*j,-.16),.109)
                arm=side*.69
                wrist=(arm+.55*sweep,-.379+.995*reach-.091*slam+.316*roar,.31+.42*slam+.38*abs(sweep))
                if slam and 'target' in a and side==a.get('side',-1):
                    target=a['target']
                    if len(target)==2:target=[target[0],0,target[1]]
                    dest=local_point(d.stack,(target[0],target[1]+.228*s['size'],target[2]))
                    wrist=lerp(wrist,dest,slam)
                elbow=(side*.814,.244+.359*reach,-.124)
                d.link(shoulder,elbow,.258,base)
                d.link(elbow,wrist,.322 if stone else .214,armor)
                plate(wrist,(.485,.456,.488) if stone else (.262,.282,.294),base)
                vein(elbow,(wrist[0],wrist[1],wrist[2]+.15),.042)
                for k in [-1,0,1]:
                    x,y,z=wrist
                    barb((x+k*.095,y-.068,z+.079),(x+k*.118,y-(.54 if bug else .24),z+(.49 if bug else .25)),.077)
                joint('hand' if side==1 else 'left',wrist)
                if plan=='wyvern':
                    flap=sin(t*4)*.19+.26*roar
                    root=(side*.27,.41,-.23);el=(side*.86,1.41+flap,-.43)
                    d.link(root,el,.14,base)
                    for j in range(4):
                        q=(side*(1.75-.22*j),1.19-.293*j+flap,-.317-.21*j)
                        end=(side*(1.53-.22*j),.88-.293*j+flap,-.527-.21*j)
                        d.facet(root,el,q,armor);d.facet(root,q,end,base)
                        vein(el,q);barb(q,(q[0]+.13*side,q[1]+.134,q[2]))
            for i in ([-1,1,0] if plan=='hydra' else [0]):
                origin=(i*.648,.88+(.3 if many else 0)+.086*sin(t*3+i)-.191*abs(i),.06+.265*roar)
                d.link((i*.19,.473,-.1),origin,.26,base)
                skull(i,origin,.83 if i else 1.04)
