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
OUT = Path(os.environ['SITE_OUT']) if os.environ.get('SITE_OUT') else ROOT / '_site'  # SITE_OUT — превью из другой копии
CFG = json.loads((ROOT / 'site.json').read_text('utf-8'))
BASE = CFG['url'].rstrip('/')
SITE = CFG['name']
DRAFTS = '--drafts' in sys.argv
MSK = timezone(timedelta(hours=3))
MONTHS = ['января', 'февраля', 'марта', 'апреля', 'мая', 'июня', 'июля', 'августа', 'сентября', 'октября',
          'ноября', 'декабря']
FORBIDDEN = re.compile(r'torrent|торрент|rutracker|nnmclub|keygen|crack|кряк|активатор|repack|репак|kmsauto', re.I)
LIST_FIELDS = {'related', 'sources', 'keywords', 'tasks'}
warnings, errors = [], []

# ---------- каталог плагинов (kind: plugin в шапке файла раздела) ----------
TASKS = {'mebel': 'Мебель и раскрой', 'interer': 'Интерьер', 'arhitektura': 'Архитектура и дом', 'landshaft': 'Ландшафт',
         '3d-pechat': '3D-печать', 'modelirovanie': 'Моделирование', 'render': 'Рендер', 'chertezhi': 'Чертежи и LayOut',
         'import-eksport': 'Импорт и экспорт', 'avtomatizaciya': 'Автоматизация', 'ii': 'ИИ'}
LICENSES = {'free': 'Бесплатно', 'donate': 'Бесплатно, донат', 'freemium': 'Бесплатно + Pro',
            'trial': 'Платно, есть пробный', 'paid': 'Платно'}
STATUS = {'alive': ('Живой', 'g'), 'stale': ('Обновлялся давно', 'y'), 'abandoned': ('Заброшен', 'r'),
          'discontinued': ('Закрыт автором', 'r'), 'unknown': ('Нет данных', 'm')}
SU2027 = {'yes': 'работает', 'partial': 'работает с оговорками', 'no': 'не работает',
          'unknown': 'не подтверждено'}
PLUGIN_LINKS = [('link_site', 'Сайт автора'), ('link_github', 'GitHub'), ('link_sketchucation', 'SketchUcation'),
                ('link_docs', 'Документация'), ('link_forum', 'Тема автора на форуме'), ('link_vk', 'ВКонтакте'),
                ('link_tg', 'Telegram'), ('link_youtube', 'YouTube'), ('link_ew', 'Extension Warehouse')]
EW_NOTE = 'Extension Warehouse на 3 декабря 2026 года из России не открывается: сайт отвечает ошибкой 403.'
PLUGIN_FRESH_DAYS = 120   # дольше без перепроверки — на странице предупреждение «данные могли устареть»
PLUGIN_THIN_WORDS = 150   # меньше слов в описании — карточка закрыта от индекса (noindex), пока её не допишут


def esc(s):
    return html.escape(str(s or ''), quote=True)


def ru_date(d):
    return f'{d.day} {MONTHS[d.month - 1]} {d.year}'


def parse_date(s):
    try:
        return date.fromisoformat(str(s).strip())
    except ValueError:
        return date.today()


MONTHS_NOM = ['январь', 'февраль', 'март', 'апрель', 'май', 'июнь', 'июль', 'август', 'сентябрь', 'октябрь', 'ноябрь',
              'декабрь']


def parse_partial(s):
    """Дата с любой точностью: ГГГГ-ММ-ДД, ГГГГ-ММ или ГГГГ -> (date, 'd'|'m'|'y'); пусто или мусор -> (None, '')."""
    s = str(s or '').strip()
    for fmt, prec in (('%Y-%m-%d', 'd'), ('%Y-%m', 'm'), ('%Y', 'y')):
        try:
            return datetime.strptime(s, fmt).date(), prec
        except ValueError:
            pass
    return None, ''


def fmt_partial(d, prec):
    if not d:
        return ''
    if prec == 'd':
        return ru_date(d)
    if prec == 'm':
        return f'{MONTHS_NOM[d.month - 1]} {d.year}'
    return f'{d.year} год'


def ru_plural(n, one, few, many):
    n = abs(int(n))
    if n % 10 == 1 and n % 100 != 11:
        return one
    if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
        return few
    return many


def age_text(months, short=False):
    """Сколько прошло с выпуска (на дату проверки): «3 мес. назад», «2 года назад»; short — для плашки на плитке."""
    if months is None:
        return ''
    if months < 1:
        return 'свежий' if short else 'в этом месяце'
    if months < 12:
        return f'{months} мес.' + ('' if short else ' назад')
    y, r = divmod(months, 12)
    if short:  # плашка: «1 год», «1,5 года», «2 года»
        return f'{y},5 года' if r >= 6 else f'{y} {ru_plural(y, "год", "года", "лет")}'
    t = f'{y} {ru_plural(y, "год", "года", "лет")}'
    if r:
        t += f' и {r} {ru_plural(r, "месяц", "месяца", "месяцев")}'
    return t + ' назад'


def plugin_info(p):
    """Поля карточки плагина из шапки + вычисленная «живость» на дату проверки (checked), а не на день сборки:
    статус не должен молча стареть или молодеть без новой проверки."""
    m, src = p['meta'], p['src']
    checked, _ = parse_partial(m.get('checked'))
    if not checked:
        warnings.append(f'{src}: нет даты проверки checked — берётся updated')
        checked = p['updated']
    rel, prec = parse_partial(m.get('released'))
    months = None if not rel else max(0, (checked.year - rel.year) * 12 + checked.month - rel.month)
    st = (m.get('status') or '').strip()
    if st and st not in STATUS:
        errors.append(f'{src}: status «{st}» — допустимо {", ".join(STATUS)}')
        st = ''
    if not st:
        st = 'unknown' if months is None else 'alive' if months <= 12 else 'stale' if months <= 36 else 'abandoned'
    label, color = STATUS[st]
    if st == 'abandoned' and rel:
        label = f'Заброшен с {rel.year}'
    lic = (m.get('license') or '').strip()
    if lic not in LICENSES:
        errors.append(f'{src}: license «{lic}» — допустимо {", ".join(LICENSES)}')
    bad = [t for t in m['tasks'] if t not in TASKS]
    if bad:
        warnings.append(f'{src}: неизвестные задачи {bad} — допустимо {", ".join(TASKS)}')
    if not m['tasks']:
        warnings.append(f'{src}: не указаны задачи (tasks) — плагин не найдут по фильтру')

    def year(k):
        try:
            return int(str(m.get(k) or '').strip()[:4])
        except ValueError:
            return 0
    su_min, su_max = year('su_min'), year('su_max')
    su27 = (m.get('su2027') or 'unknown').strip()
    if su27 not in SU2027:
        errors.append(f'{src}: su2027 «{su27}» — допустимо {", ".join(SU2027)}')
        su27 = 'unknown'
    if su27 in ('yes', 'partial'):
        su_max = max(su_max, 2027)
    icon = (m.get('icon') or '').strip()
    if icon and not (STATIC / icon.lstrip('/')).exists():
        warnings.append(f'{src}: нет файла иконки {icon}')
        icon = ''
    shots = []
    for i in range(1, 10):
        v = m.get(f'shot{i}')
        if not v:
            continue
        path, caption, credit, url = [x.strip() for x in (v.split('|') + ['', '', ''])[:4]]
        if not (STATIC / path.lstrip('/')).exists():
            warnings.append(f'{src}: нет файла скриншота {path}')
            continue
        if not credit:
            errors.append(f'{src}: у скриншота {path} не указан источник (третья часть через «|»)')
        if url and not url.startswith('https://'):
            errors.append(f'{src}: у скриншота {path} ссылка на первоисточник должна начинаться с https://')
        shots.append((path, caption, credit, url))
    # ролики автора: vidN: <id YouTube> | название | канал | ссылка на канал; обложка — /img/plaginy/<slug>/video-<id>.webp
    videos = []
    for i in range(1, 5):
        v = m.get(f'vid{i}')
        if not v:
            continue
        vid, title, channel, curl = [x.strip() for x in (v.split('|') + ['', '', ''])[:4]]
        if not re.fullmatch(r'[A-Za-z0-9_-]{11}', vid):
            warnings.append(f'{src}: vid{i} должно начинаться с id ролика YouTube из 11 символов, а не «{vid}»')
            continue
        if not channel:
            errors.append(f'{src}: у ролика {vid} не указан канал (третья часть через «|»)')
        poster = f'/img/plaginy/{p["slug"]}/video-{vid}.webp'
        videos.append((vid, title, channel, curl, poster if (STATIC / poster.lstrip('/')).exists() else ''))
    try:
        price_usd = float(m.get('price_usd')) if m.get('price_usd') else (0.0 if lic in ('free', 'donate') else None)
    except ValueError:
        price_usd = None
    links = [(label_, m[k].strip()) for k, label_ in PLUGIN_LINKS if (m.get(k) or '').strip()]
    for _, u in links:
        if FORBIDDEN.search(u):
            errors.append(f'{src}: запрещённая ссылка {u}')
    if not links:
        warnings.append(f'{src}: нет ни одной официальной ссылки (link_*)')
    name = m.get('name') or m.get('h1') or p['slug']
    return dict(name=name, author=m.get('author', ''), country=(m.get('country') or '').upper(), tasks=[t for t in m['tasks'] if t in TASKS],
                lic=lic, lic_label=LICENSES.get(lic, lic), lic_note=m.get('license_note', ''), price=m.get('price', ''),
                price_usd=price_usd, version=m.get('version', ''), rel=rel, rel_prec=prec, months=months,
                checked=checked, st=st, st_label=label, st_color=color, st_note=m.get('status_note', ''),
                su_min=su_min, su_max=su_max, su27=su27, su27_note=m.get('su2027_note', ''), os=m.get('os', ''),
                ru_ui=(m.get('ru_ui') or 'unknown').strip(), activity=m.get('author_activity', ''), icon=icon,
                icon_credit=m.get('icon_credit', ''), shots=shots, videos=videos, links=links, summary=m.get('summary', ''),
                cover_video=(m.get('cover') or '').strip() == 'video' and any(v[4] for v in videos),
                ru_author=(m.get('ru_author') or '').strip() == 'yes',
                requires=m.get('requires', ''), thin=p['words'] < PLUGIN_THIN_WORDS,
                old_check=(date.today() - checked).days > PLUGIN_FRESH_DAYS)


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
            if meta.get('kind') == 'plugin':
                kind = 'plugin'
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
        if not any(p['kind'] in ('article', 'plugin') and p['section'] == sec for p in pages.values()):
            del pages[url]
    for url in [u for u, p in pages.items() if p['kind'] == 'plugin']:
        pages[url]['plugin'] = plugin_info(pages[url])
    for url in [u for u, p in pages.items() if p['kind'] in ('article', 'plugin')]:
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
        if p['kind'] == 'plugin':
            if p['plugin']['thin']:
                warnings.append(f"{p['src']}: описание {p['words']} слов (< {PLUGIN_THIN_WORDS}) — карточка закрыта от индекса")
            if p['plugin']['old_check']:
                warnings.append(f"{p['src']}: живость проверялась {ru_date(p['plugin']['checked'])} — пора перепроверить")
        if p['kind'] in ('article', 'plugin'):
            try:  # «живость» текста: штампы, ритм, тире (правила docs/voice.md)
                sc, verdict, *_rest, tnotes = text_check.analyze(text_check.clean(p['body']))
                p['liveliness'] = sc
                if sc < 70:
                    warnings.append(f"{p['src']}: живость текста {sc}/100 ({verdict}): " + '; '.join(tnotes)[:200])
            except Exception as e:  # проверка не должна ломать сборку
                warnings.append(f"{p['src']}: проверка живости не выполнилась: {e}")
            if not p['meta']['sources']:
                warnings.append(f"{p['src']}: нет источников (sources)")
            if p['words'] < 400 and p['kind'] == 'article':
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


def page_html(pages, *, title, description, url, body, jsonld, active=None, og_type='website', robots=None, image=None,
              extra_css=''):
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
<style>{CSS}{extra_css}</style>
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
        if u in pages and u != p['url'] and pages[u]['kind'] in ('article', 'plugin'):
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


# ---------- каталог плагинов ----------

PLUGIN_CSS = """
:root{--y:#a2680f}
@media (prefers-color-scheme:dark){:root{--y:#e3a63f}}
.vh{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.pf{margin:22px 0 0}
.pf-q{display:block;width:100%;font:inherit;font-size:18px;padding:12px 14px 12px 44px;border:1.5px solid var(--hair);border-radius:8px;color:var(--ink);
background:var(--paper) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='20' height='20' fill='none' stroke='%23888' stroke-width='2'%3E%3Ccircle cx='8.5' cy='8.5' r='6'/%3E%3Cpath d='M13 13l5 5'/%3E%3C/svg%3E") no-repeat 14px 50%}
.pf-q:focus{outline:none;border-color:var(--b);box-shadow:0 0 0 3px rgba(47,99,201,.2)}
.pf-tasks{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0 0}
.chip{font:inherit;font-size:14px;line-height:1.2;padding:7px 11px;border:1.5px solid var(--hair);border-radius:4px;background:var(--paper);color:var(--ink);cursor:pointer}
.chip span{color:var(--muted);font-size:12px;margin-left:2px}
.chip:hover{border-color:var(--ink)}
.chip[aria-pressed=true]{background:var(--ink);border-color:var(--ink);color:var(--bg)}.chip[aria-pressed=true] span{color:inherit;opacity:.7}
.pf-more summary{display:none}
.pf-row{display:flex;flex-wrap:wrap;gap:10px 18px;align-items:center;margin:14px 0 0;font-size:14px;color:var(--muted)}
@media (max-width:720px){
.pf-tasks{flex-wrap:nowrap;overflow-x:auto;margin:12px -20px 0;padding:0 20px 4px;scrollbar-width:none}.pf-tasks::-webkit-scrollbar{display:none}
.chip{flex:none}.pf-q{font-size:17px}
.pf-more summary{display:list-item;margin:12px 0 0;font-size:14px;color:var(--b);cursor:pointer}
.pf-row{gap:10px 14px}.pf-row label{flex:1 1 140px;justify-content:space-between}.pf-row select{flex:1}}
.pf-row label{display:inline-flex;align-items:center;gap:6px}
.pf select{font:inherit;color:var(--ink);background:var(--paper);border:1.5px solid var(--hair);border-radius:4px;padding:5px 6px;max-width:100%}
.pf input[type=checkbox]{width:16px;height:16px;accent-color:var(--b)}
.pf-reset{font:inherit;font-size:14px;background:none;border:0;padding:0;color:var(--b);text-decoration:underline;cursor:pointer}
.chip:focus-visible,.pf select:focus-visible,.pf input:focus-visible,.pf-reset:focus-visible,.pl:focus-visible{outline:2px solid var(--b);outline-offset:3px}
.pf-n{margin:20px 0 0;font-size:14px;color:var(--muted)}
.pgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(228px,1fr));gap:30px 18px;margin:14px 0 36px}
.pl{display:block;color:var(--ink);text-decoration:none;border-radius:10px}.pl[hidden]{display:none}
.pl:hover{color:var(--ink)}.pl:hover b{color:var(--b)}
.th{position:relative;display:grid;place-items:center;aspect-ratio:16/9;border-radius:10px;overflow:hidden;background:var(--code)}
.th .shot{width:100%;height:100%;object-fit:cover}
.th .big{width:auto;height:46%;max-width:60%;object-fit:contain}
.th .mono{padding:0 12%;font-size:25px;line-height:1.08;font-weight:750;letter-spacing:-.02em;text-align:center;color:var(--ink);opacity:.82;overflow-wrap:anywhere}
.th .mono small{display:block;margin-top:8px;font-size:13px;font-weight:500;letter-spacing:0;color:var(--muted)}
.age{position:absolute;right:8px;bottom:8px;padding:2px 6px;border-radius:4px;background:rgba(18,19,22,.84);color:#fff;font-size:12px;font-weight:600;line-height:1.4}
.pi{display:grid;grid-template-columns:minmax(0,1fr);gap:10px;margin-top:10px}.pi.av-on{grid-template-columns:36px minmax(0,1fr)}
.av{width:36px;height:36px;border-radius:8px;background:var(--paper);border:1px solid var(--hair);object-fit:contain;padding:3px}
.pi b{display:block;font-size:16px;line-height:1.3;font-weight:650}
.pi .au{display:block;font-size:14px;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.pi .ln{display:flex;flex-wrap:wrap;gap:0 12px;font-size:13px;color:var(--muted);margin-top:2px}
.st{white-space:nowrap}.st::before{content:"";display:inline-block;width:8px;height:8px;border-radius:50%;background:currentColor;margin-right:6px;vertical-align:1px}
.st.g{color:var(--g)}.st.y{color:var(--y)}.st.r{color:var(--r)}.st.m{color:var(--muted)}
.pf-empty{padding:28px 0 36px;font-size:16px}
.ph{display:flex;gap:18px;align-items:center;margin:0 0 14px}.ph h1{margin:0 0 4px}
.ph-ic{flex:none;width:72px;height:72px;border-radius:14px;background:var(--paper);border:1px solid var(--hair);object-fit:contain;padding:8px}
.ph-a{margin:0;color:var(--muted)}
.facts{display:grid;grid-template-columns:max-content minmax(0,1fr);gap:7px 20px;margin:18px 0;padding:16px 18px;background:var(--paper);border:1px solid var(--hair);border-radius:10px;font-size:15px}
.facts dt{color:var(--muted)}.facts dd{margin:0}
.facts .tg a{display:inline-block;margin:0 6px 4px 0;padding:1px 8px;border:1px solid var(--hair);border-radius:4px;color:var(--ink);text-decoration:none;font-size:14px}
.facts .tg a:hover{border-color:var(--b);color:var(--b)}
@media (max-width:560px){.facts{grid-template-columns:minmax(0,1fr);gap:0}.facts dd{margin:0 0 10px}.ph-ic{width:56px;height:56px;padding:6px}}
.dlh{margin:0}.dl{display:flex;flex-wrap:wrap;gap:0 4px;margin:0 0 22px}.dl .btn{margin:6px 6px 0 0;font-size:15px;padding:8px 14px}
.dln{margin:-12px 0 22px;font-size:14px;color:var(--muted)}
.shots{display:grid;gap:18px;margin:8px 0 26px}.shots figure{margin:0}
.shots img{display:block;width:auto;max-width:100%;height:auto;border-radius:10px;border:1px solid var(--hair)}
.shots figcaption{font-size:14px;color:var(--muted);margin-top:6px}
.pfig,.pvid{margin:22px 0 26px}.pfig.top{margin:6px 0 20px}
.pfig img{display:block;width:auto;max-width:100%;height:auto;margin:0 auto;border-radius:10px;border:1px solid var(--hair);background:var(--paper)}
.pfig.top img{max-height:520px;object-fit:contain}
.pfig figcaption,.pvid figcaption{font-size:14px;line-height:1.45;color:var(--muted);margin-top:7px}
.pfig figcaption a,.pvid figcaption a{color:inherit}
.pvid .yt{margin:0}.yt .poster{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.yt.has-poster button{background:linear-gradient(rgba(0,0,0,0) 35%,rgba(0,0,0,.72))}
.yt.has-poster b{text-shadow:0 1px 3px rgba(0,0,0,.6)}
.alive{margin:40px 0 26px;padding:18px 20px;background:var(--paper);border:1px solid var(--hair);border-left:4px solid var(--g);border-radius:10px}
.alive.y{border-left-color:var(--y)}.alive.r{border-left-color:var(--r)}.alive.m{border-left-color:var(--muted)}
.alive h2{margin:0;font-size:22px}.alive .chk{margin:2px 0 12px;font-size:14px;color:var(--muted)}
.alive .big{margin:0 0 12px;font-size:19px;font-weight:650}
.alive dl{display:grid;grid-template-columns:max-content minmax(0,1fr);gap:6px 20px;margin:0 0 12px;font-size:15px}
.alive dt{color:var(--muted)}.alive dd{margin:0}
@media (max-width:560px){.alive dl{grid-template-columns:minmax(0,1fr);gap:0}.alive dd{margin:0 0 8px}}
.alive .warn{color:var(--r);font-size:15px}.alive .fine{margin:0;font-size:14px;color:var(--muted)}
.pgrid.mini{grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:22px 16px;margin:10px 0 28px}
@media (max-width:560px){
.pgrid,.pgrid.mini{grid-template-columns:repeat(2,minmax(0,1fr));gap:22px 12px}
.th .mono{padding:0 8%;font-size:17px}.th .mono small{margin-top:4px;font-size:11px}
.age{right:5px;bottom:5px;padding:1px 5px;font-size:11px}
.pi{margin-top:8px}.pi.av-on{grid-template-columns:28px minmax(0,1fr);gap:8px}.av{width:28px;height:28px;border-radius:6px;padding:2px}
.pi b{font-size:15px}.pi .au{font-size:13px}.pi .ln{flex-direction:column;font-size:12.5px}}
"""

CATALOG_JS = """<script>
(function(){
var g=document.getElementById('pgrid'),f=document.getElementById('pf');if(!g||!f||!window.URLSearchParams)return;f.hidden=false;
var tiles=[].slice.call(g.querySelectorAll('.pl')),total=tiles.length,q=document.getElementById('pf-q'),n=document.getElementById('pf-n'),
empty=document.getElementById('pf-empty'),chips=[].slice.call(f.querySelectorAll('.chip')),$=function(i){return document.getElementById(i)},
lic=$('pf-lic'),st=$('pf-st'),su=$('pf-su'),ru=$('pf-ru'),rus=$('pf-rus'),sort=$('pf-sort'),
LIC={free:['free','donate'],base:['free','donate','freemium'],paid:['paid','trial'],trial:['trial']};
function norm(s){return(s||'').toLowerCase().replace(/ё/g,'е').replace(/[^0-9a-zа-я²³]+/g,' ')}
function stem(x){var y=x.replace(/(ами|ями|ого|его|ому|ему|ыми|ими|ах|ях|ов|ев|ей|ой|ий|ый|ая|яя|ое|ее|ые|ие|ую|юю|ам|ям|ом|ем|а|я|о|е|ы|и|у|ю|ь)$/,'');return y.length>=4?y:x}
function ok(t,w,on){var d=t.dataset,i;
if(on.length&&!on.some(function(x){return(' '+d.tasks+' ').indexOf(' '+x+' ')>=0}))return false;
if(lic.value&&LIC[lic.value].indexOf(d.lic)<0)return false;
if(st.value&&(st.value==='dead'?(d.st!=='abandoned'&&d.st!=='discontinued'):d.st!==st.value))return false;
if(su.value&&(su.value==='2027'?(d.su27!=='yes'&&d.su27!=='partial'):(+d.sumax||0)<+su.value))return false;
if(ru.checked&&d.ru!=='yes')return false;if(rus.checked&&d.rua!=='1')return false;
for(i=0;i<w.length;i++)if(d.q.indexOf(w[i].length<4?' '+w[i]:w[i])<0)return false;return true}
function nm(a,b){return a.dataset.name.localeCompare(b.dataset.name,'ru',{sensitivity:'base'})}
var RANK={free:0,donate:0,freemium:1,trial:2,paid:3};function pr(t){var r=RANK[t.dataset.lic];return r===undefined?9:r}
var CMP={az:nm,za:function(a,b){return nm(b,a)},fresh:function(a,b){return(b.dataset.rel||'').localeCompare(a.dataset.rel||'')||nm(a,b)},
price:function(a,b){return pr(a)-pr(b)||nm(a,b)}};
function apply(){var w=norm(q.value).split(/\\s+/).filter(Boolean).map(stem),on=chips.filter(function(c){return c.getAttribute('aria-pressed')==='true'}).map(function(c){return c.dataset.t}),k=0,p=new URLSearchParams(),s;
tiles.slice().sort(CMP[sort.value]||nm).forEach(function(t){var v=ok(t,w,on);t.hidden=!v;if(v)k++;g.appendChild(t)});
n.textContent=k===total?'Плагинов в каталоге: '+total:'Найдено: '+k+' из '+total;empty.hidden=k>0;
if(q.value.trim())p.set('q',q.value.trim());if(on.length)p.set('t',on.join(','));
[['lic',lic],['st',st],['su',su]].forEach(function(x){if(x[1].value)p.set(x[0],x[1].value)});
if(ru.checked)p.set('ru','1');if(rus.checked)p.set('rus','1');if(sort.value!=='az')p.set('sort',sort.value);
s=p.toString();try{history.replaceState(null,'',location.pathname+(s?'?'+s:'')+location.hash)}catch(e){}}
var u=new URLSearchParams(location.search),ts=(u.get('t')||'').split(',');q.value=u.get('q')||'';
chips.forEach(function(c){c.setAttribute('aria-pressed',ts.indexOf(c.dataset.t)>=0?'true':'false');
c.addEventListener('click',function(){c.setAttribute('aria-pressed',c.getAttribute('aria-pressed')==='true'?'false':'true');apply()})});
[['lic',lic],['st',st],['su',su],['sort',sort]].forEach(function(x){var v=u.get(x[0]);
if(v&&/^[a-z0-9-]+$/.test(v)&&x[1].querySelector('option[value="'+v+'"]'))x[1].value=v;x[1].addEventListener('change',apply)});
ru.checked=u.get('ru')==='1';rus.checked=u.get('rus')==='1';[ru,rus].forEach(function(c){c.addEventListener('change',apply)});
var more=$('pf-more');if(window.matchMedia('(min-width:721px)').matches||['lic','st','su','ru','rus','sort'].some(function(k){return u.get(k)}))more.open=true;
q.addEventListener('input',apply);
[].forEach.call(document.querySelectorAll('.pf-reset'),function(b){b.addEventListener('click',function(){q.value='';
chips.forEach(function(c){c.setAttribute('aria-pressed','false')});lic.value=st.value=su.value='';ru.checked=rus.checked=false;sort.value='az';apply();q.focus()})});
apply()})();
</script>"""


def plugin_search_blob(p):
    L, m = p['plugin'], p['meta']
    parts = [L['name'], p['slug'], L['author'], L['summary'], L['lic_label'], L['st_label'], L['os'], m.get('description', '')]
    parts += [TASKS[t] for t in L['tasks']] + m['keywords']
    # только слова через пробел: так короткий запрос («ии», «3d») ищется с начала слова, а не внутри «линии»
    return ' ' + re.sub(r'[^0-9a-zа-я²³]+', ' ', ' '.join(parts).lower().replace('ё', 'е')).strip() + ' '


def _sized(path):
    size = _img_size(STATIC / path.lstrip('/'))
    return f' width="{size[0]}" height="{size[1]}"' if size else ''


def plugin_cover(L):
    """Обложка плагина: первый кадр работы, иначе обложка ролика автора (`cover: video` — ролик первым)."""
    if L['shots'] and not L.get('cover_video'):
        return L['shots'][0][0]
    return next((v[4] for v in L['videos'] if v[4]), '')


def plugin_fig(L, shot, hero=False):
    """Кадр в тексте карточки: картинка и подпись с источником в скобках (ссылка на первоисточник)."""
    s, c, cr, url = shot
    load = ' fetchpriority="high" decoding="async"' if hero else ' loading="lazy" decoding="async"'
    src = f'<a href="{esc(url)}" rel="noopener" target="_blank">{esc(cr)}</a>' if url else esc(cr)
    cap = f'{esc(c)} ({src})' if c else f'Источник: {src}'
    return (f'<figure class="pfig{" top" if hero else ""}"><img src="{esc(s)}" alt="{esc(c or L["name"])}"{_sized(s)}{load}>'
            f'<figcaption>{cap}</figcaption></figure>')


def plugin_video(v):
    """Ролик автора: обложка своя (скачана), плеер YouTube грузится только по нажатию."""
    vid, title, channel, curl, poster = v
    img = f'<img class="poster" src="{esc(poster)}" alt=""{_sized(poster)} loading="lazy" decoding="async">' if poster else ''
    ch = f'<a href="{esc(curl)}" rel="noopener" target="_blank">{esc(channel)}</a>' if curl else esc(channel)
    return (f'<figure class="pvid"><div class="yt{" has-poster" if poster else ""}" data-id="{vid}">{img}'
            f'<button type="button" onclick="ytLoad(this.parentNode)"><span class="play" aria-hidden="true">▶</span>'
            f'<b>{esc(title or "Ролик автора")}</b><span>Загрузится с YouTube после нажатия</span></button></div>'
            f'<figcaption>Ролик канала {ch} на YouTube (<a href="https://www.youtube.com/watch?v={vid}" rel="noopener" '
            f'target="_blank">смотреть на YouTube</a>)</figcaption></figure>')


def interleave_media(html, media):
    """Медиа равномерно по тексту: после вступления и после каждого раздела h2 — по одному элементу, остаток в конце.
    Так на каждом экране прокрутки есть картинка или ролик."""
    if not media:
        return html
    parts = re.split(r'(?=<h2\b)', html)
    out = []
    for part in parts:
        out.append(part)
        if media and part.strip():
            out.append(media.pop(0))
    return ''.join(out) + ''.join(media)


def plugin_tile(p):
    """Плитка как у YouTube: превью — скриншот работы (или крупная иконка), плашка в углу — сколько прошло с выпуска,
    «аватар канала» — иконка плагина, под названием — автор, лицензия и статус живости."""
    L = p['plugin']
    data = {'name': L['name'], 'tasks': ' '.join(L['tasks']), 'lic': L['lic'], 'st': L['st'], 'sumax': L['su_max'] or '',
            'su27': L['su27'], 'ru': L['ru_ui'], 'rua': '1' if L['ru_author'] else '',
            'rel': L['rel'].isoformat() if L['rel'] else '', 'q': plugin_search_blob(p)}
    attrs = ' '.join(f'data-{k}="{esc(v)}"' for k, v in data.items())
    shot = plugin_cover(L)
    if shot:
        th = f'<img class="shot" src="{esc(shot)}" alt=""{_sized(shot)} loading="lazy" decoding="async">'
    elif L['icon']:
        th = f'<img class="big" src="{esc(L["icon"])}" alt=""{_sized(L["icon"])} loading="lazy" decoding="async">'
    else:  # значка с ясными правами пока нет: название крупно и главная задача — тоже «обложка»
        task = f'<small>{esc(TASKS[L["tasks"][0]])}</small>' if L['tasks'] else ''
        th = f'<span class="mono" aria-hidden="true">{esc(L["name"])}{task}</span>'
    age = ''
    if L['months'] is not None:
        tip = f'Последний выпуск: {fmt_partial(L["rel"], L["rel_prec"])}; проверено {ru_date(L["checked"])}'
        age = f'<span class="age" title="{esc(tip)}">{esc(age_text(L["months"], True))}</span>'
    av = (f'<img class="av" src="{esc(L["icon"])}" alt="" loading="lazy" decoding="async">'
          if shot and L['icon'] else '')
    return (f'<a class="pl" href="{p["url"]}" {attrs}><span class="th">{th}{age}</span>'
            f'<span class="pi{" av-on" if av else ""}">{av}<span><b>{esc(L["name"])}</b>'
            f'<span class="au">{esc(L["author"])}</span><span class="ln"><span>{esc(L["lic_label"])}</span>'
            f'<span class="st {L["st_color"]}">{esc(L["st_label"])}</span></span></span></span></a>')


def plugins_of(pages, section):
    return sorted([p for p in pages.values() if p['kind'] == 'plugin' and p['section'] == section],
                  key=lambda p: p['plugin']['name'].casefold())


def render_catalog(p, pages):
    """Хаб раздела с плагинами — каталог: поиск, фильтры и сортировка на клиенте (без внешних сервисов).
    Без JavaScript видна вся сетка по алфавиту; состояние фильтров живёт в адресе (?t=mebel&lic=free)."""
    m, sec = p['meta'], p['section']
    plugs = plugins_of(pages, sec)
    arts = articles_of(pages, sec)
    crumbs = [('Главная', '/'), (hub_name(pages, sec), p['url'])]
    counts = {t: sum(1 for x in plugs if t in x['plugin']['tasks']) for t in TASKS}
    chips = ''.join(f'<button type="button" class="chip" data-t="{t}" aria-pressed="false">{esc(lbl)} <span>{counts[t]}</span></button>'
                    for t, lbl in TASKS.items() if counts[t])
    lead = esc((m.get('lead') or '').replace('{n}', str(len(plugs))))
    filters = f"""<div class="pf" id="pf" hidden>
<label class="vh" for="pf-q">Поиск по каталогу</label>
<input class="pf-q" id="pf-q" type="search" autocomplete="off" placeholder="Название, автор или задача: раскрой, крыша, скругление">
<div class="pf-tasks" role="group" aria-label="Задачи">{chips}</div>
<details class="pf-more" id="pf-more"><summary>Лицензия, живость, версия SketchUp, порядок</summary>
<div class="pf-row">
<label>Лицензия <select id="pf-lic"><option value="">любая</option><option value="free">бесплатные</option><option value="base">есть бесплатная версия</option><option value="trial">с пробным периодом</option><option value="paid">платные</option></select></label>
<label>Живость <select id="pf-st"><option value="">любая</option><option value="alive">живые</option><option value="stale">обновлялись давно</option><option value="dead">заброшенные</option></select></label>
<label>SketchUp <select id="pf-su"><option value="">любой</option><option value="2027">работает в 2027</option><option value="2026">2026 и новее</option><option value="2025">2025 и новее</option></select></label>
<label><input type="checkbox" id="pf-ru"> русский интерфейс</label>
<label><input type="checkbox" id="pf-rus"> русскоязычные авторы</label>
<label>Порядок <select id="pf-sort"><option value="az">А–Я</option><option value="za">Я–А</option><option value="fresh">недавно обновлённые</option><option value="price">сначала бесплатные</option></select></label>
<button type="button" class="pf-reset">Сбросить</button>
</div></details></div>"""
    checked = max([x['plugin']['checked'] for x in plugs], default=p['updated'])
    body = (f'{crumbs_html(crumbs)}<h1>{esc(m.get("h1") or m["title"])}</h1>'
            + (f'<p class="lead">{lead}</p>' if lead else '')
            + filters
            + f'<p class="pf-n" id="pf-n" aria-live="polite">Плагинов в каталоге: {len(plugs)}. Последняя проверка — {ru_date(checked)}</p>'
            + f'<div class="pgrid" id="pgrid">{"".join(plugin_tile(x) for x in plugs)}</div>'
            + '<div class="pf-empty" id="pf-empty" hidden><p>Ничего не нашлось. Уберите часть фильтров или поищите '
              'по-английски: многие плагины так и называются.</p><button type="button" class="pf-reset">Сбросить фильтры</button></div>'
            + (f'<h2>Статьи о плагинах</h2><div class="cards">{"".join(card(a) for a in arts)}</div>' if arts else '')
            + f'<article class="content">{p["html"]}</article>' + CATALOG_JS)
    jsonld = [ld_crumbs(crumbs), {
        '@context': 'https://schema.org', '@type': 'CollectionPage', 'name': m.get('h1') or m['title'],
        'description': m.get('description', ''), 'url': BASE + p['url'], 'inLanguage': 'ru',
        'hasPart': [{'@type': 'SoftwareApplication', 'name': x['plugin']['name'], 'url': BASE + x['url']} for x in plugs]
        + [{'@type': 'Article', 'headline': a['meta'].get('h1') or a['meta']['title'], 'url': BASE + a['url']} for a in arts]}]
    return page_html(pages, title=m['title'], description=m.get('description', ''), url=p['url'], body=body,
                     jsonld=jsonld, active=sec, extra_css=PLUGIN_CSS)


RU_UI = {'yes': 'есть', 'partial': 'частично', 'no': 'нет', 'unknown': 'не проверяли'}


def alive_html(L):
    """Блок внизу карточки: насколько жив плагин на дату проверки."""
    rows = []
    when = fmt_partial(L['rel'], L['rel_prec'])
    if L['version'] or when:
        v = ' '.join(x for x in [L['version'] and f'версия {L["version"]}', when and f'от {when}' if L['rel_prec'] == 'd'
                                 else when and f'({when})'] if x)
        if L['months'] is not None:
            v += f', к дню проверки прошло {age_text(L["months"]).replace(" назад", "")}' if L['months'] >= 1 else ', вышла в этом месяце'
        rows.append(('Последний выпуск', esc(v)))
    note27 = f'. {esc(L["su27_note"])}' if L['su27_note'] else ''
    rows.append(('SketchUp 2027', esc(SU2027[L['su27']]) + note27))
    if L['su_min'] or L['su_max']:
        rows.append(('Версии SketchUp', esc(f'{L["su_min"] or "?"}–{L["su_max"] or "?"} (по данным автора)')))
    if L['activity']:
        rows.append(('Автор', esc(L['activity'])))
    if L['st_note']:
        rows.append(('Наш комментарий', esc(L['st_note'])))
    warn = ('<p class="warn">Проверке больше четырёх месяцев, данные могли устареть.</p>' if L['old_check'] else '')
    return (f'<section class="alive {L["st_color"]}" id="zhivost" aria-labelledby="zhivost-h">'
            f'<h2 id="zhivost-h">Насколько жив плагин</h2><p class="chk">Проверено {ru_date(L["checked"])}</p>'
            f'<p class="big"><span class="st {L["st_color"]}">{esc(L["st_label"])}</span></p>'
            f'<dl>{"".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in rows)}</dl>{warn}'
            f'<p class="fine">Статус ставим по дате последнего выпуска на день проверки: до года — «живой», от года до трёх '
            f'лет — «обновлялся давно», дольше — «заброшен». Если автор чинит плагин через общую библиотеку (так делает '
            f'Fredo6 с LibFredo6), считаем по ней и пишем об этом выше. Старый плагин бывает, что исправно работает, а '
            f'свежий ломается в новой версии SketchUp, поэтому про 2027 пишем отдельно. Видите данные новее — напишите в '
            f'<a href="{CFG["vk"]}" rel="noopener">группе ВКонтакте</a>, поправим.</p></section>')


def render_plugin(p, pages):
    m, L, sec = p['meta'], p['plugin'], p['section']
    h1 = m.get('h1') or L['name']
    crumbs = [('Главная', '/'), (hub_name(pages, sec), f'/{sec}/'), (L['name'], p['url'])]
    icon = (f'<img class="ph-ic" src="{esc(L["icon"])}" alt="Значок плагина {esc(L["name"])}" width="72" height="72">'
            if L['icon'] else '')
    where = {'RU': 'Россия', 'KZ': 'Казахстан', 'BY': 'Беларусь', 'UA': 'Украина', 'UZ': 'Узбекистан'}
    author = esc(L['author']) + (f' · {where.get(L["country"], "русскоязычный автор")}' if L['ru_author'] else '')
    head = f'<div class="ph">{icon}<div><h1>{esc(h1)}</h1><p class="ph-a">{author}</p></div></div>'
    facts = []
    if L['summary']:
        facts.append(('Что делает', esc(L['summary'])))
    facts.append(('Лицензия', esc(L['lic_label']) + (f' ({esc(L["lic_note"])})' if L['lic_note'] else '')))
    if L['price']:
        facts.append(('Цена', esc(L['price']) + f' <small>(на {L["checked"].strftime("%d.%m.%Y")})</small>'))
    if L['version']:
        when = fmt_partial(L['rel'], L['rel_prec'])
        facts.append(('Версия', esc(L['version'] + (f', {when}' if when else ''))))
    su = f'{L["su_min"] or "?"}–{L["su_max"] or "?"}' if (L['su_min'] or L['su_max']) else 'не указано'
    facts.append(('SketchUp', esc(f'{su}; в 2027: {SU2027[L["su27"]]}')))
    if L['os']:
        facts.append(('Система', esc(L['os'])))
    facts.append(('Русский интерфейс', RU_UI.get(L['ru_ui'], 'не проверяли')))
    if L['requires']:
        facts.append(('Нужно ещё', esc(L['requires'])))
    if L['tasks']:
        facts.append(('Задачи', '<span class="tg">' + ''.join(
            f'<a href="/{sec}/?t={t}">{esc(TASKS[t])}</a>' for t in L['tasks']) + '</span>'))
    facts.append(('Живость', f'<a href="#zhivost" class="st {L["st_color"]}">{esc(L["st_label"])}</a>'
                             f' <small>(проверено {L["checked"].strftime("%d.%m.%Y")})</small>'))
    facts_html = '<dl class="facts">' + ''.join(f'<dt>{k}</dt><dd>{v}</dd>' for k, v in facts) + '</dl>'
    dl = ''
    if L['links']:
        dl = ('<p class="dlh"><b>Где скачать официально:</b></p><div class="dl">' + ''.join(
            f'<a class="btn" href="{esc(u)}" rel="noopener" target="_blank">{esc(lbl)}</a>' for lbl, u in L['links']) + '</div>')
        if any(lbl == 'Extension Warehouse' for lbl, _ in L['links']):
            dl += f'<p class="dln">{EW_NOTE}</p>'
    # обложка — первый кадр над фактами; остальные кадры и ролики автора — через текст, по одному на раздел
    vids = [plugin_video(v) for v in L['videos']]
    if L.get('cover_video'):  # кадры скучные (окно, полоска) — сверху ролик с обложкой
        hero, rest = vids.pop(0), [plugin_fig(L, s) for s in L['shots']]
    else:
        hero = plugin_fig(L, L['shots'][0], hero=True) if L['shots'] else ''
        rest = [plugin_fig(L, s) for s in L['shots'][1:]]
    media = []
    while rest or vids:  # кадр, ролик, кадр…
        if rest:
            media.append(rest.pop(0))
        if vids:
            media.append(vids.pop(0))
    if not hero and media and L['videos'] and media[0].startswith('<figure class="pvid"'):
        hero, media = media[0], media[1:]
    body_html = interleave_media(p['html'], media)
    icon_credit = (f'<p class="sources">Значок плагина: {esc(L["icon_credit"])}</p>' if L['icon'] and L['icon_credit'] else '')
    # похожие: общие задачи, сначала живые
    sim = [x for x in plugins_of(pages, sec) if x is not p and set(x['plugin']['tasks']) & set(L['tasks'])]
    sim.sort(key=lambda x: (-len(set(x['plugin']['tasks']) & set(L['tasks'])), x['plugin']['st'] != 'alive', x['plugin']['name'].casefold()))
    sim_html = (f'<h2>Похожие плагины</h2><div class="pgrid mini">{"".join(plugin_tile(x) for x in sim[:4])}</div>' if sim else '')
    toc = ''
    if len(p['toc']) >= 3:
        toc = '<div class="box"><div class="t">Содержание</div><ol>' + ''.join(
            f'<li><a href="#{i}">{esc(n)}</a></li>' for i, n in p['toc']) + '<li><a href="#zhivost">Насколько жив плагин</a></li></ol></div>'
    arts = [a for a in articles_of(pages, sec)][:4]
    side = toc + ('<div class="box"><div class="t">Статьи о плагинах</div><ul>' + ''.join(
        f'<li><a href="{a["url"]}">{esc(a["meta"].get("h1") or a["meta"]["title"])}</a></li>' for a in arts) + '</ul></div>' if arts else '')
    side += f'<div class="box"><div class="t">Весь каталог</div><p style="margin:0"><a href="/{sec}/">Все плагины с поиском и фильтрами</a></p></div>'
    sources = ''
    if m['sources']:
        sources = '<div class="sources"><b>Источники:</b> ' + ', '.join(
            f'<a href="{esc(s)}" rel="noopener" target="_blank">{esc(re.sub(r"^https?://", "", s).rstrip("/"))}</a>'
            for s in m['sources']) + '</div>'
    video_html = video_block(m, warnings, p['src'])
    body = (f'{crumbs_html(crumbs)}<div class="layout"><article class="content">{head}{hero}{facts_html}{dl}{video_html}'
            f'{body_html}{alive_html(L)}{sim_html}{sources}{icon_credit}</article><aside class="side">{side}</aside></div>')
    app = {'@context': 'https://schema.org', '@type': 'SoftwareApplication', 'name': L['name'],
           'applicationCategory': 'DesignApplication', 'applicationSubCategory': 'Плагин для SketchUp',
           'operatingSystem': L['os'] or 'Windows, macOS', 'url': BASE + p['url'], 'inLanguage': 'ru',
           'description': m.get('description', ''), 'dateModified': L['checked'].isoformat()}
    if L['version']:
        app['softwareVersion'] = L['version']
    if L['author']:
        app['author'] = {'@type': 'Organization', 'name': L['author']}
    if L['icon']:
        app['image'] = BASE + L['icon']
    if L['lic'] in ('free', 'donate'):
        app['offers'] = {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'}
    cover = m.get('cover', '')
    image = plugin_cover(L) or (cover if cover and (STATIC / cover.lstrip('/')).exists() else None)
    return page_html(pages, title=m.get('title') or f'{L["name"]} — плагин для SketchUp', description=m.get('description', ''),
                     url=p['url'], body=body, jsonld=[ld_crumbs(crumbs), app], active=sec, og_type='article',
                     robots='noindex, follow' if L['thin'] else None, image=image, extra_css=PLUGIN_CSS)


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
        if p['kind'] == 'plugin' and p['plugin']['thin']:
            continue  # недописанная карточка закрыта noindex — в sitemap не нужна
        if p['kind'] == 'hub':
            upd = max([upd] + [a['updated'] for a in pages.values()
                               if a['kind'] in ('article', 'plugin') and a['section'] == p['section']])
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


PORTABLE = '--portable' in sys.argv  # превью из папки без сервера (file://): ссылки /a/b/ -> ../a/b/index.html


def _portable(path, text):
    up = '../' * (len(path.relative_to(OUT).parts) - 1) or './'

    def fix(m):
        url, frag = (m.group(2).split('#', 1) + [''])[:2]
        url, query = (url.split('?', 1) + [''])[:2]
        if url.endswith('/'):
            url += 'index.html'
        return f'{m.group(1)}="{up}{url.lstrip("/")}' + (f'?{query}' if query else '') + (f'#{frag}' if frag else '') + '"'
    return re.sub(r'\b(href|src)="(/(?!/)[^"]*)"', fix, text)


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    if PORTABLE and path.suffix == '.html':
        text = _portable(path, text)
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
        fn = {'article': render_article, 'hub': render_hub, 'page': render_page, 'plugin': render_plugin}[p['kind']]
        if p['kind'] == 'hub' and plugins_of(pages, p['section']):
            fn = render_catalog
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
    print(f"страниц: {len(pages) + 1} (статей {kinds.get('article', 0)}, плагинов {kinds.get('plugin', 0)}, "
          f"разделов {kinds.get('hub', 0)}, страниц {kinds.get('page', 0)}, главная 1)"
          f"{' + черновики' if DRAFTS else ''} -> {OUT}")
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
