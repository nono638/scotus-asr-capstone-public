import pickle,pandas as pd,re
from collections import Counter,defaultdict
pd.set_option('display.width',250,'display.max_colwidth',200,'display.max_rows',400)
o=pickle.load(open('ex3.pkl','rb'))
S=pd.DataFrame([x for r in o for x in r['swaps']],columns='corpus part rec role ref eng t ctx tk'.split())
W=Counter();OM=Counter();EX=Counter();parts=Counter()
for r in o:
    grp=lambda role:(r['corpus'],r['part'] if r['corpus']=='scotus' else '',role)
    for k,v in r['w'].items(): W[grp(k)]+=v
    for (ro,x),v in r['om'].items(): OM[grp(ro)]+=v
    for (ro,x),v in r['ex'].items(): EX[grp(ro)]+=v
S['p']=S.part.where(S.corpus=='scotus','')
g=S.groupby(['corpus','p','role']).size()
T=pd.DataFrame({'words':W,'left_out':OM,'has_extra':EX}); T['swaps']=g; 
for c in ['left_out','has_extra','swaps']: T[c+'_100k']=(T[c]/T.words*1e5).round(1)
print(T.to_string())
num=S[S.ref.str.contains(r'\d')&S.eng.str.contains(r'\d')]
print('unanimous number swaps',num.corpus.value_counts().to_dict())
for c in ['scotus','edacc','coraal','earnings22']:
    s=num[num.corpus==c]
    for r in s.sample(min(25,len(s)),random_state=1).itertuples(): print(c,r.rec,r.t,r.ref,'->',r.eng,'|',r.ctx)
# direction asymmetry
for c in ['scotus','edacc','coraal','earnings22']:
    q=Counter(zip(S[S.corpus==c].ref,S[S.corpus==c].eng)); print(c,[(a,b,n,q.get((b,a),0)) for (a,b),n in q.most_common(60)])
