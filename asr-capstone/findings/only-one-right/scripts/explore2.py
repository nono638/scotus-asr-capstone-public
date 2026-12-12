import sys, os, pickle, time
sys.path.insert(0, r"C:\Users\noahc\code\Fall-2026\asr-capstone\tools")
os.environ["CUDA_VISIBLE_DEVICES"]="-1"
import lineup
from concurrent.futures import ProcessPoolExecutor
CAN={'can':0,'cannot':1}
def one(job):
    L=lineup.load(job); names=list(L); tr,rw,al,_=L[names[0]]
    tok=al.reference.tokens; rs=al.reference.source_index; N=len(tok)
    turn_of=lineup.word_turns(tr); spk=[t.speaker for t in tr.turns]
    st={e:[None]*N for e in names}
    for e in names:
        a=L[e][2]; h=a.hypothesis.tokens
        for c in a.chunks:
            if c.kind=='equal' or (c.kind=='substitute' and c.ref_end-c.ref_start==c.hyp_end-c.hyp_start):
                for i,j in zip(range(c.ref_start,c.ref_end),range(c.hyp_start,c.hyp_end)):
                    t=h[j]
                    # "can not"
                    if t=='can' and j+1<len(h) and h[j+1]=='not': t='cannot'
                    st[e][i]=t
    times=None; rows=[]
    for i in range(1,N-1):
        if tok[i] in CAN:
            r=tok[i]
            if r=='can' and tok[i+1]=='not': r='cannot'
            v={e:st[e][i] for e in names}
            vote={e:CAN.get(x) for e,x in v.items()}
            known=[x for x in vote.values() if x is not None]
            dis=any(x!=CAN[r] for x in known)
            if dis and times is None: times=lineup.reference_times(L)
            k=i+1 if not(tok[i]=='can' and r=='cannot') else i+2
            rows.append({'corpus':job['corpus'],'part':job['term'],'recording':job['docket'],'rec':CAN[r],'vote':vote,'n':len(names),'nxt':tok[k] if k<N else '','prev':tok[i-1],
              'raw':rw[rs[i]],'same':turn_of[rs[i]]==turn_of[rs[min(N-1,i+1)]],
              't':round(times[rs[i]],1) if dis else None,'ctx':' '.join(rw[x] for x in range(max(0,rs[i]-12),min(len(rw),rs[i]+12))) if dis else '','spk':spk[turn_of[rs[i]]] if dis else '',
              'next_nt':(tok[i+1] if i+1<N else '')})
    return rows
if __name__=='__main__':
    jobs=[j for c in lineup.PARTS for j in lineup.recordings(c)]; out=[]
    with ProcessPoolExecutor(12) as p:
        for r in p.map(one,jobs,chunksize=2): out+=r
    pickle.dump(out,open('can.pkl','wb')); 
    import pandas as pd, numpy as np
    pd.set_option('display.width',250,'display.max_colwidth',190,'display.max_rows',300)
    D=pd.DataFrame(out)
    D['known']=D.vote.map(lambda v:sum(x is not None for x in v.values()))
    D['agree']=[sum(x==r for x in v.values() if x is not None) for v,r in zip(D.vote,D.rec)]
    D=D[D.known==D.n]
    D['cat']=np.select([D.agree==D.n,D.agree==0,D.agree==D.n-1],['all agree','record alone','one engine alone'],'split')
    print(pd.crosstab([D.corpus,D.rec],D['cat'],margins=True).to_string())
    D['dis']=D['cat']!='all agree'
    D['nl']=D.nxt.str[0].fillna('')
    print(D.groupby(['corpus','rec']).dis.agg(['mean','sum','count']).to_string())
    print(D.assign(td=D.nl.isin(['t','d'])).groupby(['rec','td']).dis.agg(['mean','sum','count']).to_string())
    print(D[D.rec==1].groupby('nl').dis.agg(['mean','sum','count']).sort_values('count').tail(14).to_string())
    for e in ['Parakeet','Qwen3','Whisper','Nemotron']:
        x=D[[ (e in v) for v in D.vote]]
        ev=np.array([v[e] for v in x.vote])
        print(e,'record can->cannot',int(((x.rec==0)&(ev==1)).sum()),'of',int((x.rec==0).sum()),'| cannot->can',int(((x.rec==1)&(ev==0)).sum()),'of',int((x.rec==1).sum()))
    for c in ['scotus','edacc','earnings22','coraal']:
        s=D[(D.corpus==c)&D['cat'].isin(['record alone','split'])]; print(c,len(s))
        for r in s.sample(min(16,len(s)),random_state=4).itertuples(): print('  ',r.cat,r.recording,r.t,'rec=',['can','CANNOT'][r.rec],{k[:2]:v for k,v in r.vote.items()},'|',r.ctx)
    D.to_pickle('can_df.pkl')
