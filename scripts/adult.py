"""Adult body in hip-local coordinates. Retains the existing hand and ankle controls."""
from parts import ink, gold, ivory, sin, lerp
from math import sqrt,dist

def legs(d,i,hip,ankle,w,coat,c,tag):
    x,y,z=ankle
    pelvis=(i*.163*w,hip,0)
    knee=lerp(pelvis,ankle,.506)
    # Pole forward. Take up shortening with knee flexion rather than a scaled shin.
    bend=sqrt(max(.008,.683**2-(dist(pelvis,ankle)*.5)**2))
    knee=(knee[0]+i*bend*.33,knee[1]+bend*z*.52,knee[2]+.87*bend)
    leather=0x211f36
    boot=0x222840 if tag!='forge' else 0x343751
    d.link(pelvis,knee,.242*w,leather)
    d.link(pelvis,lerp(pelvis,knee,.62),.264*w,ink)
    d.link(lerp(pelvis,knee,.52),lerp(pelvis,knee,.59),.271*w,coat)
    d.link(knee,ankle,.188*w,leather)
    d.link(lerp(knee,ankle,.23),ankle,.219*w,boot,.34)
    d.link(lerp(knee,ankle,.24),lerp(knee,ankle,.32),.239*w,c,.34)
    d.box(knee,(.224*w,.206,.227),coat,.57,.45)
    d.box((x,y,z+.063),(.232*w,.201,.396),boot,.54,.47)
    d.box((x,y-.088,z+.063),(.238*w,.071,.4),ink,.27)
    d.box((x,y+.073,z+.021),(.229*w,.053,.253),c,.23,.38)

def tunic(d,spec,w,coat,c,skin,t,move):
    tag=spec.get('signature')
    b=d.box
    b((0,.297,0),(.535*w,.665,.354),coat,.47)
    b((0,.645,0),(.706*w,.496,.408),coat,.5)
    b((0,.055,0),(.599*w,.153,.394),ink,.21)
    b((0,.064,.205),(.15,.105,.044),gold,.18,.5)
    b((0,.066,.23),(.083,.065,.015),ink,.12)
    b((0,.898,0),(.275,.304,.263),skin,.73)
    b((0,.853,0),(.469,.158,.394),ink,.42)
    b((0,.914,0),(.478,.056,.41),c,.32)
    for i in ((-1,1) if tag=='moon' else (1,) if tag=='frost' else ()):
        with d.at((i*.208*w,.64,.171),roll=-i*.55):
            b((0,0,0),(.181*w,.523,.062),ink,.14)
            b((-i*.073,0,.033),(.019,.489,.024),c,.14,.35)
    for i in (-1,1):
        with d.at((i*.264*w,.038,-.067),roll=i*.14,pitch=.11+.24*abs(move)):
            length=.51 if tag in ('moon','forge') else .32
            b((0,-length*.5,0),(.163,length,.346),coat,.16)
            b((0,-length,.01),(.17,.042,.348),c,.13)
    for j in range(3):b((0,.221+.1*j,.19),(.036,.036,.029),gold,.38,.62)
    if tag=='moon':
        d.star((0,.53,.249),.084,gold)
        for i in (-1,1):d.link((0,.53,.243),(i*.244,.805,.186),.022,gold)
    if tag=='comet':
        d.link((-.316,.81,.236),(.29,.121,.217),.093,ink)
        b((.226,.117,.25),(.243,.191,.16),0x82342b)
        prev=(-.19,.89,-.17)
        for j in range(1,14):
            q=(-.18-.059*j,.902+.102*sin(t*6-j*.57)-.024*j,-.18-.071*j)
            d.link(prev,q,.109,c)
            prev=q
    if tag=='frost':
        for i in (-1,1):
            d.link((i*.311,.78,.149),(0,.54,.238),.076,ivory)
            with d.at((i*.239,.33,.19),roll=-i*.41):b((0,0,0),(.067,.34,.042),c)
        b((0,.845,.118),(.607,.172,.359),ivory,.77)
        for j in range(9):
            v=j/8
            d.ball((-.12-.51*v,.012-.53*sin(v*2)+.15*v,-.25-.542*v+.09*sin(4*t+v)),(.223-.09*v,)*3,ivory if j>5 else coat)
    if tag=='forge':
        for i in (-1,1):
            b((i*.456,.729,0),(.376,.377,.473),0xb0643a,.22,.56)
            for j in range(3):
                b((i*.422,.661+j*.08,.232),(.214,.042,.045),ink,.2)
        d.ball((0,.561,.242),(.371,.372,.125),ink,.6)
        d.ball((0,.56,.298),(.241,.24,.049),c,-1.45)
    if spec.get('cape',False):
        for j in range(14):
            v=j/13
            with d.at((.085*v*sin(5*t-j*.54),.806-v*1.46,-.245-.25*v-.54*v*abs(move)+.082*v*sin(5*t-j*.49)),yaw=.106*sin(5*t-3*v)):
                span=(.622+.25*v)*w
                b((0,0,0),(span,.159,.076),c if j==13 else coat,.1)
                for i in (-1,1):b((i*(span*.5-.019),0,-.031),(.034,.158,.041),gold)
                if j==4:d.star((0,0,-.073),.163,gold)

def arm(d,i,shoulder,hand,skin,coat,c,w,tag):
    elbow=lerp(shoulder,hand,.51)
    bend=sqrt(max(.009,.467**2-(dist(shoulder,hand)*.5)**2))
    elbow=(elbow[0]+i*bend*.55,elbow[1]-bend*.57,elbow[2]-bend*.61)
    d.link(shoulder,elbow,.21*w,coat)
    d.link(elbow,hand,.178*w,ink)
    d.link(lerp(elbow,hand,.21),lerp(elbow,hand,.73),.193*w,coat,.23)
    d.link(lerp(elbow,hand,.65),lerp(elbow,hand,.74),.199*w,c,.34)
    with d.at(shoulder,roll=i*.17):
        d.box((0,0,0),(.274*w,.288,.376),coat if tag!='forge' else 0xb75c32,.52,.43)
        d.box((0,.063,.012),(.28*w,.035,.381),c,.34,.64)
    with d.at(hand,size=.79):d.hand((0,0,0),skin)
