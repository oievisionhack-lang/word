import os;os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import cv2,numpy as np,json,sys,math,random,glob,subprocess
import PyOpenColorIO as OC
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from functools import lru_cache
from timeline import *;from shots import PLAN;from script_data import L
cv2.setNumThreads(1)
SD=os.environ.get('SD','/tmp/claude-0/s/572895293025/scratchpad');OUT=SD+'/out';W,H,FPS=1920,1080,24
SUB={l[0]:l[3] for l in L};SPK={l[0]:l[1] for l in L};IDS=[l[0] for l in L]
_c=OC.Config.CreateFromFile(glob.glob(SD+'/bl/lib/python3.11/site-packages/**/config.ocio',recursive=True)[0])
_g=OC.GroupTransform();_g.appendTransform(OC.LookTransform(src='Linear Rec.709',dst='Linear Rec.709',looks='AgX - Medium High Contrast'));
_d=OC.DisplayViewTransform(src='Linear Rec.709',display='sRGB',view='AgX')
_p=OC.LegacyViewingPipeline();_p.setDisplayViewTransform(_d);_p.setLooksOverrideEnabled(True);_p.setLooksOverride('AgX - Medium High Contrast')
CPU=_p.getProcessor(_c,_c.getCurrentContext()).getDefaultCPUProcessor()
def tone(x):
    a=np.ascontiguousarray(np.maximum(x,0).astype(np.float32));CPU.applyRGB(a);return np.clip(a,0,1)
def rd(p):
    import OpenEXR
    c=OpenEXR.File(p).channels();a=(c['RGBA'] if 'RGBA' in c else c['RGB']).pixels.astype(np.float32);return np.nan_to_num(a,posinf=50)
def bloom(x):
    s=cv2.resize(np.clip(x-.9,0,14),(W//4,H//4),interpolation=cv2.INTER_AREA);b=0
    for r,k in((2.5,.10),(9,.055),(30,.035)):b=b+cv2.GaussianBlur(s,(0,0),r)*k
    return cv2.resize(b,(W,H),interpolation=cv2.INTER_LINEAR)
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def rb(b):
    # Blenderは枠を単精度で切り捨てるため、実際に描かれた範囲を同じ計算で求める
    g=lambda v,n:int(np.float32(np.float32(v)*np.float32(n)));x0,y0,x1,y1=b
    return [g(x0/W,W),H-g(1-y0/H,H),g(x1/W,W),H-g(1-y1/H,H)]
class Set:
    def __init__(s,n):
        d=f'{OUT}/{n}';s.n=n;s.m=json.load(open(d+'/meta.json'));s.m['patch']={k:rb(b) for k,b in s.m['patch'].items()};s.m['mask']={k:rb(b) for k,b in s.m.get('mask',{}).items()}
        if 'P0' in s.m:s.m['P0']=rb(s.m['P0'])
        lin=rd(d+'/B.exr');s.bl=bloom(lin);s.B=tone(lin+s.bl);s.d={}
        for k,b in s.m['patch'].items():
            x0,y0,x1,y1=b;p=rd(f'{d}/{k}.exr')[...,:3]
            q=tone(p+s.bl[y0:y1,x0:x1])
            if k[0] in 'TFX' and k[1]!='_' or k.startswith('T_'):s.d[k]=q;continue
            dl=q-s.B[y0:y1,x0:x1];a=cv2.GaussianBlur(np.abs(dl).max(2),(0,0),2.5);a=ss(.012,.045,a)
            h,w=a.shape;f=np.minimum(np.minimum(np.arange(w),np.arange(w)[::-1])[None],np.minimum(np.arange(h),np.arange(h)[::-1])[:,None])/8.;s.d[k]=(dl*(a*np.clip(f,0,1))[...,None]).astype(np.float32)
        s.k={}
        if 'P0' in s.m:
            x0,y0,x1,y1=s.m['P0'];p0=s.B.copy();q=tone(rd(d+'/P0.exr')[...,:3]+s.bl[y0:y1,x0:x1]*.6);un=np.zeros((H,W),np.float32)
            for k,b in s.m['mask'].items():
                a=rd(f'{d}/{k}_mask.exr')[...,3];m=np.zeros((H,W),np.float32);m[b[1]:b[3],b[0]:b[2]]=np.clip(a,0,1);s.k[k]=m;un=np.maximum(un,m)
            un=cv2.GaussianBlur(cv2.dilate((un>.01).astype(np.float32),np.ones((9,9))),(0,0),2.5);p0[y0:y1,x0:x1]=q;s.F=s.B*(1-un[...,None])+p0*un[...,None]
        s.lin={}
        for e in('off','L0','L1','L2'):
            if os.path.exists(f'{d}/{e}.exr'):x=rd(f'{d}/{e}.exr');s.lin[e]=tone(x+bloom(x))
        yy,xx=np.mgrid[0:H,0:W].astype(np.float32);s.xy=(xx,yy)
@lru_cache(6)
def get(n):return Set(n)
# ---------- 演技 ----------
MO={l[0]:json.load(open(f'{AU}/{l[0]}.json')) for l in L}
def viseme(i,t):
    u=t-st(i)
    for a,d,v in MO[i]:
        if a<=u<a+d:
            if d>.09 and u>a+d*.86:return 'N'
            return {'a':'a','i':'i','e':'i','o':'o','u':'o'}.get(v,'N')
    return 'N'
def talk(c,t):
    for i in IDS:
        if T[i][2]==c and T[i][0]-.02<=t<=T[i][1]:return i
def env(c,t):
    """話中の弾み"""
    i=talk(c,t)
    if not i:return 0
    u=t-st(i);e=0
    for a,d,v in MO[i]:
        if v in'aeiou' and a<=u+.0<a+d+.12:e=max(e,math.sin(math.pi*min(1,(u-a)/(d+.12))))
    return e
def blink(c,t):
    r=random.Random(hash((c,7))&0xffff if 0 else ord(c)*31);x=.8
    while x<t+1:
        if 0<=t-x<.20:
            k=int((t-x)*24);return('half','shut','shut','half','half')[min(k,4)]
        x+=r.uniform(2.2,4.6)
def gaze(c,t):
    r=random.Random(ord(c)*17);x=2.
    while x<t+1:
        d=r.uniform(.7,1.3)
        if x<=t<x+d and not talk(c,t):return True
        x+=d+r.uniform(3.5,7)
def scene(n,t,act=None):
    s=get(n);im=s.B.copy();act=act or{}
    def add(k):
        if k in s.d:x0,y0,x1,y1=s.m['patch'][k];im[y0:y1,x0:x1]+=s.d[k]
    for c in s.m['chars']:
        b=blink(c,t)
        if b:add(f'{c}_{b}')
        elif gaze(c,t):add(f'{c}_gaze')
        i=talk(c,t)
        if i:
            v=viseme(i,t)
            if v!='N':add(f'{c}_{v}')
    cars=[c for c in s.m['chars'] if c in'HG' and s.m['chars'][c]['face']]
    dy=None;xx,yy=s.xy
    for c in cars:
        f=s.m['chars'][c]['face'];w=f[2]-f[0];cx=(f[0]+f[2])/2;top=f[1]-w*.75;bot=f[3]+w*.35
        e=env(c,t);A=w*.0075*e+w*.0014*math.sin(t*5.1+ord(c));lean=w*.004*math.sin(t*1.7+ord(c))+(w*.0025*e*math.sin(t*6))
        if abs(A)+abs(lean)<.12:continue
        mx=np.clip(1.25-np.abs(xx[0]-cx)/(w*1.0),0,1);mx=mx*mx*(3-2*mx);my=np.clip((bot-yy[:,0])/(bot-top),0,1);my=my*my*(3-2*my);g=np.outer(my,mx)
        if dy is None:dy=np.zeros((H,W),np.float32);dx=np.zeros((H,W),np.float32)
        dy+=(g*A).astype(np.float32);dx+=(g*lean).astype(np.float32)
    F=getattr(s,'F',None)
    src=im
    if F is not None:im=F.copy()
    if dy is not None:im=cv2.remap(im,xx-dx,yy+dy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    for c in sorted(s.k,key=lambda k:'MP'.index(k)):
        a=s.k[c];b=s.m['mask'][c];px=(b[0]+b[2])/2;py=min(H*1.15,b[3]);h=b[3]-b[1];e=env(c,t)
        if c=='P':hop=abs(math.sin(t*7.2))*.055*h*(.25+e) if talk(c,t) else .006*h*abs(math.sin(t*2.6));sq=1+.05*e*math.sin(t*14.4)+.008*math.sin(t*2.9);th=3.2*math.sin(t*4.1)*(.3+e)
        else:hop=0;sq=1+.012*e+.004*math.sin(t*2.2);th=1.0*math.sin(t*1.9)+1.6*e*math.sin(t*5.3)
        if act.get(c):hop+=act[c].get('hop',0)*h;sq*=act[c].get('sq',1);th+=act[c].get('th',0)
        r=math.radians(th);ca,sa=math.cos(r),math.sin(r);sx,sy=1/math.sqrt(sq),sq
        M=np.array([[ca*sx,-sa*sy,0],[sa*sx,ca*sy,0]],np.float32);M[0,2]=px-M[0,0]*px-M[0,1]*py;M[1,2]=py-M[1,0]*px-M[1,1]*py-hop
        pm=np.dstack([src*a[...,None],a]);q=cv2.warpAffine(pm,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);im=im*(1-q[...,3:])+q[...,:3]
    return im
def paste(im,s,k):x0,y0,x1,y1=s.m['patch'][k];im[y0:y1,x0:x1]=s.d[k]
# ---------- 仕上げ ----------
_y,_x=np.mgrid[0:H,0:W].astype(np.float32);VIG=(1-.34*np.clip((((_x-W/2)/(W*.62))**2+((_y-H/2)/(H*.72))**2)-.25,0,1.4))[...,None]
_r=np.random.default_rng(5);GR=[cv2.GaussianBlur(_r.standard_normal((H,W)).astype(np.float32),(0,0),.8)*.012 for _ in range(5)]
_q=random.Random(3);MOT=[(_q.random(),_q.random(),_q.uniform(1.5,6.5),_q.uniform(.004,.02),_q.uniform(0,6.3),_q.uniform(.05,.22)) for _ in range(34)]
def camera(im,t,u,z0,z1,cx=.5,cy=.5,px=0,py=0,hand=1.):
    k=ss(0,1,u) if z1!=z0 else 0;z=z0+(z1-z0)*k;hx=hand*(1.6*math.sin(t*.83)+1.0*math.sin(t*1.71+1));hy=hand*(1.2*math.sin(t*.97+2)+.8*math.sin(t*2.13))
    z=max(z,1.012);mx=(z-1)*W;my=(z-1)*H;tx=np.clip(-mx*cx+px*k+hx,-mx,0);ty=np.clip(-my*cy+py*k+hy,-my,0)
    return cv2.warpAffine(im,np.array([[z,0,tx],[0,z,ty]],np.float32),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def finish(im,t,kind='night'):
    if kind in('night','dawn'):
        ov=np.zeros((H//2,W//2,3),np.float32);col=(1,.72,.42) if kind=='night' else(1,.80,.6)
        for x,y,r,v,p,a in MOT:
            X=(x+.015*math.sin(t*.5+p)+t*v*.35)%1.1-.05;Y=(y-t*v+.01*math.sin(t*.9+p))%1.1-.05;f=a*(.55+.45*math.sin(t*1.3+p));cv2.circle(ov,(int(X*W*8),int(Y*H*8)),int(r*16),(col[0]*f,col[1]*f,col[2]*f),-1,cv2.LINE_AA,4)
        ov=cv2.resize(cv2.GaussianBlur(ov,(0,0),1.6),(W,H));im=1-(1-im)*(1-np.clip(ov,0,1))
    lum=im.mean(2,keepdims=True)
    if kind=='night':g=np.array([-.004,.002,.016],np.float32)*(1-lum)**2+np.array([.022,.006,-.016],np.float32)*lum
    elif kind=='day':g=np.array([.030,.014,-.022],np.float32)*(1-.4*lum)
    elif kind=='dawn':g=np.array([.030,.004,.004],np.float32)
    else:g=0
    im=(lum+(im-lum)*(1.10 if kind!='day' else 1.06)+g)*VIG;return im+GR[int(t*FPS)%5][...,None]*(1-.5*lum)
# ---------- 文字 ----------
@lru_cache(64)
def font(n,s):return ImageFont.truetype(f'{SD}/fonts/{n}.ttf',s)
def grad(w,h,a,b):return Image.fromarray((np.linspace(np.array(a),np.array(b),h)[:,None].repeat(w,1)).astype(np.uint8))
@lru_cache(200)
def txt(s,size,fill=(255,255,255),fill2=None,ol=(14,18,34),ow=8,fn='zenb',glow=None,sp=0):
    f=font(fn,size);w=int(f.getlength(s))+sp*len(s);p=ow+26+(40 if glow else 0);h=int(size*1.28);im=Image.new('RGBA',(w+2*p,h+2*p),(0,0,0,0))
    def draw(d,**k):
        x=p
        if not sp:d.text((x,p),s,font=f,**k)
        else:
            for c in s:d.text((x,p),c,font=f,**k);x+=f.getlength(c)+sp
    sh=Image.new('L',im.size,0);draw(ImageDraw.Draw(sh),fill=255,stroke_width=ow,stroke_fill=255)
    if glow:g=sh.filter(ImageFilter.GaussianBlur(20)).point(lambda v:int(v*.9));im.paste(Image.new('RGBA',im.size,glow+(255,)),(0,0),g)
    sd=sh.filter(ImageFilter.GaussianBlur(7)).point(lambda v:int(v*.6));k=Image.new('RGBA',im.size,(4,6,16,0));k.putalpha(sd);b=Image.new('RGBA',im.size,(0,0,0,0));b.paste(k,(0,6));im=Image.alpha_composite(im,b) if glow else b
    if ow:o=Image.new('RGBA',im.size,ol+(0,));o.putalpha(sh);im=Image.alpha_composite(im,o)
    m=Image.new('L',im.size,0);draw(ImageDraw.Draw(m),fill=255);c=grad(*im.size,fill,fill2 or fill).convert('RGBA');c.putalpha(m);im=Image.alpha_composite(im,c);return np.asarray(im,np.float32)/255
@lru_cache(64)
def panel(w,h,r=28,col=(12,18,36),al=.80,edge=None):
    im=Image.new('RGBA',(w*2,h*2),(0,0,0,0));d=ImageDraw.Draw(im);d.rounded_rectangle((3,3,w*2-4,h*2-4),r*2,fill=col+(int(255*al),),outline=(edge+(255,)) if edge else None,width=7 if edge else 0);return np.asarray(im.resize((w,h),Image.LANCZOS),np.float32)/255
def blit(im,s,x,y,a=1.,z=1.,rot=0,anc=(.5,.5)):
    if a<=.003:return
    h,w=s.shape[:2]
    if z!=1 or rot:
        c,sn=math.cos(math.radians(rot))*z,math.sin(math.radians(rot))*z;nw,nh=int(w*abs(c)+h*abs(sn))+2,int(w*abs(sn)+h*abs(c))+2;M=np.array([[c,-sn,nw/2-c*w/2+sn*h/2],[sn,c,nh/2-sn*w/2-c*h/2]],np.float32)
        q=s.copy();q[...,:3]*=q[...,3:];q=cv2.warpAffine(q,M,(nw,nh),flags=cv2.INTER_AREA if z<1 else cv2.INTER_LINEAR);h,w=nh,nw
    else:q=s.copy();q[...,:3]*=q[...,3:]
    x0,y0=int(round(x-w*anc[0])),int(round(y-h*anc[1]));a0,b0=max(0,-x0),max(0,-y0);a1,b1=min(w,W-x0),min(h,H-y0)
    if a1<=a0 or b1<=b0:return
    q=q[b0:b1,a0:a1]*a;r=im[y0+b0:y0+b1,x0+a0:x0+a1];r[:]=r*(1-q[...,3:])+q[...,:3]
def io(t,a,b,i=.18,o=.2):return float(np.clip((t-a)/i,0,1)*np.clip((b-t)/o,0,1))
def pop(t,a,d=.32):
    u=(t-a)/d
    if u<=0:return .01
    if u>=1:return 1.
    return 1+2.2*(u-1)**3+1.2*(u-1)**2
SC={'H':(196,226,112),'G':(236,214,170),'P':(255,206,64),'M':(176,214,240)}
def split(s,mx=27):
    import re
    if len(s)<=mx*1.6:return[s]
    p=[x for x in re.findall(r'[^。]+。?',s)];o=[]
    for x in p:
        if o and len(o[-1])+len(x)<=mx:o[-1]+=x
        elif len(x)>mx*1.7:
            q=re.findall(r'[^、]+、?',x);a='';
            for y in q:
                if len(a)+len(y)>mx*1.15 and a:o.append(a);a=''
                a+=y
            o.append(a)
        else:o.append(x)
    return o
def wrap(s,mx=26):
    if len(s)<=mx:return[s]
    m=len(s)/2;c=[i+1 for i,ch in enumerate(s) if ch in'、。？！' and i+1<len(s)] or[i for i in range(4,len(s)-3) if s[i-1] in'はがをにでのてと' ];k=min(c,key=lambda i:abs(i-m)) if c else int(m)
    if max(k,len(s)-k)>mx+4:k=int(math.ceil(m))
    return[s[:k],s[k:]]
def subtitle(im,t):
    for i in IDS:
        a,b,c=T[i]
        if a-.05<=t<=b+.22:
            ps=split(SUB[i]);n=sum(map(len,ps));u=a;
            for j,p in enumerate(ps):
                e=u+(b-a)*len(p)/n
                if t<e or j==len(ps)-1:
                    ls=wrap(p);al=io(t,a-.05,b+.22,.08,.12)
                    for k,l in enumerate(ls):s=txt(l,56,(255,255,255),None,(12,15,30),9,'zenb');blit(im,s,W/2,H-62-(len(ls)-1-k)*76,al)
                    return
                u=e
OR,OR2=(255,206,92),(255,120,32)
def stampfx(im,t,a,b,big,l1,l2,y=.40):
    al=io(t,a-.25,b,.2,.25)
    if al<=0:return
    blit(im,panel(1240,330,34,(248,242,226),.97),W/2,H*y,al)
    blit(im,txt(l1,70,(30,40,66),None,(248,242,226),0),W/2+130,H*y-(52 if l2 else 0),al)
    if l2:blit(im,txt(l2,54,(196,44,28),None,(248,242,226),0),W/2+130,H*y+58,al)
    if t>=a:z=1+1.6*max(0,1-(t-a)/.10);blit(im,seal(big),W/2-440,H*y,min(1,(t-a)/.05)*al,z,-9)
@lru_cache(4)
def seal(s):
    im=Image.new('RGBA',(300,300),(0,0,0,0));d=ImageDraw.Draw(im);R_=(206,34,22,255);d.ellipse((14,14,286,286),outline=R_,width=15);d.ellipse((36,36,264,264),outline=R_,width=4);f=font('dela',92 if len(s)==2 else 66);d.text((150,146),s,font=f,fill=R_,anchor='mm')
    a=np.asarray(im,np.float32).copy()/255;n=cv2.GaussianBlur(np.random.default_rng(2).standard_normal((300,300)).astype(np.float32),(0,0),1.6)*3;a[...,3]*=np.clip(1.15-ss(.6,1.4,n)*.75,0,1);return a
def nametag(im,t,i,nm,ds):
    a=st(i)+.15;b=a+2.7;al=io(t,a,b,.2,.25)
    if al<=0:return
    dx=-60*(1-ss(0,.3,t-a));c=SC[T[i][2]];blit(im,panel(14,132,6,c,1),92+dx,H*.15,al,anc=(0,.5));blit(im,txt(nm,86,(255,255,255),c,(12,15,30),9),84+dx,H*.15-28,al,anc=(0,.5));blit(im,txt(ds,40,(235,238,244),None,(12,15,30),7,'zen'),84+dx,H*.15+46,al,anc=(0,.5))
def chip(im,t,a,b,s,x,y,size=54,c=OR):
    al=io(t,a,b,.12,.2)
    if al<=0:return
    w=int(font('zenb',size).getlength(s))+90;blit(im,panel(w,int(size*1.9),26,(12,18,38),.90,c),x,y,al,pop(t,a));blit(im,txt(s,size,(255,255,255),None,(12,18,38),0),x,y,al,pop(t,a))
def telops(im,t,sh):
    a=st('0b')+.25;al=io(t,a,en('0b')+1.1,.05,.35)
    if al>0:
        j=max(0,1-(t-a)/.5)*14;blit(im,txt('51.5万円〜',210,(255,255,255),(255,190,150),(20,8,10),14,glow=(214,52,24)),W/2+j*math.sin(t*90),H*.235+j*math.cos(t*77),al,pop(t,a,.22))
    al=io(t,st('0c')+.1,TS-.3,.3,.3);
    if al>0:
        blit(im,panel(1180,136,24,(8,10,22),.72),W/2,104,al);blit(im,txt('この動画の金額は、2023年にあった実話です。',44,ow=0,fn='zen'),W/2,76,al);blit(im,txt('車たちの会話は創作です。',44,ow=0,fn='zen'),W/2,134,al)
    al=io(t,TS+3.45,TS+TITLE-.25,.35,.35)
    if al>0:blit(im,txt('第1話',64,OR,OR2,(12,15,30),9,sp=10),W/2,H*.60,al);blit(im,txt('51.5万円の夜',150,(255,255,255),(255,226,180),(12,15,30),14,glow=(190,84,20)),W/2,H*.735,al,1+.02*(t-TS-3.4))
    nametag(im,t,'1c','ゲンさん','売れ残って長い軽トラ');nametag(im,t,'1f','ピカ','新人の洗車スポンジ');nametag(im,t,'1g','ミツモリ','数字しか信じない見積書');nametag(im,t,'1k','ハチゴー','走行8,500kmの軽')
    chip(im,t,st('1m')+.3,en('1m')+.3,'8,500km ÷ 3年 ＝ 1年あたり約2,833km',W/2,130)
    if sh in('day_w','day_c','ph_form','ph_res','ph_mail','ph_time'):
        blit(im,txt('回想' if sh[0]=='d' else '画面は再現イメージです',36,(255,255,255),None,(30,30,40),6,'zen',sp=4 if sh[0]=='d' else 0),W-50,60,.9,anc=(1,.5))
    chip(im,t,st('2a')+.5,st('2a')+3.0,'2020年 新古車で購入',W*.72,170);chip(im,t,st('2a')+3.3,en('2a')+.25,'乗り出し 約160万円',W*.72,170)
    al=io(t,st('2c')+.4,en('2c')+.3,.2,.2)
    if al>0:blit(im,panel(760,372,30,(248,242,226),.96),W-460,300,al);blit(im,txt('新古車とは',52,(196,74,20),ow=0),W-460,176,al);blit(im,txt('登録済・ほぼ走行なし',54,(30,40,66),ow=0),W-460,262,al);blit(im,txt('お店での呼び名',36,(110,112,124),ow=0,fn='zen'),W-460,334,al);blit(im,txt('登録済未使用車',44,(30,40,66),ow=0),W-460,386,al);blit(im,txt('軽：届出済未使用車',44,(30,40,66),ow=0),W-460,440,al)
    al=io(t,st('2h')+1.0,en('2i')-.2,.15,.2)
    if al>0:blit(im,txt('約160万円 − 51.5万円',76,ow=10),W*.5,110,al);blit(im,txt('＝ 約108.5万円の差',104,OR,OR2,(12,15,30),12),W*.5,220,al,pop(t,st('2h')+2.0) if t>st('2h')+2 else .01)
    stampfx(im,t,en('3a')+.45,st('3b')-.05,'確定','「51.5万円〜」は相場の表示','買取店の入札額ではない')
    chip(im,t,st('3o')+2.0,en('3o')+.35,'入札 4社',W*.80,H*.42,76)
    s=T
    if sh=='shops':
        m=get('shops').m['flags'];X=[min(W-225,max(225,(b[0]+b[2])/2)) for b in m]
        def val(i,a,b,l,v,big=False):
            al=io(t,a,b,.1,.2)
            if al>0:blit(im,panel(400,186,28,(12,18,38),.90,OR if big else (150,170,205)),X[i],118,al,pop(t,a));blit(im,txt(l,42,ow=0,fn='zen'),X[i],72,al,pop(t,a));blit(im,txt(v,72,OR if big else(255,255,255),OR2 if big else None,ow=0),X[i],144,al,pop(t,a))
        val(3,st('4c')+4.3,st('4d'),'4番目のお店 上限','125.1万円');val(2,st('4e')+2.3,st('4f'),'3番目のお店 上限','142万円');val(3,st('4e')-1,st('4f'),'4番目のお店 上限','125.1万円')
        val(0,st('4k')+2.2,st('4l'),'1番目のお店 上限','156万円',True);val(3,st('4k')+3.6,st('4l'),'4番目のお店 上限','125.1万円')
        al=io(t,en('4k')-3.2,st('4l'),.15,.2)
        if al>0:blit(im,txt('同じ車で',58,ow=9),W/2,110,al);blit(im,txt('30.9万円差',104,OR,OR2,(12,15,30),13),W/2,206,al,pop(t,en('4k')-3.2))
    a=en('4h')+.25;al=io(t,a,st('4i')-.15,.04,.25)
    if al>0:
        k=t-a;q=max(0,1-k/.35)*16;blit(im,txt('156万円',330,(255,246,206),(255,150,36),(40,16,6),20,glow=(255,140,40)),W/2+q*math.sin(t*95),H*.30+q*math.cos(t*81),al,pop(t,a,.35)*(1+.018*k))
    chip(im,t,st('4n')+3.6,en('4n')+.3,'売却額 156万円',W*.77,130,66);chip(im,t,st('4o')+.6,en('4o')+.3,'約160万円で購入 → 156万円で売却',W/2,120,58);chip(im,t,st('4p')+1.0,en('4p')+.2,'車検・保険・ガソリン代は別',W/2,120,58,(150,190,225))
    stampfx(im,t,en('5b')+.95,st('5c')+2.4,'注意','2023年の、1台の記録です','金額は車ごとに変わります',.40 if t<st('5c')-.06 else .68)
    chip(im,t,st('5c')+1.0,st('5c')+11.6,'走行 8,500km',W*.80,180);chip(im,t,st('5c')+4.0,st('5c')+11.6,'カーナビ・ドラレコ付き',W*.80,310);chip(im,t,st('5c')+11.8,en('5c')+.3,'車も時期も違えば、結果は変わる',W/2,130,60)
    chip(im,t,st('5d')+.8,en('5d')+.3,'入札 0件のことも',W*.24,190,56,(150,190,225));chip(im,t,st('5d')+4.3,en('5d')+.3,'実車確認後の減額も',W*.24,320,56,(150,190,225));chip(im,t,st('5e')+3.0,en('5e')+.2,'18時過ぎ 上位3社から電話',W/2,120)
    a=en('5i')-4.6;al=io(t,a,st('6a')-.5,.35,.4)
    if al>0:blit(im,panel(W,430,0,(6,9,22),.78),W/2,H*.36,al);blit(im,txt('最初に見た数字は、',96,ow=8),W/2,H*.36-78,al);blit(im,txt('最後の数字とは限らない。',116,OR,OR2,(12,15,30),10),W/2,H*.36+70,io(t,a+2.1,st('6a')-.5,.3,.4))
    chip(im,t,st('7a')+2.2,en('7a')+.4,'どちらも 559万9,000円',W/2,130,70)
    al=io(t,en('7c')+.9,END0-.1,.2,.4)
    if al>0:blit(im,panel(W,360,0,(6,9,22),.80),W/2,H*.42,al);blit(im,txt('次回',60,OR,OR2,ow=8,sp=14),W/2,H*.42-88,al);blit(im,txt('559万9,000円のふたご',126,ow=12),W/2,H*.42+36,al,1+.012*(t-en('7c')))
# ---------- カット表 ----------
CUTS=[]
def build():
    C=[];PRE=.10
    for k,i in enumerate(IDS):
        a=0 if k==0 else st(i)-PRE
        C.append([a,PLAN[i],i])
    x=[(TS-.05,'sign','ti'),(TS+3.25,'wide','ti2'),(en('2f')+.0,'ph_res','2f+'),(en('3q')+.15,'ph_time','3q+'),(en('4b')+.25,'ph_time','4b+'),(en('4h')+2.05,'h_wow','4h+'),(en('5b')+.12,'climax_w','5b+'),(en('6h')+.65,'wiper','6h+'),(en('6f')+1.0,'b_h2','6f+'),(en('6j')+.75,'drive','6j+'),(END0,'end','end')]
    C+=x;C.sort(key=lambda c:c[0]);o=[]
    for c in C:
        if o and o[-1][1]==c[1] and not(c[1] in('b_g','twins') and 0):o[-1][3].append(c[2]);continue
        o.append([c[0],c[1],c[2],[c[2]]])
    for j,c in enumerate(o):CUTS.append((c[0],o[j+1][0] if j+1<len(o) else TOTAL,c[1],c[3]))
build()
# (開始倍率,終了倍率,中心x,中心y)
CAM={'hook':(1.02,1.16,.5,.45),'wide':(1.12,1.02,.5,.6),'sign':(1.10,1.03,.5,.4),'h_cu':(1.02,1.12,.5,.6),'g_soft':(1.02,1.09,.45,.6),'day_w':(1.03,1.10,.45,.6),'day_c':(1.02,1.08,.5,.5),'ph_res':(1.02,1.16,.45,.5),'ph_time':(1.02,1.14,.4,.4),'climax_w':(1.02,1.10,.5,.55),'h_wow':(1.02,1.10,.5,.55),'m_cu':(1.02,1.10,.55,.35),'b_w':(1.02,1.09,.4,.6),'b_g':(1.02,1.12,.5,.6),'b_h2':(1.02,1.09,.5,.6),'wiper':(1.02,1.10,.6,.35),'shops':(1.05,1.05,.5,1.),'twins':(1.10,1.02,.5,.6),'stretch':(1.02,1.06,.5,.6)}
def drive(t,a):
    d=OUT+'/drive';fs=sorted(glob.glob(d+'/f*.exr'))
    if not fs:return scene('d_gp',t)
    k=min(len(fs)-1,int((t-a)*12));return dframe(fs[k])
@lru_cache(3)
def dframe(p):
    x=rd(p)[...,:3]
    if x.shape[1]!=W:x=np.maximum(0,cv2.resize(x,(W,H),interpolation=cv2.INTER_CUBIC))
    return tone(x+bloom(x))
def frame(t):
    for a,b,n,ids in CUTS:
        if a<=t<b:break
    u=(t-a)/max(b-a,3.0);kind='night'
    if n[:3]=='day':kind='day'
    elif n[:3]=='ph_':kind='flat'
    elif n in('wiper','d_gp','drive'):kind='dawn'
    if n=='end':
        im=cv2.GaussianBlur(scene('group',t),(0,0),14)*.42;im=finish(camera(im,t,u,1.04,1.10),t);al=io(t,a+.2,TOTAL-.3,.4,.6)
        blit(im,txt('あなたの車が今夜しゃべったら、',66,ow=8),W/2,108,al);blit(im,txt('何と言うと思いますか？',84,OR,OR2,(12,15,30),10),W/2,206,al);blit(im,txt('コメントで教えてください',42,ow=6,fn='zen'),W/2,292,al)
        for x in(520,1400):blit(im,panel(720,405,24,(20,30,56),.62,(120,146,190)),x,565,al)
        blit(im,txt('次回予告',40,(190,204,230),ow=0,fn='zen'),520,565,al*.8);blit(im,txt('おすすめ',40,(190,204,230),ow=0,fn='zen'),1400,565,al*.8)
        for k,l in enumerate(('声　VOICEVOX:白上虎太郎 ／ VOICEVOX:麒ヶ島宗麟 ／ VOICEVOX:満別花丸 ／ VOICEVOX:九州そら','元記事　asia-cars.co.jp「MOTA車買取の評判は？」','金額は2023年の1台の記録です。同じ金額での売却を約束するものではありません','この動画の映像・音声・音楽はAIを使って制作しています')):blit(im,txt(l,31,(226,230,240),ow=5,fn='zen'),W/2,826+k*50,al)
        im*=float(np.clip((t-a)/.3,0,1));return out(im)
    s=get(n) if n!='drive' else None
    if n=='hook':
        im=scene(n,t);q=t
        on=0 if q<.25 else .8 if q<.30 else 0 if q<.42 else .9 if q<.5 else .1 if q<1.0 else 1 if q<1.06 else .2 if q<1.10 else .75 if q<1.35 else 1
        if q>1.35:on=1-.10*(math.sin(q*31)>.93)-.03*math.sin(q*13)
        if q>TS-.55:on*=max(0,1-(q-TS+.55)/.35)
        im=im*on+s.lin['off']*(1-on);im*=np.clip(t/.3,0,1)
        if q>TS-.3:im*=max(0,1-(q-TS+.3)/.2)
    elif n=='sign':
        im=s.B.copy();q=t-TS;on=0 if q<.35 else 1 if q<.42 else 0 if q<.65 else .9 if q<.74 else .15 if q<.95 else 1-.05*(math.sin(q*37)>.9);im=im*on+s.lin['off']*(1-on);im*=np.clip((t-a)/.2,0,1)
    elif n=='climax_w':
        if ids[0]=='5b+':
            q=t-en('5b')-.18;ks=['B','L2','L1','L0'];k=0 if q<0 else 1 if q<.14 else 2 if q<.27 else 3;im=(s.B if k==0 else s.lin[ks[k]]).copy()
        else:
            q=t-en('4h')-.25;im=(s.lin['L0'] if q<0 else s.lin['L1'] if q<.12 else s.lin['L2'] if q<.24 else None);im=scene(n,t) if im is None else im.copy()
            if 0<=q<.9:im=1-(1-np.clip(im,0,1))*(1-.55*math.exp(-q*6)*np.array([1,.82,.55],np.float32))
    elif n[:3]=='ph_':
        im=s.B.copy();tx=None
        if n=='ph_form':tx='T_form' if t<en('2f')-.75 else'T_result'
        if n=='ph_mail':
            c=1 if t>=st('3n')+.6 else 0
            for q in(.9,1.55,2.1):c+=t>=st('3o')+q+.25
            tx=f'T_n{c}'
        if n=='ph_time':tx='T_t1' if ids[0]=='4b+' and t>=en('4b')+3.3 else'T_t0'
        if tx:paste(im,s,tx)
    elif n=='shops':
        im=s.B.copy();up=[0]*4;R_=lambda x:float(np.clip((t-x)/.35,0,1))
        i0=ids[0]
        if i0=='4c':up[3]=R_(st('4c')+3.9)
        elif i0=='4e':up[3]=1;up[2]=R_(st('4e')+1.9)
        else:up=[R_(st('4k')+1.8),0,0,R_(st('4k')+3.2)]
        x0,y0,x1,y1=s.m['patch']['F0'];e=[x0]+[int((s.m['flags'][i][2]+s.m['flags'][i+1][0])/2) for i in range(3)]+[x1]
        for i in range(4):k=int(round((1-(1-up[i])**3)*6));im[y0:y1,e[i]:e[i+1]]=s.d[f'F{k}'][:,e[i]-x0:e[i+1]-x0]
    elif n=='stretch':
        z0=en('2h')-1.7;k=int(np.clip((t-z0)/2.0,0,1)**.8*11.99);im=scene(n,t);
        if k<11:paste(im,s,f'X{k:02d}')
        if k<11 and talk('M',t):
            v=viseme(talk('M',t),t);kk='M_'+v
            if kk in s.d:bx=s.m['patch'][kk];im[bx[1]:bx[3],bx[0]:bx[2]]+=s.d[kk]
    elif n=='drive':im=drive(t,a)
    else:
        act={}
        if t>st('4i')-.2 and t<st('4i')+1.2 and n=='p_lit':act['P']={'hop':.10*abs(math.sin((t-st('4i'))*9)),'th':6*math.sin(t*18)}
        im=scene(n,t,act)
    z=CAM.get(n,(1.018,1.055,.5,.5))
    if n!='drive':
        # 同じ画が続くときは2回目以降を寄りにする
        rep=[c for c in CUTS if c[2]==n].index((a,b,n,ids))%3;ex=(0,.07,.03)[rep] if n not in('shops','hook','climax_w','stretch','sign','wide','ph_time') else 0
        im=camera(im,t,u,z[0]+ex,z[1]+ex,z[2],z[3])
    if n=='climax_w' and ids[0]!='5b+':
        q=t-en('4h')-.25
        if 0<q<.4:im=np.roll(im,(int(7*math.sin(q*80)*(1-q/.4)),int(9*math.cos(q*70)*(1-q/.4))),(0,1))
    im=finish(im,t,kind)
    # 場面転換
    for c,d in((st('2a')-.10,.5),(st('6a')-.10,.6),(st('7a')-.10,.45)):
        if abs(t-c)<d:im*=ss(0,1,abs(t-c)/d)
    if n in('day_w','day_c'):
        f=min(1,(t-a)/.35);im=im+(1-f)*.5*np.array([1,.95,.85],np.float32)
    im=np.ascontiguousarray(im,np.float32);telops(im,t,n);subtitle(im,t);return out(im)
def out(im):return (np.clip(im,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    m=sys.argv[1]
    if m=='still':
        for x in sys.argv[3:]:
            t=eval(x);cv2.imwrite(f'{sys.argv[2]}/{x.replace("/","_")}.png',frame(t)[...,::-1])
    elif m=='cuts':[print(round(a,2),round(b-a,2),n,i) for a,b,n,i in CUTS]
    else:
        f0,f1,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-crf','19','-threads','1','-g','48','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',o],stdin=subprocess.PIPE)
        for f in range(f0,f1):p.stdin.write(frame(f/FPS).tobytes())
        p.stdin.close();p.wait()
