import json,re,html,sys,collections
def strip_tpl(s):
    while True:
        t=re.sub(r'\{\{[^{}]*\}\}','',s)
        if t==s: return s
        s=t
def clean(w):
    w=re.split(r'\n==\s*(?:Источники|Примечания|Ссылки|См\. также)',w)[0]
    w=re.sub(r'<!--.*?-->','',w,flags=re.S); w=re.sub(r'<ref[^>]*/>|<ref.*?</ref>','',w,flags=re.S)
    w=re.sub(r'\{\{(?:цитата|cquote|начало цитаты)\|([^{}|]*)[^{}]*\}\}',r'\1',w,flags=re.I)
    w=strip_tpl(w); w=re.sub(r'\{\|.*?\|\}','',w,flags=re.S)
    for _ in range(3): w=re.sub(r'\[\[(?:Файл|File|Image|Изображение|Категория):(?:[^\[\]]|\[\[[^\[\]]*\]\])*\]\]','',w,flags=re.I)
    w=re.sub(r'\[\[(?:[^\[\]|]*\|)?([^\[\]|]*)\]\]',r'\1',w)
    w=re.sub(r'\[https?://\S+\s+([^\]]*)\]',r'\1',w); w=re.sub(r'\[?https?://\S+','',w)
    w=re.sub(r'<[^>]+>',' ',w); w=html.unescape(w); w=re.sub(r"'{2,}",'',w); w=re.sub(r'^=+\s*(.*?)\s*=+$',r'\1',w,flags=re.M)
    w=re.sub(r'^[*#:;]+\s*','',w,flags=re.M); w=re.sub(r'[ \t\xa0]+',' ',w)
    return '\n'.join(x.strip() for x in w.split('\n') if x.strip())
if __name__=='__main__':
    D=[json.loads(l) for l in open('raw.jsonl')]
    C=collections.Counter(); bad=0; n=[]
    for d in D:
        d['t']=clean(d['text']); n.append(len(re.findall('[а-яё]+',d['t'].lower())))
        bad+=bool(re.search(r'[{}\[\]|]|https?:|Категория:',d['t'])); C.update(x[:70] for x in set(d['t'].split('\n')))
    n.sort(); print(len(D),'остатки разметки',bad,'слов: мин',n[0],'медиана',n[len(n)//2],'макс',n[-1],'<30:',sum(x<30 for x in n))
    print([c for c in C.most_common(12) if c[1]>1])
    for d in D[::max(1,len(D)//4)][:4]: print('\n#',d['rub'],'|',d['title'],'\n',d['t'][:600])
    print([re.search(r'.{40}[{}\[\]|].{40}',d['t'],re.S).group() for d in D if re.search(r'.{40}[{}\[\]|].{40}',d['t'],re.S)][:8])
