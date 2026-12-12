import sys, os, pickle, time
sys.path.insert(0, r"C:\Users\noahc\code\Fall-2026\asr-capstone\tools")
os.environ["CUDA_VISIBLE_DEVICES"]="-1"
import lineup
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
AUX="can could would will do does did is are was were have has had should must may might".split()
def one(job):
    L=lineup.load(job); names=list(L); tr,rw,al,_=L[names[0]]
    tok=al.reference.tokens; rs=al.reference.source_index
    turn_of=lineup.word_turns(tr); N=len(tok)
    turn=[turn_of[rs[t]] if rs[t]<len(turn_of) else -1 for t in range(N)]
    spk=[t.speaker for t in tr.turns]
    eqto={e:{} for e in names}; ins={e:{} for e in names}; st={e:['?']*N for e in names}; sub={e:{} for e in names}
    for e in names:
        a=L[e][2]; h=a.hypothesis.tokens
        for c in a.chunks:
            if c.kind=='equal':
                for i,j in zip(range(c.ref_start,c.ref_end),range(c.hyp_start,c.hyp_end)): eqto[e][i]=j; st[e][i]='='
            elif c.kind=='insert': ins[e][c.ref_start]=tuple(h[c.hyp_start:c.hyp_end])
            else:
                for i in range(c.ref_start,c.ref_end): st[e][i]='d' if c.kind=='delete' else 's'
                if c.kind=='substitute': sub[e][(c.ref_start,c.ref_end)]=tuple(h[c.hyp_start:c.hyp_end])
    times=None
    base={'corpus':job['corpus'],'part':job['term'],'recording':job['docket']}
    pol=[]; miss=[]; extra=[]
    def T(i):
        nonlocal times
        if times is None: times=lineup.reference_times(L)
        return round(times[rs[min(i,N-1)]],1)
    def ctx(a,b): return ' '.join(rw[rs[k]] for k in range(max(0,a),min(N,b)))
    for i in range(1,N-1):
        if tok[i] in AUX and turn[i]==turn[i+1]:
            p={}
            for e in names:
                j=eqto[e].get(i)
                if j is None or not (st[e][i-1]=='='): p[e]=None;continue
                h=L[e][2].hypothesis.tokens
                p[e]= (h[j+1]=='not') if j+1<len(h) else None
            rec=tok[i+1]=='not'
            if rec or any(v for v in p.values() if v is not None):
                k=i+2 if rec else i+1
                nxt=tok[k] if k<N else ''
                allk=[v for v in p.values() if v is not None]
                row={**base,'aux':tok[i],'rec':rec,'nxt':nxt,'n':len(names),'known':len(allk),'neg':sum(allk),'pol':p,'spk':spk[turn[i]] if 0<=turn[i]<len(spk) else ''}
                if not all(v==rec for v in allk) : row['t']=T(i); row['ctx']=ctx(i-10,i+9)
                else: row['t']=None; row['ctx']=''
                pol.append(row)
            elif tok[i]=='can':
                pol.append({**base,'aux':'can','rec':False,'nxt':tok[i+1],'n':len(names),'known':sum(v is not None for v in p.values()),'neg':0,'pol':p,'spk':'','t':None,'ctx':''})
    # human omission: identical inserted run (>=2 tokens) by all engines, neighbours equal
    for i in range(1,N):
        runs=[ins[e].get(i) for e in names]
        if all(r for r in runs) and all(st[e][i-1]=='=' and st[e][i]=='=' for e in names):
            c=Counter(runs); top,k=c.most_common(1)[0]
            miss.append({**base,'t':T(i),'n':len(names),'k':k,'run':' '.join(top),'len':len(top),'same_turn':turn[i-1]==turn[i],'before':ctx(i-8,i),'after':ctx(i,i+8),'spk':spk[turn[i]] if 0<=turn[i]<len(spk) else '','prev':tok[i-1],'next':tok[i]})
    # human extra: tokens deleted by all engines
    i=1
    while i<N:
        if all(st[e][i]=='d' for e in names):
            j=i
            while j<N and all(st[e][j]=='d' for e in names): j+=1
            if j<N and all(st[e][i-1]=='=' and st[e][j]=='=' for e in names):
                extra.append({**base,'t':T(i),'n':len(names),'run':' '.join(tok[i:j]),'len':j-i,'same_turn':turn[i-1]==turn[j],'before':ctx(i-8,i),'after':ctx(j,j+8),'raw':ctx(i,j),'spk':spk[turn[i]] if 0<=turn[i]<len(spk) else '','prev':tok[i-1],'next':tok[j]})
            i=j
        i+=1
    words=Counter()
    for t in range(N): words[spk[turn[t]] if 0<=turn[t]<len(spk) else '']+=1
    agree=Counter()
    for t in range(N): agree[sum(st[e][t]=='=' for e in names)]+=1
    return pol,miss,extra,{**base,'N':N,'words':words,'agree':agree,'n':len(names)}
if __name__=='__main__':
    t0=time.time(); jobs=[j for c in lineup.PARTS for j in lineup.recordings(c)]
    out=[[],[],[],[]]
    with ProcessPoolExecutor(12) as p:
        for k,r in enumerate(p.map(one,jobs,chunksize=2),1):
            out[0]+=r[0];out[1]+=r[1];out[2]+=r[2];out[3].append(r[3])
            if k%100==0: print(k,len(jobs),round(time.time()-t0),flush=True)
    pickle.dump(out,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'ex1.pkl'),'wb'))
    print([len(o) for o in out], round(time.time()-t0))
