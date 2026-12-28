from wn import api
import json,os
R=['Спорт','Экономика','Культура','Технологии']; N=2700; F='raw.jsonl'
have={}
if os.path.exists(F):
    for l in open(F): d=json.loads(l); have[d['pageid']]=d['rub']
f=open(F,'a'); req=0
while req<240 and any(sum(v==t for v in have.values())<N for t in R):
    for t in R:
        if sum(v==t for v in have.values())>=N: continue
        q=f'incategory:"{t}" insource:"newsru.com" '+' '.join(f'-incategory:"{x}"' for x in R+['Политика','Происшествия'] if x!=t)
        r=api(action='query',generator='search',gsrsearch=q,gsrsort='random',gsrlimit=50,gsrnamespace=0,prop='revisions',rvprop='content|ids',rvslots='main'); req+=1
        for p in r.get('query',{}).get('pages',[]):
            if p['pageid'] in have or 'revisions' not in p: continue
            have[p['pageid']]=t; v=p['revisions'][0]
            f.write(json.dumps(dict(pageid=p['pageid'],revid=v['revid'],title=p['title'],rub=t,text=v['slots']['main']['content']),ensure_ascii=False)+'\n')
        f.flush()
    if req%20<4: print(req,len(have),flush=True)
print('готово',req,{t:sum(v==t for v in have.values()) for t in R})
