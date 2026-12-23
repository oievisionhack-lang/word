"""全カットの舞台・カメラ・照明・表情"""
from scene import *
UI=os.environ.get('UI','')
def mood(c,m,gaze=(0,0)):
    n=c.name;op,low,tl,sm,by,bt={'neutral':(.8,.0,0,0,0,0),'sad':(.5,.0,13,-.5,.02,-14),'cry':(.4,.15,16,-1,.03,-20),'happy':(.92,.22,0,1,.03,0),'wow':(1.08,-.1,0,.5,.06,0),'grump':(.48,.1,-7,-.5,-.02,12),'soft':(.54,.12,5,.5,.0,-5),'dry':(.66,.12,0,0,0,0),'worry':(.85,.05,10,-.5,.03,-14),'angry':(.7,.12,-14,-.5,-.03,18)}[m]
    c.st=dict(open=op,low=low,tl=tl,sm=sm,gaze=gaze);pose(c)
    if hasattr(c,'brows'):
        k=1 if n!='mitsu' else .28
        for s,b in zip((-1,1),c.brows):
            b.location.z=b.location.z+by*k;b.rotation_euler=(0,R(-s*bt),0)
    return c
def pose(c,mouth='N',eyes=None,gaze=None):
    s=c.st;op=s['open'] if eyes is None else eyes*s['open']
    for sg,e in zip((-1,1),c.eyes):e.set(op,gaze or s['gaze'],s['low'] if op>.05 else .45,tilt=sg*s['tl'])
    c.mouth.set(mouth,s['sm'])
def rig(p,cam,key=90,kc=(1,.72,.42),rim=140,rc=(.40,.60,1),fill=14,side=1,h=2.6,sz=1.3):
    p=Vector(p);f=(Vector(cam)-p);f.z=0;f.normalize();sd=Vector((-f.y,f.x,0))*-side
    light('AREA',p+f*2.2+sd*2.2+Vector((0,0,h)),key,kc,sz,look=p,grp='key');light('AREA',p-f*2.4-sd*1.6+Vector((0,0,h*.9)),rim,rc,1.2,look=p,grp='key')
    light('AREA',p+f*3-sd*2.5+Vector((0,0,.8)),fill,(.5,.66,1),2.5,look=p,grp='key')
HP,GP_,PP,MP=(-1.3,.5,0),(2.05,1.3,0),(1.0,-.75,.36),(.3,-.3,0)
def stage(h=None,g=None,p=None,m=None,hr=22,gr=-28,bgl=0.,lampE=1.,trail='curl',hl=1.2,gl=.9,mr=5,pr=10,HP=HP,GP=GP_,PP=PP,MP=MP,bk=True):
    lot(bgl=bgl,lampE=lampE);C={}
    if h:C['H']=mood(hachigo(loc=HP,rot=R(hr),lamp=hl),*h)
    if g:C['G']=mood(genn(loc=GP,rot=R(gr),lamp=gl),*g)
    if p:C['P']=mood(pika(PP,R(pr)),*p)
    if p and bk:bucket((PP[0],PP[1],0))
    if m:C['M']=mood(mitsumori(MP,R(mr),trail),*m)
    return C
def dawnsky(k=1):
    world((.10,.17,.36),(.85,.42,.22),.75*k);light('SUN',(0,0,5),2.6*k,(1,.62,.36),.02,look=None,rot=(R(74),0,R(28)),grp='sun')
def blue():world((.03,.06,.15),(.16,.15,.24),1.)
def moon():
    m=cap('moon',1.5,0,R(180),mat('moonm',(1,.95,.8),.9,emit=(1,.93,.78),es=2.2));m.location=(-17,60,21);m.data.materials[0].cycles.emission_sampling='NONE'
S={}
def setup(f):S[f.__name__]=f;return f
def cam(l,t,mm=50,f=2.8,foc=None,roll=0):return camera(l,t,mm,f,foc,roll)
# ---- 夜 ----
@setup
def hook():
    C=stage(h=('cry',(4,-10)),lampE=.0,HP=(0,0,0),hr=0);world((.002,.004,.012),(.008,.014,.032),1);cam((.35,-4.6,.62),(0,-1.4,.98),52,2.8,(0,-1.55,.8));rig((0,-1,.9),(.3,-5,0),key=16,kc=(.5,.66,1),rim=70,fill=3);return C
@setup
def wide():
    C=stage(PP=(2.95,-.5,.36),h=('sad',(12,-4)),g=('neutral',(-10,0)),p=('neutral',(-15,0)),m=('neutral',(-10,0)));night();moon();cam((-3.6,-9.6,2.1),(.7,1.2,1.75),31,4,(0,0,1));rig((.6,0,.8),(-3,-9,0),key=230,rim=260,fill=30,sz=2);return C
@setup
def group():
    C=stage(PP=(2.95,-.5,.36),h=('sad',(16,0)),g=('neutral',(-14,0)),p=('happy',(-14,4)),m=('neutral',(-10,0)));night();cam((-.6,-6.5,1.15),(.72,.5,1.0),38,3.2,(0,-.6,.9));rig((.5,-.2,.8),(-.6,-6,0),key=170,rim=210,fill=24,sz=2);return C
@setup
def h_sad():
    C=stage(h=('sad',(14,-6)),g=('neutral',));night();cam((.75,-4.4,.95),(-.78,-.75,.98),62,2.4,(-.75,-.95,.85));rig((-.9,-.9,.8),(.7,-4,0));return C
@setup
def h_neu():
    C=stage(h=('worry',(16,2)),g=('neutral',));night();cam((-1.15,-4.75,.85),(-.62,-.7,1.0),58,2.4,(-.72,-.95,.85));rig((-.9,-.9,.8),(-1.4,-4.6,0),side=-1);return C
@setup
def h_cu():
    C=stage(h=('cry',(6,-12)));night();cam((-.35,-3.7,.78),(-.72,-.9,.84),70,2,(-.72,-.98,.82));rig((-.8,-.9,.8),(-.3,-4,0),key=45,rim=150,fill=8);return C
@setup
def g_neu():
    C=stage(h=('sad',),g=('grump',(-12,-2)));night();cam((-.55,-3.5,.9),(1.42,.05,1.12),58,2.4,(1.35,-.1,.95));rig((1.4,0,.9),(-.5,-3.5,0),key=80,side=1);return C
@setup
def g_soft():
    C=stage(h=('sad',),g=('soft',(-14,-3)));night();cam((1.75,-3.9,.72),(1.42,.05,1.12),60,2.2,(1.35,-.1,.95));rig((1.4,0,.9),(1.8,-3.9,0),key=80,side=-1);return C
@setup
def p_hap():
    C=stage(g=('dry',(-12,-12)),p=('happy',(-6,2)));night();cam((.55,-2.75,.78),(1.05,-.7,.76),58,2.2,(1.0,-.95,.8));rig((1,-.8,.7),(.5,-2.8,0),key=34,rim=60,fill=6,sz=.8,h=1.6);return C
@setup
def p_ask():
    C=stage(h=('sad',),p=('worry',(-16,4)),pr=-14);night();cam((1.75,-2.6,.72),(.95,-.72,.78),60,2.2,(1.0,-.95,.8));rig((1,-.8,.7),(1.7,-2.6,0),key=34,rim=60,fill=6,sz=.8,h=1.6,side=-1);return C
@setup
def m_neu():
    C=stage(m=('neutral',(-4,0)));night();cam((.75,-3.1,1.12),(.32,-.3,1.02),62,2.4,(.3,-.35,1.1));rig((.3,-.3,1),(.7,-3.1,0),key=54,rim=95,fill=7,sz=.8,h=1.6);return C
@setup
def m_cu():
    C=stage(g=('neutral',),m=('dry',(3,0)),mr=-8);night();cam((-.35,-2.0,1.16),(.3,-.3,1.12),62,2.2,(.3,-.36,1.12));rig((.3,-.3,1),(-.3,-2,0),key=46,rim=80,fill=7,sz=.8,h=1.6,side=-1);return C
@setup
def gp():
    C=stage(PP=(.35,-.75,.36),g=('grump',(-16,-10)),p=('happy',(12,8)),pr=22);night();cam((-.1,-5.2,1.0),(1.02,.0,1.0),48,3.2,(1.1,-.6,.9));rig((1.3,-.4,.8),(-.2,-4.6,0),key=100,rim=140,fill=14);return C
@setup
def hm():
    C=stage(h=('worry',(20,4)),m=('neutral',(-16,-2)),mr=-22);night();cam((-.2,-4.7,1.0),(-.42,-.4,.98),47,3.2,(-.3,-.6,.95));rig((-.4,-.6,.8),(-.2,-4.7,0),key=100,rim=140,fill=14);return C
@setup
def stretch():
    C=stage(h=('worry',(14,-14)),g=('grump',(-16,-8)),m=('neutral',(0,0)),trail=3.3,mr=0,MP=(.25,-.2,0));night();cam((.9,-6.2,2.0),(.35,-.6,.72),36,4.5,(.3,-1,.7));rig((.5,-.8,.6),(.9,-6,0),key=170,rim=190,fill=22,sz=2);return C
# ---- 回想 ----
def day(hm=('happy',(6,3)),rot=-24):
    world((.10,.27,.62),(.62,.72,.80),.85);light('SUN',(0,0,5),4.2,(1,.80,.55),.03,rot=(R(52),R(8),R(-38)),grp='sun')
    ground(False,(.42,.38,.33));wl=mat('hw',(.86,.78,.64),.85,bump=('noise',12,.15));wd=mat('wood2',(.30,.15,.065),.6,bump=('noise',8,.2));gr=mat('leaf',(.10,.22,.045),.8,bump=('noise',18,1));rf=mat('roofr',(.42,.14,.08),.7)
    box('house',(1.2,5.2,1.6),(8,3,3.2),wl,None,.04);extr('hr',[(3.1,3.1),(3.1,3.3),(5.2,4.6),(7.3,3.3),(7.3,3.1)],9,rf,None,.03,2,x0=1.2);box('dr',(3.2,3.68,1.1),(1.1,.08,2.2),wd,None,.02);box('wi',(-.6,3.68,1.75),(1.9,.06,1.2),mat('hwin',(.5,.65,.75),.08,coat=1),None,.02)
    for x in(-1.58,-.6,.38):box('wf',(x,3.63,1.75),(.07,.06,1.3),mat('wh',(.9,.88,.82),.5),None,.01)
    random.seed(5)
    hl=mat('hill',(.16,.27,.10),.95,bump=('noise',3,.6))
    for x,y,r in((-16,26,9),(-4,32,11),(9,30,10),(20,26,9)):
        o=cap('hill',r,0,R(180),hl);o.scale=(1.5,1,.62);o.location=(x,y,-1)
    pw=mat('wh',(.9,.88,.82),.5)
    for i in range(26):
        for sg in(-1,1):
            x=(-2.9-i*.21) if sg<0 else (5.4+i*.21);box('pk',(x,3.0,.42),(.1,.03,.84),pw,None,.02,2)
    for x in(-5.6,8):
        for z in(.25,.62):box('pr',(x,3.03,z),(5.4,.03,.06),pw,None,.01,2)
    tl=mat('tulip',(.85,.12,.10),.6);ty=mat('tulipy',(.95,.62,.08),.6)
    for i in range(44):
        x=random.choice((random.uniform(-6.5,-2.8),random.uniform(-2.2,2.2)));y=random.uniform(2.5,2.85) if x<-2.6 else random.uniform(3.25,3.5);h=random.uniform(.2,.32);tube('stm',[(x,y,0),(x,y,h)],.01,gr);o=cap('tu',.055,0,R(180),(tl,ty)[i%2],None,12,8);o.scale=(1,1,1.3);o.location=(x,y,h+.04)
    for i in range(46):
        o=cap('bush',random.uniform(.22,.42),0,R(180),gr,None,20,10);x=random.uniform(-6.5,-2.9) if i%2 else random.uniform(4.2,8);o.location=(x,random.uniform(2.2,3.4),random.uniform(.15,.75))
    pk=mat('petal',(.95,.42,.50),.8,sss=.2)
    for i in range(420):
        x=random.gauss(-3.6,1.15);z=random.gauss(3.7,.62);o=cap('pt',random.uniform(.08,.24),0,R(180),pk,None,12,8);o.location=(x,random.gauss(3.4,.6),z)
    tube('trunk',[(-3.7,3.5,0),(-3.6,3.5,1.2),(-3.8,3.5,2.4),(-3.5,3.5,3.6)],.13,wd)
    for i in range(60):o=cap('pf',.035,0,R(180),pk,None,8,5);o.scale=(1,1,.2);o.location=(random.uniform(-6,3),random.uniform(-3,3),.01)
    return {'H':mood(hachigo(loc=(-.4,.3,0),rot=R(rot),lamp=.5),*hm)}
@setup
def day_w():
    C=day();cam((-2.6,-7.2,1.05),(-1.1,.4,1.35),38,4.5,(-.4,-.8,.9));return C
@setup
def day_c():
    C=day(('soft',(10,4)),22);cam((1.9,-4.2,.95),(.05,-.9,.95),56,2.4,(.15,-1.1,.85));return C
def table(tex,night_=False,cl=False):
    col=(.02,.03,.07) if night_ else (.10,.07,.05);world(col,col,1);wd=mat('tw',(.23,.10,.04),.38,coat=.3)
    nt=wd.node_tree;b=nt.nodes['Principled BSDF'];tc=nt.nodes.new('ShaderNodeTexCoord');mp=nt.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(9,.8,1);n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=2.2;n.inputs['Detail'].default_value=9;n.inputs['Distortion'].default_value=1.4;r=nt.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.3;r.color_ramp.elements[0].color=(.09,.034,.012,1);r.color_ramp.elements[1].position=.72;r.color_ramp.elements[1].color=(.34,.16,.065,1)
    for a,q in((tc.outputs['Object'],mp.inputs[0]),(mp.outputs[0],n.inputs['Vector']),(n.outputs[0],r.inputs[0]),(r.outputs[0],b.inputs['Base Color'])):nt.links.new(a,q)
    box('table',(0,.6,-.05),(6,3.6,.1),wd,None,.02)
    ph=empty('phone',(0,0,.012));ph.rotation_euler=(R(0),0,R(-7));ph.scale=(1,1,1)
    def rr(n,w,h,r,z,m):
        vs=[]
        for cx,cy,a0 in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
            for k in range(9):a=R(a0+k*11.25);vs.append((cx+r*math.cos(a),cy+r*math.sin(a),z))
        return mesh(n,vs,[tuple(range(len(vs)))],m,ph,False)
    b0=rr('case',.78,1.56,.11,0,mat('phb',(.02,.02,.024),.25,.6,coat=1));so=b0.modifiers.new('s','SOLIDIFY');so.thickness=.07;so.offset=1;bv=b0.modifiers.new('b','BEVEL');bv.width=.018;bv.segments=4
    sc=rr('scr',.72,1.4667,.085,.0725,None);uv=sc.data.uv_layers.new()
    for l in sc.data.loops:v=sc.data.vertices[l.vertex_index].co;uv.data[l.index].uv=(v.x/.72+.5,v.y/1.4667+.5)
    m=bpy.data.materials.new('screen');m.use_nodes=True;nt=m.node_tree;P=nt.nodes['Principled BSDF'];im=nt.nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load(f'{UI}/{tex}.png');im.extension='EXTEND';P.inputs['Base Color'].default_value=(0,0,0,1);P.inputs['Roughness'].default_value=.12;P.inputs['Emission Strength'].default_value=.95;nt.links.new(im.outputs[0],P.inputs['Emission Color']);sc.data.materials.append(m)
    # マグカップと鍵
    mg=lathe('mug',[(0,.02),(.17,.02),(.2,.05),(.205,.42),(.19,.43),(.18,.42),(.175,.36),(0,.36)],mat('mug',(.75,.70,.60),.3,coat=.7));mg.location=(-.95,.62,0);tube('mh',[(-1.14,.62,.33),(-1.30,.62,.34),(-1.32,.62,.13),(-1.14,.62,.11)],.028,mat('mug'));cf=lathe('cf',[(0,.355),(.178,.355)],mat('coffee',(.035,.013,.006),.05));cf.location=(-.95,.62,.0)
    torus('kr',.1,.009,mat('chrome',(.8,.8,.8),.12,1),None,(.86,-.2,.012),'z');box('key',(.95,-.42,.035),(.17,.33,.06),mat('keyb',(.03,.03,.034),.35,coat=.4),None,.03,5,(0,0,R(16)));box('kt',(.80,.06,.012),(.12,.2,.014),mat('tag',(.19,.25,.07),.6),None,.006,3,(0,0,R(30)))
    random.seed(4)
    for i in range(26):cap('bk',.05,0,R(180),mat(f'bok{i%3}',(1,.6,.3),.5,emit=((1,.5,.18),(1,.75,.45),(.35,.6,1))[i%3],es=5),None,16,8).location=(random.uniform(-4,4),random.uniform(6,8),random.uniform(-.5,2.4))
    light('AREA',(-2,1.6,2.2),70 if not night_ else 22,(1,.68,.38),1,look=(0,0,0));light('AREA',(2.2,-.5,1.8),14,(.5,.65,1),1.5,look=(0,0,0))
    C=type('X',(),{})();C.im=im;C.name='phone';return {'T':C}
@setup
def ph_form():
    C=table('form');cam((.25,-2.25,1.55),(.0,.03,.03),50,4,(0,-.1,.07));C['T'].tex=['form','result'];return C
@setup
def ph_res():
    C=table('result');cam((-.35,-1.45,1.45),(-.0,.08,.06),50,4,(0,.05,.07));return C
@setup
def ph_mail():
    C=table('n0',True);cam((.5,-1.95,1.55),(.03,.05,.05),50,4,(0,.05,.07));C['T'].tex=['n0','n1','n2','n3','n4'];return C
@setup
def ph_time():
    C=table('t0',True);cam((-.2,-1.35,1.35),(-.02,.12,.06),50,4,(0,.1,.07));C['T'].tex=['t0','t1'];return C
# ---- 4つの店 ----
@setup
def shops():
    world((.006,.010,.03),(.03,.045,.09),1);ground();box('bk',(0,20,2),(80,1,7),mat('far',(.012,.02,.045),1),None,.01);cols=[(.62,.10,.05),(.80,.45,.06),(.07,.30,.36),(.24,.12,.34)];C=type('X',(),{})();C.name='shops';C.fl=[]
    for i in range(4):
        x=(i-1.5)*1.62;o=empty('shop',(x,.12*abs(i-1.5),0));o.rotation_euler=(0,0,R(-7*(i-1.5)));wl=mat('sw',(.72,.66,.54),.75);cl=mat(f'sc{i}',cols[i],.5,coat=.3)
        box('b',(0,.35,.58),(1.25,.8,1.16),wl,o,.04);box('r',(0,.33,1.2),(1.36,.92,.1),cl,o,.03);box('sg',(0,-.1,1.42),(1.0,.08,.32),cl,o,.03)
        for k in range(7):box('aw',((k-3)*.178,-.2,.93),(.178,.42,.035),cl if k%2==0 else mat('awh',(.9,.86,.78),.7),o,.006,2,(R(24),0,0))
        box('wn',(-.22,-.055,.46),(.62,.03,.52),mat('win',(1,.72,.38),.5,emit=(1,.60,.25),es=3.2),o,.02);box('d',(.36,-.055,.38),(.3,.03,.74),mat('dkw',(.12,.06,.03),.5),o,.02)
        q=empty('flag',(0,.35,1.25),o);tube('p',[(.0,0,0),(.0,0,1.02)],.02,mat('chrome',(.8,.8,.8),.12,1),q);vs=[];n=14
        for a in range(n+1):
            for z in(.62,1.0):vs.append((a/n*.62,.05*math.sin(a/n*6),z+.02*math.sin(a/n*5)))
        fg=mesh('f',vs,[(2*a,2*a+1,2*a+3,2*a+2) for a in range(n)],cl,q);C.fl.append(q)
    light('AREA',(-4,-4,4.5),240,(1,.74,.46),2,look=(0,0,.6));light('AREA',(4,3,3.5),260,(.4,.6,1),2,look=(0,0,.8));light('AREA',(3,-5,1.5),30,(.6,.7,1),2,look=(0,0,.6))
    random.seed(9)
    for i in range(40):cap('bk',.09,0,R(180),mat(f'bok{i%3}',(1,.6,.3),.5,emit=((1,.5,.18),(1,.75,.45),(.35,.6,1))[i%3],es=5),None,16,8).location=(random.uniform(-9,9),random.uniform(12,16),random.uniform(.5,5.5))
    cam((0,-7.6,1.75),(0,0,1.15),42,3.5,(0,-.2,.8));return {'S':C}
# ---- 山場 ----
def beams(C,face=None):
    for o in list(bpy.data.objects):
        if o.name.startswith('bg') and o.type=='EMPTY' and not o.name.split('.')[0].endswith('_b'):
            for s in(-1,1):light('SPOT',(s*.47,-1.62,.82),420,(1,.80,.52),.1,rot=(R(86),0,0),spot=62,blend=.7,grp='beam',par=o)
def climax(mh,**k):
    C=stage(**k,h=mh,g=('wow',(-14,0)),p=('wow',(-14,4)),m=('neutral',(-10,0)),bgl=26,hl=3,gl=2.4,hr=16);night();beams(C);return C
@setup
def climax_w():
    C=climax(('wow',(0,6)),PP=(2.95,-.5,.36));cam((-1.0,-8.6,.85),(.45,1.2,1.55),30,4,(-.5,-.4,.9));rig((.4,-.2,.8),(-1,-8,0),key=200,rim=420,rc=(1,.76,.45),fill=36,sz=2);return C
@setup
def h_wow():
    C=climax(('wow',(6,4)));cam((-.1,-4.0,.8),(-.95,-.8,.98),56,2.6,(-.95,-.98,.85));rig((-1,-.9,.8),(0,-4,0),key=110,rim=330,rc=(1,.76,.45),fill=20);return C
@setup
def h_hap():
    C=climax(('happy',(12,2)));cam((.5,-4.4,.9),(-.9,-.75,.98),60,2.6,(-.9,-.98,.85));rig((-1,-.9,.8),(.5,-4,0),key=120,rim=300,rc=(1,.76,.45),fill=20);return C
@setup
def group_lit():
    C=climax(('happy',(16,0)),PP=(2.95,-.5,.36));cam((-.4,-6.6,1.15),(.72,.5,1.0),38,3.4,(0,-.6,.9));rig((.5,-.2,.8),(-.4,-6,0),key=190,rim=380,rc=(1,.76,.45),fill=32,sz=2);return C
@setup
def g_lit():
    C=stage(h=('happy',),g=('soft',(-14,-3)),bgl=26,gl=1.6);night();beams(C);cam((-.35,-3.6,.85),(1.42,.05,1.12),56,2.4,(1.35,-.1,.95));rig((1.4,0,.9),(-.3,-3.6,0),key=95,rim=300,rc=(1,.76,.45),fill=18);return C
@setup
def m_lit():
    C=stage(m=('neutral',(-3,0)),bgl=26);night();beams(C);cam((.75,-3.1,1.12),(.32,-.3,1.02),60,2.4,(.3,-.35,1.1));rig((.3,-.3,1),(.7,-3.1,0),key=42,rim=160,rc=(1,.76,.45),fill=9,sz=.8,h=1.6);return C
@setup
def p_lit():
    C=stage(g=('wow',(-12,-12)),p=('wow',(-10,4)),bgl=26);night();beams(C);cam((.6,-2.75,.74),(1.05,-.7,.77),56,2.2,(1.0,-.95,.8));rig((1,-.8,.7),(.5,-2.8,0),key=38,rim=130,rc=(1,.76,.45),fill=8,sz=.8,h=1.6);return C
# ---- 夜明け前 ----
def rb(p,c,k=60,side=1,**a):rig(p,c,key=k,kc=(.72,.78,1),rim=k*1.7,rc=(1,.55,.42),fill=k*.25,side=side,**a)
@setup
def b_h():
    C=stage(h=('sad',(12,-10)),lampE=.5);blue();cam((.75,-4.4,.95),(-.78,-.75,.98),62,2.4,(-.75,-.95,.85));rb((-.9,-.9,.8),(.7,-4,0));return C
@setup
def b_h2():
    C=stage(h=('soft',(16,6)),lampE=.5);blue();cam((-1.0,-4.7,.8),(-.62,-.7,1.02),58,2.4,(-.72,-.95,.85));rb((-.9,-.9,.8),(-2.4,-4,0),side=-1);return C
@setup
def b_g():
    C=stage(h=('sad',),g=('soft',(-16,-2)),lampE=.5);blue();cam((-.3,-3.6,.85),(1.42,.05,1.12),58,2.4,(1.35,-.1,.95));rb((1.4,0,.9),(-.3,-3.6,0));return C
@setup
def b_p():
    C=stage(g=('soft',(-12,-12)),p=('worry',(-14,4)),lampE=.5);blue();cam((.55,-2.75,.78),(1.05,-.7,.76),58,2.2,(1.0,-.95,.8));rb((1,-.8,.7),(.5,-2.8,0),26,sz=.8,h=1.6);return C
@setup
def b_m():
    C=stage(m=('soft',(-6,0)),lampE=.5);blue();cam((.75,-3.0,1.12),(.32,-.3,1.04),62,2.4,(.3,-.35,1.1));rb((.3,-.3,1),(.7,-3.1,0),28,sz=.8,h=1.6);return C
@setup
def b_w():
    C=stage(PP=(2.95,-.5,.36),h=('sad',(10,-6)),g=('soft',(-14,0)),p=('worry',(-14,4)),m=('neutral',(-10,0)),lampE=.5);blue();cam((-2.6,-8.6,1.7),(.5,1.0,1.55),34,4,(0,0,1));rb((.5,0,.8),(-2,-8,0),150,sz=2);return C
@setup
def wiper():
    C=stage(h=('soft',(4,10)),HP=(0,0,0),hr=0);dawnsky();PM=mat('paper',(.90,.855,.74),.75,sss=.15,bump=('noise',14,.12))
    vs=[];n=12
    for j in range(n+1):
        for i in range(n+1):
            u=i/n;v=j/n;x=.08+u*.34;z=1.14+v*.27;y=-1.055+(z-1.13)*.447-.012*math.sin(v*5+u*2)-.05*v*v*u;vs.append((x,y,z))
    o=mesh('note',vs,[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)],PM);o.modifiers.new('s','SOLIDIFY').thickness=.004
    tube('w',[(.02,-1.075,1.15),(.46,-1.07,1.21)],.012,rubber());cam((-.75,-3.4,1.5),(.1,-1.1,1.10),58,2.6,(.2,-1.1,1.22));rig((0,-1.2,1),(-.7,-3.4,0),key=40,kc=(1,.75,.55),rim=60,rc=(1,.6,.4),fill=14);return C
@setup
def d_gp():
    C=stage(PP=(.35,-.75,.36),g=('soft',(12,6)),p=('happy',(14,8)),pr=24,lampE=.3);dawnsky();cam((-.1,-5.3,.85),(1.02,.1,1.02),47,3.2,(1.1,-.5,.9));rig((1.3,-.4,.8),(-.2,-4.6,0),key=80,kc=(1,.70,.45),rim=130,rc=(1,.6,.4),fill=24);return C
def minivan(n,x,y,rot,col):
    e=empty(n,(x,y,0));e.rotation_euler=(0,0,rot);B=mat(n+'b',col,.25,.4,coat=1);G=glass();W=1.86;T=lambda z:1 if z<1.1 else 1-.14*(z-1.1)/.9
    extr('l',[(-2.2,.28),(-2.3,.45),(-2.3,1.0),(-2.18,1.14),(2.2,1.2),(2.3,1.0),(2.3,.4),(2.2,.28)],W,B,e,.12);extr('c',[(-2.0,1.1),(-1.0,1.86),(1.9,1.92),(2.22,1.1)],W*.97,B,e,.14,taper=T);quad('ws',[(-.76,-1.86,1.24),(.76,-1.86,1.24),(.62,-1.1,1.79),(-.62,-1.1,1.79)],G,e,.07,.03)
    for i in range(6):box('g',(0,-2.31,.55+i*.075),(1.05-.04*i,.03,.028),mat('chrome',(.8,.8,.8),.12,1),e,.01)
    for s in(-1,1):
        box('hl',(s*.72,-2.29,.92),(.42,.06,.12),mat('mvl',(1,.95,.85),.2,emit=(1,.88,.68),es=60),e,.03);box('fl',(s*.74,-2.30,.5),(.16,.05,.08),mat('mvf',(1,.6,.2),.2,emit=(1,.6,.2),es=6),e,.02);light('SPOT',(s*.72,-2.4,.92),500,(1,.88,.66),.08,rot=(R(84),0,0),spot=58,blend=.7,par=e)
        for y0 in(-1.45,1.45):wheel(e,s*(W/2-.04),y0,.33)
        X=lambda z:s*(W*.97/2*T(z)+.006);quad('sw',[(X(1.24),-1.4,1.24),(X(1.24),1.9,1.24),(X(1.76),1.75,1.76),(X(1.76),-.95,1.76)][::s],G,e,.07);box('mr',(s*1.08,-1.42,1.24),(.2,.1,.17),B,e,.04)
@setup
def twins():
    C=stage(p=('wow',(6,10)),m=('neutral',(4,2)),PP=(1.9,-2.4,.36),MP=(1.2,-2.2,0),pr=-150,mr=-160);C={};night();minivan('va',-1.75,.4,R(9),(.012,.012,.016));minivan('vb',1.05,1.3,R(-6),(.62,.61,.58));cam((-.9,-8.2,.95),(.05,.3,1.15),36,4,(-.5,-1.6,.9));rig((-.3,-.6,.8),(-1,-8,0),key=120,rim=330,fill=22,sz=2);return C

@setup
def sign():
    C=stage();night();cam((2.0,-1.6,1.15),(4.05,6.1,3.05),36,3.2,(4.4,6.2,3.5));light('AREA',(1.5,2.0,4.5),160,(.45,.62,1),2.5,look=(4.5,6.5,2.5));return C
