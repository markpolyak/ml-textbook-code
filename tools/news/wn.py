import json,urllib.request,urllib.parse,urllib.error,time
def api(**p):
    p.update(format='json',formatversion=2,maxlag=5)
    for k in range(6):
        time.sleep(4)
        r=urllib.request.Request('https://ru.wikinews.org/w/api.php',data=urllib.parse.urlencode(p).encode(),headers={'User-Agent':'corpus-builder/0.1'})
        try:
            d=json.load(urllib.request.urlopen(r,timeout=40))
            if 'error' in d: raise RuntimeError(d['error'])
            return d
        except urllib.error.HTTPError as e:
            if e.code not in(429,503): raise
            w=int(e.headers.get('Retry-After') or 30); print('пауза',w,flush=True); time.sleep(min(w,120))
    raise SystemExit('сайт не отвечает')
