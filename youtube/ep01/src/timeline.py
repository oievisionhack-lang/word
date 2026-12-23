import wave,os,json
from script_data import L
AU=os.environ.get('AU','/tmp/claude-0/s/572895293025/scratchpad/au')
LEAD=2.2;TITLE=6.6;END=11.
T={};t=LEAD
for l in L:
    w=wave.open(f'{AU}/{l[0]}.wav');d=w.getnframes()/w.getframerate();T[l[0]]=(round(t,3),round(t+d,3),l[1]);t+=d+l[8]
    if l[0]=='0c':TS=t;t+=TITLE
END0=t;TOTAL=t+END
st=lambda i:T[i][0]
en=lambda i:T[i][1]
if __name__=='__main__':
    print(TS,END0,TOTAL);print({k:v[0] for k,v in T.items() if k[1]=='a'})
