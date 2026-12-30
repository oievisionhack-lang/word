"""12秒の音を numpy だけで合成（外部素材なし）。拍は timeline.json と同じ 120BPM"""
import json,sys,wave,pathlib,numpy as np
here=pathlib.Path(__file__).parent; T=json.load(open(here/'timeline.json')); sr=48000; dur=T['frames']/T['fps']; n=int(sr*dur)
rs=np.random.default_rng(T['seed']); L=np.zeros(n+sr*3); R=L.copy(); wetL=L.copy(); wetR=L.copy()
sec=lambda f:f/T['fps']; B={k:sec(v) for k,v in T['beats'].items()}
hz=lambda m:440*2**((m-69)/12)
def add(x,t,g=1,pan=0,wet=0):
    i=int(t*sr); 
    if i<0: x=x[-i:]; i=0
    x=x[:len(L)-i]; a=(pan+1)*np.pi/4; l,r=np.cos(a)*g*1.414,np.sin(a)*g*1.414
    L[i:i+len(x)]+=x*l; R[i:i+len(x)]+=x*r; wetL[i:i+len(x)]+=x*l*wet; wetR[i:i+len(x)]+=x*r*wet
def lp(x,fc):  # FFTの緩やかな低域通過
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/sr); return np.fft.irfft(X/(1+(f/fc)**4)**.5,len(x))
def hp(x,fc): X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/sr); return np.fft.irfft(X*(f/fc)**2/(1+(f/fc)**4)**.5,len(x))
def pad(notes,d,att,rel,br):
    t=np.arange(int(sr*(d+rel)))/sr; e=np.minimum(1,t/att)*np.clip((d+rel-t)/rel,0,1)**1.5
    out=[]
    for side in(-1,1):
        x=sum(np.sin(2*np.pi*k*hz(m)*(1+side*c*.0016)*t+rs.random()*6.28)/k**br for m in notes for k in range(1,9) for c in(.4,1)); out.append(x*e)
    return out
# 和音: 2秒ごと、結びは4秒+余韻
for i,(st,d,ns) in enumerate([(0,2,(47,54,62,69)),(2,2,(43,55,62,66)),(4,2,(50,57,64,66)),(6,2,(45,57,61,64)),(8,4,(38,50,57,62,66,69))]):
    a,b=pad(ns,d,.55 if i==0 else .06,.9 if i<4 else .5,1.75 if i<4 else 1.45); add(a,st,.026,-.7,.5); add(b,st,.026,.7,.5)
def pluck(m,t,g,pan):
    x=np.arange(int(sr*.7))/sr; add((np.sin(2*np.pi*hz(m)*x)+.35*np.sin(4*np.pi*hz(m)*x)*np.exp(-x*9)+.12*np.sin(2*np.pi*hz(m)*5.0*x)*np.exp(-x*30))*np.exp(-x*8)*np.minimum(1,x/.002),t,g,pan,.7)
arps=[(62,69,74,78),(62,66,71,74),(62,64,69,74),(61,64,69,73),(62,66,69,74)]
for i in range(int(dur*8)-6):
    t=i/8; c=arps[min(int(t//2),4)]; g=.05*min(1,.25+t/2)*(1 if t<8 else max(.25,1-(t-8)/3.2)); pluck(c[[0,2,1,3,2,1,3,2][i%8]]+(12 if i%8 in(3,6) else 0),t,g*(1 if i%2==0 else .65),np.sin(i*1.7)*.6)
def kick(t,g):
    x=np.arange(int(sr*.4))/sr; add(np.sin(2*np.pi*(46*x+95*(1-np.exp(-x*32))/32))*np.exp(-x*9)*np.minimum(1,x/.001),t,g)
for k in range(12): kick(2+k*.5,.33)
hat=hp(rs.standard_normal(int(sr*.09)),7000)*np.exp(-np.arange(int(sr*.09))/sr*65)
for k in range(12): add(hat,2.25+k*.5,.05,.25,.2)
# 場面転換: 風切り音が拍で終わる + 着地音
def whoosh(end,d,g):
    m=int(sr*d); x=np.arange(m)/m; w=rs.standard_normal(m); y=lp(hp(w,500),2600)*(1-x)+hp(w,1800)*.6*x; add(y*x**3,end-d,g,-.3,.5); add(np.roll(y,911)*x**3,end-d,g,.3,.5)
def hit(t,g,f=52):
    x=np.arange(int(sr*1.8))/sr; add(np.sin(2*np.pi*(f*x+40*(1-np.exp(-x*18))/18))*np.exp(-x*2.6)*np.minimum(1,x/.002),t,g,0,.25); y=hp(rs.standard_normal(len(x)),3500)*np.exp(-x*7); add(y,t,g*.09,0,.9)
for k,g in(('found',.07),('told',.06),('work',.06)): whoosh(B[k],.55,g); hit(B[k],.22)
whoosh(B['final'],1.1,.12); hit(B['final'],.5,38)
tick=hp(rs.standard_normal(int(sr*.02)),2500)*np.exp(-np.arange(int(sr*.02))/sr*260)
q=len(T['copy']['query'])
for i in range(q): add(tick,B['found']+sec(14+18*(i+1)/q),.10,.35,.15)          # 検索の入力音
for i in range(3): pluck(86+[0,2,5][i],B['told']+sec(17+i*5),.07,.4)               # チェック音
for i in range(2): pluck([81,86][i],B['work']+sec(12+i*8),.07,[.1,.6][i])          # 役割の札
# 残響（減衰ノイズとの畳み込み）
m=int(sr*2.2); x=np.arange(m)/sr
def conv(a): 
    ir=lp(rs.standard_normal(m),5200)*np.exp(-x*3.1); ir/=np.sqrt((ir**2).sum()); N=2**int(np.ceil(np.log2(len(a)+m))); return np.fft.irfft(np.fft.rfft(a,N)*np.fft.rfft(ir,N),N)[:len(a)]
S=np.stack([L+.55*conv(wetL),R+.55*conv(wetR)],1)[:n]; S=np.tanh(S*1.5)/1.5
fo=int(sr*.7); S[-fo:]*=np.cos(np.linspace(0,np.pi/2,fo))[:,None]**1.3; S*=.8/np.abs(S).max()
w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((S*32767).astype('<i2').tobytes()); w.close()
