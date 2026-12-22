"""Graphic head pieces attached inside the existing head transform."""
from parts import *

def spike(d,a,b,w,base,shine):
    x,y,z=a
    ring=[(x-w,y,z),(x,y+.02,z+w*.66),(x+w,y,z),(x,y-.04,z-w*.72)]
    for i in range(4):
        d.facet(ring[i],ring[(i+1)%4],b,[shine,base,ink,base][i])
    d.facet(ring[0],ring[1],ring[2],base)
    d.facet(ring[0],ring[2],ring[3],base)

def eye(d,i,c,mood,gaze,blink,mech,t):
    focused=mood in ('angry','determined','focused','furious','smug')
    worry=mood in ('sad','terrified','scared','crying')
    tilt=.245 if focused else -.24 if worry else .09
    with d.at((i*.174,.001,.359 if not mech else .395),roll=i*tilt):
        if blink or mood in ('sleepy','happy','relieved','crying') or mood=='wink' and i<0:
            d.arc((-.12,0,.01),(0,.114 if mood=='happy' else -.069,.01),(.121,0,.01),.032,c if mech else ink)
        else:
            h=.127 if focused else .215 if worry or mood in ('stunned','shocked') else .175
            b=d.ball
            b((0,0,0),(.239,h,.026),ink,-1)
            b((0,-.004,.01),(.224,h-.023,.022),0xfffaec,-1)
            xx=.036*gaze-i*.012
            r=.09 if worry else .124
            b((xx,.002,.021),(r,h-.014,.019),0x140e27,-1)
            b((xx,-.012,.031),(r*.82,h*.72,.013),c,-1.15)
            b((xx,.012,.04),(.048,h*.69,.01),ink,-1)
            b((xx-.026,.031,.053),(.042,.042,.009),0xffffff,-1.15)
            b((xx+.026,-.032,.051),(.021,.021,.009),ivory,-1.25)
            d.facet((-i*.116,h*.29,.044),(i*.169,h*.72,.044),(i*.087,h*.21,.044),ink)
            d.link((-i*.11,h*.28,.048),(i*.108,h*.43,.048),.018,ink,-1)
        br=.132+(.039*i if mood in ('skeptical','smug') else 0)
        d.facet((-i*.127,br-.033,.024),(-i*.073,br+.015,.024),(i*.118,br+.025,.024),c if mech else ink)
        if mood=='crying':b=d.ball;b((i*.084,-.095-.129*((t*1.65+i*.18)%1),.02),(.046,.11,.035),cyan,-1.25)

def face(d,spec,look,mood,t,mouth,gaze,blink,key):
    skin,hair,coat,trim,_=look
    tag=spec['signature'];mech=tag=='forge'
    iris,light={'moon':(0x85eafa,0x674eb1),'comet':(0xff9b2d,0x993151),
                'frost':(0x35ecd7,0x6b9dd4),'forge':(gold,0xe66b24)}[tag]
    iris=int(spec.get('iris',f'{iris:06x}'),16)
    b=d.box
    b((0,0,0),(.843,.74,.69),skin,.47)
    if mech:b((0,.017,.302),(.846,.436,.174),ink,.45,.57)
    for i in (-1,1):
        d.ball((i*.408,-.066,.008),(.142,.188,.126),skin)
        eye(d,i,iris,mood,gaze,blink,mech,t)
        if not mech:
            for j in range(3):d.link((i*(.218+j*.032),-.119,.344),(i*(.233+j*.032),-.088,.344),.008,0xbc5751,-1)
    open_=dict(rest=0,round=.54,wide=.48,open=1,teeth=.17).get(key,mouth)
    if mech:
        for i in range(-2,3):
            b((i*.054,-.142,.399),(.03,.028+.096*open_*(1-abs(i)/3),.022),gold,.44,-1.27)
    elif open_>.085 or mood in ('shocked','stunned'):
        h=.042+.122*open_;w=.106 if key=='round' else .187
        b((0,-.174,.349),(w,h,.023),ink,.98,-1)
        b((0,-.174+.25*h,.364),(w*.74,h*.264,.01),ivory,.59,-1)
        d.ball((0,-.174-.244*h,.362),(.083,h*.32,.01),0xec5264,-1)
    else:
        q=.063 if mood in ('angry','furious','sad','crying','scared') else -.085 if mood in ('happy','wink','smug') else -.016
        d.arc((-.094,-.166,.351),(0,-.166+q,.354),(.106,-.148,.351),.022,ink)
    if mech:
        b((0,.292,-.027),(.939,.294,.82),coat,.42,.61)
        for i in (-1,1):
            spike(d,(i*.32,.41,.02),(i*.664,.744,-.16),.125,0xb45632,gold)
            d.link((i*.29,-.18,.344),(i*.402,-.03,.32),.053,trim,.31)
        return
    b((0,.318,-.05),(.916,.367,.764),hair,.6)
    # Swept crest, nape and sideburns have depth from every view.
    direction=-1 if tag=='moon' else 1
    for j in range(9):
        x=(j-4)*.091
        side=-1 if x<0 else 1
        crest=.21 if tag=='moon' else .11 if tag=='comet' else .035
        tip=(x+.22*direction+.126*side,.58+crest+.172*sin(j*4)-.32*abs(x),.02+.23*cos(j))
        spike(d,(x,.381,.205),tip,.151,hair,light if j%3==0 else hair)
        spike(d,(x,.249,-.302),(x*1.49,-.29-.09*cos(j),-.42),.124,hair,light)
    for i in (-1,1):
        for j in range(3):
            spike(d,(i*.365,.315,.245-.14*j),(i*(.384+.106*j),-.227+.07*j+.017*sin(t*5+j),.302-.237*j),.112,hair,light)
    for j in range(7):
        x=(j-3)*.106
        tipY=(.044 if j==3 else .147+.067*sin(j*2))+.009*cos(5*t+j)
        sweep=(.169 if j<4 else -.082)*direction
        if tag=='frost':sweep=.096*(3-j)
        spike(d,(x,.422+.041*sin(j*3),.318),(x-sweep+.035*sin(j*4),tipY,.391),.136,hair,light if j in (1,4,6) else hair)
        if j%2==1:
            d.facet((x-.056,.304,.428),(x+.038,.309,.424),(x-.05-sweep*.29,.257,.433),light)
    if tag=='moon':
        with d.at((-.11,-.161-open_*.028,.37),yaw=-.22,roll=.23):
            d.link((0,0,0),(-.495,0,.14),.055,0x829845)
            for v in (.19,.51,.82,.99):
                d.link((-.495*v,0,.14*v),(-.495*v-.019,0,.14*v+.006),.063,0xdce48a)
            d.ball((-.513,0,.148),(.039,.052,.055),0x4a5929)
        d.star((-.336,.241,.436),.063,gold)
    if tag=='frost':
        for i in [-1,1]:
            for j in range(2):
                d.link((i*.238,-.131-j*.048,.354),(i*.345,-.075-j*.048,.331),.019,0x196979,-1)
        with d.at((.439,-.184,.19),roll=.785):
            b((0,0,0),(.105,.105,.063),cyan,.1,-1.47)
    if tag=='comet':
        d.link((-.298,-.135,.351),(-.202,.03,.379),.012,0x82222c)
