import pandas as pd, numpy as np, re
pd.set_option('display.width',250,'display.max_colwidth',150,'display.max_rows',300)
d=pd.read_csv(r'C:\Users\noahc\code\Fall-2026\asr-capstone\findings\error-meaning\spots-all.csv.gz',low_memory=False,keep_default_na=False)
d['strong']=(d.backers==d.others)   # everyone else agrees
Nw={'coraal':1636245,'earnings22':981945,'edacc':305000,'scotus':3272196}
OPP="""more less|first last|before after|increase decrease|increased decreased|higher lower|up down|majority minority|petitioner respondent|petitioners respondents|plaintiff defendant|plaintiffs defendants|affirm reverse|affirmed reversed|grant deny|granted denied|over under|above below|good bad|all none|always never|inter intra|he she|him her|his her|we you|i you|they we|i he|your our|our their|my your|million billion|thousand million|state federal|buy sell|with without|in out|on off|right wrong|true false|positive negative|start stop|legal illegal|for against|can cannot|anything nothing|anybody nobody|anyone noone|every any|some no|now not|will would|may must|shall should|majority minority|prospective retrospective|appellant appellee|bigger smaller|better worse|better best|most least|fewer more|civil criminal|express implied""".split('|')
opp=set()
for p in OPP:
    a,b=p.split(); opp|={(a,b),(b,a)}
PRE=('un','in','im','ir','il','non','dis','mis','a','over','under','re','inter','intra')
def typ(w,r):
    if (w,r) in opp:
        a=frozenset((w,r))
        pron={'i','you','he','she','we','they','him','her','his','your','our','my','their'}
        if w in pron: return 'pronoun'
        if a in (frozenset(('will','would')),frozenset(('may','must')),frozenset(('shall','should'))): return 'modal'
        if a in (frozenset(('can','cannot')),frozenset(('now','not')),frozenset(('some','no'))): return 'negation'
        if 'illion' in w or w=='thousand': return 'scale'
        return 'antonym'
    for p in ('un','in','im','ir','il','non','dis'):
        for x,y in ((w,r),(r,w)):
            if x==p+y and len(y)>3: return 'prefix'
    NEG={'not','never','no','nothing','none','nobody','cannot','without','neither','nor'}
    if (w in NEG)!=(r in NEG): return 'negation'
    AC={'a','an','the','this','that','these','those'}
    if w in AC and r in AC: return 'article/that'
    F=set('a an the this that these those and or but in on at of to for with by as is are was were be been am do did does has have had will would it its so if then than there they i you he she we what which who when where how just like well oh yeah'.split())|{''}
    if w in F and r in F: return 'small word'
    return 'other'
d['t']=[typ(w,r) for w,r in zip(d.wrong,d.right)]
swap=d[d.strong]
tab=pd.crosstab([swap.source.where(swap.source=='record','engine'),swap.t],swap.corpus)
print('counts, lone side vs unanimous rest'); print(tab.to_string())
rec=tab.loc['record']; print('record alone per 100k words'); print((rec/pd.Series(Nw)*1e5).round(2).to_string())
for t in ['antonym','prefix','modal','pronoun','scale','negation']:
  for c in ['scotus','earnings22','edacc','coraal']:
    s=swap[(swap.source=='record')&(swap.t==t)&(swap.corpus==c)&~swap.repeated]
    print('##',t,c,len(s), s.groupby(['wrong','right']).size().sort_values(ascending=False).head(12).to_dict())
for t in ['antonym','prefix']:
    s=swap[(swap.source=='record')&(swap.t==t)]
    for r in s.itertuples(): print(t,r.corpus,r.recording,r.time,'| record:',r.window_wrong,'| engines:',r.wrong,'->',r.right)
