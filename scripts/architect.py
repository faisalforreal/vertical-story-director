"""Compile a small director brief into a validated five-act or short episode."""
import argparse,json,math
from pathlib import Path
from collections import Counter
import studio as st

def stock():
    return {k:sorted(v) for k,v in dict(leads=st.rig.LEADS,types=st.LOOKS,
        styles={v.split()[-1] for v in st.PRESETS.values()},bosses=st.rig.beasts.BESTIARY,
        worlds=st.WORLDS,props=st.PROPS,actions=st.ACTIONS,bossActions=st.rig.beasts.MOVES,
        moods=st.MOODS,cameras=st.CAMERAS,moves=st.vfx.MOVES,titan=st.titan.MODES,
        blocks=st.read(st.LIB/'blocks.json'),cards=st.score.CARDS,routes=st.encounters.ROUTES,
        fightMoves=set(' '.join(st.encounters.ROUTES.values()).split())|{'vault'},
        fx=set(st.FX)|set(st.vfx.PRESETS),sockets=st.kinetics.JOINTS,sounds=st.SOUNDS).items()}

def compile_brief(b,seconds):
    h,a,m='hero','partner','boss'
    hero,partner,enemy=[st.rig.resolve(b[k]) for k in (h,a,m)]
    if 'boss' not in enemy or any('boss' in x for x in (hero,partner)):raise ValueError('Invalid roles')
    final={**enemy,'size':b.get('finalSize',14)}
    if not 3<=final['size']<=24:raise ValueError('Use finalSize 3 to 24')
    cast={h:hero,a:partner,m:enemy,'giant':final}
    used=set()
    for key in (h,a,m,'narrator'):
        s=cast.get(key,{})
        v=b.get('voices',{}).get(key,s.get('voice'))
        if not v:v=next(v for v in st.VOICES if v not in used)
        if v not in st.VOICES or v in used:raise ValueError('Use distinct supported voices')
        used.add(v)
        s.update(voice=v,direction='General American English. '+s.get('direction','commanding guardian' if key==m else 'dry storyteller'))
        if key=='narrator':narrator=s
    doc=dict(title=b['title'],world=b['world'],cast=cast,narrator=narrator,
             masterGain=.74,syncCaptions=True,fitVoice=True,shots=[])
    lines=b['lines'];short=seconds<55
    if not 15<=seconds<=120:raise ValueError('Use 15–120 seconds or author custom shots directly')
    if not 2<=len(lines['callback'].split())<=7 or len(lines['turn'].split())>8:raise ValueError('Check callback or turn length')
    def pose(who,cam,do='idle',mood='focused',line=None,**q):
        actor=dict(at=[0,0],do=do,mood=mood,yaw=-12 if who==a else 11)
        if cam=='hands':actor['hold']=b['prop']
        if cam in ('medium','close'):q.setdefault('move','rack_in');q.setdefault('power',.23)
        if line:q.update(speaker=who,say=lines[line])
        return dict(cam=cam,focus=who,actors={who:actor},**q)
    def fx(k,p,at=0,**opts):return {'type':k,'from':p,'at':at,**opts}
    def duel(move):
        src=dict(cast=cast,battle=dict(hero=h,ally=a,boss=m,weapon=b['weapon'],combo=[move]))
        return st.encounters.plan(src)['shots'][0]
    def giant(act,mode):
        return dict(titan=mode,cam='wide',actors={h:dict(do='guard',yaw=151,at=[-.83,2]),
                     'giant':dict(do=act,phase=2,yaw=0,at=[0,-20])})
    acts=[[],[],[],[],[]]
    def add(i,weight,q,**kw):acts[i-1].append((weight,{**q,**kw}))
    add(1,3,dict(cam='low',focus=a,move='chase',power=.42,crowd=8,react=True,
        actors={a:dict(do='sprint',at=[-2,0],to=[1.9,0],yaw=59)},speaker='narrator',say=lines['rule']))
    add(1,1,pose(a,'feet','skid'),sounds=[[.12,'foot']])
    add(1,1.7,pose(a,'close','talk','terrified','excuse'))
    add(1,1.6,pose(h,'medium','nod','calm','warning'))
    add(1,1.8,pose(a,'close','shake','skeptical','dare'))
    add(1,1.1,pose(h,'eyes','idle','skeptical'))
    add(1,2,duel('arrival'))
    add(2,2,dict(cam='low',focus=m,actors={m:dict(do='bellow',at=[0,0])},speaker=m,say=lines['law'],move='rise',power=.33))
    add(2,1.6,duel('mark'))
    add(2,1.7,duel('crush'))
    add(2,2,pose(a,'wide','recoil','terrified'),fx=[fx('binding_chains',a)])
    add(2,1.8,pose(a,'close','talk','scared','trap'))
    add(2,1.3,pose(h,'hands','offer'),sounds=[[.14,'latch']])
    add(2,2,pose(h,'medium','talk','skeptical','question'))
    add(2,1.6,pose(a,'close','point','scared','reply'))
    add(2,2,pose(h,'close','nod','smug','turn'),music=0)
    add(3,1.5,pose(h,'hands','lift'),sounds=[[.24,'ping']])
    add(3,2.2,pose(h,'low','cast'),fx=[fx(b.get('power','time_stop'),h)])
    add(3,2.1,duel('assist'))
    add(3,2.3,pose(h,'orbit','stomp'),react=True,peak=1,fx=[fx('ground_cracks',h,.44),fx('impact',h,.45,sec=.1),fx('aura_spiral',h,.44)])
    add(3,2.3,duel('counter'))
    add(3,2,pose(a,'feet','jump'),react=True)
    add(3,2,pose(a,'medium','cheer','relieved'))
    add(3,1.8,pose(h,'eyes','idle','smug'))
    add(4,2.65,pose(a,'close','talk','stunned','realize'),breather=True)
    add(4,2.65,pose(h,'medium','shake','smug','joke'),breather=True)
    add(4,1.3,pose(a,'close','idle','skeptical'),breather=True)
    add(4,2,duel('rage'),speaker=m,say=lines['escalate'])
    add(4,2.6,giant('enrage','reveal'))
    add(4,2,giant('pounce','look_up'),sounds=[[.19,'gust']])
    add(4,2.2,pose(a,'close','recoil','terrified','panic'))
    add(4,1.8,pose(h,'eyes','idle','focused','counter'),music=0)
    add(4,1,pose(h,'hands','offer'),music=0)
    add(5,1.5,pose(h,'feet','stomp'),react=True)
    add(5,2.2,giant('stagger_back','circle'),fx=[fx('lightning',h,.12,bone='hand',to='giant',targetBone='core')])
    add(5,2.1,pose(h,'high','cast'),move='top_drop',power=.32,react=True,peak=2,
        fx=[fx('sky_pillar',h,.33,force=2.6),fx('impact',h,.49,sec=.13),fx('lightning_dome',h,.49,force=2.4)])
    add(5,2.4,giant('crumble','standoff'),sounds=[[.67,'slam',.5]])
    ticket=pose(h,'medium','offer','smug','verdict')
    ticket['actors'][h]['hold']=b.get('payoffProp','scroll')
    add(5,1.8,ticket)
    add(5,3.9,pose(a,'close','nod','smug','callback'),music=0,button=True)
    if short:
        keep=[[0,1,2,6],[0,3,4,8],[1],[],[0,2,3,4,5]]
        acts=[[group[i] for i in order] for group,order in zip(acts,keep)]
    if 'scenes' in b:
        for index,group in b['scenes'].items():
            if not 1<=int(index)<=5:raise ValueError('Use act numbers 1–5')
            acts[int(index)-1]=[(s.get('weight',2),dict(s['shot'])) for s in group]
    if short:
        for group in acts:
            for _,shot in group:
                if shot.get('peak'):shot['peak']=1
    total=round(30*seconds);long=60<=seconds<=90
    fixed=sum(1 for group in acts for _,s in group if s.get('breather') or s.get('button')) if long else 0
    def lock(s):return fixed and (s.get('breather') or s.get('button'))
    flexible=sum(w for group in acts for w,s in group if not lock(s))
    reserved=sum(w for group in acts for w,s in group if lock(s))
    scale=(seconds-reserved)/flexible
    cursor=0;elapsed=0
    for act,group in enumerate(acts,1):
        for weight,sh in group:
            elapsed+=weight if lock(sh) else weight*scale
            end=round(elapsed*30);duration=(end-cursor)/30;cursor=end
            if duration<.3:raise ValueError('Increase runtime or reduce scene count')
            factor=duration/sh.get('sec',weight)
            for e in sh.get('fx',[]):
                if isinstance(e,str):continue
                for key in ('at','sec'):
                    if key in e:e[key]*=factor
            for cue in sh.get('sounds',[]):cue[0]*=factor
            sh.update(sec=duration,act=act)
            sh.setdefault('world',b['finalWorld'] if act>=4 and not sh.get('breather') else b['world'])
            if len(sh.get('say','').split())>9:raise ValueError('Limit dialogue to nine words per shot')
            if b.get('noFlashes'):
                sh['fx']=[e for e in sh.get('fx',[]) if (e if isinstance(e,str) else e['type']) not in ('impact','ink_wipe')]
            doc['shots'].append(sh)
    slots,voices,N=st.compile_story(st.expand(doc,st.read(st.LIB/'blocks.json')))
    assert N==total
    cams=Counter(x['cam'] for x in slots)
    if long:
        checks=[30<=len(slots)<=50,len({v[1] for v in voices}-{'narrator'})<=4,
                all(any(x['shot']['act']==i and x['shot'].get('peak')==j for x in slots) for i,j in ((3,1),(5,2))),sum(cams[k] for k in ['eyes','hands','feet'])>=6,
                cams['medium']+cams['close']>=10,cams['wide']+cams['low']>=4,
                all(any(x['shot']['act']==i and x['cam'] in ('orbit','high') for x in slots) for i in (3,5)),
                all(any(x['shot']['act']==i and x['shot'].get('music')==0 for x in slots) for i in (2,4))]
        if not all(checks):raise ValueError('Review shot count, inserts, reactions, wides, aerials or quiet beats')
    report=[doc['title'],b['logline'],f'{N/30:g} seconds before voice fitting, {len(slots)} shots',
        'Cast and voices',' / '.join(f'{r} ({b.get(r,r)}) {v}' for r,v in dict((role,v) for _,role,v,*_ in voices).items()),
        'Locations and props',', '.join([b['world'],b['finalWorld'],b['prop'],b['weapon'],b.get('payoffProp','scroll')]),
        'Selected effects',', '.join(sorted({e['type'] for x in slots for e in x['fx']}))]
    for i,g in enumerate(acts,1):
        if g:
            group=[x for x in slots if x['shot']['act']==i]
            report.append(f"Act {i} at {group[0]['start']/30:.2f}s — "+b['acts'][i-1])
            for x in group:
                q=x['shot']
                report.append(f"{x['start']/30:6.2f}  {q.get('titan',x['cam'])}  "+q.get('say','')+('  PEAK' if q.get('peak') else ''))
    return doc,'\n'.join(line.rstrip() for line in report)+'\n'

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('out',type=Path,nargs='?')
    cli.add_argument('--brief',type=Path,default=st.LIB/'midnight.json')
    cli.add_argument('--seconds',type=float)
    cli.add_argument('--stock',action='store_true')
    args=cli.parse_args()
    inventory=stock()
    if args.stock:print(json.dumps(inventory,indent=2))
    else:
        if not args.out:cli.error('Provide a fresh output directory')
        b=st.read(args.brief)
        doc,report=compile_brief(b,args.seconds if args.seconds is not None else b.get('seconds',75))
        args.out.mkdir(parents=True,exist_ok=False)
        st.save(args.out/'episode.json',doc)
        st.save(args.out/'stock.json',inventory)
        (args.out/'beats.txt').write_text(report,encoding='utf8')
        print(args.out/'episode.json',len(doc['shots']),'shots')
