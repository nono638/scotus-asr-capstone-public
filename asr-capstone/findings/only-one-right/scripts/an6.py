import pickle,pandas as pd,numpy as np
from collections import Counter
pd.set_option('display.width',250,'display.max_colwidth',200,'display.max_rows',400)
R=r'C:\Users\noahc\code\Fall-2026\asr-capstone\findings'
f=pd.read_csv(R+r'\scotus-transcript-firms.csv'); print(pd.crosstab(f.term,f.firm).to_string())
d=pd.read_csv(R+r'\error-meaning\spots-all.csv.gz',low_memory=False,keep_default_na=False)
d=d[d.corpus=='scotus']; d['uni']=d.backers==d.others
W={'OT2010':780010,'OT2017':657603,'OT2021':901867,'OT2025':932200}
t=d.assign(side=np.where(d.source=='record','record',d.source)).pivot_table(index='side',columns='part',values='pos',aggfunc='count',observed=True)
for p in W: t[p]=t[p]/W[p]*1e5
print('lone spots (majority) per 100k'); print(t.round(0).to_string())
u=d[d.uni]
t=u.assign(side=np.where(u.source=='record','record',u.source)).pivot_table(index=['side','kind'],columns='part',values='pos',aggfunc='count',observed=True)
for p in W: t[p]=t[p]/W[p]*1e5
print('unanimous rest per 100k'); print(t.round(1).to_string())
print('record omitted/added/swap among not-small,not name, by part, negation'); n=u[(u.source=='record')&u.negation.astype(str).eq('True')]
print(n.groupby(['part','kind']).size().unstack(0).to_string())
o=pickle.load(open('ex3.pkl','rb'))
rows=[]
for r in o:
    if r['corpus']!='scotus': continue
    w=sum(r['w'].values()); om=sum(r['om'].values()); rows.append((r['part'],r['rec'],om/w*1e5,len(r['swaps'])/w*1e5,w))
Q=pd.DataFrame(rows,columns='part rec om sw w'.split()); print(Q.groupby('part').om.describe().round(1).to_string()); print(Q.groupby('part').sw.describe().round(1).to_string())
for p in ['OT2010','OT2017','OT2025']:
    c=Counter()
    for r in o:
        if r['corpus']=='scotus' and r['part']==p:
            for (ro,x),v in r['om'].items(): c[x]+=v
    print(p,[(k,round(v/W[p]*1e5,1)) for k,v in c.most_common(45)])
pol,miss,extra,meta=pickle.load(open('ex1.pkl','rb'))
M=pd.DataFrame(miss); M=M[(M.k==M.n)&M.same_turn&(M.corpus=='scotus')]
for p in ['OT2010','OT2017','OT2025']:
    print(p,'3+ word runs per 100k',round((M[M.part==p].len>=3).sum()/W[p]*1e5,2),'2+',round((M[M.part==p].len>=2).sum()/W[p]*1e5,2))
s=M[(M.part=='OT2010')]
for r in s.sample(40,random_state=7).itertuples(): print('  ',r.recording,r.t,'|',r.before,'[[',r.run,']]',r.after)
# OT2010 by month order: docket-level trend
print(Q[Q.part=='OT2010'].sort_values('om').to_string())
