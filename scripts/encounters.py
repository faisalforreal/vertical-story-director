"""Compile boss choreography to ordinary studio shots. No renderer dependencies."""
from ensemble import resolve

ROUTES={
 'raid':'arrival mark resolve crush breath assist counter break_core fall relief',
 'duel':'arrival resolve sweep rush flurry riposte rage fissure counter break_core fall',
 'hunt':'mark slide draw rush flurry breaker rage breath counter break_core fall',
 'ambush':'pounce mark crush rescue assist rush riposte break_core fall relief',
 'siege':'arrival fissure rush rage breath counter vault break_core fall'}
def plan(doc):
    if 'battle' not in doc:return doc
    doc=dict(doc);spec=doc.pop('battle')
    if 'shots' in doc or 'storyBeats' in doc:raise ValueError('Use battle.combo to interleave ordinary shots')
    cast=doc['cast'];h=spec['hero'];b=spec['boss'];a=spec.get('ally')
    if h==b or a in (h,b) or any(i not in cast for i in [h,b]+([a] if a else [])):
        raise ValueError('Provide distinct cast IDs for battle roles')
    doc.setdefault('masterGain',.63)
    monster=resolve(cast[b])
    if 'boss' not in monster or any('boss' in resolve(cast[i]) for i in (h,a) if i):
        raise ValueError('Specify a monster boss and humanoid heroes')
    combo=spec.get('combo','raid' if a else 'duel')
    if isinstance(combo,str):combo=ROUTES.get(combo,'').split()
    if not isinstance(combo,list) or not combo:raise ValueError('Use a route name or list of battle moves')
    tempo=spec.get('tempo',1);force=spec.get('force',1.45)
    if not .65<=tempo<=1.6 or not .1<=force<=3:raise ValueError('Check battle tempo or force')
    S=monster['size'];home=[.19*S,-.49*S];mark=[-.28*S,.37*S];safe=[.44*S,.47*S]
    blade=spec.get('weapon','sword');ice=spec.get('color','61fcff')
    phase=1;shots=[];doc['shots']=shots
    for raw in combo:
        if isinstance(raw,dict) and 'moveId' not in raw:
            shots.append(raw);continue
        options=dict(raw) if isinstance(raw,dict) else {'moveId':raw}
        m=options.pop('moveId')
        if m=='rage':phase=2
        if m in ('assist','rescue') and not a:raise ValueError(m+' needs battle.ally')
        fire=monster['accent'] if phase==1 else monster.get('rage','ff245f')
        def hero(act='guard',at=mark,**kw):
            return dict(dict(do=act,at=at,yaw=136,pose=dict(nod=-16),mood='determined',hold=blade),**kw)
        def boss(act='idle',**kw):
            return dict(dict(do=act,at=home,yaw=-12,phase=phase),**kw)
        def shot(sec,H,B=None,**kw):
            actors={h:H}
            if B:actors[b]=B
            return dict(dict(sec=sec,actors=actors,cam='wide',angle=-9,aim=[0,.91*S,0],zoom=.94,react=False),**kw)
        def fx(k,src,at=0,sec=None,bone=None,**kw):
            e={'type':k,'from':src,'at':at,**kw}
            if sec:e['sec']=sec
            if bone:e['bone']=bone
            return e
        def hit(at):return dict(type='impact',at=at,sec=.1)
        def ground(p,at):
            return [fx(k,p,at,force=force) for k in ('ground_cracks','shockwave','ejecta')]
        def spark(at):return fx('shatter',b,at,bone='core',force=force,color=fire)
        if m=='arrival':
            q=shot(1.45,hero('brace'),boss('bellow'),move='scale_reveal',power=.39,zoom=1.19,
                   fx=[fx('shockwave',b,.54,force=force)],sounds=[[.49,'gust',.55],[.64,'slam',.36]])
        elif m=='mark':
            q=shot(.97,hero('guard'),boss('windup'),move='rack_in',power=.51,zoom=1.05,
                   fx=[fx('danger_zone',mark),fx('weak_point',b,.2,bone='core',color=fire)])
        elif m in ('resolve','relief'):
            q=dict(sec=.91 if m=='resolve' else 1.24,cam='close',focus=h,move='rack_in',power=.32,
                   actors={h:hero('nod',[0,0],yaw=9,pose={},mood='smug' if m=='resolve' else 'relieved',hold=None)},
                   music=0,sounds=[[.3,'latch' if m=='resolve' else 'bell',.3]])
        elif m=='crush':
            q=shot(1.22,hero('dodge',to=safe),boss('crush',target=mark,raised=True),aim=[0,.54*S,0],
                   move='handheld',zoom=1.04,fx=[fx('danger_zone',mark,0,.62),fx('trail',b,.1,.61,'left',color=fire),
                   hit(.62),*ground(mark,.62)],sounds=[[.15,'swish',.37],[.62,'slam',.69,-.35]])
        elif m=='pounce':
            q=shot(1.1,hero('skid',safe,to=mark),boss('pounce',at=[home[0],home[1]-3],to=home),
                   cam='low',focus=b,zoom=1.09,aim=[0,1.26*S,0],move='dutch',
                   fx=[fx('trail',b,0,.89,'left',color=fire),*ground(home,.94)],sounds=[[.94,'slam',.66]])
        elif m=='sweep':
            q=shot(1.3,hero('vault',to=safe,height=1.65),boss('sweep'),cam='high',zoom=.85,
                   move='whip',power=.43,fx=[fx('trail',b,0,1.25,'tail',width=.16,color=fire),
                   fx('trail',h,color=ice),*ground(safe,1.05)],sounds=[[.19,'sweep',.45],[.86,'swish',.36]])
        elif m=='fissure':
            q=shot(1.5,hero('long_jump',to=safe,height=1.6),boss('crush',target=[0,0]),move='rise',power=.46,
                   fx=[fx('danger_zone',[0,0],0,.75),fx('fault_line',[0,0],.76,to=[mark[0],S],color=fire,force=force),
                       *ground([0,0],.76)],sounds=[[.76,'slam',.6]])
        elif m=='breath':
            q=shot(1.54,hero('brace',safe,hold='shield',yaw=-135),boss('breathe'),angle=-31,move='handheld',
                   fx=[fx('dragon_fire',b,.4,1.12,'head',to=h,targetBone='hand',color=fire,force=force),
                       fx('shield_dome',h,.59,radius=1.24,color=ice),fx('shatter',h,.68,.48,'hand',color=ice)],
                   sounds=[[.28,'gust',.43],[.68,'strike',.44]])
        elif m=='rage':
            q=shot(1.32,hero('recoil'),boss('enrage'),move='crash_zoom',power=.49,
                   fx=[fx('lightning_dome',b,.16,radius=min(6,S*1.19),color=fire),fx('weak_point',b,.37,bone='core')],
                   sounds=[[.44,'burst',.5]])
        elif m=='rush':
            q=dict(sec=.96,cam='track',move='chase',power=.36,focus=h,actors={h:hero('sprint',[-2.3,0],to=[1.6,0],yaw=63)},
                   fx=[fx('trail',h,color=ice),fx('speed_burst',h,.24)],sounds=[[i,'foot',.27] for i in (.05,.27,.5,.73)])
        elif m=='rescue':
            q=dict(sec=1.08,cam='medium',zoom=.72,move='whip',power=.42,
                   actors={h:hero('kneel_reach',[-.53,0],hold=None,mood='stunned'),a:hero('brace',[1.55,.5],to=[.51,.5],yaw=-34,hold='shield')},
                   fx=[fx('shield_dome',a,.36,color=ice),fx('dragon_fire',[3,2,1],.18,.89,to=a,targetBone='hand',color=fire)],sounds=[[.41,'slam',.35]])
        elif m=='assist':
            q=shot(1.25,hero('guard',safe,yaw=-132),boss('stagger_back'),move='dutch',power=.43,
                   fx=[fx('lightning',a,.19,.96,'hand',to=b,targetBone='core',color=ice),spark(.41)])
            q['actors'][a]=hero('cast',hold='staff',yaw=126)
        elif m=='counter':
            q=shot(1.2,hero('parry',safe,yaw=-124),boss('staggered'),angle=-30,move='crash_zoom',power=.28,
                   fx=[fx('blade_arc',h,0,.48,'hand',color=ice),fx('beam',h,.27,.83,'hand',to=b,targetBone='core',color=ice),spark(.45)])
        elif m in ('vault','riposte'):
            rising=m=='vault'
            end=[.08*S,.28*S]
            q=shot(1.26,hero('long_jump' if rising else 'lunge',to=end,height=min(4,S*.88)),
                   boss('staggered'),move='rise' if rising else 'dutch',power=.45,zoom=1.04,
                   fx=[fx('trail',h,color=ice),fx('blade_arc',h,.29,.58,'hand',color=ice,force=force),
                       spark(.58) if rising else fx('shatter',h,.58,bone='hand',color=fire)],
                   sounds=[[.57,'strike',.49]])
        elif m in ('slide','draw','flurry','breaker'):
            act={'slide':'low_slide','draw':'draw_cut','flurry':'cross_slash','breaker':'breaker'}[m]
            q=shot(1.12,hero(act,at=[-.29*S,.28*S],to=[.36*S,.31*S] if m=='slide' else [-.1*S,.28*S]),
                   boss('sweep' if m=='slide' else 'stagger_back'),aim=[0,.46*S,.14*S],
                   angle=-19,zoom=1.36,move='dutch',power=.57,
                   fx=[fx('trail',h,color=ice),fx('trail',b,bone='left',color=fire)])
            if m!='slide':
                q['fx'] += [fx('blade_arc',h,.24,.48,'hand',color=ice),fx('shatter',h,.49,.51,'hand',color=fire)]
                if m=='flurry':q['fx'] += [fx('blade_arc',h,.62,.43,'hand',color=ice),fx('shatter',h,.84,.28,'hand',color=fire)]
                if m=='breaker':q['fx']+=ground([0,.3*S],.53)
            else:q['fx'].append(fx('ejecta',h,.28,bone='foot'))
        elif m=='break_core':
            q=shot(1.36,hero('skystrike',[-.34*S,.18*S],to=[-.22*S,.19*S],height=max(.2,min(4,S*1.19-resolve(cast[h]).get('size',1)*(1.87 if resolve(cast[h]).get('adult') else .83))),yaw=107),
                   boss('stagger_back'),aim=[0,.91*S,.09*S],move='crash_zoom',zoom=1.22,angle=-9,
                   fx=[fx('weak_point',b,0,.6,'core'),fx('trail',h,color=ice),fx('blade_arc',h,.36,.6,'hand',color=ice),
                       hit(.62),spark(.62),fx('shockwave',h,1.18,bone='foot')],sounds=[[.62,'slam',.43],[1.18,'foot',.35]])
        elif m=='fall':
            q=shot(1.52,hero('land'),boss('crumble'),move='rise',power=.43,fx=[spark(.04),*ground(home,1.04)],sounds=[[1.04,'slam',.55]])
        else:raise ValueError('Unknown battle move '+str(m))
        if m in ('mark','crush','sweep','slide','break_core','fall','counter','breath'):
            q['angle']={'mark':21,'crush':26,'sweep':36,'slide':32,'break_core':16,'fall':-22,'counter':-32,'breath':-31}[m]
        if m=='crush':
            q.update(zoom=1.29,move='handheld',power=.68)
            q['actors'][h].update(yaw=72)
        if m=='mark':q.update(cam='high',zoom=1.19,aim=[0,.48*S,0])
        if m in ('vault','break_core'):
            q['actors'][h]['yaw']=109
        if m=='break_core':
            q['actors'][h]['pose']={'nod':-6}
            q['actors'][h]['propSize']=1.11
            q.update(zoom=1.43,aim=[0,1.08*S,.094*S])
        factor=options.pop('sec',q['sec']/tempo)/q['sec']
        q['sec']=round(q['sec']*factor,4)
        for e in q.get('fx',[]):
            for key in ('at','sec'):
                if key in e:e[key]*=factor
        for cue in q.get('sounds',[]):cue[0]*=factor
        shots.append({**q,**options})
    return doc
