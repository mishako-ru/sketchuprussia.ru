"""IndexNow: сообщить Яндексу и Bing о новых и изменённых страницах после деплоя.

  python tools/indexnow.py old-sitemap.xml _site/sitemap.xml

Сравнивает старый sitemap (скачан с сайта до деплоя) с новым: новые URL и URL с изменившимся lastmod
отправляются в IndexNow. Если старого нет — отправляются все. Ошибки не роняют деплой.
"""
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CFG = json.loads((ROOT / 'site.json').read_text('utf-8'))
ENDPOINTS = ['https://yandex.com/indexnow', 'https://api.indexnow.org/indexnow']


def parse(path):
    p = Path(path)
    if not p.exists():
        return {}
    xml = p.read_text('utf-8', errors='replace')
    return dict(re.findall(r'<loc>([^<]+)</loc>\s*<lastmod>([^<]+)</lastmod>', xml))


def main():
    old, new = parse(sys.argv[1]), parse(sys.argv[2])
    urls = [u for u, d in new.items() if old.get(u) != d]
    print(f'IndexNow: в sitemap {len(new)}, новых/изменённых {len(urls)}')
    if not urls or not CFG.get('indexnow_key'):
        return
    host = CFG['url'].split('://', 1)[1].rstrip('/')
    payload = json.dumps({'host': host, 'key': CFG['indexnow_key'],
                          'keyLocation': f"{CFG['url'].rstrip('/')}/{CFG['indexnow_key']}.txt",
                          'urlList': urls[:10000]}).encode('utf-8')
    for ep in ENDPOINTS:
        try:
            req = urllib.request.Request(ep, data=payload, method='POST',
                                         headers={'Content-Type': 'application/json; charset=utf-8'})
            with urllib.request.urlopen(req, timeout=30) as r:
                print(f'  {ep}: {r.status}')
        except Exception as e:  # не роняем деплой
            print(f'  {ep}: {type(e).__name__}: {str(e)[:120]}')


if __name__ == '__main__':
    main()
