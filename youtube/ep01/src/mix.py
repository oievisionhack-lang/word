"""効果音はすべて数式合成。声・劇伴・効果音をステレオにミックス"""
import numpy as np,soundfile as sf,sys
from scipy import signal as sg
from timeline import *
from script_data import L
SR=48000;N=int(TOTAL*SR);rng=np.random.default_rng(1)
fx=np.zeros((N,2));amb=np.zeros((N,2))
bp=lambda x,a,b,o=2:sg.sosfilt(sg.butter(o,[a,b],'band',fs=SR,output='sos'),x)
lp=lambda x,a,o=2:sg.sosfilt(sg.butter(o,a,'low',fs=SR,output='sos'),x)
hp=lambda x,a,o=2:sg.sosfilt(sg.butter(o,a,'high',fs=SR,output='sos'),x)
tt=lambda d:np.arange(int(d*SR))/SR
nz=lambda d:rng.standard_normal(int(d*SR))
def put(t,x,g=1.,pan=0.,bus=None):
    b=fx if bus is None else bus;i=int(t*SR)
    if i<0:x=x[-i:];i=0
    x=x[:N-i]*g;b[i:i+len(x),0]+=x*np.cos((pan+1)*np.pi/4)*1.2;b[i:i+len(x),1]+=x*np.sin((pan+1)*np.pi/4)*1.2
ex=lambda d,k:np.exp(-tt(d)*k)
def click(f=2200):return bp(nz(.05),f*.6,f*1.6)*ex(.05,130)*2
def clunk():
    d=.45;return (np.sin(2*np.pi*92*tt(d))*ex(d,18)*.8+bp(nz(d),700,3200)*ex(d,55)*.9+np.sin(2*np.pi*1480*tt(d))*ex(d,26)*.10)
def hum(d):return (np.sin(2*np.pi*100*tt(d))+.5*np.sin(2*np.pi*200*tt(d))+.3*np.sin(2*np.pi*300*tt(d)))*.05
def stamp():
    d=.6;return np.sin(2*np.pi*(120*tt(d)*np.exp(-tt(d)*3)))*ex(d,14)*1.3+bp(nz(d),300,2600)*ex(d,45)*1.2+hp(nz(d),3000)*ex(d,26)*.12
def boom(d=3.):t=tt(d);return np.sin(2*np.pi*(38*t+9*(1-np.exp(-t*9))))*np.exp(-t*1.5)*.9+lp(nz(d),180)*np.exp(-t*4)*1.6
def whoosh(d=.6,a=400,b=3800):
    x=nz(d);t=tt(d);e=np.sin(np.pi*t/d)**2;return (bp(x,a,b)*e+bp(x,b,b*2)*e**3*.4)*.7
def chime():
    o=np.zeros(int(1.4*SR));
    for k,f in enumerate((880,1174.7,1760)):
        t=tt(1.4-k*.09);o[int(k*.09*SR):][:len(t)]+=(np.sin(2*np.pi*f*t)+.25*np.sin(4*np.pi*f*t))*np.exp(-t*5.5)*.3
    return o
def tick(hi=True):return bp(nz(.06),2400 if hi else 1700,6000 if hi else 4200)*ex(.06,120)*2.4+np.sin(2*np.pi*(2100 if hi else 1600)*tt(.06))*ex(.06,90)*.3
def zipp(d=1.6):
    o=np.zeros(int(d*SR));t=0;k=0
    while t<d-.05:g=bp(nz(.03),1500+900*t,5200+900*t)*ex(.03,130)*1.3;i=int(t*SR);o[i:i+len(g)]+=g*(.6+.4*(k%2));t+=.055-.028*t/d;k+=1
    return o+bp(nz(d),2500,7000)*np.sin(np.pi*tt(d)/d)*.12
def squeak(f=520,d=.22):t=tt(d);return np.sin(2*np.pi*(f*t+90*t*t*6+3*np.sin(2*np.pi*32*t)/6))*np.sin(np.pi*t/d)*.16
def boing():t=tt(.35);return np.sin(2*np.pi*(150*t+18*np.sin(2*np.pi*7*t)*np.exp(-t*6)))*np.exp(-t*9)*.35
def shutter(d=3.):
    o=np.zeros(int(d*SR));t=0
    while t<d-.1:g=(bp(nz(.09),500,2600)*ex(.09,50)+np.sin(2*np.pi*310*tt(.09))*ex(.09,60)*.3);i=int(t*SR);o[i:i+len(g)]+=g*rng.uniform(.5,1);t+=rng.uniform(.045,.065)
    return o*np.minimum(1,(d-tt(d))*2)
def engine(d=7.5):
    t=tt(d);r=np.interp(t,[0,.5,1.1,1.5,2.6,3.6,4.1,d],[9,11,30,21,22,44,38,62]);ph=np.cumsum(r)/SR;x=sum(np.sin(2*np.pi*ph*k+k)*(1/k**.75) for k in range(1,14))
    x=np.tanh(x*.8)+lp(nz(d),900)*.35*(1+.6*np.sin(2*np.pi*ph));st_=np.where(t<.55,np.sign(np.sin(2*np.pi*13*t))*.3*bp(nz(d),300,1800)*2,0)
    g=np.interp(t,[0,.55,1.1,3.4,4.5,d],[.35,.4,1,.75,.6,0]);y=lp(x,1100)*g+st_;return y*.33
def bird(f):
    o=np.zeros(int(.8*SR));t0=0
    for _ in range(rng.integers(2,5)):d=rng.uniform(.05,.12);t=tt(d);g=np.sin(2*np.pi*(f*t+rng.uniform(-9000,9000)*t*t))*np.sin(np.pi*t/d)**2;i=int(t0*SR);o[i:i+len(g)]+=g*.12;t0+=d+rng.uniform(.03,.09)
    return o
def crick(d):
    t=tt(d);return np.sin(2*np.pi*4300*t)*np.clip(np.sin(2*np.pi*27*t),0,1)*np.clip(np.sin(2*np.pi*.62*t+rng.uniform(0,6)),0,1)**2*.030
# ---- 環境音 ----
def bed(a,b,x,g,pan=0):
    f=np.minimum(1,np.minimum(tt(b-a),(b-a)-tt(b-a))/.5);put(a,x[:len(f)]*f,g,pan,amb)
night=[(0,st('2a')-.6),(st('2g')-.2,st('2k')-.2),(st('2l')-.1,st('3n')-.1),(st('3p')-.1,st('6h'))]
for a,b in night:
    d=b-a;bed(a,b,lp(nz(d),420)*.10,1,-.3);bed(a,b,lp(nz(d),380)*.10,1,.3);bed(a,b,crick(d),.8,-.7);bed(a,b,crick(d)*.8,.7,.75)
    for _ in range(int(d/2.6)):f=rng.uniform(900,1500);t=tt(.1);put(a+rng.uniform(.5,max(.6,d-.6)),np.sin(2*np.pi*(f*t+f*3*t*t))*np.exp(-t*50)*.09,1,rng.uniform(-.9,.9),amb)
for a,b in((st('2a')-.5,st('2b')),(st('2d')-.1,st('2e')),(st('2k')-.1,st('2l')),(st('6h')-1,END0-7)):
    d=b-a;bed(a,b,lp(nz(d),700)*.05,1);
    for _ in range(max(2,int(d/1.1))):put(a+rng.uniform(0,max(.2,d-.9)),bird(rng.uniform(2600,4600)),.8,rng.uniform(-.8,.8),amb)
d=TOTAL-END0+9;bed(TOTAL-d,TOTAL,lp(nz(d),420)*.10,1);bed(TOTAL-d,TOTAL,crick(d),.7,.6)
# ---- 効果音 ----
for q in(.25,.42,1.0,1.10):put(q,click(1700),.5);put(q,hum(.12),1.5)
put(1.35,clunk(),.55);put(1.35,hum(2.5)*np.exp(-tt(2.5)*1.2),.8)
put(st('0b')+.05,whoosh(.5),.25);put(st('0b')+.25,boom(),.75)
put(TS-.05,whoosh(.9,200,2600),.55);put(TS+.35,clunk(),.6,-.4);put(TS+.65,clunk(),.5,.4);put(TS+.95,clunk(),.45)
for i in('1d','1f','3p','4d','4i','5a'):put(st(i)-.06,squeak(560),.8,.25)
for i in('1a','1i','2i','3f','4q','6m'):put(st(i)-.03,boing(),.35,.25)
put(st('1m')+.3,whoosh(.35),.3);put(st('2c')+.3,whoosh(.35),.3)
for k,q in enumerate((.35,.75,1.2,1.6)):put(st('2f')+q,click(2600),.3)
put(en('2f')-.75,click(2000),.6);put(en('2f')+.15,boom(3.5),.95)
put(en('2h')-1.7,zipp(2.2),.8);put(en('2i')+.15,whoosh(.4),.4)
put(en('3a')+.45,stamp(),1.0);put(en('3a')+.05,whoosh(.4,300,2000),.3)
put(st('3n')+.15,chime(),.8);
for k,q in enumerate((.0,.9,1.55,2.1)):put(st('3o')+q+.25 if k else st('3n')+.6,chime(),.65)
a=en('4b')+.35;put(a-.2,whoosh(.5),.3)
for k in range(6):put(a+k*.5,tick(k%2==0),.7)
put(a+3.0-.05,chime(),.55);put(en('3q')+.4,tick(),.5);put(en('3q')+.9,tick(False),.5);put(en('3q')+1.4,tick(),.5)
for i in('4c','4e'):put(st(i)+1.6,whoosh(.45),.35);put(en(i)-1.4,clunk(),.35)
t=en('4h')+.25;put(t-.9,whoosh(.95,300,5000),.6)
for k,q in enumerate((0,.18,.34)):put(t+q,clunk(),1.0,(-.6,.6,0)[k])
put(t,boom(2.5),.7);put(t,hum(3)*np.exp(-tt(3)),.8);put(st('4h')+.05,whoosh(.3),.2)
put(st('4k')+1.8,whoosh(.45),.35);put(en('4k')-1.0,stamp(),.4)
for k,q in enumerate((0,.14,.27)):put(en('5b')+.18+q,clunk(),.8,(.6,-.6,0)[k])
put(en('5b')+.95,stamp(),.9)
for i,q in(('5c',1.2),('5c',4.0),('5d',.6),('5d',4.3)):put(st(i)+q,whoosh(.3),.22)
for k in range(5):put(st('5e')+3.2+k*.55,np.concatenate([np.sign(np.sin(2*np.pi*(1200 if j%2 else 900)*tt(.04)))*.05 for j in range(8)]),.55,.5 if k%2 else -.5)
put(en('5i')-3.3,whoosh(.6),.35);put(en('5i')+.35,stamp(),.6)
r=bp(nz(.5),1800,7000)*np.abs(np.interp(tt(.5),[0,.1,.2,.35,.5],[0,1,.35,.9,0]));put(en('6h')+.75,r,.7,.1);put(en('6h')+2.3,bp(nz(.3),900,4500)*ex(.3,14),.5)
e=en('6j');put(e+.35,shutter(2.6),.30,.4);put(e+.5,engine(8.0),.75,0)
for q in(3.0,3.4,3.8,4.2):put(e+q,click(1500),.5)
for q in(4.7,4.98):t_=tt(.17);put(e+q,(np.sin(2*np.pi*440*t_)+np.sin(2*np.pi*554*t_)+.4*np.sin(2*np.pi*880*t_))*np.minimum(1,np.minimum(t_,.17-t_)*60)*.13,.6)
put(st('7a')-1.5,engine(4)[:int(3.4*SR)][::-1]*.8,.35);put(st('7a')-.4,clunk(),.6,-.4);put(st('7a')-.15,clunk(),.6,.4);put(en('7c')+.9,whoosh(.6),.4)
# ---- 残響 ----
def verb(x,d,wet,cut=5200):
    m=int(d*SR);ir=np.stack([lp(rng.standard_normal(m),cut)*np.exp(-np.arange(m)/SR*6.9/d) for _ in(0,1)],1);ir[:int(.012*SR)]*=0;ir/=np.sqrt((ir**2).sum(0));return np.stack([sg.fftconvolve(x[:,c],ir[:,c])[:len(x)] for c in(0,1)],1)*wet
# ---- 声 ----
vo=np.zeros((N,2));PAN={'H':-.14,'G':.16,'P':.10,'M':0};EQ={'H':(120,1.),'G':(75,1.12),'P':(150,.92),'M':(130,1.)}
for l in L:
    x,_=sf.read(f'{AU}/{l[0]}.wav');h,g=EQ[l[1]];x=hp(x,h);
    if l[1]=='G':x=x+lp(x,240)*.35
    x=x+hp(x,4500)*.22;env=np.sqrt(sg.fftconvolve(x**2,np.ones(960)/960,'same')+1e-9);th=.09;x*=np.where(env>th,(th/env)**.42,1);act=env>.02;x*=g*.085/np.sqrt((x[act]**2).mean());x=np.tanh(x*1.05)
    put(T[l[0]][0],x,1.,PAN[l[1]],vo)
vo+=verb(vo,.55,.085)
mu,_=sf.read(sys.argv[1]);mu=np.pad(mu,((0,max(0,N-len(mu))),(0,0)))[:N]
ve=sg.fftconvolve(np.abs(vo).sum(1),np.hanning(int(.35*SR))/int(.175*SR),'same');duck=1-.60*np.clip(ve/.10,0,1);duck=lp(duck,3)
gain=np.full(N,2.9);
def boost(a,b,g):
    i,j=int(a*SR),int(b*SR);r=int(.6*SR);w=np.zeros(N);w[i:j]=1;w=sg.fftconvolve(w,np.hanning(r)/np.hanning(r).sum(),'same');gain[:]=gain*(1+(g-1)*w)
boost(TS,TS+TITLE-.6,1.35);boost(en('4h')+.2,st('4i')-.1,1.25);boost(en('6j')+.6,st('6k')-.5,1.25);boost(st('2l'),st('2n'),.85);boost(END0+.0,TOTAL,1.2)
db=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
lines=list(T.items());G=np.zeros(N)
for i,(a,b,_s) in lines:
    p,q=int(a*SR),int(b*SR);need=(11 if i in('4i','4j') else 13.5)-(db(vo[p:q])-db((mu*(gain*duck)[:,None])[p:q]));G[int((a-.12)*SR):int((b+.10)*SR)]=np.minimum(0,-need)
kk=np.hanning(int(.36*SR));G=sg.fftconvolve(G,kk/kk.sum(),'same');duck=duck*10**(G/20)
r=[db(vo[int(a*SR):int(b*SR)])-db((mu*(gain*duck)[:,None])[int(a*SR):int(b*SR)]) for i,(a,b,_s) in lines];print('声-音楽 最小差dB',round(min(r),1),'平均',round(float(np.mean(r)),1))
mix=vo*1.0+mu*(gain*duck)[:,None]+(fx+verb(fx,1.3,.16))*.42*(1-.25*np.clip(ve/.1,0,1))[:,None]+amb*.5
f=np.ones(N);k=int(.4*SR);f[:k]=np.linspace(0,1,k);k=int(1.8*SR);f[-k:]=np.linspace(1,0,k)**1.5;mix*=f[:,None]
sf.write(sys.argv[2],np.clip(mix*.8,-1.4,1.4).astype(np.float32),SR,subtype='FLOAT')
for a,x in(('vo',vo),('mu',mu*(gain*duck)[:,None]),('fx',fx*.42),('amb',amb*.5)):print(a,round(20*np.log10(np.sqrt((x**2).mean())+1e-9),1),'peak',round(np.abs(x).max(),2))
