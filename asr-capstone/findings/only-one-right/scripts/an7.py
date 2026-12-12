import pickle,pandas as pd,numpy as np,re
from collections import Counter
pd.set_option('display.width',250,'display.max_colwidth',200,'display.max_rows',400)
R=r'C:\Users\noahc\code\Fall-2026\asr-capstone\findings'
o=pickle.load(open('ex3.pkl','rb'))
Q={'quote','unquote','quote unquote','end quote','close quote','slash','capital','parenthetical','subsection','period'}
rng=np.random.default_rng(1)
rows=[]
for r in o:
    w=sum(r['w'].values()); om=sum(v for (ro,x),v in r['om'].items() if not any(t in x.split() for t in ('quote','unquote')))
    g={'OT2010':'Alderson 2010'}.get(r['part'],'Heritage 2017-25') if r['corpus']=='scotus' else r['corpus']
    rows.append((g,w,om,len(r['swaps'])))
T=pd.DataFrame(rows,columns='g w om sw'.split())
def rate(d,c): return d[c].sum()/d.w.sum()*1e5
for g,d in T.groupby('g'):
    for c in ('om','sw'):
        b=[rate(d.iloc[rng.integers(0,len(d),len(d))],c) for _ in range(1000)]
        print(g,c,round(rate(d,c),1),np.percentile(b,[2.5,97.5]).round(1),d[c].sum())
pol,miss,extra,meta=pickle.load(open('ex1.pkl','rb'))
M=pd.DataFrame(miss); M=M[(M.k==M.n)&M.same_turn&(M.len>=3)&~M.run.str.contains('quote')]
M['g']=np.where(M.corpus=='scotus',np.where(M.part=='OT2010','Alderson 2010','Heritage 2017-25'),M.corpus)
Nw=T.groupby('g').w.sum(); c=M.groupby('g').size(); print(pd.DataFrame({'n':c,'per100k':(c/Nw*1e5).round(2),'recs':M.groupby('g').recording.nunique(),'allrecs':T.groupby('g').size()}))
for g in ['Alderson 2010','Heritage 2017-25']:
    for r in M[M.g==g].head(40).itertuples(): print('  ',g,r.part,r.recording,r.t,'|',r.before,'[[',r.run,']]',r.after)
# earnings: concentration
e=M[M.corpus=='earnings22']; print(e.groupby('recording').size().sort_values(ascending=False).head(10).to_dict(), len(e))
# tense
S=pd.DataFrame([x for r in o for x in r['swaps']],columns='corpus part rec role ref eng t ctx tk'.split())
def past(a,b): return a in (b+'d',b+'ed') or (b.endswith('y') and a==b[:-1]+'ied')
for c in ['scotus','edacc','coraal','earnings22']:
    s=S[S.corpus==c]
    print(c,'record past(-ed)/engines present',sum(past(a,b) for a,b in zip(s.ref,s.eng)),'reverse',sum(past(b,a) for a,b in zip(s.ref,s.eng)),'| was/were vs is/are: record past',sum((a,b) in {('was','is'),('were','are')} for a,b in zip(s.ref,s.eng)),'reverse',sum((b,a) in {('was','is'),('were','are')} for a,b in zip(s.ref,s.eng)),'| plural -s record has',sum(a==b+'s' for a,b in zip(s.ref,s.eng)),'engines have',sum(b==a+'s' for a,b in zip(s.ref,s.eng)))
q=pd.read_csv(R+r'\whose-error\queue.csv'); a=pd.read_csv(R+r'\whose-error\answers.csv').drop_duplicates('item',keep='last'); d=q.merge(a,on='item')
print(pd.crosstab([d.stratum,d.part][0:2] if 0 else [d.stratum[d.corpus=='scotus'],d.part[d.corpus=='scotus']],d.verdict))
print(pd.crosstab(q[q.corpus=='scotus'].stratum,q[q.corpus=='scotus'].part))
print(d[(d.stratum=='negation_record')][['corpus','part','recording','verdict','record_context','engine_context']].to_string())
ng=d[d.stratum.str.startswith('negation')]; print(ng.verdict.value_counts().to_dict(),len(ng)); 
D=pd.read_pickle('can_df.pkl'); x=D[(D.corpus=='scotus')&D['cat'].isin(['record alone','split'])]
for r in x.itertuples(): print(r.cat,r.part,r.recording,r.t,'REC',['can','cannot'][r.rec],r.vote,'|',r.ctx)
