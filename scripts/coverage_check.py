"""Non-network integration tests and optional contact sheets for renderer review."""
from studio import *
from check_studio import tests
import kinetics
def count():
    return dict(titan_cameras=len(titan.MODES),giant_effects=len(titan.HEIGHTS),monsters=len(rig.beasts.BESTIARY),plans=len({v[0] for v in rig.beasts.BESTIARY.values()}),monster_actions=len(rig.beasts.MOVES),routes=len(encounters.ROUTES),named=len(rig.LEADS),looks=len(LOOKS),actions=len(ACTIONS),faces=len(MOODS),sets=len(WORLDS),props=len(PROPS),cameras=len(CAMERAS),moves=len(vfx.MOVES),effects=len(FX)+len(vfx.PRESETS),blocks=len(read(LIB/'blocks.json')),cards=len(score.CARDS),examples=len(list((LIB/'examples').glob('*.json'))),sounds=len(SOUNDS))
def scene(shots):
    return expand(dict(title='Contact',world='arena',cast={'a':'Zia','b':'Rune'},shots=shots),read(LIB/'blocks.json'))
def check_all():
    tests()
    doc=scene([{'use':k,'place':'grove','a':'a','b':'b','who':'a','item':'key','title':'Test','line':'One','reply':'Two'} for k in read(LIB/'blocks.json')])
    for slot in compile_story(doc)[0]:
        for f in [0,slot['n']//2,slot['n']-1]:
            assert np.isfinite(build(doc,slot,f,0)).all()
    posed=scene([dict(actors={'a':{'do':'talk','pose':{'left':[-.28,.77,.5],'right':[.33,.92,.61],'roll':13,'sink':.11}}},speaker='a',say='Hello',mouthKeys=[[0,.25,'round'],[.25,.48,'wide']],subtitles=[[0,1,'HELLO']])])
    ps=compile_story(posed)[0][0]
    assert score.pose(ps['shot'],1)=='round' and score.pose(ps['shot'],10)=='wide'
    assert np.isfinite(build(posed,ps,1,.1)).all()
    for k in score.CARDS:
        doc=expand(dict(cast={'a':'Zia'},storyBeats=[dict(beat=k,who='a')]))
        compile_story(doc)
    doc=scene([dict(sec=1.6,cam='track',actors={'a':dict(do='sprint',at=[-2,0],to=[2,0])})])
    slot=compile_story(doc)[0][0]
    for key in ['foot','backfoot']:
        feet=np.array([kinetics.joints(slot,doc['cast'],'a',j)[key] for j in range(slot['n'])])
        planted=feet[:,1]<.001
        slide=np.linalg.norm(np.diff(feet,axis=0)[planted[1:]&planted[:-1]],axis=1)
        print(key,len(slide),'adjacent planted samples, max delta',slide.max())
        assert feet[:,1].min()>=0 and slide.max()<.001
    for bad in [dict(type='trail'),dict(type='aura_rings',count=100),dict(type='meteor',radius=-1),dict(type='shield_dome',bogus=1),dict(type='beam',bone='bad',**{'from':'a'})]:
        try:compile_story(scene([dict(actors={'a':'idle'},fx=[bad])]))
        except ValueError:pass
        else:raise AssertionError(bad)
    print(count())

def effects(out=None):
    shots=[]
    for i,k in enumerate(vfx.PRESETS):
        shots.append(dict(actors={'a':dict(do='sprint',at=[-1,0],to=[1,0]) if k=='trail' else dict(at=[0,0],do='guard')},move=vfx.MOVES[i%len(vfx.MOVES)],power=.27,sec=1.4,cam='wide',fx=[dict(type=k,**{'from':'a'})]))
    doc=scene(shots)
    slots,_,n=compile_story(doc)
    for s in slots:
        for f in [0,14,29,41]:
            a=build(doc,s,f,0)
            assert np.isfinite(a).all() and a==build(doc,s,f,0)
    if out:
        film.cues=[(s['start'],s['start']+s['n'],s['fx'][0]['type'].upper()) for s in slots]
        with tempfile.TemporaryDirectory() as tmp:
            exe=Path(tmp)/'stage.exe'
            run(['g++','-std=c++17','-O2','-Wno-narrowing','-fopenmp',ROOT/'scripts/stage.cpp','-o',exe])
            it=frames(doc,slots,np.zeros(n),360,exe,True)
            sheet(out,[(i//3,p) for i,p in enumerate(it) if i%3==1])

if __name__=='__main__':
    check_all()
    effects(Path(sys.argv[1]) if len(sys.argv)>1 else None)
