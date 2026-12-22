"""One inexpensive view per monster and two hero portraits."""
from studio import *
def main():
    cast={k:k for k in rig.beasts.BESTIARY}
    shots=[dict(world='rift',actors={k:dict(do='bellow',at=[0,0],yaw=17)},focus=k,cam='wide',zoom=1.39 if rig.beasts.BESTIARY[k][0]!='wyvern' else 1.13,caption=k.upper(),sec=.5) for k in cast]
    for k in ('Rune','Kest'):
        cast[k]=k
        shots.append(dict(world='temple',actors={k:dict(do='idle',at=[0,0],mood='focused')},focus=k,cam='close',caption=k.upper(),sec=.5))
    doc=expand(dict(cast=cast,shots=shots))
    slots,_,n=compile_story(doc)
    film.cues=[(s['start'],s['start']+s['n'],s['focus'].upper()) for s in slots]
    with tempfile.TemporaryDirectory() as tmp:
        exe=Path(tmp)/'stage.exe'
        run(['g++','-std=c++17','-O2','-Wno-narrowing','-fopenmp',ROOT/'scripts/stage.cpp','-o',exe])
        stream=frames(doc,slots,np.zeros(n),360,exe,True)
        sheet(Path(sys.argv[1]),[(i//3,p) for i,p in enumerate(stream) if i%3==1])
if __name__=='__main__':main()
