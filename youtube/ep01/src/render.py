import sys,os,json,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from setups import *
from shots import PLAN
from bpy_extras.object_utils import world_to_camera_view as w2c
OUT=os.environ['OUT'];W,H=1920,1080;SPP=int(os.environ.get('SPP',18))
who={'0':'H','a':0}
from script_data import L
SPKS={}
for l in L:SPKS.setdefault(PLAN[l[0]],set()).add(l[1])
def ren(p,box=None,spp=SPP,exr=True):
    s=bpy.context.scene;r=s.render;s.cycles.samples=spp
    if box:
        r.use_border=r.use_crop_to_border=True;x0,y0,x1,y1=box;r.border_min_x=x0/W;r.border_max_x=x1/W;r.border_min_y=1-y1/H;r.border_max_y=1-y0/H
    else:r.use_border=False
    r.image_settings.file_format='OPEN_EXR';r.image_settings.color_mode='RGBA' if r.film_transparent else 'RGB';r.image_settings.color_depth='16';r.image_settings.exr_codec='ZIP';r.filepath=p;bpy.ops.render.render(write_still=True)
def desc(o):
    for c in o.children:yield c;yield from desc(c)
def wm(o):
    return (wm(o.parent)@o.matrix_parent_inverse@o.matrix_basis) if o.parent else o.matrix_basis
def bbox(objs,pad,mouth=None):
    dg=bpy.context.evaluated_depsgraph_get();s=bpy.context.scene;xs=[];ys=[]
    for o in objs:
        if o.type in('MESH','CURVE'):
            m=wm(o)
            for c in o.bound_box:
                v=w2c(s,s.camera,m@Vector(c));xs.append(v.x*W);ys.append((1-v.y)*H)
    if mouth:
        w=mouth.w
        for x in(-.62,.62):
            for z in(-.75,.42):v=w2c(s,s.camera,wm(mouth.e)@Vector((x*w,-.02,z*w)));xs.append(v.x*W);ys.append((1-v.y)*H)
    x0,x1=max(0,int(min(xs)-pad)),min(W,int(max(xs)+pad));y0,y1=max(0,int(min(ys)-pad)),min(H,int(max(ys)+pad))
    return (x0,y0,x1,y1) if x1-x0>8 and y1-y0>8 else None
def main(n):
    t=time.time();d=f'{OUT}/{n}';os.makedirs(d,exist_ok=True)
    if os.path.exists(d+'/meta.json'):return
    reset();C=S[n]();render_settings(W,H,SPP);sc=bpy.context.scene;bpy.context.view_layer.update();meta={'patch':{},'mask':{},'chars':{}}
    ch={k:c for k,c in C.items() if k in 'HGPM'}
    ren(d+'/B.exr')
    def P(name,box):ren(f'{d}/{name}.exr',box);meta['patch'][name]=box
    if n=='hook':
        # 自分のライトだけの光(加算用)
        for m in bpy.data.materials:
            if m.name.endswith(('_white','_iris','_fog')):m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=0
        ren(d+'/off.exr')
        for m,v in(('_white',1.2),('_iris',.25),('_fog',.96)):
            for q in bpy.data.materials:
                if q.name.endswith(m):q.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=v
    if n=='sign':
        for m in bpy.data.materials:
            if m.name.startswith('neon'):m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=0;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.05,.05,.06,1)
        ren(d+'/off.exr')
    if n=='climax_w':
        ems=[m for m in bpy.data.materials if m.name.startswith('bg') and m.name.endswith('_lamp')];bm=[o for o in bpy.data.objects if o.type=='LIGHT' and o.get('grp')=='beam'];ky=[o for o in bpy.data.objects if o.type=='LIGHT' and o.get('grp')=='key']
        es=lambda m,v:setattr(m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],'default_value',v)
        for o in ky:o.data.energy*=.45
        for q in range(3):  # 消灯→奥から3段で点灯
            for m in ems:es(m,26 if int(m.name[2])%3<q else 0)
            for o in bm:o.hide_render=not(int(o.parent.name[2])%3<q)
            ren(f'{d}/L{q}.exr')
        for m in ems:es(m,26)
        for o in bm:o.hide_render=False
        for o in ky:o.data.energy/=.45
    if 'T' in C:
        c=C['T'];scr=[o for o in bpy.data.objects if o.name.startswith('scr')];b=bbox(scr,60)
        for tx in getattr(c,'tex',[]):c.im.image=bpy.data.images.load(f'{UI}/{tx}.png');P('T_'+tx,b)
    if 'S' in C:
        fl=C['S'].fl;all_=[o for q in fl for o in desc(q)];b=bbox(all_,14);meta['flags']=[bbox(list(desc(q)),12) for q in fl]
        for k in range(7):
            for q in fl:q.location.z=1.25-1.12*(1-k/6)
            bpy.context.view_layer.update();P(f'F{k}',(b[0],b[1],b[2],b[3]))
    if n=='stretch':
        bx=None
        b0=bbox(list(desc(ch['M'].r)),30)
        for k in range(12):
            for o in list(desc(ch['M'].r))+[ch['M'].r]:bpy.data.objects.remove(o,do_unlink=True)
            tr=.35+(3.3-.35)*k/11;c=mitsumori((.25,-.2,0),0,tr);c=mood(c,'neutral',(0,0));ch['M']=c;bpy.context.view_layer.update();P(f'X{k:02d}',(max(0,b0[0]-40),b0[1],min(W,b0[2]+60),min(H,b0[3]+40)))
    for k,c in ch.items():
        fo=[o for e in c.eyes for o in desc(e.e)];fb=bbox(fo,10,c.mouth)
        meta['chars'][k]={'face':fb,'bbox':bbox([o for o in desc(c.body)],0)}
        if not fb:continue
        if k not in SPKS.get(n,()) and n not in('group','group_lit','hm','gp','stretch','b_w','wiper','h_wow','climax_w','d_gp'):continue
        eb=bbox([o for e in c.eyes for o in desc(e.e)],10);mb=bbox([],8,c.mouth);small=(fb[2]-fb[0])<70
        if k in SPKS.get(n,()) or n in('b_g','b_h'):
            for sh in 'iao':pose(c,sh);P(f'{k}_{sh}',mb)
            pose(c)
        for nm,v in(('half',.45),('shut',-.16)):
            c.st['open'];pose(c,eyes=None)
            s0=c.st['open'];c.st['open']=v*s0 if v>0 else 0;pose(c);
            if v<0:
                for e in c.eyes:e.u.rotation_euler.x=R(12);e.l.rotation_euler.x=R(18)
            P(f'{k}_{nm}',eb);c.st['open']=s0;pose(c)
        if not small:
            g=c.st['gaze'];pose(c,gaze=(-g[0]*.6 or 8,g[1]-6));P(f'{k}_gaze',eb);pose(c)
    # 小さいキャラの動き用: 抜き背景とマスク
    sm=[k for k in ch if k in 'PM']
    if sm and n!='stretch':
        hid=[o for k in sm for o in desc(ch[k].r)];st=[o.hide_render for o in hid]
        bs=[bbox([o for o in desc(ch[k].r)],70) for k in sm];bs=[b for b in bs if b];u=(min(b[0] for b in bs),min(b[1] for b in bs),max(b[2] for b in bs),max(b[3] for b in bs))
        for o in hid:o.hide_render=True
        meta['P0']=u;ren(d+'/P0.exr',u)
        for o,v in zip(hid,st):o.hide_render=v
        sc.render.film_transparent=True;sc.cycles.use_denoising=False
        for k in sm:
            mine=set(desc(ch[k].r));
            for o in bpy.data.objects:
                if o.type in('MESH','CURVE','FONT'):o.is_holdout=o not in mine
            b=bbox([o for o in mine],24);ren(f'{d}/{k}_mask.exr',b,32);meta['mask'][k]=b
    json.dump(meta,open(d+'/meta.json','w'));print('OKK',n,round(time.time()-t),flush=True)
if __name__=="__main__":main(sys.argv[1])
