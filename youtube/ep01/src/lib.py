"""キャラと道具の3Dモデル。すべて独自デザイン(実在車・ロゴなし)"""
import bpy,bmesh,math,random
from mathutils import Vector,Matrix
R=math.radians
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear()
MATS={}
def link(o,par=None):
    bpy.context.scene.collection.objects.link(o)
    if par: o.parent=par
    return o
def empty(n,loc=(0,0,0),par=None):
    o=bpy.data.objects.new(n,None);o.location=loc;return link(o,par)
def mat(name,col=(.8,.8,.8),rough=.4,metal=0,coat=0,emit=None,es=0,trans=0,sss=0,bump=None,dirt=None,alpha=1):
    k=(name)
    if k in MATS: return MATS[k]
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];MATS[k]=m
    if name.startswith(('cwin','bulb','win2','neon','hilite')) or name.endswith(('_white','_iris','_fog')): m.cycles.emission_sampling='NONE'
    I=b.inputs;I['Base Color'].default_value=(*col,1);I['Roughness'].default_value=rough;I['Metallic'].default_value=metal
    I['Coat Weight'].default_value=coat;I['Coat Roughness'].default_value=.08;I['Transmission Weight'].default_value=trans
    if sss: I['Subsurface Weight'].default_value=sss;I['Subsurface Radius'].default_value=(.06,.03,.015);I['Subsurface Scale'].default_value=1
    if emit: I['Emission Color'].default_value=(*emit,1);I['Emission Strength'].default_value=es
    N=nt.nodes.new;K=nt.links.new
    if bump or dirt:
        tc=N('ShaderNodeTexCoord')
    if bump:
        kind,sc,st=bump;t=N('ShaderNodeTexNoise' if kind=='noise' else 'ShaderNodeTexVoronoi');t.inputs['Scale'].default_value=sc
        if kind=='noise': t.inputs['Detail'].default_value=6
        K(tc.outputs['Object'],t.inputs['Vector']);bp=N('ShaderNodeBump');bp.inputs['Strength'].default_value=st;bp.inputs['Distance'].default_value=.02
        K(t.outputs[0],bp.inputs['Height']);K(bp.outputs[0],I['Normal'])
    if dirt:
        c2,sc,lo,hi=dirt;t=N('ShaderNodeTexNoise');t.inputs['Scale'].default_value=sc;t.inputs['Detail'].default_value=9;t.inputs['Roughness'].default_value=.65
        K(tc.outputs['Object'],t.inputs['Vector']);r=N('ShaderNodeMapRange');r.inputs[1].default_value=lo;r.inputs[2].default_value=hi;K(t.outputs[0],r.inputs[0])
        mx=N('ShaderNodeMix');mx.data_type='RGBA';mx.inputs[6].default_value=(*col,1);mx.inputs[7].default_value=(*c2,1);K(r.outputs[0],mx.inputs[0]);K(mx.outputs[2],I['Base Color'])
        rr=N('ShaderNodeMapRange');rr.inputs[3].default_value=rough;rr.inputs[4].default_value=.85;K(r.outputs[0],rr.inputs[0]);K(rr.outputs[0],I['Roughness'])
    return m
def mesh(n,vs,fs,m,par=None,smooth=True):
    me=bpy.data.meshes.new(n);me.from_pydata(vs,[],fs);me.update();o=bpy.data.objects.new(n,me);link(o,par)
    if m: me.materials.append(m)
    if smooth:
        for p in me.polygons:p.use_smooth=True
    return o
def fin(o,bev=0,seg=4,sub=0):
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
    if bev:
        b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=seg;b.limit_method='ANGLE';b.angle_limit=R(25);b.harden_normals=False
        o.modifiers.new('w','WEIGHTED_NORMAL').keep_sharp=False
    if sub: s=o.modifiers.new('s','SUBSURF');s.levels=s.render_levels=sub
    return o
def box(n,c,s,m,par=None,bev=.02,seg=4,rot=(0,0,0)):
    x,y,z=[a/2 for a in s];vs=[(i*x,j*y,k*z) for i in(-1,1) for j in(-1,1) for k in(-1,1)]
    o=mesh(n,vs,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,par);o.location=c;o.rotation_euler=rot
    return fin(o,min(bev,min(s)*.49),seg)
def extr(n,prof,w,m,par=None,bev=.08,seg=6,taper=None,x0=0):
    """(y,z)輪郭をx方向に押し出す"""
    k=len(prof);T=taper or(lambda z:1)
    vs=[(x0+s*w/2*T(z),y,z) for s in(-1,1) for y,z in prof]
    fs=[tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)]
    return fin(mesh(n,vs,fs,m,par),bev,seg)
def lathe(n,prof,m,par=None,seg=48,axis='z',ang=None):
    vs=[];fs=[];k=len(prof)
    for i in range(seg):
        a=2*math.pi*i/seg
        for r,h in prof: vs.append((r*math.cos(a),r*math.sin(a),h))
    for i in range(seg):
        for j in range(k-1): fs.append((i*k+j,((i+1)%seg)*k+j,((i+1)%seg)*k+j+1,i*k+j+1))
    o=mesh(n,vs,fs,m,par)
    if axis=='x':o.rotation_euler=(0,R(90),0)
    if axis=='y':o.rotation_euler=(R(90),0,0)
    return o
def cap(n,r,a0,a1,m,par=None,seg=48,rings=20):
    """球の一部。極は-Y方向"""
    vs=[];fs=[]
    for j in range(rings+1):
        t=a0+(a1-a0)*j/rings
        for i in range(seg):
            p=2*math.pi*i/seg;vs.append((r*math.sin(t)*math.cos(p),-r*math.cos(t),r*math.sin(t)*math.sin(p)))
    for j in range(rings):
        for i in range(seg): fs.append((j*seg+i,j*seg+(i+1)%seg,(j+1)*seg+(i+1)%seg,(j+1)*seg+i))
    return mesh(n,vs,fs,m,par)
def torus(n,r,t,m,par,loc=(0,0,0),axis='y'):
    o=lathe(n,[(r+t*math.cos(a),t*math.sin(a)) for a in[2*math.pi*i/20 for i in range(21)]],m,par,64,axis);o.location=loc;return o
def tube(n,pts,r,m,par=None,cyc=False,res=6):
    c=bpy.data.curves.new(n,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=res;c.use_fill_caps=True
    s=c.splines.new('NURBS' if len(pts)>3 else 'POLY');s.points.add(len(pts)-1)
    for p,q in zip(s.points,pts):p.co=(*q,1)
    if len(pts)>3:s.use_endpoint_u=not cyc;s.order_u=4;s.use_cyclic_u=cyc;s.resolution_u=12
    c.materials.append(m);return link(bpy.data.objects.new(n,c),par)
# ---------- 顔 ----------
class Eye:
    def __init__(s,n,loc,r,par,lid,iris=(.12,.045,.012),glow=1.2,flat=.55,ring=None,irisA=40):
        s.e=empty(n,loc,par);s.e.scale=(1,flat,1);s.n=n
        s.wm=mat(n+'_white',(.95,.93,.88),.15,coat=1,emit=(1,.86,.62),es=glow)
        cap(n+'w',r,0,R(180),s.wm,s.e)
        s.g=empty(n+'g',(0,0,0),s.e)
        cap(n+'i',r*1.012,0,R(irisA),mat(n+'_iris',iris,.12,coat=1,emit=iris,es=.25),s.g)
        cap(n+'p',r*1.022,0,R(irisA*.62),mat('pupil',(.004,.004,.006),.05,coat=1),s.g)
        hm=mat('hilite',(1,1,1),.1,emit=(1,1,1),es=6)
        for ax,az,a in((-16,18,8.5),(14,-14,4)):
            h=cap(n+'h',r*1.03,0,R(a),hm,s.e);h.rotation_euler=(R(-az),0,R(ax))
        s.u=empty(n+'u',(0,0,0),s.e);s.l=empty(n+'l',(0,0,0),s.e)
        # まぶた: 半球(上半分)
        for nm,e,sg in(('U',s.u,1),('L',s.l,-1)):
            vs=[];fs=[];A=40;B=20
            for j in range(B+1):
                t=math.pi*j/B
                for i in range(A+1):
                    p=math.pi*i/A;q=r*1.055;vs.append((q*math.cos(p),q*math.sin(p)*math.cos(t),sg*q*math.sin(p)*math.sin(t)))
            for j in range(B):
                for i in range(A):fs.append((j*(A+1)+i,j*(A+1)+i+1,(j+1)*(A+1)+i+1,(j+1)*(A+1)+i))
            o=mesh(n+nm,vs,fs,lid,e);o.modifiers.new('so','SOLIDIFY').thickness=r*.05
        if ring: torus(n+'r',r*1.12,r*.13,ring,par,(loc[0],loc[1]+.01,loc[2]))
        s.set()
    def set(s,open=1.,gaze=(0,0),low=0.,tilt=0.,pup=1.):
        # open 1=全開,0=閉
        s.u.rotation_euler=(R(-78+ 82*(1-open)),R(tilt),0);s.l.rotation_euler=(R(78-70*low),0,0)
        s.g.rotation_euler=(R(-gaze[1]),0,R(gaze[0]))
        s.g.scale=(pup,1,pup) if pup!=1 else (1,1,1)
class Mouth:
    def __init__(s,n,loc,w,par,depth=.02,rot=0,line=None,thick=.018):
        s.e=empty(n,loc,par);s.e.rotation_euler=(rot,0,0);s.w=w;s.n=n;s.d=depth;s.th=thick;s.o={}
        s.line=line or mat('mouthline',(.02,.012,.012),.35)
        for sm in(-1,-.5,0,.5,1):
            for sh in('N','i','a','o'):s.build(sm,sh)
        s.set('N',0)
    def build(s,sm,sh):
        w,op={'N':(1,0),'i':(1,.2),'a':(.98,.62),'o':(.5,.52)}[sh];w*=s.w/2;op*=s.w
        cv=sm*s.w*.16;n=28;xs=[-math.cos(math.pi*i/n) for i in range(n+1)]
        top=[(w*x,cv*(x*x-.5)+(0 if sh!='o' else op*.45*math.sqrt(max(0,1-x*x)))) for x in xs]
        bot=[(w*x,cv*(x*x-.5)-op*(1 if sh!='o' else .55)*max(0,1-x*x)**(.5)) for x in xs]
        g=empty(f'{s.n}_{sm}_{sh}',(0,0,0),s.e);s.o[(sm,sh)]=g
        if sh=='N':
            tube('ml',[(x,0,z) for x,z in top[::2]],s.th,s.line,g)
        else:
            vs=[(x,-.004,z) for x,z in top]+[(x,-.004,z) for x,z in bot];k=n+1
            mesh('mi',vs,[(i,i+1,k+i+1,k+i) for i in range(n)],mat('mouthin',(.10,.012,.012),.5),g,False)
            # 舌
            tz=max(z for x,z in bot[n//2-2:n//2+3]);tw=w*.62;th=op*.33
            tv=[(0,-.007,tz+.004)]+[(tw*math.cos(a),-.007,tz+.004+th*max(0,math.sin(a))) for a in[math.pi*i/20 for i in range(21)]]
            mesh('mt',tv,[(0,i,i+1) for i in range(1,21)],mat('tongue',(.75,.16,.13),.4),g,False)
            loop=[(x,-.004,z) for x,z in top[::2]]+[(x,-.004,z) for x,z in bot[::-1][::2]]
            tube('mr',loop,s.th*.8,s.line,g,True)
    def set(s,sh,sm=0):
        sm=min((-1,-.5,0,.5,1),key=lambda a:abs(a-sm))
        for k,g in s.o.items():
            h=k!=(sm,sh)
            for c in g.children:c.hide_render=c.hide_viewport=h
# ---------- 車 ----------
def glass(): return mat('glass',(.012,.018,.028),.04,coat=1)
def rubber(): return mat('rubber',(.018,.018,.02),.75)
def wheel(par,x,y,r=.27,rim=None):
    e=empty('wheel',(x,y,r),par);s=1 if x>0 else -1;w=.17
    lathe('tire',[(r*.62,-w/2),(r*.86,-w/2),(r*.97,-w*.36),(r,-w*.2),(r,w*.2),(r*.97,w*.36),(r*.86,w/2),(r*.62,w/2)],rubber(),e,48,'x')
    m=rim or mat('rim',(.62,.62,.6),.3,.9);d=lathe('rim',[(0,w*.34),(r*.16,w*.36),(r*.2,w*.24),(r*.52,w*.2),(r*.6,w*.46),(r*.66,w*.5),(r*.66,-w*.4)],m,e,48,'x')
    if s<0:d.rotation_euler=(0,R(-90),0)
    for i in range(6):
        a=i*math.pi/3;b=lathe('hole',[(0,.004),(r*.07,.004),(r*.075,0)],rubber(),e,16,'x');b.location=(s*w*.225,r*.37*math.cos(a),r*.37*math.sin(a))
        if s<0:b.rotation_euler=(0,R(-90),0)
    return e
def quad(n,pts,m,par,bev=.03,th=.012):
    """平面多角形パネル"""
    P=[Vector(p) for p in pts];c=sum(P,Vector())/len(P);nm=(P[1]-P[0]).cross(P[2]-P[0]).normalized()
    # 角を丸める
    out=[]
    for i,p in enumerate(P):
        a=P[i-1];b=P[(i+1)%len(P)];d1=(a-p);d2=(b-p);k=min(bev,d1.length*.4,d2.length*.4);p1=p+d1.normalized()*k;p2=p+d2.normalized()*k
        for t in(0,.2,.4,.6,.8,1):out.append((1-t)**2*p1+2*t*(1-t)*p+t*t*p2)
    k=len(out);vs=[q-nm*th for q in out]+[q+nm*th for q in out]
    o=mesh(n,vs,[tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],m,par,False);fin(o);return o
class Car: pass
def hachigo(name='hachigo',body=(.19,.25,.07),face=True,loc=(0,0,0),rot=0,roof=(.62,.61,.56),lamp=1.2):
    c=Car();c.r=e=empty(name,loc);e.rotation_euler=(0,0,rot);c.name=name
    B=mat(name+'_body',body,.32,.25,coat=1,bump=None);RF=mat(name+'_roof',roof,.35,coat=.8);G=glass();K=rubber()
    TR=mat('trim',(.045,.045,.05),.55);CH=mat('chrome',(.8,.8,.8),.12,1)
    c.body=empty(name+'_b',(0,0,0),e);b=c.body;W=1.56
    tp=lambda z:1 if z<1.02 else 1-.13*(z-1.02)/.8
    extr('lower',[(-1.46,.3),(-1.54,.42),(-1.54,.92),(-1.47,1.04),(1.45,1.06),(1.5,.95),(1.5,.36),(1.44,.3)],W,B,b,.09)
    extr('hood',[(-1.5,.85),(-1.45,1.05),(-1.0,1.17),(-.8,1.17),(-.8,.85)],W*.93,B,b,.07)
    extr('cabin',[(-1.02,1.0),(-.74,1.72),(1.38,1.74),(1.46,1.0)],W*.985,B,b,.1,taper=tp)
    extr('roofp',[(-.76,1.69),(-.66,1.795),(1.3,1.815),(1.4,1.71)],W*.9,RF,b,.05)
    # 窓
    quad('ws',[(-.66,-1.012,1.13),(.66,-1.012,1.13),(.575,-.775,1.66),(-.575,-.775,1.66)],G,b,.06,.02)
    for s in(-1,1):
        X=lambda z:s*(W*.985/2*tp(z)+.004)
        quad('sw1',[(X(1.12),-.86,1.12),(X(1.12),.05,1.12),(X(1.62),.05,1.62),(X(1.62),-.66,1.62)][::s],G,b,.05)
        quad('sw2',[(X(1.12),.13,1.12),(X(1.12),.86,1.12),(X(1.62),.86,1.62),(X(1.62),.13,1.62)][::s],G,b,.05)
        quad('sw3',[(X(1.12),.94,1.12),(X(1.12),1.32,1.12),(X(1.62),1.28,1.62),(X(1.62),.94,1.62)][::s],G,b,.05)
        for y in(-.93,.09,.9): box('line',(s*(W/2+.001),y if y>-.9 else -.9,.74),(.008,.012,.56),TR,b,.002)
        for y in(-.08,.72): box('hnd',(s*(W/2+.015),y,.96),(.035,.16,.035),CH,b,.015)
        box('sill',(s*(W/2-.01),0,.36),(.08,2.0,.13),TR,b,.03)
        box('mir',(s*(W/2+.12),-.84,1.17),(.17,.09,.2),B,b,.04);box('mirs',(s*(W/2+.02),-.84,1.12),(.14,.04,.04),TR,b,.01)
        tube('rail',[(s*.6,-.5,1.81),(s*.6,-.4,1.87),(s*.6,.4,1.885),(s*.6,1.05,1.885),(s*.6,1.15,1.82)],.018,TR,b)
        for y in(-.95,.98):
            a=lathe('arch',[(0,.012),(.33,.012),(.355,0)],TR,b,48,'x');a.location=(s*(W/2+.002),y,.31)
            if s<0:a.rotation_euler=(0,R(-90),0)
            wheel(b,s*(W/2-.03),y)
        lf=lathe('fog',[(0,.02),(.045,.018),(.055,0)],mat(name+'_fog',(.9,.45,.1),.2,emit=(1,.42,.08),es=.8*lamp),b,32,'y');lf.location=(s*.56,-1.6,.47)
    box('bump',(0,-1.53,.45),(W*.97,.14,.2),TR,b,.05)
    box('plate',(0,-1.612,.42),(.32,.012,.15),mat('plate',(.86,.72,.12),.5),b,.004)
    tube('wip1',[(-.5,-1.035,1.125),(-.1,-1.02,1.16)],.01,K,b);tube('wip2',[(.02,-1.035,1.125),(.44,-1.02,1.16)],.01,K,b)
    c.eyes=[]
    ring=mat('eyering',(.03,.03,.032),.4)
    if face:
        lid=mat(name+'_lid',tuple(a*1.15 for a in body),.4,.1,coat=.6)
        c.eyes=[Eye(f'{name}_e{i}',(s*.475,-1.54,.79),.2,b,lid,glow=lamp,ring=ring) for i,s in enumerate((-1,1))]
        extr('face',[(-1.553,.60),(-1.558,.64),(-1.558,.94),(-1.553,.98),(-1.5,.98),(-1.5,.60)],.50,RF,b,.02,4)
        c.mouth=Mouth(name+'_m',(0,-1.57,.80),.36,b,thick=.016)
    else:
        for s in(-1,1):
            l=lathe('lamp',[(0,.03),(.13,.022),(.17,0)],mat(name+'_lamp',(.7,.7,.66),.12,emit=(1,.86,.62),es=lamp),b,32,'y');l.location=(s*.475,-1.545,.8);torus('lr',.18,.022,ring,b,(s*.475,-1.545,.8))
        box('gr',(0,-1.546,.8),(.5,.02,.1),TR,b,.01)
    return c
def genn(name='gen',face=True,loc=(0,0,0),rot=0,body=(.66,.63,.54),lamp=.9,rust=True):
    c=Car();c.r=e=empty(name,loc);e.rotation_euler=(0,0,rot);c.name=name
    B=mat(name+'_body',body,.5,coat=.25,dirt=((.2,.065,.022),3.2,.60,.67) if rust else None,bump=('noise',9,.05));G=glass();TR=mat('trim',(.045,.045,.05),.55)
    c.body=b=empty(name+'_b',(0,0,0),e);W=1.5;tp=lambda z:1 if z<1.1 else 1-.12*(z-1.1)/.7
    extr('cab',[(-1.42,.36),(-1.5,.46),(-1.52,1.0),(-1.44,1.12),(-1.13,1.74),(-1.02,1.79),(-.42,1.79),(-.36,1.72),(-.34,.36)],W,B,b,.07,taper=tp)
    box('frame',(0,.6,.52),(.9,2.0,.14),TR,b,.02)
    box('bed',(0,.6,.68),(W,1.88,.07),B,b,.02)
    for s in(-1,1):box('side',(s*(W/2-.02),.6,.85),(.04,1.88,.3),B,b,.012);[box('rib',(s*(W/2+.004),y,.85),(.02,.03,.26),B,b,.006) for y in(-.2,.2,.6,1,1.4)]
    box('gate',(0,1.53,.85),(W,.04,.3),B,b,.012);box('fw',(0,-.3,.95),(W*.95,.04,.5),B,b,.012)
    for y in(-.28,):
        for x in(-.6,.6):tube('post',[(x,y,1.1),(x,y,1.62)],.018,TR,b)
        tube('bar',[(-.6,y,1.62),(.6,y,1.62)],.018,TR,b);tube('bar',[(-.6,y,1.38),(.6,y,1.38)],.014,TR,b)
    quad('ws',[(-.62,-1.408,1.2),(.62,-1.408,1.2),(.56,-1.17,1.68),(-.56,-1.17,1.68)],G,b,.05,.02)
    for s in(-1,1):
        X=lambda z:s*(W/2*tp(z)+.004)
        quad('sw',[(X(1.16),-1.3,1.16),(X(1.16),-.46,1.16),(X(1.66),-.46,1.66),(X(1.66),-1.08,1.66)][::s],G,b,.05)
        box('line',(s*(W/2+.001),-.44,.8),(.008,.012,.62),TR,b,.002);box('hnd',(s*(W/2+.012),-.56,1.0),(.03,.13,.03),TR,b,.012)
        tube('ms',[(s*.7,-1.42,1.12),(s*.86,-1.5,1.24),(s*.88,-1.5,1.34)],.012,TR,b)
        box('mir',(s*.89,-1.5,1.4),(.13,.05,.22),TR,b,.025)
        for y in(-.98,1.0):
            a=lathe('arch',[(0,.012),(.31,.012),(.335,0)],TR,b,48,'x');a.location=(s*(W/2+.002),y,.3)
            if s<0:a.rotation_euler=(0,R(-90),0)
            if y>0:a.hide_render=True
            wheel(b,s*(W/2-.05),y,.26,mat('steel',(.42,.4,.36),.5,.6,dirt=((.2,.07,.03),6,.5,.65)))
    # 銀テープで直したミラー
    tp_=mat('tape',(.62,.63,.65),.3,.8,bump=('noise',30,.4));box('tape',(.885,-1.503,1.38),(.15,.066,.06),tp_,b,.01,rot=(0,R(9),0));box('tape2',(.885,-1.503,1.42),(.15,.07,.045),tp_,b,.01,rot=(0,R(-13),0))
    bm=box('bump',(0,-1.53,.45),(W*.98,.13,.17),mat('gbump',(.5,.49,.46),.5,.2,dirt=((.18,.06,.025),5,.55,.66)),b,.05);bm.rotation_euler=(0,R(1.8),0)
    box('plate',(.05,-1.603,.45),(.3,.012,.13),mat('plate',(.86,.72,.12),.5),b,.004,rot=(0,R(-3),0))
    c.eyes=[]
    if face:
        lid=mat(name+'_lid',(.6,.565,.47),.5,coat=.2)
        c.eyes=[Eye(f'{name}_e{i}',(s*.47,-1.52,.86),.165,b,lid,(.05,.06,.07),glow=lamp,ring=mat('gring',(.32,.31,.29),.35,.7)) for i,s in enumerate((-1,1))]
        c.mouth=Mouth(name+'_m',(0,-1.535,.80),.42,b,thick=.02)
        # 眉
        br=mat('brow',(.72,.71,.67),.9,bump=('noise',40,1));c.brows=[]
        for s in(-1,1):
            q=empty('brow',(s*.46,-1.535,1.075),b);tube('br',[(-.19*s,0,.028),(-.06*s,-.03,.045),(.08*s,-.03,.025),(.2*s,-.005,-.045)],.036,br,q);c.brows.append(q)
        # ねじり鉢巻き
        tw=mat('towel',(.86,.85,.82),.95,bump=('noise',60,.8));tb=mat('towelb',(.12,.22,.45),.95,bump=('noise',60,.8))
        for k in(0,1):
            pts=[]
            for i in range(120):
                a=2*math.pi*i/120;x=.735*math.copysign(abs(math.cos(a))**.35,math.cos(a));y=-.76+.43*math.copysign(abs(math.sin(a))**.35,math.sin(a));p=a*26+k*math.pi
                pts.append((x+.02*math.cos(p),y+.02*math.cos(p),1.765+.026*math.sin(p)))
            tube('tw',pts,.03,(tw,tb)[k],b,True,3)
        for s in(-1,1):tube('knot',[(.45,-1.2,1.8),(.45+.06*s,-1.24,1.88),(.45+.15*s,-1.25,1.92),(.45+.2*s,-1.25,1.88)],.034,tw,b)
    else:
        for s in(-1,1):
            l=lathe('lamp',[(0,.03),(.12,.022),(.15,0)],mat(name+'_lamp',(.7,.7,.66),.12,emit=(1,.86,.62),es=lamp),b,32,'y');l.location=(s*.47,-1.52,.86);torus('lr',.16,.02,TR,b,(s*.47,-1.52,.86))
    return c
def pika(loc=(0,0,0),rot=0,S=1.):
    c=Car();c.name='pika';c.r=e=empty('pika',loc);e.rotation_euler=(0,0,rot);e.scale=(S,)*3;c.body=b=empty('pika_b',(0,0,0),e)
    Y=mat('foam',(.95,.56,.045),.85,sss=.25,bump=('voro',44,.8));U=mat('scrub',(.12,.42,.62),.95,bump=('noise',70,1.5));T=mat('limb',(.95,.60,.08),.6,sss=.2)
    def foam(n,c0,s,m,st,sc):
        o=box(n,c0,s,None,b,.09,6);o.data.materials.append(m)
        sb=o.modifiers.new('r','REMESH');sb.mode='VOXEL';sb.voxel_size=.011;sb.use_smooth_shade=True
        t=bpy.data.textures.new(n,'CLOUDS');t.noise_scale=sc;d=o.modifiers.new('d','DISPLACE');d.texture=t;d.strength=st;d.mid_level=.5;d.texture_coords='LOCAL';return o
    foam('foam',(0,0,.34),(.6,.3,.4),Y,.03,.09);foam('scr',(0,0,.575),(.61,.31,.1),U,.05,.03)
    for s in(-1,1):
        tube('leg',[(s*.13,0,.17),(s*.135,0,.05)],.045,T,b);box('sh',(s*.14,-.03,.035),(.12,.18,.07),mat('boot',(.75,.1,.06),.35,coat=.6),b,.03)
    c.arms=[]
    for s in(-1,1):
        a=empty('arm',(s*.29,-.02,.36),b);tube('ar',[(0,0,0),(s*.07,-.02,-.03),(s*.13,-.04,-.01),(s*.17,-.05,.04)],.034,T,a);cap('hand',.05,0,R(180),T,a).location=(s*.18,-.05,.055);c.arms.append(a)
    lid=mat('pika_lid',(.95,.6,.07),.7)
    c.eyes=[Eye(f'pika_e{i}',(s*.125,-.15,.405),.078,b,lid,(.03,.10,.16),glow=.35,flat=.45,irisA=52) for i,s in enumerate((-1,1))]
    ck=mat('cheek',(.95,.2,.1),.8)
    for s in(-1,1):o=cap('ck',.034,0,R(90),ck,b);o.scale=(1,.25,.7);o.location=(s*.225,-.157,.325)
    c.mouth=Mouth('pika_m',(0,-.178,.30),.17,b,thick=.009)
    bb=mat('bubble',(1,1,1),.02,trans=1);random.seed(3);bb.node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value=1.05;bb.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value=.6
    for x,y,z,r in((.3,.0,.68,.035),(.36,.05,.77,.022),(-.31,.02,.63,.026)):o=cap('bb',r,0,R(180),bb,b);o.location=(x,y,z)
    return c
def mitsumori(loc=(0,0,0),rot=0,trail='curl',S=1.):
    c=Car();c.name='mitsu';c.r=e=empty('mitsu',loc);e.rotation_euler=(0,0,rot);e.scale=(S,)*3;c.body=b=empty('mitsu_b',(0,0,0),e)
    PM=mat('paper',(.90,.855,.74),.75,sss=.15,bump=('noise',14,.12));LN=mat('rule',(.30,.42,.52),.8);RD=mat('shu',(.72,.05,.03),.5);BK=mat('clip',(.015,.015,.018),.25,coat=1);ST=mat('chrome',(.8,.8,.8),.12,1)
    W=.5
    # 上から下への経路 (y,z)
    P=[(0.03,1.42),(0,1.3),(-.012,1.1),(-.005,.9),(.02,.7),(.03,.5),(.0,.3),(-.05,.14)]
    if trail=='curl': P+=[(-.13,.045),(-.24,.02),(-.36,.035),(-.42,.10),(-.38,.16),(-.31,.145),(-.31,.10)]
    else:
        P+=[(-.13,.03),(-.3,.012)];y=-.3
        for i in range(1,int(trail*8)): P.append((y-i*.125,.012+.05*max(0,math.sin(i*.75))**2))
        yy=P[-1][0];P+=[(yy-.1,.05),(yy-.13,.13),(yy-.05,.18),(yy+.02,.12)]
    def smooth(P,n=10):
        o=[]
        for i in range(len(P)-1):
            p0=P[max(0,i-1)];p1=P[i];p2=P[i+1];p3=P[min(len(P)-1,i+2)]
            for k in range(n):
                t=k/n;o.append(tuple(.5*(2*p1[j]+(p2[j]-p0[j])*t+(2*p0[j]-5*p1[j]+4*p2[j]-p3[j])*t*t+(3*p1[j]-p0[j]-3*p2[j]+p3[j])*t**3) for j in(0,1)))
        return o+[P[-1]]
    Q=smooth(P);D=[0]
    for a,q in zip(Q,Q[1:]):D.append(D[-1]+math.hypot(q[0]-a[0],q[1]-a[1]))
    sway=lambda d:0 if d<1.4 else .13*math.sin((d-1.4)*1.7)*min(1,(d-1.4))
    def at(d):
        for i in range(len(D)-1):
            if D[i+1]>=d:
                t=(d-D[i])/(D[i+1]-D[i]+1e-9);y=Q[i][0]+(Q[i+1][0]-Q[i][0])*t;z=Q[i][1]+(Q[i+1][1]-Q[i][1])*t;dy=Q[i+1][0]-Q[i][0];dz=Q[i+1][1]-Q[i][1];l=math.hypot(dy,dz)+1e-9;return y,z,dz/l,-dy/l
        return Q[-1][0],Q[-1][1],1,0
    def strip(n,x0,x1,d0,d1,m,off,k=14,th=0):
        vs=[];fs=[];M=max(1,int((d1-d0)/.02))
        for i in range(M+1):
            d=d0+(d1-d0)*i/M;y,z,ny,nz=at(d)
            for j in range(k+1):
                x=x0+(x1-x0)*j/k;cu=.035*(x/(W/2))**2 if d<1.5 else .035*(x/(W/2))**2*max(0,1-(d-1.5)*3)
                vs.append((x+sway(d),y+ny*off+cu,z+nz*off))
        for i in range(M):
            for j in range(k):a=i*(k+1)+j;fs.append((a,a+1,a+k+2,a+k+1))
        o=mesh(n,vs,fs,m,b)
        if th:so=o.modifiers.new('s','SOLIDIFY');so.thickness=th;so.offset=0
        return o
    tot=D[-1];strip('paper',-W/2,W/2,0,tot,PM,0,16,.006)
    F=.0052
    strip('hd',-.19,.19,.60,.645,LN,F)
    for i in range(int((tot-.8)/.07)):
        d=.72+i*.07;strip('ln',-.2,.2,d,d+.006,LN,F,8)
    for x in(-.2,.06,.2):strip('vl',x-.003,x+.003,.72,min(tot-.05,.72+.07*int((tot-.8)/.07)),LN,F,1)
    a=torus('seal',.035,.0035,RD,b,(.15,at(.56)[0]-.012,at(.56)[1]))
    # ダブルクリップ
    q=empty('clip',(0,.03,1.40),b);extr('ck',[(-.05,-.03),(.05,-.03),(.012,.07),(-.012,.07)],.36,BK,q,.006,3)
    for s in(-1,1):tube('w',[(-.1,s*.03,-.02),(-.09,s*.045,.09),(-.045,s*.055,.165),(.045,s*.055,.165),(.09,s*.045,.09),(.1,s*.03,-.02)],.0075,ST,q)
    INK=mat('ink',(.02,.018,.025),.5);c.arms=[]
    for s,pts in((-1,[(0,0,0),(-.07,-.03,-.1),(-.06,-.1,-.19),(-.0,-.14,-.2)]),(1,[(0,0,0),(.1,-.02,-.07),(.14,-.09,-.03),(.13,-.14,.06)])):
        a=empty('arm',(s*W/2,.03,.93),b);tube('ar',pts,.0125,INK,a);h=cap('hd',.032,0,R(180),INK,a);h.location=pts[-1];c.arms.append(a)
        if s>0:
            st=empty('stamp',(pts[-1][0],pts[-1][1]-.01,pts[-1][2]+.02),a);st.rotation_euler=(R(12),R(-10),0);c.stamp=st
            lathe('sb',[(0,.0),(.036,0),(.04,.008),(.04,.03),(.024,.045),(.02,.10),(.03,.13),(.026,.15),(0,.158)],mat('wood',(.42,.13,.05),.3,coat=1),st,32);lathe('sf',[(0,-.006),(.034,-.006),(.034,.002)],RD,st,32)
    lid=mat('mit_lid',(.88,.83,.71),.75)
    c.eyes=[Eye(f'mit_e{i}',(s*.1,-.012,1.13),.05,b,lid,(.012,.012,.016),glow=0,flat=.4,irisA=179) for i,s in enumerate((-1,1))]
    for x in c.eyes:x.wm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.01,.01,.013,1)
    c.brows=[]
    for s in(-1,1):q=empty('brow',(s*.1,-.024,1.215),b);tube('br',[(-.045,0,0),(0,0,.008),(.045,0,0)],.0075,INK,q);c.brows.append(q)
    c.mouth=Mouth('mit_m',(0,-.032,1.02),.115,b,thick=.0065)
    return c
def bucket(loc,par=None,flip=True):
    e=empty('bucket',loc,par);m=mat('tin',(.35,.42,.46),.35,.9,dirt=((.2,.12,.07),6,.6,.75))
    lathe('bk',[(0,.36),(.19,.36),(.2,.35),(.25,.02),(.262,.015),(.262,0),(.245,0)],m,e);return e
