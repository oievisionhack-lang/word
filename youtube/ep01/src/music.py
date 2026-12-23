"""劇伴: 自作スコアをMIDI化 -> fluidsynth"""
import mido,random,sys
from timeline import *
random.seed(2);EV=[]
CH=dict(pf=(0,0),rh=(1,4),bs=(2,32),vb=(3,11),pz=(4,45),st=(5,48),ce=(6,8),hn=(7,60),hp=(8,46),dr=(9,40),mb=(10,12),cl=(11,71),tr=(12,44),tm=(13,47),gl=(14,9),pd=(15,89))
def n(i,t,p,d,v):
    c=CH[i][0];v=max(1,min(127,int(v+random.uniform(-4,4))));t=max(0,t+random.uniform(-.008,.008));EV.append((t,1,c,p,v));EV.append((t+d,0,c,p,0))
def ch(i,t,ps,d,v,ro=.0):
    for k,p in enumerate(ps):n(i,t+k*ro,p,d-k*ro,v)
# 主題「ハチゴーのテーマ」(拍, 音, 長さ) ニ短調 / ヘ長調
THEME=[(0,69,1),(1,72,1),(2,74,1.5),(3.5,77,.5),(4,76,1),(5,72,1),(6,74,2),(8,69,1),(9,72,1),(10,74,1.5),(11.5,79,.5),(12,77,1),(13,76,1),(14,74,2)]
MAJ=[(0,72,1),(1,74,.5),(1.5,77,1.5),(3,81,1),(4,79,1.5),(5.5,77,.5),(6,74,1),(7,77,1),(8,72,1),(9,74,.5),(9.5,77,1.5),(11,84,1),(12,82,1),(13,81,.5),(13.5,79,.5),(14,77,3)]
def mel(i,t,m,b,v,tr=0,a=0,z=99):
    for q,p,d in m:
        if a<=q<z:n(i,t+(q-a)*b,p+tr,d*b*.96,v)
MINC=[[50,57,60,65],[46,58,62,65],[43,58,62,67],[45,55,61,64]];MAJC=[[53,57,60,64],[50,57,60,65],[46,58,62,65],[48,58,64,67]]
def groove(t0,t1,bpm=88,ma=False,v=46,mel_=None,drum=True,vib=True):
    b=60/bpm;t=t0;bar=0
    C=[(38,[53,57,60,64]),(43,[53,57,59,64]),(36,[52,55,59,62]),(33,[55,58,61,64])] if not ma else [(41,[57,60,64,67]),(38,[53,57,60,64]),(43,[53,58,62,65]),(36,[52,58,62,64])]
    while t<t1-.05:
        r,c=C[bar%4];r2=C[(bar+1)%4][0]
        for q,p in enumerate((r,r+7,r+(10 if not ma else 9),r2+(1 if r2<r else -1))):
            if t+q*b<t1:n('bs',t+q*b,p,b*.85,v+22)
        for q in(.0,1.62) if bar%2==0 else (.62,2.62):
            if t+q*b<t1:ch('rh',t+q*b,c,b*1.1,v-2,.012)
        if drum:
            for q in range(4):
                x=t+q*b
                if x<t1:
                    n('dr',x,51 if ma else 42,.1,v-12)
                    if q%2:n('dr',x,40,.15,v-6);n('dr',x+b*.64,51 if ma else 42,.1,v-18)
        if vib and bar%4 in(1,3):
            for k,q in enumerate((1.5,2,2.62,3.2)):
                if t+q*b<t1:n('vb',t+q*b,random.choice([69,72,74,76,77,81] if not ma else [72,74,77,79,81,84]),b*.9,v-8)
        t+=4*b;bar+=1
def pno(t0,t1,b,prog,v,arp=(0,1,2,3,2,1)):
    t=t0;k=0
    while t<t1-.1:
        c=prog[k%len(prog)]
        for j,a in enumerate(arp):
            if t+j*b/1.5<t1:n('pf',t+j*b/1.5,c[a],b*2.2,v-8)
        t+=len(arp)*b/1.5;k+=1
# A 冒頭
n('pd',.2,38,14,58);n('pd',.2,45,14,48);mel('pf',st('0a')+3.0,THEME,1.15,44,0,0,4);n('tm',st('0b')+2.9,38,3,62)
ch('pd',st('0b')+1.4,[37,44],8,50)
for k in(0,1.5):n('gl',en('0c')+.35+k,50,3,60);n('ce',en('0c')+.35+k,62,3,90);n('vb',en('0c')+.35+k,50,4,96);n('hp',en('0c')+.35+k,38,4,80)
# B タイトル
b=60/96;t=TS+.35
for q,p in enumerate((38,45,50,49,43,50,55,45)):n('bs',t+q*b,p,b*.9,92)
for q in range(8):n('dr',t+q*b,51,.1,66);q%2 and n('dr',t+q*b,40,.1,74);n('dr',t+(q+.66)*b,51,.1,50)
ch('rh',t,[53,57,60,64,69],b*3.6,74,.015);ch('rh',t+4*b,[53,59,64,69],b*3.6,74,.015);mel('vb',t,THEME,b,98,0,0,8);mel('cl',t,THEME,b,70,-12,0,8)
ch('st',t+5*b,[50,57,62,65,69],3.0,62);n('dr',t+8*b,49,2,60);n('bs',t+8*b,38,2,95);ch('rh',t+8*b,[53,57,60,64,69,74],2.4,78,.03)
# C
groove(st('1a')+.1,st('1o')-.3,86,False,42)
mel('pf',en('1p')+.05,THEME,.95,46,0,0,2)
# D 回想
F=[[53,60,65,69],[50,57,65,69],[46,58,62,65],[48,55,64,67]];t0,t1=st('2a')-.5,st('2e')
pno(t0,t1,.62,F,50);ch('st',t0,[57,60,65],8,34);ch('st',t0+9,[58,62,65],8,34);ch('st',t0+18,[57,60,65,69],max(3,t1-t0-18),36);mel('ce',t0+1,MAJ,.72,48,0)
pno(st('2e'),st('2f')+3,.8,[[50,57,62,65],[46,53,58,62]],42)
x=en('2f')-.75;n('tm',x+.9,33,4,96);ch('st',x+.9,[38,39,45],4,54);n('pf',x+.9,26,4,80)
for k in range(9):n('pz',en('2h')-1.6+k*.18,50+k*2+(k%2)*5,.15,60)
n('cl',en('2h')+.45,57,.25,80);n('cl',en('2h')+.75,50,.7,78)
t=st('2j')-.3;pno(t,st('2l')-.2,.95,MINC,38);mel('pf',st('2j')+.6,THEME,.95,50,0);mel('st',st('2l'),THEME,1.1,40,0,8,12)
for k in range(6):n('pz',st('2m')+k*1.0,[38,45,41,45,38,37][k],.3,56)
# E 検算
def pizz(t0,t1,v=54):
    b=60/108;t=t0;k=0;P=[50,57,53,57,49,57,52,57,48,57,53,57,46,53,50,53]
    while t<t1:
        n('pz',t,P[k%16],.2,v)
        if k%8==0:n('bs',t,P[k%16]-12,.5,v+8)
        if k%4==2:n('mb',t+b/2,[69,72,74,70][k//4%4],.2,v-6)
        if k%16 in(12,13,14):n('mb',t+b/2,[74,72,69][k%16-12],.2,v)
        t+=b;k+=1
pizz(st('3a')-.4,st('3b')-.1);pizz(st('3c'),st('3h')-.2,48);n('tm',en('3a')+.45,38,2,96)
pno(st('3h'),en('3h')+.3,.8,MINC,36);n('pz',en('3j')+.1,50,.2,60);n('pz',en('3l')+.5,38,.3,84);n('pz',en('3l')+.75,33,.4,84)
pizz(st('3m'),st('3n')-.2,48);pno(st('3n')-.1,en('3q')+1.2,.62,[[50,57,62,65],[46,58,62,65],[53,57,60,65],[48,55,60,64]],44);ch('st',st('3o'),[57,62,65],6,38);ch('st',st('3p'),[58,62,65,70],4,46);ch('st',st('3q'),[55,60,64],6,36)
# F 18時
n('pd',st('4a'),38,st('4c')-st('4a'),52);ch('st',st('4b'),[50,53],6,30)
a,z=st('4c'),en('4g')+.9;k=0
for i,(q,c) in enumerate(((st('4c'),[50,57]),(st('4d'),[51,58,62]),(st('4e'),[53,60,65]),(st('4f'),[55,62,67]),(st('4g'),[57,64,69,73]))):
    e=[st('4d'),st('4e'),st('4f'),st('4g'),z][i];ch('tr',q,c,e-q,34+i*9)
q=st('4c')
while q<z-.2:n('tm',q,38 if k%2==0 else 45,.4,40+38*(q-a)/(z-a));q+=.62-.30*(q-a)/(z-a);k+=1
t=en('4h')+.25;b=.60
ch('st',t,[41,48,53,57,60,65,69],b*4,104);ch('hn',t,[53,57,60],b*4,84);n('tm',t,41,2.5,115);n('dr',t,49,3,100);n('dr',t+.02,57,3,90)
for j in range(16):n('hp',t-.75+j*.05,[53,55,57,60,62,65,67,69,72,74,77,79,81,84,86,89][j],2,74)
mel('st',t,MAJ,b,108,0);mel('gl',t,MAJ,b,60,0);mel('hn',t,MAJ,b,78,-12)
for i,c in enumerate(([41,53,60],[38,50,57],[46,53,58],[48,55,64])):ch('st',t+i*4*b,c,4*b,80);n('tm',t+i*4*b,c[0],1.5,80);pno(t+i*4*b,t+i*4*b+4*b,.36,[MAJC[i]],58)
groove(max(st('4k')-.1,t+17*b),st('5b')-.15,104,True,44)
n('dr',en('5b')+.3,36,.3,90);n('tm',en('5b')+.35,33,2,70)
groove(st('5c')+.2,st('5h')-.4,80,False,34,vib=False,drum=False);t=st('5h');ch('pd',t,[50,57],en('5i')-t+2.3,46);mel('pf',st('5i')+.6,THEME,.95,46,0,0,8)
# H 夜明け前
t=st('6a')-1.0;n('pd',t,38,10,42);mel('pf',t+.2,THEME,1.12,48,0);pno(st('6c'),st('6e')-.2,1.1,MINC,32)
t=st('6e');ch('st',t,[50,57,62],4,34);ch('st',t+4,[46,58,62],3.6,38);ch('st',t+7.6,[53,57,60,65],3.4,42);mel('pf',t+.3,MAJ,.92,46,0,0,8)
mel('ce',en('6f')+.7,THEME,.8,36,0,0,3);pno(st('6h'),en('6h')+.3,1.0,[[50,57,62,65]],34);t=en('6h')+.7
pno(t,en('6j'),.78,F,46);ch('st',t,[57,60,65],st('6j')-t,34);ch('st',st('6j'),[55,60,64],en('6j')-st('6j')+.8,44)
t=en('6j')+.85;b=.54;mel('st',t,MAJ,b,100,0);mel('hn',t,MAJ,b,70,-12);mel('pf',t,MAJ,b,66,12)
for i,c in enumerate(([41,53,57,60],[38,50,57,65],[46,53,58,62],[48,55,58,64])):ch('st',t+i*4*b,c,4*b*1.03,78);pno(t+i*4*b,t+i*4*b+4*b,.40,[MAJC[i]],56);n('bs',t+i*4*b,c[0],2*b,84)
t+=16*b;ch('st',t,[41,53,57,60,65],3.5,54);pno(t,en('6m')+1.8,.9,F,36);n('ce',en('6m')+.6,81,2,50);n('ce',en('6m')+1.0,84,3,50)
# I 予告とエンド
groove(st('7a')-.5,en('7c')+.6,92,False,42);t=en('7c')+1.0;groove(t,TOTAL-3.2,96,False,56);mel('vb',t,THEME,60/96,84);mel('cl',t+16*60/96,THEME,60/96,64,-12,0,12)
ch('rh',TOTAL-3.0,[50,57,60,64,69],2.8,64,.05);n('bs',TOTAL-3.0,38,2.8,90);n('vb',TOTAL-2.6,81,2.4,70)
m=mido.MidiFile(ticks_per_beat=960);tk=mido.MidiTrack();m.tracks.append(tk);tk.append(mido.MetaMessage('set_tempo',tempo=1000000))
pan=dict(pf=54,rh=44,bs=64,vb=84,pz=48,st=64,ce=88,hn=40,hp=90,dr=70,mb=84,cl=46,tr=60,tm=66,gl=80,pd=64);vol=dict(st=96,tr=104,rh=84,vb=88,pd=86,bs=104)
for k,(c,p) in CH.items():
    tk.append(mido.Message('program_change',channel=c,program=p));tk.append(mido.Message('control_change',channel=c,control=10,value=pan[k]));tk.append(mido.Message('control_change',channel=c,control=7,value=vol.get(k,94)));tk.append(mido.Message('control_change',channel=c,control=91,value=78 if k not in('bs','dr') else 34))
EV.sort(key=lambda e:(e[0],e[1]));last=0
for t,on,c,p,v in EV:
    q=int(t*960);tk.append(mido.Message('note_on' if on else 'note_off',channel=c,note=p,velocity=v,time=max(0,q-last)));last=max(last,q)
m.save(sys.argv[1]);print(len(EV)//2,'notes',TOTAL)
