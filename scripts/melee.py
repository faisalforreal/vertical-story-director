"""Shared melee curves. Local hand poses, torso load and weapon roll use the same clock."""
from math import sin,cos,pi
from parts import smooth,lerp
MOVES=('skystrike','draw_cut','breaker','cross_slash','low_slide')
def jump(u):
    v=max(0,min(1,(u-.1)/.77))
    return 4*v*(1-v)
def pose(name,u):
    # sink, pitch, roll, grip, off hand, weapon rotation
    if name=='low_slide':
        v=sin(pi*u)
        return .31*v,-.51*v,-.31*v,(.54,.28,.33),(-.58,.06,.05),-1.19*v
    prep=smooth(u/.28)
    swing=smooth((u-.28)/.21)
    rest=smooth((u-.58)/.42)
    if name=='cross_slash':
        swing-=smooth((u-.59)/.19)
    loading=prep-swing
    if name in ('breaker','skystrike'):
        grip=lerp((.44,.26,.37),(.32,1.29,.24),prep)
        grip=lerp(grip,(.66,.37,.53),swing)
        if name=='skystrike':
            sink=.23*(sin(pi*min(1,u/.1))+sin(pi*max(0,(u-.87)/.13)))
        else:sink=.21*swing*(1-rest)
        lean=-.33*loading+.42*swing*(1-rest)
        return sink,lean,-.11*loading,lerp(grip,(.46,.22,.3),rest),(-.42,.65-.53*swing,.47),(.61*prep-2.05*swing)*(1-rest)
    load=(.57,.96,.21)
    grip=lerp((.21,.21,.38),load,prep)
    grip=lerp(grip,(-.25,.32,.61),swing)
    return (.16*loading,.25*swing*(1-rest),(.29*loading-.31*swing)*(1-rest),
            lerp(grip,(.51,.22,.41),rest),(-.48,.24+.38*swing,.33),(-1.24*prep+2.91*swing)*(1-rest))
