"""Сборщик sketchuprussia.ru: content/*.md -> _site/ (статический HTML).

  python tools/build.py            сборка без черновиков (draft: true пропускаются)
  python tools/build.py --drafts   с черновиками (для локального просмотра)

Структура:
  content/<раздел>/_index.md     хаб раздела (вводный текст)
  content/<раздел>/<slug>.md     статья -> /<раздел>/<slug>/
  content/<slug>.md              отдельная страница -> /<slug>/ (о проекте и т. п.)
  content/_home.md               вводный текст главной
  static/                        копируется как есть (CNAME, иконки, картинки)
  site.json                      настройки сайта и порядок разделов

Проверки качества: битые внутренние ссылки (превращаются в текст), запрещённые ссылки (ошибка),
длина title/description, дубли, отсутствие источников — печатаются предупреждениями.
Нужен пакет markdown (pip install markdown).
"""
import html
import json
import os
import re
import shutil
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import markdown
from markdown.extensions.toc import slugify_unicode

sys.path.insert(0, str(Path(__file__).resolve().parent))
import text_check  # noqa: E402  (проверка «живости» текста, общая с tools/text_check.py)

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding='utf-8', errors='replace')
    except (AttributeError, ValueError):
        pass

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / 'content'
STATIC = ROOT / 'static'
OUT = ROOT / '_site'
CFG = json.loads((ROOT / 'site.json').read_text('utf-8'))
BASE = CFG['url'].rstrip('/')
SITE = CFG['name']
DRAFTS = '--drafts' in sys.argv
MSK = timezone(timedelta(hours=3))
MONTHS = ['января', 'февраля', 'марта', 'апреля', 'мая', 'июня', 'июля', 'августа', 'сентября', 'октября',
          'ноября', 'декабря']
FORBIDDEN = re.compile(r'torrent|торрент|rutracker|nnmclub|keygen|crack|кряк|активатор|repack|репак|kmsauto', re.I)
LIST_FIELDS = {'related', 'sources', 'keywords'}
warnings, errors = [], []


def esc(s):
    return html.escape(str(s or ''), quote=True)


def ru_date(d):
    return f'{d.day} {MONTHS[d.month - 1]} {d.year}'


def parse_date(s):
    try:
        return date.fromisoformat(str(s).strip())
    except ValueError:
        return date.today()


# ---------- разбор контента ----------

def read_md(path):
    text = path.read_text('utf-8-sig').replace('\r\n', '\n')
    meta, body = {}, text
    m = re.match(r'^---\s*\n(.*?)\n---\s*\n(.*)$', text, re.S)
    if m:
        for line in m.group(1).split('\n'):
            if ':' in line and not line.lstrip().startswith('#'):
                k, v = line.split(':', 1)
                v = re.sub(r'\s+#.*$', '', v).strip() if k.strip() == 'order' else v.strip()
                meta[k.strip()] = v
        body = m.group(2)
    for k in LIST_FIELDS:
        meta[k] = [x.strip() for x in meta.get(k, '').split(',') if x.strip()]
    body = re.sub(r'<!--.*?-->', '', body, flags=re.S)          # ТЗ картинок и заметки — не на сайт
    body = re.sub(r'^\s*#\s+[^\n]*\n', '', body, count=1) if body.lstrip().startswith('# ') else body
    return meta, body.strip() + '\n'


def plain(md_text):
    t = re.sub(r'!\[[^\]]*\]\([^)]*\)', '', md_text)
    t = re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', t)
    t = re.sub(r'[*_`]{1,3}([^*_`]+)[*_`]{1,3}', r'\1', t)
    t = re.sub(r'^\s*[-*+]\s+', '• ', t, flags=re.M)
    return re.sub(r'\s+', ' ', t).strip()


def extract_faq(body):
    m = re.search(r'^##\s+(Частые вопросы|Вопросы и ответы|FAQ)\s*$(.*?)(?=^##\s|\Z)', body, re.M | re.S | re.I)
    if not m:
        return []
    items = re.split(r'^###\s+', m.group(2), flags=re.M)[1:]
    out = []
    for it in items:
        q, _, a = it.partition('\n')
        if q.strip() and a.strip():
            out.append((plain(q), plain(a)))
    return out


def md_to_html(body):
    md = markdown.Markdown(extensions=['extra', 'toc', 'sane_lists'],
                           extension_configs={'toc': {'slugify': slugify_unicode, 'toc_depth': '2-2'}})
    out = md.convert(body)
    toc = [(t['id'], t['name']) for t in md.toc_tokens]
    out = re.sub(r'<table>.*?</table>', _wrap_table, out, flags=re.S)
    out = re.sub(r'<img\b([^>]*)>', _img_attrs, out)
    return out, toc


def _img_size(path):
    """Ширина и высота PNG / JPEG / WebP по заголовку файла (без сторонних библиотек)."""
    try:
        b = path.read_bytes()
    except OSError:
        return None
    if b[:8] == b'\x89PNG\r\n\x1a\n':
        return int.from_bytes(b[16:20], 'big'), int.from_bytes(b[20:24], 'big')
    if b[:4] == b'RIFF' and b[8:12] == b'WEBP':
        kind = b[12:16]
        if kind == b'VP8X':
            return 1 + int.from_bytes(b[24:27], 'little'), 1 + int.from_bytes(b[27:30], 'little')
        if kind == b'VP8 ':
            return int.from_bytes(b[26:28], 'little') & 0x3fff, int.from_bytes(b[28:30], 'little') & 0x3fff
        if kind == b'VP8L':
            v = int.from_bytes(b[21:25], 'little')
            return (v & 0x3fff) + 1, ((v >> 14) & 0x3fff) + 1
    if b[:2] == b'\xff\xd8':
        i = 2
        while i + 9 < len(b):
            if b[i] != 0xFF:
                i += 1
                continue
            marker = b[i + 1]
            if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
                return int.from_bytes(b[i + 7:i + 9], 'big'), int.from_bytes(b[i + 5:i + 7], 'big')
            i += 2 + int.from_bytes(b[i + 2:i + 4], 'big')
    return None


def _img_attrs(m):
    """Картинки в тексте: ленивая загрузка, асинхронное декодирование и размеры из файла — страница не прыгает,
    а обложка (LCP) не делит канал со скриншотами ниже первого экрана."""
    attrs = m.group(1).rstrip()
    if attrs.endswith('/'):
        attrs = attrs[:-1].rstrip()
    if 'loading=' not in attrs:
        attrs += ' loading="lazy"'
    if 'decoding=' not in attrs:
        attrs += ' decoding="async"'
    src = re.search(r'src="(/[^"]+)"', attrs)
    if src and 'width=' not in attrs:
        size = _img_size(STATIC / src.group(1).lstrip('/'))
        if size:
            attrs += f' width="{size[0]}" height="{size[1]}"'
    return f'<img{attrs}>'


def _wrap_table(m):
    """Таблица в обёртке .table. Широкие (от 4 колонок) — .table.stack: на телефоне строки складываются в карточки,
    у каждой ячейки подпись из шапки (data-label), чтобы страница не уезжала вбок."""
    t = m.group(0)
    heads = [re.sub(r'<[^>]+>', '', h).strip() for h in re.findall(r'<th\b[^>]*>(.*?)</th>', t, flags=re.S)]
    if len(heads) < 4:
        return f'<div class="table">{t}</div>'

    def row(rm):
        labels = iter(heads)
        return re.sub(r'<td\b', lambda cm: f'<td data-label="{esc(next(labels, ""))}"', rm.group(0))
    t = re.sub(r'<tr>.*?</tr>', row, t, flags=re.S)
    return f'<div class="table stack">{t}</div>'


def load():
    pages = {}
    home_meta, home_body = read_md(CONTENT / '_home.md') if (CONTENT / '_home.md').exists() else ({}, '')
    order = [s['slug'] for s in CFG['sections']]
    for path in sorted(CONTENT.rglob('*.md')):
        rel = path.relative_to(CONTENT)
        if rel.name == '_home.md':
            continue
        meta, body = read_md(path)
        if meta.get('draft', '').lower() == 'true' and not DRAFTS:
            continue
        if len(rel.parts) == 1:
            kind, section, slug = 'page', None, rel.stem
            url = f'/{slug}/'
        elif rel.name == '_index.md':
            kind, section, slug = 'hub', rel.parts[0], None
            url = f'/{section}/'
        else:
            kind, section, slug = 'article', rel.parts[0], rel.stem
            url = f'/{section}/{slug}/'
            if section not in order:
                warnings.append(f'{rel}: раздел «{section}» не описан в site.json — статья пропущена')
                continue
        html_body, toc = md_to_html(body)
        pages[url] = dict(kind=kind, section=section, slug=slug, url=url, meta=meta, body=body, html=html_body,
                          toc=toc, faq=extract_faq(body), words=len(re.findall(r'\w+', plain(body))),
                          updated=parse_date(meta.get('updated', '')), src=str(rel))
    # хаб публикуется, только если в разделе есть статьи
    for url in [u for u, p in pages.items() if p['kind'] == 'hub']:
        sec = pages[url]['section']
        if not any(p['kind'] == 'article' and p['section'] == sec for p in pages.values()):
            del pages[url]
    for url in [u for u, p in pages.items() if p['kind'] == 'article']:
        if f"/{pages[url]['section']}/" not in pages:
            warnings.append(f"{pages[url]['src']}: нет _index.md для раздела — хаб не создан")
    return pages, home_meta, home_body


# ---------- проверки и ссылки ----------

def fix_links(page, pages):
    def repl(m):
        href, rest, text = m.group(1), m.group(2), m.group(3)
        if FORBIDDEN.search(href):
            errors.append(f"{page['src']}: запрещённая ссылка {href}")
            return text
        if href.startswith(('http://', 'https://')) and not href.startswith(BASE):
            return f'<a href="{href}"{rest} rel="noopener" target="_blank">{text}</a>'
        if href.startswith('/') and not href.startswith('//'):
            path = href.split('#')[0]
            if not path.endswith('/') and '.' not in path.rsplit('/', 1)[-1]:
                path += '/'
            if path != '/' and path not in pages and not (STATIC / path.lstrip('/')).exists():
                warnings.append(f"{page['src']}: ссылка на ещё не опубликованную страницу {href} — пока без ссылки")
                return text
        return m.group(0)
    page['html'] = re.sub(r'<a href="([^"]+)"([^>]*)>(.*?)</a>', repl, page['html'], flags=re.S)


def quality(pages):
    seen_t, seen_d = {}, {}
    for p in pages.values():
        t, d = p['meta'].get('title', ''), p['meta'].get('description', '')
        if not t:
            errors.append(f"{p['src']}: нет title")
        if len(t) > 65:
            warnings.append(f"{p['src']}: title {len(t)} знаков (лучше до 60)")
        if not (60 <= len(d) <= 170):
            warnings.append(f"{p['src']}: description {len(d)} знаков (лучше 70–160)")
        if t in seen_t:
            errors.append(f"{p['src']}: title совпадает с {seen_t[t]}")
        if d and d in seen_d:
            errors.append(f"{p['src']}: description совпадает с {seen_d[d]}")
        seen_t[t], seen_d[d] = p['src'], p['src']
        if p['kind'] == 'article':
            try:  # «живость» текста: штампы, ритм, тире (правила docs/voice.md)
                sc, verdict, *_rest, tnotes = text_check.analyze(text_check.clean(p['body']))
                p['liveliness'] = sc
                if sc < 70:
                    warnings.append(f"{p['src']}: живость текста {sc}/100 ({verdict}): " + '; '.join(tnotes)[:200])
            except Exception as e:  # проверка не должна ломать сборку
                warnings.append(f"{p['src']}: проверка живости не выполнилась: {e}")
            if not p['meta']['sources']:
                warnings.append(f"{p['src']}: нет источников (sources)")
            if p['words'] < 400:
                warnings.append(f"{p['src']}: всего {p['words']} слов — тонкая страница")
            for s in p['meta']['sources']:
                if FORBIDDEN.search(s):
                    errors.append(f"{p['src']}: запрещённый источник {s}")


# ---------- шаблоны ----------

CSS = """
:root{--bg:#f4f1ea;--paper:#fffdf8;--ink:#1d1f22;--muted:#5f636b;--hair:rgba(29,31,34,.13);--r:#c93d35;--g:#3a8f47;--b:#2f63c9;--code:#ebe6dc}
@media (prefers-color-scheme:dark){:root{--bg:#14161a;--paper:#1b1e23;--ink:#eceae4;--muted:#a3a7ae;--hair:rgba(236,234,228,.14);--r:#ef6a61;--g:#5cc06b;--b:#7ea3f2;--code:#262a31}}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif}
a{color:var(--b)}a:hover{color:var(--r)}
.wrap{max-width:1120px;margin:0 auto;padding:0 20px}
header.site{border-bottom:1px solid var(--hair);background:var(--paper)}
header.site .wrap{display:flex;align-items:center;gap:20px;min-height:60px;flex-wrap:wrap}
.brand{display:flex;align-items:center;gap:10px;font-weight:750;color:var(--ink);text-decoration:none;letter-spacing:-.01em;white-space:nowrap}
.brand span{color:var(--muted);font-weight:400}
nav.main{display:flex;gap:4px 16px;flex-wrap:wrap;font-size:15px}
nav.main a{color:var(--muted);text-decoration:none;padding:4px 0}nav.main a:hover,nav.main a.on{color:var(--ink)}
@media (max-width:720px){header.site .wrap{padding-top:10px;padding-bottom:8px;gap:6px}nav.main{width:100%;gap:0 14px}nav.main a{padding:6px 0;white-space:nowrap}}
main{padding:28px 0 56px}
.crumbs{font-size:14px;color:var(--muted);margin:0 0 14px}.crumbs a{color:var(--muted)}
h1{font-size:clamp(30px,5vw,46px);line-height:1.12;letter-spacing:-.025em;margin:0 0 14px}
h2{font-size:clamp(22px,3vw,28px);line-height:1.25;margin:2em 0 .6em;letter-spacing:-.01em}
h3{font-size:19px;margin:1.6em 0 .4em}
.lead{font-size:19px;color:var(--muted);max-width:46em}
.meta{font-size:14px;color:var(--muted);margin:0 0 22px}
.layout{display:grid;grid-template-columns:minmax(0,1fr) 260px;gap:48px;align-items:start}
@media (max-width:960px){.layout{grid-template-columns:minmax(0,1fr);gap:24px}}
.layout>*{min-width:0}
@media (max-width:960px){aside.side{position:static}}
article.content{max-width:760px;overflow-wrap:break-word}code{overflow-wrap:anywhere}
article.content p,article.content li{max-width:44em}
article.content img{max-width:100%;height:auto}
.cover{display:block;width:100%;height:auto;border-radius:10px;margin:0 0 22px;border:1px solid var(--hair)}
#cc{position:fixed;left:16px;right:16px;bottom:16px;z-index:50;max-width:560px;margin:0 auto;background:var(--paper);border:1px solid var(--hair);border-radius:12px;padding:14px 16px;box-shadow:0 6px 24px rgba(0,0,0,.12);font-size:14px;line-height:1.45}
#cc[hidden]{display:none}#cc p{margin:0 0 10px}#cc .b{display:flex;gap:8px;flex-wrap:wrap}
#cc button{font:inherit;font-weight:600;padding:8px 14px;border-radius:6px;border:1.5px solid var(--ink);background:var(--ink);color:var(--bg);cursor:pointer}
#cc button.alt{background:transparent;color:var(--ink)}
.linkbtn{background:none;border:0;padding:0;font:inherit;color:var(--muted);text-decoration:underline;cursor:pointer}
code{background:var(--code);padding:.1em .35em;border-radius:4px;font:.9em ui-monospace,"SF Mono",Consolas,monospace}
pre{background:var(--code);padding:14px 16px;border-radius:8px;overflow-x:auto;line-height:1.45}pre code{background:none;padding:0}
.table{overflow-x:auto;margin:1em 0}table{border-collapse:collapse;min-width:100%;font-size:15px}
th,td{border-bottom:1px solid var(--hair);padding:8px 10px;text-align:left;vertical-align:top}th{font-weight:650;background:var(--paper)}
blockquote{margin:1em 0;padding:.6em 1em;border-left:3px solid var(--b);background:var(--paper)}
aside.side{position:sticky;top:16px;font-size:15px}
.box{background:var(--paper);border:1px solid var(--hair);border-radius:10px;padding:16px 18px;margin:0 0 16px}
.box h2,.box .t{font-size:13px;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);margin:0 0 8px;font-weight:650}
.box ol,.box ul{margin:0;padding-left:18px}.box li{margin:4px 0}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:16px;margin:18px 0}
.card{display:block;background:var(--paper);border:1px solid var(--hair);border-radius:10px;padding:16px 18px;color:var(--ink);text-decoration:none}
.card:hover{border-color:var(--b);color:var(--ink)}.card b{display:block;font-size:17px;margin-bottom:6px;line-height:1.3}
.card span{font-size:15px;color:var(--muted)}.card i{font-style:normal;font-size:13px;color:var(--muted);display:block;margin-top:8px}
.pn{display:flex;justify-content:space-between;gap:16px;margin:32px 0;flex-wrap:wrap}.pn a{max-width:48%}
.cta{background:var(--paper);border:1px solid var(--hair);border-left:4px solid var(--g);border-radius:10px;padding:16px 18px;margin:32px 0}
.yt{position:relative;aspect-ratio:16/9;margin:18px 0 24px;border-radius:10px;overflow:hidden;background:#0b1430}
.yt button{all:unset;box-sizing:border-box;cursor:pointer;position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px;padding:16px;text-align:center;color:#fff}
.yt button:focus-visible{outline:3px solid var(--b);outline-offset:-3px}
.yt .play{width:68px;height:48px;border-radius:12px;background:#e62117;display:flex;align-items:center;justify-content:center;font-size:22px}
.yt b{font-size:18px;line-height:1.3;max-width:90%}.yt span:last-child{font-size:13px;opacity:.75}
.yt iframe{position:absolute;inset:0;width:100%;height:100%;border:0}
.sources{font-size:14px;color:var(--muted)}.sources a{color:var(--muted);word-break:break-all}
.hero{display:grid;grid-template-columns:1.2fr .8fr;gap:32px;align-items:center;margin:8px 0 18px}
.hero svg{width:100%;max-width:320px;height:auto;justify-self:center}
@media (max-width:760px){.hero{grid-template-columns:minmax(0,1fr)}.hero svg{max-width:200px}}
@media (max-width:640px){
.table.stack{overflow:visible}
.table.stack table,.table.stack tbody,.table.stack tr,.table.stack td{display:block;width:100%;min-width:0}
.table.stack thead{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.table.stack tr{border:1px solid var(--hair);border-radius:10px;padding:8px 12px;margin:0 0 12px;background:var(--paper)}
.table.stack td{border:0;padding:4px 0}
.table.stack td::before{content:attr(data-label);display:block;font-size:13px;font-weight:650;color:var(--muted)}
.table.stack td:first-child{font-weight:650;font-size:16px}.table.stack td:first-child::before{display:none}
.yt b{font-size:15px}.yt .play{width:56px;height:40px;font-size:18px}.yt span:last-child{font-size:12px}
}
.btn{display:inline-block;padding:10px 18px;border:1.5px solid var(--ink);border-radius:4px;color:var(--ink);text-decoration:none;font-weight:600;margin:6px 8px 0 0}
.btn:hover{background:var(--ink);color:var(--bg)}
footer.site{border-top:1px solid var(--hair);padding:22px 0 30px;font-size:14px;color:var(--muted)}
footer.site a{color:var(--muted)}footer.site .ver{margin-top:8px;font:12px ui-monospace,Consolas,monospace;opacity:.75}
"""

LOGO_SVG = ('<svg width="26" height="26" viewBox="0 0 32 32" aria-hidden="true"><g stroke-width="3" stroke-linecap="round">'
            '<path d="M16 18V4" stroke="#3b6fd6"/><path d="M16 18l12 7" stroke="#d6453d"/>'
            '<path d="M16 18L4 25" stroke="#3f9d4d"/></g></svg>')

HERO_SVG = """<svg viewBox="0 0 400 320" aria-hidden="true"><g fill="none" stroke-linecap="round" stroke-width="2">
<path stroke="#3b6fd6" d="M200 200V34"/><path stroke="#d6453d" d="M200 200l147.2 85"/><path stroke="#3f9d4d" d="M200 200L52.8 285"/></g>
<g stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" fill="rgba(127,127,127,.12)">
<path d="M122.1 245L200 290V210L122.1 165Z"/><path d="M277.9 245L200 290V210L277.9 165Z"/><path d="M200 120L277.9 165L200 210L122.1 165Z"/></g></svg>"""


def metrika():
    """Метрика грузится только после согласия посетителя (баннер #cc, выбор хранится в localStorage на 1 год)."""
    mid = CFG.get('metrika_id')
    if not mid:
        return ''
    return f"""<script>
window.loadYM=function(){{if(window.__ym)return;window.__ym=1;(function(m,e,t,r,i,k,a){{m[i]=m[i]||function(){{(m[i].a=m[i].a||[]).push(arguments)}};m[i].l=1*new Date();
for(var j=0;j<document.scripts.length;j++){{if(document.scripts[j].src===r){{return;}}}}
k=e.createElement(t),a=e.getElementsByTagName(t)[0],k.async=1,k.src=r,a.parentNode.insertBefore(k,a)}})(window,document,'script','https://mc.yandex.ru/metrika/tag.js?id={mid}','ym');
ym({mid},'init',{{ssr:true,webvisor:true,clickmap:true,referrer:document.referrer,url:location.href,accurateTrackBounce:true,trackLinks:true}});}};
(function(){{try{{var c=JSON.parse(localStorage.getItem('cc')||'null');if(c&&c.v==='yes'&&Date.now()-c.t<31536e6)loadYM();}}catch(e){{}}}})();
</script>"""


def consent_banner():
    pol, agr = CFG.get('privacy_url', '/politika-konfidencialnosti/'), CFG.get('consent_url', '/soglasie-na-cookie/')
    return f"""<div id="cc" role="dialog" aria-label="Согласие на cookie" hidden>
<p>Мы используем cookie и сервис Яндекс Метрика, чтобы понимать, какие материалы полезны. Нажимая «Принять», вы даёте
<a href="{agr}">согласие на обработку персональных данных</a> в соответствии с <a href="{pol}">политикой</a>. Можно отказаться — сайт работает и без этого.</p>
<div class="b"><button type="button" onclick="ccSet('yes')">Принять</button><button type="button" class="alt" onclick="ccSet('no')">Отказаться</button></div></div>
<script>
function ccSet(v){{try{{localStorage.setItem('cc',JSON.stringify({{v:v,t:Date.now()}}))}}catch(e){{}}document.getElementById('cc').hidden=true;if(v==='yes'&&window.loadYM)loadYM();}}
function ccOpen(){{document.getElementById('cc').hidden=false;}}
function ytLoad(el){{var f=document.createElement('iframe');f.src='https://www.youtube-nocookie.com/embed/'+el.dataset.id+'?autoplay=1&rel=0';f.title='Видеоурок';f.allow='autoplay; encrypted-media; picture-in-picture; fullscreen';f.allowFullscreen=true;el.innerHTML='';el.appendChild(f);}}
(function(){{var c=null;try{{c=JSON.parse(localStorage.getItem('cc')||'null')}}catch(e){{}}if(!c||Date.now()-c.t>31536e6)ccOpen();}})();
</script>"""


def nav_html(pages, active=None):
    links = []
    for s in CFG['sections']:
        url = f"/{s['slug']}/"
        if url in pages:
            cls = ' class="on"' if s['slug'] == active else ''
            links.append(f'<a href="{url}"{cls}>{esc(s["nav"])}</a>')
    return ''.join(links)


def version():
    sha = os.environ.get('GITHUB_SHA', '')
    built = datetime.now(MSK).strftime('%d.%m.%Y %H:%M МСК')
    if sha:
        return (f'версия <a href="{CFG["repo"]}/commit/{sha}" rel="noopener">{sha[:7]}</a> · {built}')
    return f'локальная сборка · {built}'


def page_html(pages, *, title, description, url, body, jsonld, active=None, og_type='website', robots=None, image=None):
    canon = BASE + url
    og_image = BASE + (image or '/og-default.png')
    ver_y = CFG.get('yandex_verification')
    ver_g = CFG.get('google_verification')
    head_extra = ''
    if ver_y:
        head_extra += f'<meta name="yandex-verification" content="{esc(ver_y)}">\n'
    if ver_g:
        head_extra += f'<meta name="google-site-verification" content="{esc(ver_g)}">\n'
    if robots:
        head_extra += f'<meta name="robots" content="{robots}">\n'
    ld = ''.join(f'<script type="application/ld+json">{json.dumps(j, ensure_ascii=False)}</script>\n' for j in jsonld)
    return f"""<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{canon}">
<meta name="robots" content="max-image-preview:large">
{head_extra}<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="{esc(SITE)}">
<meta property="og:locale" content="ru_RU">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{og_image}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="alternate" type="application/rss+xml" title="{esc(SITE)}" href="/feed.xml">
<style>{CSS}</style>
{ld}{metrika()}
</head>
<body>
<header class="site"><div class="wrap">
<a class="brand" href="/">{LOGO_SVG}SketchUp <span>Russia</span></a>
<nav class="main" aria-label="Разделы">{nav_html(pages, active)}</nav>
</div></header>
<main><div class="wrap">
{body}
</div></main>
<footer class="site"><div class="wrap">
<a href="/o-proekte/">О проекте</a> · <a href="{CFG['vk']}" rel="noopener">Группа ВКонтакте</a> · <a href="{CFG['telegram']}" rel="noopener">Telegram</a> · <a href="{CFG['youtube']}" rel="noopener">YouTube</a> · <a href="/feed.xml">RSS</a> ·
<a href="{CFG.get('privacy_url', '/politika-konfidencialnosti/')}">Политика обработки персональных данных</a> · <button type="button" class="linkbtn" onclick="ccOpen()">Настройки cookie</button><br>
SketchUp — товарный знак Trimble Inc. Это сайт русскоязычного сообщества, он не связан с Trimble.
<div class="ver">{version()}</div>
</div></footer>
{consent_banner()}
</body>
</html>
"""


def video_block(m, warnings, src):
    """Видеоурок с YouTube: `video: <id ролика>` и по желанию `video_title:` в шапке статьи.
    Плеер (youtube-nocookie) грузится только по нажатию — до клика к Google нет ни одного запроса."""
    vid = (m.get('video') or '').strip()
    if not vid:
        return ''
    if not re.fullmatch(r'[A-Za-z0-9_-]{11}', vid):
        warnings.append(f'{src}: video должно быть id ролика YouTube из 11 символов, а не «{vid}»')
        return ''
    title = esc(m.get('video_title') or 'Видеоурок по теме')
    return (f'<div class="yt" data-id="{vid}"><button type="button" onclick="ytLoad(this.parentNode)">'
            f'<span class="play" aria-hidden="true">▶</span><b>{title}</b>'
            f'<span>Смотреть видеоурок · загрузится с YouTube после нажатия</span></button></div>')


def ld_org():
    return {'@type': 'Organization', 'name': SITE, 'url': BASE + '/', 'logo': BASE + '/logo.png',
            'sameAs': [CFG['vk'], CFG['telegram'], CFG['youtube']]}


def ld_crumbs(items):
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': name, 'item': BASE + url} for i, (name, url) in enumerate(items)]}


def crumbs_html(items):
    parts = [f'<a href="{u}">{esc(n)}</a>' for n, u in items[:-1]] + [esc(items[-1][0])]
    return '<nav class="crumbs" aria-label="Навигация">' + ' › '.join(parts) + '</nav>'


def hub_name(pages, section):
    hub = pages.get(f'/{section}/')
    if hub:
        return hub['meta'].get('nav') or hub['meta'].get('h1') or section
    return next((s['nav'] for s in CFG['sections'] if s['slug'] == section), section)


def articles_of(pages, section):
    arts = [p for p in pages.values() if p['kind'] == 'article' and p['section'] == section]
    return sorted(arts, key=lambda p: (int(p['meta'].get('order') or 999), p['meta'].get('h1') or p['meta'].get('title', '')))


def card(p, show_section=False, pages=None):
    sec = f'<i>{esc(hub_name(pages, p["section"]))}</i>' if show_section and pages else ''
    return (f'<a class="card" href="{p["url"]}"><b>{esc(p["meta"].get("h1") or p["meta"].get("title"))}</b>'
            f'<span>{esc(p["meta"].get("description", ""))}</span>{sec}</a>')


def render_article(p, pages):
    m = p['meta']
    sec = p['section']
    crumbs = [('Главная', '/'), (hub_name(pages, sec), f'/{sec}/'), (m.get('h1') or m['title'], p['url'])]
    minutes = max(1, round(p['words'] / 180))
    toc = ''
    if len(p['toc']) >= 3:
        toc = '<div class="box"><div class="t">Содержание</div><ol>' + ''.join(
            f'<li><a href="#{i}">{esc(n)}</a></li>' for i, n in p['toc']) + '</ol></div>'
    # читайте также: related + соседи по разделу
    rel = []
    for r in m['related']:
        u = '/' + r.strip('/') + '/'
        if u in pages and u != p['url'] and pages[u]['kind'] == 'article':
            rel.append(pages[u])
    for a in articles_of(pages, sec):
        if a['url'] != p['url'] and a not in rel:
            rel.append(a)
    rel = rel[:5]
    side = toc
    if rel:
        side += '<div class="box"><div class="t">Читайте также</div><ul>' + ''.join(
            f'<li><a href="{a["url"]}">{esc(a["meta"].get("h1") or a["meta"]["title"])}</a></li>' for a in rel) + '</ul></div>'
    # уроки по порядку
    pn = ''
    seq = [a for a in articles_of(pages, sec) if a['meta'].get('order')]
    if p in seq and len(seq) > 1:
        i = seq.index(p)
        prev_a = f'<a href="{seq[i-1]["url"]}">← {esc(seq[i-1]["meta"].get("h1"))}</a>' if i > 0 else '<span></span>'
        next_a = f'<a href="{seq[i+1]["url"]}">{esc(seq[i+1]["meta"].get("h1"))} →</a>' if i < len(seq) - 1 else '<span></span>'
        pn = f'<div class="pn">{prev_a}{next_a}</div>'
    sources = ''
    if m['sources']:
        sources = '<div class="sources"><b>Источники:</b> ' + ', '.join(
            f'<a href="{esc(s)}" rel="noopener" target="_blank">{esc(re.sub(r"^https?://", "", s).rstrip("/"))}</a>'
            for s in m['sources']) + '</div>'
    cta = (f'<div class="cta"><b>Остались вопросы?</b> Задайте их в нашей группе ВКонтакте — '
           f'<a href="{CFG["vk"]}" rel="noopener">vk.com/sketchup</a>, там отвечают практики. '
           f'Новые материалы — в <a href="{CFG["telegram"]}" rel="noopener">Telegram-канале</a>, '
           f'видеоуроки — на <a href="{CFG["youtube"]}" rel="noopener">YouTube</a>.</div>')
    video_html = video_block(m, warnings, p['src'])
    cover = m.get('cover', '')
    if cover and not (STATIC / cover.lstrip('/')).exists():
        warnings.append(f"{p['src']}: нет файла обложки {cover} — используется общая картинка")
        cover = ''
    cover_html = (f'<img class="cover" src="{esc(cover)}" width="1200" height="630" alt="{esc(m.get("h1") or m["title"])}" '
                  f'fetchpriority="high" decoding="async">' if cover else '')
    body = (f'{crumbs_html(crumbs)}<div class="layout"><article class="content">'
            f'<h1>{esc(m.get("h1") or m["title"])}</h1>'
            f'<p class="meta">Обновлено {ru_date(p["updated"])} · {minutes} мин чтения · {esc(hub_name(pages, sec))}</p>'
            f'{cover_html}{video_html}{p["html"]}{pn}{cta}{sources}</article><aside class="side">{side}</aside></div>')
    published = parse_date(m.get('published') or m.get('updated', ''))
    jsonld = [ld_crumbs(crumbs), {
        '@context': 'https://schema.org', '@type': 'Article', 'headline': (m.get('h1') or m['title'])[:110],
        'description': m.get('description', ''), 'inLanguage': 'ru', 'mainEntityOfPage': BASE + p['url'],
        'datePublished': published.isoformat(), 'dateModified': p['updated'].isoformat(),
        'image': BASE + (cover or '/og-default.png'), 'author': ld_org(), 'publisher': ld_org()}]
    if p['faq']:
        jsonld.append({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in p['faq']]})
    return page_html(pages, title=m['title'], description=m.get('description', ''), url=p['url'], body=body,
                     jsonld=jsonld, active=sec, og_type='article', image=cover or None)


def render_hub(p, pages):
    m = p['meta']
    sec = p['section']
    crumbs = [('Главная', '/'), (hub_name(pages, sec), p['url'])]
    arts = articles_of(pages, sec)
    others = [s for s in CFG['sections'] if s['slug'] != sec and f"/{s['slug']}/" in pages]
    body = (f'{crumbs_html(crumbs)}<h1>{esc(m.get("h1") or m["title"])}</h1>'
            f'<div class="cards">{"".join(card(a) for a in arts)}</div>'
            f'<article class="content">{p["html"]}</article>'
            + (f'<h2>Другие разделы</h2><div class="cards">' + ''.join(
                card(pages[f"/{s['slug']}/"]) for s in others) + '</div>' if others else ''))
    jsonld = [ld_crumbs(crumbs), {
        '@context': 'https://schema.org', '@type': 'CollectionPage', 'name': m.get('h1') or m['title'],
        'description': m.get('description', ''), 'url': BASE + p['url'], 'inLanguage': 'ru',
        'hasPart': [{'@type': 'Article', 'headline': a['meta'].get('h1') or a['meta']['title'], 'url': BASE + a['url']}
                    for a in arts]}]
    return page_html(pages, title=m['title'], description=m.get('description', ''), url=p['url'], body=body,
                     jsonld=jsonld, active=sec)


def render_page(p, pages):
    m = p['meta']
    crumbs = [('Главная', '/'), (m.get('h1') or m['title'], p['url'])]
    body = (f'{crumbs_html(crumbs)}<article class="content"><h1>{esc(m.get("h1") or m["title"])}</h1>{p["html"]}</article>')
    return page_html(pages, title=m['title'], description=m.get('description', ''), url=p['url'], body=body,
                     jsonld=[ld_crumbs(crumbs)])


def render_home(pages, meta, body_md):
    intro, _ = md_to_html(body_md) if body_md.strip() else ('', [])
    hubs = [pages[f"/{s['slug']}/"] for s in CFG['sections'] if f"/{s['slug']}/" in pages]
    arts = sorted([p for p in pages.values() if p['kind'] == 'article'],
                  key=lambda p: (p['updated'], p['meta'].get('title', '')), reverse=True)[:6]
    body = (f'<section class="hero"><div><h1>{esc(meta.get("h1", SITE))}</h1>'
            f'<p class="lead">{esc(meta.get("lead", ""))}</p>'
            f'<a class="btn" href="/obuchenie/">Начать обучение</a><a class="btn" href="{CFG["vk"]}" rel="noopener">Группа ВКонтакте</a>'
            f'</div>{HERO_SVG}</section>'
            f'<h2>Разделы</h2><div class="cards">{"".join(card(h) for h in hubs)}</div>'
            f'<h2>Свежие материалы</h2><div class="cards">{"".join(card(a, True, pages) for a in arts)}</div>'
            f'<article class="content">{intro}</article>')
    jsonld = [{'@context': 'https://schema.org', '@type': 'WebSite', 'name': SITE, 'url': BASE + '/', 'inLanguage': 'ru',
               'description': meta.get('description', '')}, {'@context': 'https://schema.org', **ld_org()}]
    return page_html(pages, title=meta.get('title', SITE), description=meta.get('description', ''), url='/', body=body,
                     jsonld=jsonld)


def render_404(pages):
    body = ('<h1>Страница не найдена</h1><p class="lead">Возможно, её перенесли. Загляните в разделы:</p>'
            '<div class="cards">' + ''.join(card(pages[f"/{s['slug']}/"]) for s in CFG['sections']
                                            if f"/{s['slug']}/" in pages) + '</div>')
    return page_html(pages, title='Страница не найдена — ' + SITE, description='Страница не найдена.', url='/404.html',
                     body=body, jsonld=[], robots='noindex')


def sitemap(pages, home_updated):
    rows = [(BASE + '/', home_updated)]
    for p in sorted(pages.values(), key=lambda p: p['url']):
        upd = p['updated']
        if p['kind'] == 'hub':
            upd = max([upd] + [a['updated'] for a in articles_of(pages, p['section'])])
        rows.append((BASE + p['url'], upd))
    xml = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    xml += [f'<url><loc>{esc(u)}</loc><lastmod>{d.isoformat()}</lastmod></url>' for u, d in rows]
    xml.append('</urlset>')
    return '\n'.join(xml) + '\n'


def rss(pages):
    arts = sorted([p for p in pages.values() if p['kind'] == 'article'], key=lambda p: p['updated'], reverse=True)[:30]
    items = ''.join(
        f'<item><title>{esc(a["meta"].get("h1") or a["meta"]["title"])}</title><link>{BASE}{a["url"]}</link>'
        f'<guid>{BASE}{a["url"]}</guid><pubDate>{datetime.combine(a["updated"], datetime.min.time(), MSK).strftime("%a, %d %b %Y %H:%M:%S %z")}</pubDate>'
        f'<description>{esc(a["meta"].get("description", ""))}</description></item>' for a in arts)
    return (f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>{esc(SITE)}</title>'
            f'<link>{BASE}/</link><description>{esc(CFG["tagline"])}</description><language>ru</language>{items}</channel></rss>\n')


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8', newline='\n')


def main():
    pages, home_meta, home_body = load()
    for p in pages.values():
        fix_links(p, pages)
    quality(pages)
    if OUT.exists():
        shutil.rmtree(OUT)
    if STATIC.exists():
        shutil.copytree(STATIC, OUT)
    OUT.mkdir(exist_ok=True)
    key = CFG.get('indexnow_key')
    if key:
        write(OUT / f'{key}.txt', key)
    for p in pages.values():
        fn = {'article': render_article, 'hub': render_hub, 'page': render_page}[p['kind']]
        write(OUT / p['url'].strip('/') / 'index.html', fn(p, pages))
    home_updated = max([p['updated'] for p in pages.values()] + [parse_date(home_meta.get('updated', ''))])
    write(OUT / 'index.html', render_home(pages, home_meta, home_body))
    write(OUT / '404.html', render_404(pages))
    write(OUT / 'sitemap.xml', sitemap(pages, home_updated))
    # Clean-param (Яндекс, межсекционная директива): ссылки с UTM из ВК/Telegram не плодят дубли страниц в индексе
    write(OUT / 'robots.txt', f'User-agent: *\nAllow: /\n\n'
                              f'Clean-param: utm_source&utm_medium&utm_campaign&utm_content&utm_term\n\n'
                              f'Sitemap: {BASE}/sitemap.xml\n')
    write(OUT / 'feed.xml', rss(pages))
    kinds = {}
    for p in pages.values():
        kinds[p['kind']] = kinds.get(p['kind'], 0) + 1
    print(f"страниц: {len(pages) + 1} (статей {kinds.get('article', 0)}, разделов {kinds.get('hub', 0)}, "
          f"страниц {kinds.get('page', 0)}, главная 1){' + черновики' if DRAFTS else ''} -> {OUT}")
    live = [p['liveliness'] for p in pages.values() if 'liveliness' in p]
    if live:
        print(f'живость текстов: средняя {sum(live) / len(live):.0f}/100, ниже 70 — {sum(1 for x in live if x < 70)} из {len(live)}')
    for w in warnings:
        print('  предупреждение:', w)
    for e in errors:
        print('  ОШИБКА:', e)
    if errors:
        sys.exit(1)


if __name__ == '__main__':
    main()
