import bpy,math,random,sys,os
from lib import *
def light(kind,loc,e,col,size=.5,rot=None,look=None,spot=60,blend=.6,grp=None,par=None):
    d=bpy.data.lights.new('L',kind);d.energy=e;d.color=col
    if kind=='AREA':d.size=size
    elif kind=='SUN':d.angle=size
    else:d.shadow_soft_size=size
    if kind=='SPOT':d.spot_size=R(spot);d.spot_blend=blend
    o=bpy.data.objects.new('L',d);o.location=loc;link(o,par)
    if look is not None:o.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    if rot:o.rotation_euler=rot
    if grp:o['grp']=grp
    return o
def camera(loc,look,lens=50,f=2.8,focus=None,roll=0):
    d=bpy.data.cameras.new('C');d.lens=lens;o=bpy.data.objects.new('C',d);o.location=loc;link(o)
    q=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y');o.rotation_euler=q.to_euler()
    if roll:o.rotation_euler.rotate_axis('Z',R(roll))
    d.dof.use_dof=True;d.dof.aperture_fstop=f;d.dof.focus_distance=(Vector(focus or look)-Vector(loc)).length;d.dof.aperture_blades=0
    bpy.context.scene.camera=o;return o
def world(top,hor,strength=1.,stars=False):
    w=bpy.data.worlds.new('W');bpy.context.scene.world=w;w.use_nodes=True;nt=w.node_tree;bg=nt.nodes['Background'];N=nt.nodes.new;K=nt.links.new
    t=N('ShaderNodeTexCoord');s=N('ShaderNodeSeparateXYZ');K(t.outputs['Generated'],s.inputs[0]);r=N('ShaderNodeValToRGB');K(s.outputs[2],r.inputs[0])
    e=r.color_ramp.elements;e[0].position=0;e[0].color=(*hor,1);e[1].position=.55;e[1].color=(*top,1);K(r.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=strength
def ground(wet=True,col=(.022,.024,.029)):
    me=mesh('ground',[(-60,-40,0),(60,-40,0),(60,80,0),(-60,80,0)],[(0,1,2,3)],None,None,False);m=bpy.data.materials.new('asphalt');m.use_nodes=True;me.data.materials.append(m)
    nt=m.node_tree;b=nt.nodes['Principled BSDF'];N=nt.nodes.new;K=nt.links.new;tc=N('ShaderNodeTexCoord')
    n1=N('ShaderNodeTexNoise');n1.inputs['Scale'].default_value=.55;n1.inputs['Detail'].default_value=5;n2=N('ShaderNodeTexNoise');n2.inputs['Scale'].default_value=55;n2.inputs['Detail'].default_value=8
    for n in(n1,n2):K(tc.outputs['Object'],n.inputs['Vector'])
    mr=N('ShaderNodeMapRange');mr.inputs[1].default_value=.47;mr.inputs[2].default_value=.56;K(n1.outputs[0],mr.inputs[0]) #1=乾 0=水たまり
    rr=N('ShaderNodeMapRange');rr.inputs[3].default_value=.03 if wet else .75;rr.inputs[4].default_value=.42 if wet else .9;K(mr.outputs[0],rr.inputs[0]);K(rr.outputs[0],b.inputs['Roughness'])
    cr=N('ShaderNodeMix');cr.data_type='RGBA';cr.inputs[6].default_value=(*[c*.45 for c in col],1);cr.inputs[7].default_value=(*col,1);K(mr.outputs[0],cr.inputs[0]);K(cr.outputs[2],b.inputs['Base Color'])
    bp=N('ShaderNodeBump');bp.inputs['Distance'].default_value=.012;K(n2.outputs[0],bp.inputs['Height']);st=N('ShaderNodeMapRange');st.inputs[3].default_value=0;st.inputs[4].default_value=.55;K(mr.outputs[0],st.inputs[0]);K(st.outputs[0],bp.inputs['Strength']);K(bp.outputs[0],b.inputs['Normal'])
def textobj(s,font,size,m,loc,rot=(R(90),0,0),par=None,ext=.01):
    c=bpy.data.curves.new('T','FONT');c.body=s;c.font=bpy.data.fonts.load(font);c.size=size;c.extrude=ext;c.align_x='CENTER';c.align_y='CENTER';c.materials.append(m);o=bpy.data.objects.new('T',c);o.location=loc;o.rotation_euler=rot;return link(o,par)
FD=os.environ.get('FONTS','')
def lot(dawn=False,lampE=1.,bgl=.0,sign=1.):
    """中古車展示場"""
    random.seed(7);ground()
    # 事務所
    wl=mat('wall',(.33,.36,.36),.7,bump=('noise',5,.1));dk=mat('trim',(.045,.045,.05),.55);o=empty('office',(4.6,7.4,0));o.rotation_euler=(0,0,R(-14))
    box('of',(0,0,1.45),(5.2,2.6,2.9),wl,o,.04);box('rf',(0,-.15,2.98),(5.6,3.1,.14),dk,o,.03)
    for i in range(18):box('rb',(-2.55+i*.3,-1.31,1.4),(.03,.02,2.7),wl,o,.005)
    we=mat('win',(1,.72,.38),.5,emit=(1,.60,.25),es=4.5*lampE)
    box('wn',(-1.0,-1.32,1.55),(1.9,.03,1.1),we,o,.01)
    for x in(-1.95,-1.0,-.05):box('fr',(x,-1.35,1.55),(.06,.05,1.2),dk,o,.01)
    for z in(.98,2.12):box('fr',(-1.0,-1.35,z),(1.96,.05,.06),dk,o,.01)
    for i in range(9):box('bl',(-1.0,-1.337,2.08-i*.04),(1.84,.012,.022),wl,o,.003)
    box('dr',(1.25,-1.33,1.1),(.95,.05,2.1),dk,o,.02);box('dg',(1.25,-1.36,1.45),(.65,.02,1.1),mat('win2',(1,.7,.4),.5,emit=(1,.6,.27),es=2.2*lampE),o,.01)
    # 看板
    if FD:
        sb=box('sb',(0,-1.1,3.62),(4.7,.16,.95),mat('signb',(.02,.035,.06),.4,coat=.5),o,.05);tube('nl',[(-2.27,-1.2,3.2),(2.27,-1.2,3.2)],.018,mat('neon2',(.1,.6,.7),.4,emit=(.1,.75,.95),es=9*sign),o)
        tube('nl',[(-2.27,-1.2,4.04),(2.27,-1.2,4.04)],.018,mat('neon2'),o)
        textobj('深夜2時の下取り場',FD+'/zenb.ttf',.46,mat('neon1',(1,.55,.2),.4,emit=(1,.42,.10),es=2.2*sign),(0,-1.22,3.62),par=o,ext=0)
    # 街灯
    for x,y in((-3.3,4.2),(9.5,3.)):
        tube('pl',[(x,y,0),(x,y,4.3),(x,y-.1,4.8),(x+.2,y-.5,5.0),(x+.3,y-.9,4.98)],.05,dk);cap('lp',.14,0,R(180),mat('lampb',(1,.8,.5),.4,emit=(1,.68,.32),es=45*lampE)).location=(x+.3,y-.9,4.9)
        light('SPOT',(x+.3,y-.9,4.8),900*lampE,(1,.66,.33),.18,look=(x+.9,y-2.6,0),spot=125,blend=.8,grp='lamp')
    # フェンスと旗
    fm=mat('fence',(.12,.13,.14),.5,.6)
    for i in range(30):tube('fp',[(-15+i*1.05,10,0),(-15+i*1.05,10,1.9)],.022,fm)
    for z in(.25,1.05,1.85):tube('fr',[(-15,10,z),(16,10,z)],.018,fm)
    cols=[(.75,.09,.05),(.85,.55,.08),(.10,.32,.5),(.75,.72,.64)]
    def flags(a,b,sag,n,bulbs):
        A,B=Vector(a),Vector(b);pt=lambda t:A.lerp(B,t)-Vector((0,0,sag*4*t*(1-t)));tube('st',[pt(i/12) for i in range(13)],.008,dk)
        for i in range(n):
            t=(i+.5)/n;p=pt(t);d=(B-A).normalized()
            if bulbs:cap('bu',.045,0,R(180),mat('bulb',(1,.7,.35),.3,emit=(1,.58,.22),es=16*lampE,)).location=p-Vector((0,0,.06))
            else:
                w=.16;s=random.uniform(-.09,.09);nn=Vector((-d.y,d.x,0));k=i%4;mesh('fl',[p-d*w,p+d*w,p+Vector((0,0,-.42))+nn*s,p+Vector((0,0,-.2))+nn*s*1.6],[(0,1,3),(1,2,3),(2,0,3)],mat(f'fl{k}',cols[k],.8,sss=0),None,False).data.polygons[0].use_smooth=False
    flags((-9,5.5,4.2),(-3.3,4.2,4.6),.5,14,False);flags((-3.3,4.2,4.6),(3.2,6.2,3.4),.6,16,False);flags((-3.3,4.2,4.4),(9.5,3,4.6),.9,20,True);flags((-12,2,4.2),(-3.3,4.2,4.4),.7,13,True)
    # 奥の車列
    pal=[(.30,.045,.035),(.55,.53,.48),(.05,.10,.19),(.33,.25,.12),(.10,.12,.13),(.42,.16,.06),(.18,.24,.25)]
    board=mat('board',(.82,.78,.66),.7);bi=0
    for i,(x,y,r,k) in enumerate(((-8.2,6.3,18,0),(-6.0,7.0,14,1),(-3.9,7.4,8,0),(-1.7,7.6,2,0),(.2,7.8,-3,1),(-10.3,4.6,26,0),(8.9,4.6,-24,0),(-7.2,2.0,38,0),(7.4,1.6,-40,1))):
        c=(hachigo(f'bg{i}',pal[i%7],False,(x,y,0),R(r),roof=pal[(i+1)%7] if i%2 else pal[i%7],lamp=bgl) if k==0 else genn(f'bg{i}',False,(x,y,0),R(r),body=pal[(i+2)%7],lamp=bgl,rust=False))
        b=box('pb',(-.22,-1.0 if k==0 else -1.36,1.42),(.46,.02,.26),board,c.body,.01,rot=(R(-24),0,0))
    # 街並み
    ws=mat('city',(.012,.018,.032) if not dawn else (.16,.14,.17),.9);lm=mat('cwin',(1,.7,.4),.5,emit=(1,.62,.3),es=1.6 if not dawn else .5)
    x=-34
    while x<36:
        w=random.uniform(2.2,5);h=random.uniform(3.5,11);y=random.uniform(28,40);box('bd',(x+w/2,y,h/2),(w,3,h),ws,None,.02,1)
        for a in range(int(w/.7)):
            for b in range(int(h/.9)):
                if random.random()<.17:box('cw',(x+.45+a*.7,y-1.52,.8+b*.9),(.3,.02,.4),lm,None,.001,1)
        x+=w+random.uniform(-.4,.9)
    # 小物
    for x,y in((-2.55,2.35),(2.9,3.4)):
        cn=lathe('cone',[(.2,0),(.2,.03),(.14,.035),(.115,.17),(.115,.17),(.09,.3),(.03,.6),(.025,.62),(0,.62)],mat('cone',(.85,.16,.03),.5));cn.location=(x,y,0);b=lathe('cb',[(.117,.18),(.092,.31)],mat('cwh',(.85,.85,.82),.4));b.location=(x,y,.0);b.scale=(1.03,1.03,1)
    tr=[(random.gauss(0,.13),random.gauss(0,.13),.18+random.random()*.09) for _ in range(6)]
    for i in range(3):o=torus('tyre',.2,.085,rubber(),None,(-3.15,3.1,.085+i*.165),'z')
def night(key=1.,rim=1.):
    world((.004,.010,.032),(.050,.062,.115),1.)
    light('SUN',(0,0,10),.12,(.38,.55,1),.03,rot=(R(48),R(-28),0),grp='moon')
def render_settings(w=1920,h=1080,spp=64):
    s=bpy.context.scene;s.render.engine='CYCLES';c=s.cycles;c.samples=spp;c.use_adaptive_sampling=True;c.adaptive_threshold=.05;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_input_passes='RGB_ALBEDO_NORMAL'
    c.max_bounces=4;c.diffuse_bounces=2;c.glossy_bounces=3;c.transmission_bounces=4;c.sample_clamp_indirect=4;c.caustics_reflective=c.caustics_refractive=False;c.blur_glossy=.5
    s.render.use_persistent_data=True;s.render.resolution_x=w;s.render.resolution_y=h;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.render.threads_mode='AUTO'
