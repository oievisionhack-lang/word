import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from render import *
def note(par):
    PM=mat('paper',(.90,.855,.74),.75);vs=[];n=8
    for j in range(n+1):
        for i in range(n+1):
            u=i/n;v=j/n;z=1.14+v*.27;vs.append((.08+u*.34,-1.055+(z-1.13)*.447-.012*math.sin(v*5+u*2)-.05*v*v*u,z))
    mesh('note',vs,[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)],PM,par)
def main():
    f0,f1,step,tag=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
    d=f'{OUT}/{tag}';os.makedirs(d,exist_ok=True);reset()
    C=stage(h=('happy',(4,2)),g=('soft',(-20,0)),p=('happy',(-20,4)),m=('soft',(-14,0)),lampE=.3,PP=(3.35,-.35,.36),MP=(.95,.35,0));dawnsky()
    cam((1.0,-6.6,.75),(.35,.6,1.3),30,5,(0,-.8,.9));rig((.6,-.2,.8),(1,-6.6,0),key=150,kc=(1,.72,.48),rim=230,rc=(1,.6,.4),fill=40,sz=2)
    h=C['H'];note(h.body);P=[Vector(p) for p in((-1.3,.5,0),(-.85,-1.1,0),(-1.05,-4.0,0),(-2.6,-10.5,0))]
    bz=lambda u:(1-u)**3*P[0]+3*u*(1-u)**2*P[1]+3*u*u*(1-u)*P[2]+u**3*P[3];tg=lambda u:(bz(min(1,u+.01))-bz(max(0,u-.01)))
    wh=[o for o in desc(h.r) if o.type=='EMPTY' and o.name.startswith('wheel')]
    def pos(t):q=max(0,t-1.9)/3.9;return min(1,q*q*(1.6-.6*min(1,q)))
    fog=MATS['hachigo_fog'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'];hop=C['P']
    def setf(f):
        t=f/12;u=pos(t);h.r.location=bz(u);v=tg(u);h.r.rotation_euler=(0,0,math.atan2(v.x,-v.y));a=pos(t+.15)-2*u+pos(t-.15)
        shake=.004*math.sin(t*70) if t>.5 else 0;kick=.03*math.sin((t-.55)*22)*math.exp(-(t-.55)*5) if t>.55 else 0
        h.body.location.z=shake+kick;h.body.rotation_euler=(R(1.6*min(1,max(0,a*220))),0,0)
        L_=u*11.5
        for w in wh:w.rotation_euler.x=L_/.27
        b=any(q<=t<q+.22 for q in(3.0,3.4,3.8,4.2));fog.default_value=22 if b else .4
        hop.r.location.z=.36+.11*abs(math.sin(t*7)) if t>2.2 else .36;hop.r.rotation_euler.z=R(-22);C['M'].body.rotation_euler.y=R(3*math.sin(t*3))
        for s_,ar in zip((-1,1),hop.arms):ar.rotation_euler.y=R(-s_*(38+24*math.sin(t*13))) if t>2.2 else 0
        cl=abs(t-1.2)<.09 or abs(t-4.9)<.09;pose(h,eyes=-.1 if cl else None)
    render_settings(1280,720,14);s=bpy.context.scene;s.render.use_motion_blur=True;s.render.motion_blur_shutter=.35;s.render.fps=12
    # 物体のモーションブラー用にキー化
    for f in range(f0-1,f1+2):
        setf(f);
        for o in[h.r,h.body]+wh+[hop.r]:o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_euler',frame=f)
    for f in range(f0,f1,step):
        p=f'{d}/f{f:03d}.exr'
        if os.path.exists(p):continue
        s.frame_set(f);setf(f);r=s.render;r.use_border=False;r.image_settings.file_format='OPEN_EXR';r.image_settings.color_mode='RGB';r.image_settings.color_depth='16';r.filepath=p;t=time.time();bpy.ops.render.render(write_still=True);print('OKF',f,round(time.time()-t,1),flush=True)
main()
