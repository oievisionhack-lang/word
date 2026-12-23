import json,urllib.request as u,urllib.parse as p,os,sys
from script_data import *
from concurrent.futures import ThreadPoolExecutor
O=sys.argv[1];os.makedirs(O,exist_ok=True)
o=u.build_opener(u.ProxyHandler({}));B='http://127.0.0.1:50021'
FIX=json.load(open('accent_fix.json')) if os.path.exists('accent_fix.json') else {}
def one(l):
    i,s,st,sub,rd,sp,inn,pit,gap=l;t=rd or sub;sid=ST[s][st]
    q=json.load(o.open(u.Request(B+'/audio_query?'+p.urlencode({'text':t,'speaker':sid}),method='POST')))
    if i in FIX:
        q['accent_phrases']=json.load(o.open(u.Request(B+'/accent_phrases?'+p.urlencode({'text':FIX[i],'speaker':sid,'is_kana':'true'}),method='POST')))
    q.update(speedScale=sp,intonationScale=inn,pitchScale=pit,prePhonemeLength=.05,postPhonemeLength=.1,outputSamplingRate=48000,pauseLengthScale=.9)
    w=o.open(u.Request(B+f'/synthesis?speaker={sid}',data=json.dumps(q).encode(),headers={'Content-Type':'application/json'})).read()
    open(f'{O}/{i}.wav','wb').write(w)
    # 口パク用のモーラ時刻
    t=.05/sp;mo=[]
    for a in q['accent_phrases']:
        for m in a['moras']+([a['pause_mora']] if a['pause_mora'] else []):
            pau=m['vowel']=='pau'
            d=((m['consonant_length'] or 0)+m['vowel_length'])/sp*(.9 if pau else 1);mo.append([round(t,3),round(d,3),m['vowel']]);t+=d
    json.dump(mo,open(f'{O}/{i}.json','w'));return i,q.get('kana') if i not in FIX else FIX[i],t
with ThreadPoolExecutor(2) as e:
    tot=0
    for (i,k,t),l in zip(e.map(one,L),L): tot+=t+l[8]; print(i,round(t,1),k)
print('TOTAL',tot)
