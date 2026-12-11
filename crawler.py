"""Indexa o Snapmaker Space: le o sitemap publico e cada pagina /model/ (permitido pelo robots.txt).
Uso:  python crawler.py            (retoma de onde parou)
      python crawler.py --limit 50 (teste rapido)
Educado por padrao: 1 requisicao a cada ~1,5 s, sem paralelismo."""
import argparse, re, sys, time, urllib.request, urllib.error
import db
from page_parser import parse_model_page

BASE = 'https://space.snapmaker.com'
UA = 'Mozilla/5.0 (compatible; snapmaker-cores personal color index; +local use)'

def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'en'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode('utf-8', 'replace')

def sitemap_models():
    xml = get(BASE + '/sitemap.xml')
    urls = re.findall(r'<loc>([^<]+/en/model/(\d+)-[^<]*)</loc>', xml)
    return [(int(i), u) for u, i in urls]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--limit', type=int, default=0)
    ap.add_argument('--delay', type=float, default=1.5)
    ap.add_argument('--refresh', action='store_true', help='reindexar tudo')
    a = ap.parse_args()
    c = db.conn()
    todo = sitemap_models()
    if not a.refresh:
        have = db.done_ids(c)
        todo = [t for t in todo if t[0] not in have]
    if a.limit:
        todo = todo[:a.limit]
    print(f'{len(todo)} modelos a indexar')
    fails = 0
    for n, (mid, url) in enumerate(todo, 1):
        try:
            p = parse_model_page(get(url))
            db.save(c, mid, url, p['title'], p['profiles'], time.time(), 'ok' if p['profiles'] else 'nocolor')
            fails = 0
        except urllib.error.HTTPError as e:
            fails += 1
            print(f'  HTTP {e.code} em {url}')
            if e.code in (403, 429) and fails >= 3:
                sys.exit('Bloqueado (Cloudflare/limite). Pare, aguarde e rode de novo; aumente --delay.')
        except Exception as e:
            fails += 1
            print('  erro', url, e)
            if fails >= 8:
                sys.exit('Muitas falhas seguidas; verifique a conexao.')
        if n % 25 == 0:
            print(f'  {n}/{len(todo)}')
        time.sleep(a.delay)
    print('ok')

if __name__ == '__main__':
    main()
