"""Render one sheet for all four named leads. No voice calls."""
from studio import *
def main():
    cells=[];names=list(rig.LEADS)
    for name in names:
        for j,(view,act,mood) in enumerate([(0,'idle','calm'),(-41,'salute','wink'),(61,'sprint','determined'),(144,'guard','angry'),(-18,'uppercut','furious')]):
            cells.append(dict(world='station',focus=name,actors={name:dict(at=[0,0],do=act,mood=mood)},cam='track',zoom=1.19,angle=view,sec=.7,caption=name.upper()))
    doc=expand(dict(cast={n:n for n in names},shots=cells))
    slots,_,n=compile_story(doc)
    film.cues=[(s['start'],s['start']+s['n'],s['focus'].upper()) for s in slots]
    with tempfile.TemporaryDirectory() as tmp:
        exe=Path(tmp)/'stage.exe'
        run(['g++','-std=c++17','-O2','-Wno-narrowing','-fopenmp',ROOT/'scripts/stage.cpp','-o',exe])
        stream=frames(doc,slots,np.zeros(n),360,exe,True)
        sheet(Path(sys.argv[1]),[(i//3,p) for i,p in enumerate(stream) if i%3==1])
if __name__=='__main__':main()
