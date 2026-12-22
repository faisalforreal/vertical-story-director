"""Offline checks. Optional --catalog writes a rendered visual library sheet."""
from studio import *
from players import step_target

def tests():
    for file in (LIB/'examples').glob('*.json'):
        doc=expand(read(file),read(LIB/'blocks.json'))
        slots,lines,n=compile_story(doc)
        assert sum(s['n'] for s in slots)==n
        for s in slots:
            for f in (0,s['n']//2,s['n']-1):
                data=build(doc,s,f,.45)
                assert data[-1]==0 and np.isfinite(data).all()
        print(file.stem,n,len(lines))
    for side in [-1,1]:
        for steps in [1,2,4,9]:
            prior=None
            for u in np.linspace(0,1,600):
                target,lift=step_target(u,steps,side)
                if prior is not None and lift<.001 and prior[1]<.001:assert abs(target-prior[0])<.001
                assert lift>=-1e-7
                prior=(target,lift)
            assert target==1
    for invalid in [{'actors':{'missing':'walk'}},{'cam':'wrong'},{'world':'missing'},
                    {'speaker':'a','say':'Hi','actors':{}},{'actors':{'a':'bogus'}},
                    {'fx':[{'type':'beam','from':'ghost'}]},{'sounds':[[99,'bell']]},
                    {'actors':{'a':{'do':['wave',{'do':'kick','weight':1e-20}]}}},
                    {'actors':{'a':{'do':[{'do':'nod','gaze':'Kit'}]}}},
                    {'actors':{'a':{'hold':'lantern','propSize':'small'}}},
                    {'sec':0},{'actors':{'a':{'hold':'bogus'}}}]:
        try:compile_story(expand(dict(cast={'a':'cat'},shots=[invalid])))
        except ValueError:pass
        else:raise AssertionError(invalid)
    for i,action in enumerate(ACTIONS):
        doc=expand(dict(cast={'a':LOOKS[i%len(LOOKS)]},shots=[dict(world=list(WORLDS)[i%len(WORLDS)],
              actors={'a':dict(do=action,hold=PROPS[i%len(PROPS)],mood=MOODS[i%len(MOODS)])},
              cam=list(CAMERAS)[i%len(CAMERAS)],fx=[FX[i%len(FX)]])]))
        slots,_,_=compile_story(doc)
        assert len(build(doc,slots[0],14,.25))>100
    print('Passed dynamics, validation, all presets and actions')

def catalog(path):
    doc=expand(dict(title='Library',cast={name:name for name in LOOKS},shots=[
        dict(actors={name:dict(at=[0,0],do='idle',hold=PROPS[i])},world=list(WORLDS)[i%len(WORLDS)],cam='medium',caption=name.upper(),sec=.5) for i,name in enumerate(LOOKS)]))
    slots,_,n=compile_story(doc)
    film.cues=[(s['start'],s['start']+s['n'],s['shot']['caption']) for s in slots]
    with tempfile.TemporaryDirectory() as tmp:
        exe=Path(tmp)/'stage.exe'
        run(['g++','-std=c++17','-O2','-Wno-narrowing','-fopenmp',ROOT/'scripts/stage.cpp','-o',exe])
        it=frames(doc,slots,np.zeros(n),360,exe,True)
        sheet(path,[(i//3,p) for i,p in enumerate(it) if i%3==1])
if __name__=='__main__':
    tests()
    if len(sys.argv)==3 and sys.argv[1]=='--catalog':catalog(Path(sys.argv[2]))
