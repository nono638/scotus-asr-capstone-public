import sys, os, pickle, re
sys.path.insert(0, r"C:\Users\noahc\code\Fall-2026\asr-capstone\tools")
os.environ["CUDA_VISIBLE_DEVICES"]="-1"
import lineup
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
def role(s):
    s=s or ''
    return 'justice' if ('JUSTICE' in s.upper()) else 'counsel'
def one(job):
    L=lineup.load(job); names=list(L); tr,rw,al,_=L[names[0]]
    tok=al.reference.tokens; rs=al.reference.source_index; N=len(tok)
    turn_of=lineup.word_turns(tr); spk=[t.speaker for t in tr.turns]
    hyp={e:[None]*N for e in names}; ins={e:{} for e in names}; k={e:[None]*N for e in names}
    for e in names:
        a=L[e][2]; h=a.hypothesis.tokens
        for c in a.chunks:
            if c.kind=='equal':
                for i,j in zip(range(c.ref_start,c.ref_end),range(c.hyp_start,c.hyp_end)): hyp[e][i]=h[j];k[e][i]='='
            elif c.kind=='insert': ins[e][c.ref_start]=tuple(h[c.hyp_start:c.hyp_end])
            else:
                eqlen=c.ref_end-c.ref_start==c.hyp_end-c.hyp_start
                for q,i in enumerate(range(c.ref_start,c.ref_end)):
                    k[e][i]='s' if (c.kind=='substitute') else 'd'
                    hyp[e][i]=h[c.hyp_start+q] if eqlen and c.kind=='substitute' else None
    times=None; swaps=[]; cnt=Counter(); om=Counter(); ex=Counter(); w=Counter()
    for i in range(1,N-1):
        r=role(spk[turn_of[rs[i]]]) if job['corpus']=='scotus' else ''
        w[r]+=1
        edge=turn_of[rs[i-1]]!=turn_of[rs[i]] or turn_of[rs[i+1]]!=turn_of[rs[i]]
        calm=all(k[e][i-1]=='=' and k[e][i+1]=='=' and i not in ins[e] and i+1 not in ins[e] for e in names)
        if calm and not edge:
            hs={hyp[e][i] for e in names}; 
            if len(hs)==1 and None not in hs and all(k[e][i]=='s' for e in names):
                if times is None: times=lineup.reference_times(L)
                x=hs.pop(); swaps.append((job['corpus'],job['term'],job['docket'],r,tok[i],x,round(times[rs[i]],1),' '.join(rw[max(0,rs[i]-12):rs[i]+12]),' '.join(tok[max(0,i-4):i+5])))
            if all(k[e][i]=='d' for e in names): ex[r,tok[i]]+=1
        if not (turn_of[rs[i-1]]!=turn_of[rs[i]]):
            g=[ins[e].get(i) for e in names]
            if all(g) and len(set(g))==1 and all(k[e][i-1]=='=' and k[e][i]=='=' for e in names): om[r,' '.join(g[0])]+=1
    return {'corpus':job['corpus'],'part':job['term'],'rec':job['docket'],'swaps':swaps,'om':om,'ex':ex,'w':w,'ref':' '.join(tok),'hyps':{e:' '.join(L[e][2].hypothesis.tokens) for e in names}}
if __name__=='__main__':
    jobs=[j for c in lineup.PARTS for j in lineup.recordings(c)]; out=[]
    with ProcessPoolExecutor(12) as p:
        for r in p.map(one,jobs,chunksize=2): out.append(r)
    pickle.dump(out,open('ex3.pkl','wb')); print(len(out))
