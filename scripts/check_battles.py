"""Small offline check for battle routes, custom shots and rig attachments."""
from studio import read, LIB, expand, compile_story, build, rig, encounters, kinetics, np
def check_battles():
    shots=0
    for index,boss in enumerate(rig.beasts.BESTIARY):
        data=read(LIB/'examples/breach.json')
        data['cast']['B']=boss
        data['battle']['combo']=list(encounters.ROUTES)[index%len(encounters.ROUTES)]
        if index==7:data['battle']['combo']=['mark',{'cam':'medium','actors':{'R':'talk'},'speaker':'R','say':'Duck.'},'crush']
        doc=expand(data)
        for slot in compile_story(doc)[0]:
            shots+=1
            f=slot['n']//2
            assert np.isfinite(build(doc,slot,f,0)).all()
            if 'B' in slot['actors']:
                assert set(('head','core','tail','hand','left'))<=kinetics.joints(slot,doc['cast'],'B',f).keys()
            if slot['actors'].get('R',[{}])[0].get('do')=='skystrike':
                foot=lambda j:kinetics.joints(slot,doc['cast'],'R',j)['foot'][1]
                assert foot(f)>1 and abs(foot(0))<.002 and abs(foot(slot['n']-1))<.002
    print('Sampled',shots,'shots across',len(rig.beasts.BESTIARY),'bosses and',len(encounters.ROUTES),'routes')
if __name__=='__main__':check_battles()
