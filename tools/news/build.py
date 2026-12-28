# очистка, отсев, баланс рубрик; выход: news.csv.gz (рубрика, заголовок, текст, pageid, revid)
import json,re,random,collections,pandas as pd,os,sys
from clean import clean
BAD=re.compile(r'порно|проститу|эскорт|секс|интимн|эротич|обнаж|изнасил|педофил|растлен|несовершеннолетн|насил|самоуб|суицид|наркот|убий|убит|расчлен|теракт|террор|гей-|гомосекс|фашис|нацист',re.I)
D=[json.loads(l) for l in open('raw.jsonl')]; out=[];why=collections.Counter();seen=set()
for d in D:
    ps=[re.sub(r'\{pic\w*[^}]*\}','',p).strip() for p in clean(d['text']).split('\n')]
    ps=[p for p in ps if p and not p.startswith('[#') and '[#' not in p]
    ps=[p for i,p in enumerate(ps) if not(i+1<len(ps) and ps[i+1].startswith(p.rstrip('.… ')[:60]))]
    t='\n'.join(ps); n=len(re.findall(r'[а-яё]+',t.lower()))
    if n<60: why['короче 60 слов']+=1; continue
    if n>800: why['длиннее 800 слов']+=1; continue
    if BAD.search(d['title']+' '+t): why['содержание']+=1; continue
    if re.search(r'[{}\[\]|]|https?:',t): why['разметка']+=1; continue
    k=t[:150]
    if k in seen: why['повтор']+=1; continue
    seen.add(k); out.append((d['rub'],d['title'],t,d['pageid'],d['revid'],n))
df=pd.DataFrame(out,columns='rubric title text pageid revid n'.split()); print(len(D),dict(why)); print(df.rubric.value_counts().to_dict())
m=min(2500,df.rubric.value_counts().min()//100*100)
df=pd.concat([g.sample(m,random_state=0) for _,g in df.groupby('rubric')]).sample(frac=1,random_state=0).reset_index(drop=True)
print('взято по',m,'слов всего',df.n.sum(),'медиана',df.n.median())
df=df.drop(columns='n'); df['rubric']=df.rubric.str.lower(); df.columns=['рубрика','заголовок','текст','страница','версия']
df.to_csv('news.csv.gz',index=False,compression={'method':'gzip','compresslevel':9,'mtime':0}); print('МБ',os.path.getsize('news.csv.gz')/1e6)
