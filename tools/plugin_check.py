"""Перепроверка «живости» плагинов каталога: content/plaginy/*.md с kind: plugin.

  python tools/plugin_check.py              проверить все карточки, изменения записать в файлы
  python tools/plugin_check.py --dry        только отчёт, файлы не трогать
  python tools/plugin_check.py opencutlist  проверить одну карточку (по имени файла)
  python tools/plugin_check.py --report docs/plugins/check.md   отчёт ещё и в файл
  python tools/plugin_check.py --discourse  включить и форум SketchUp (по умолчанию выключен, см. ниже)

Откуда берутся даты (поля в шапке карточки, можно несколько):
  check_github: owner/repo       GitHub Releases (последний выпуск, не черновик и не пре-релиз), иначе последний тег
  check_sketchucation: <tid>     тема автора на форуме SketchUcation (community.sketchucation.com, JSON NodeBB):
                                 последний пост автора темы и номер версии из заголовка
                                 (если в заголовке есть дата «29 Nov 26» — берётся она: авторы так помечают выпуск)
  check_discourse: <id>          тема автора на форуме SketchUp (forums.sketchup.com, JSON Discourse) — так же;
                                 запрашивается только с флагом --discourse
  check_url: <адрес>             любая страница + check_regex: <регулярка с группами (?P<version>…) и/или (?P<date>…)>

Что меняется в карточке: released и version — если нашёлся выпуск новее; checked — если хотя бы один источник
ответил. Статус (живой / давно / заброшен) считает сборщик по released на дату checked, поэтому скрипт его не пишет.
Ручной status: в шапке скрипт не трогает, а только сообщает о расхождении — решает человек.
Сайты под защитой от ботов (sketchucation.com, Extension Warehouse) скрипт не запрашивает: первый запрещает
автоматический сбор в robots.txt, второй закрыт для России.
"""
import json
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import date, datetime, timezone
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding='utf-8', errors='replace')
    except (AttributeError, ValueError):
        pass

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / 'content' / 'plaginy'
UA = 'sketchuprussia-plugin-check/1.0 (+https://sketchuprussia.ru/plaginy/)'
TODAY = date.today()
DRY = '--dry' in sys.argv
# Форум SketchUp: robots.txt чтение .json разрешает, но условия Trimble (Terms of Use, разд. 5) против роботов —
# поэтому только по явному флагу, решение за владельцем (docs/plugins/update-plan.md).
DISCOURSE = '--discourse' in sys.argv


def get_json(url, headers=None):
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': 'application/json', **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode('utf-8'))


def get_text(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode('utf-8', errors='replace')


def iso_day(s):
    """'2025-12-10T09:01:02Z' или миллисекунды NodeBB -> date."""
    if isinstance(s, (int, float)):
        return datetime.fromtimestamp(s / 1000, tz=timezone.utc).date()
    return date.fromisoformat(str(s)[:10])


VERSION_RE = re.compile(r'\bv(?:er(?:sion)?\.?)?\s*(\d+(?:\.\d+){1,3}[a-z]?)\b|\b(\d+\.\d+(?:\.\d+){0,2})\b', re.I)


STRICT_VERSION_RE = re.compile(r'\b(?:v|ver\.?|version|версия)\s*(\d+(?:\.\d+){1,3}[a-z]?)\b', re.I)


def version_in(text, strict=False):
    """Номер версии: в заголовке темы — любой «1.2.3», в тексте поста — только «v1.2» / «version 1.2»."""
    m = (STRICT_VERSION_RE if strict else VERSION_RE).search(text or '')
    return (m.group(1) if strict else (m.group(1) or m.group(2))) if m else ''


def vtuple(v):
    nums = re.findall(r'\d+', v or '')
    return tuple(int(x) for x in nums) if nums else None


# ---------- источники ----------

_GH = None


def gh_headers():
    """Токен GitHub (лимит 5000 запросов в час вместо 60): GITHUB_TOKEN из окружения или `gh auth token`."""
    global _GH
    if _GH is None:
        import os
        import subprocess
        tok = os.environ.get('GITHUB_TOKEN', '')
        if not tok:
            try:
                tok = subprocess.run(['gh', 'auth', 'token'], capture_output=True, text=True, timeout=15).stdout.strip()
            except (OSError, subprocess.SubprocessError):
                tok = ''
        _GH = {'Authorization': f'Bearer {tok}'} if tok else {}
    return _GH


def clean_tag(tag):
    """Номер версии из имени тега: v1.2, release_1.0.1, version-2.0 → 1.2, 1.0.1, 2.0."""
    return re.sub(r'^(?:release|version|ver|v)[-_ .]?(?=\d)', '', tag.strip(), flags=re.I)


def from_github(repo):
    hdr = gh_headers()
    try:
        rel = get_json(f'https://api.github.com/repos/{repo}/releases/latest', hdr)
        return dict(version=clean_tag(rel['tag_name']), released=iso_day(rel['published_at']),
                    source=rel['html_url'], note='GitHub, последний выпуск')
    except urllib.error.HTTPError as e:
        if e.code != 404:
            raise
    tags = get_json(f'https://api.github.com/repos/{repo}/tags?per_page=1', hdr)
    if not tags:
        raise ValueError('в репозитории нет ни выпусков, ни тегов')
    commit = get_json(tags[0]['commit']['url'], hdr)
    return dict(version=clean_tag(tags[0]['name']), released=iso_day(commit['commit']['committer']['date']),
                source=f'https://github.com/{repo}/tags', note='GitHub, последний тег')


def from_sketchucation(tid):
    t = get_json(f'https://community.sketchucation.com/api/topic/{int(tid)}')
    author = t.get('uid')
    posts = list(t.get('posts', []))
    pages = (t.get('pagination') or {}).get('pageCount') or 1
    if pages > 1:  # в длинной теме свежие посты автора — на последней странице
        posts += get_json(f'https://community.sketchucation.com/api/topic/{int(tid)}?page={pages}').get('posts', [])
    posts = [p for p in posts if p.get('uid') == author]
    last = max((p['timestamp'] for p in posts), default=t.get('timestamp'))
    title = t.get('title', '')
    ver = version_in(title)
    for p in sorted(posts, key=lambda p: p['timestamp'], reverse=True):
        ver = ver or version_in(re.sub(r'<[^>]+>', ' ', p.get('content', ''))[:600], strict=True)
    # авторы пишут дату выпуска в заголовке: «FredoBend - v1.7a - 29 Nov 26», «… - v1.2.7 - 14 Nov. 2026»
    released, note = title_date(title), 'SketchUcation, дата из заголовка темы'
    if not released:
        released, note = iso_day(last), 'SketchUcation, последний пост автора темы'
    return dict(version=ver, released=released, source=f'https://community.sketchucation.com/topic/{int(tid)}',
                note=note, activity=iso_day(t.get('lastposttime') or last))


MON = {m: i + 1 for i, m in enumerate(['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec'])}


def title_date(title):
    m = re.search(r'\b(\d{1,2})(?:st|nd|rd|th)?\s+([A-Za-z]{3})[a-z]*\.?,?\s+(\d{4}|\d{2})\b', title or '')
    if not m or m.group(2).lower() not in MON:
        return None
    y = int(m.group(3))
    try:
        return date(y + 2000 if y < 100 else y, MON[m.group(2).lower()], int(m.group(1)))
    except ValueError:
        return None


def from_discourse(tid):
    t = get_json(f'https://forums.sketchup.com/t/{int(tid)}.json')
    op = t['details']['created_by']['username']
    stream = list(t['post_stream']['posts'])
    last_n = t.get('highest_post_number') or 1
    if last_n > len(stream):  # длинная тема: подгрузить хвост
        stream += get_json(f'https://forums.sketchup.com/t/{int(tid)}/{last_n}.json')['post_stream']['posts']
    mine = [p for p in stream if p['username'] == op]
    last = max((p['created_at'] for p in mine), default=t['created_at'])
    ver = version_in(t.get('title', ''))
    for p in sorted(mine, key=lambda p: p['created_at'], reverse=True):
        ver = ver or version_in(re.sub(r'<[^>]+>', ' ', p.get('cooked', ''))[:600], strict=True)
    return dict(version=ver, released=iso_day(last), source=f'https://forums.sketchup.com/t/{int(tid)}',
                note='форум SketchUp, последний пост автора темы', activity=iso_day(t.get('last_posted_at') or last))


def from_url(url, rx):
    m = re.search(rx, get_text(url), re.S)
    if not m:
        raise ValueError('регулярка check_regex ничего не нашла — страница поменялась?')
    g = m.groupdict()
    released = None
    if g.get('date'):
        try:
            released = date.fromisoformat(g['date'])
        except ValueError:
            released = None
    return dict(version=(g.get('version') or '').strip(), released=released, source=url, note='страница автора')


# ---------- карточки ----------

def read_head(text):
    m = re.match(r'^(---\s*\n)(.*?)(\n---\s*\n)', text, re.S)
    if not m:
        return None, {}
    meta = {}
    for line in m.group(2).split('\n'):
        if ':' in line and not line.lstrip().startswith('#'):
            k, v = line.split(':', 1)
            meta[k.strip()] = v.strip()
    return m, meta


def set_fields(text, m, changes):
    head = m.group(2)
    for k, v in changes.items():
        if re.search(rf'^{re.escape(k)}:.*$', head, re.M):
            head = re.sub(rf'^{re.escape(k)}:.*$', f'{k}: {v}', head, count=1, flags=re.M)
        else:
            head += f'\n{k}: {v}'
    return text[:m.start(2)] + head + text[m.end(2):]


def check(path):
    text = path.read_text('utf-8-sig')
    m, meta = read_head(text)
    if not m or meta.get('kind') != 'plugin':
        return None
    jobs = []
    if meta.get('check_github'):
        jobs.append(('GitHub', lambda: from_github(meta['check_github'])))
    if meta.get('check_sketchucation'):
        jobs.append(('SketchUcation', lambda: from_sketchucation(meta['check_sketchucation'])))
    if meta.get('check_discourse') and DISCOURSE:
        jobs.append(('форум SketchUp', lambda: from_discourse(meta['check_discourse'])))
    if meta.get('check_url') and meta.get('check_regex'):
        jobs.append(('сайт', lambda: from_url(meta['check_url'], meta['check_regex'])))
    row = dict(slug=path.stem, name=meta.get('name', path.stem), old_v=meta.get('version', ''),
               old_r=meta.get('released', ''), found=[], errors=[], changes={}, manual=not jobs)
    for name, fn in jobs:
        try:
            row['found'].append(fn())
        except Exception as e:  # один упавший источник не должен ронять проверку остальных
            row['errors'].append(f'{name}: {e}')
        time.sleep(1)
    if not row['found']:
        return row
    best = max((f for f in row['found'] if f.get('released')), key=lambda f: f['released'], default=None)
    try:
        old = date.fromisoformat(meta.get('released', '')[:10]) if len(meta.get('released', '')) >= 10 else None
    except ValueError:
        old = None
    if best and (old is None or best['released'] > old):
        # форумная дата — последний пост автора, это ещё не обязательно выпуск: меняем, только если версия строго новее
        newer = vtuple(best['version']) and vtuple(meta.get('version')) and vtuple(best['version']) > vtuple(meta.get('version'))
        trusted = best['note'].startswith('GitHub') or best['note'] in ('страница автора', 'SketchUcation, дата из заголовка темы')
        if trusted or newer:
            row['changes']['released'] = best['released'].isoformat()
            if best['version']:
                row['changes']['version'] = best['version']
        else:
            row['activity'] = f"{best['note']}: {best['released'].isoformat()} (версия та же — проверьте вручную)"
    row['changes']['checked'] = TODAY.isoformat()
    row['source'] = best['source'] if best else row['found'][0]['source']
    if meta.get('status') and 'released' in row['changes']:
        row['errors'].append(f"в карточке ручной статус «{meta['status']}», а вышел новый выпуск — пересмотрите")
    if not DRY:
        path.write_text(set_fields(text, m, row['changes']), encoding='utf-8', newline='\n')
    return row


def main():
    only = [a for a in sys.argv[1:] if not a.startswith('--') and not a.endswith('.md')]
    report_to = None
    if '--report' in sys.argv:
        i = sys.argv.index('--report')
        report_to = Path(sys.argv[i + 1]) if i + 1 < len(sys.argv) else None
        only = [a for a in only if a != str(report_to)]
    rows = []
    for path in sorted(CATALOG.glob('*.md')):
        if path.name.startswith('_') or (only and path.stem not in only):
            continue
        r = check(path)
        if r:
            rows.append(r)
    upd = [r for r in rows if 'released' in r['changes']]
    lines = [f'# Проверка живости плагинов — {TODAY.isoformat()}', '',
             f'Карточек: {len(rows)}; новые выпуски: {len(upd)}; '
             f'без автоисточника (только ручная проверка): {sum(r["manual"] for r in rows)}; '
             f'с ошибками источников: {sum(bool(r["errors"]) for r in rows)}.' + (' Режим --dry: файлы не менялись.' if DRY else ''), '']
    if upd:
        lines += ['## Новые выпуски', ''] + [
            f'- {r["name"]}: {r["old_v"] or "?"} ({r["old_r"] or "?"}) → {r["changes"].get("version", r["old_v"])} '
            f'({r["changes"]["released"]}) — {r["source"]}' for r in upd] + ['']
    act = [r for r in rows if r.get('activity')]
    if act:
        lines += ['## Автор писал, но версия та же', ''] + [f'- {r["name"]}: {r["activity"]} — {r["source"]}' for r in act] + ['']
    err = [r for r in rows if r['errors']]
    if err:
        lines += ['## Ошибки и вопросы', ''] + [f'- {r["name"]}: ' + '; '.join(r['errors']) for r in err] + ['']
    man = [r for r in rows if r['manual']]
    if man:
        lines += ['## Проверять вручную (нет check_*)', '', ', '.join(r['name'] for r in man), '']
    out = '\n'.join(lines)
    print(out)
    if report_to:
        report_to.parent.mkdir(parents=True, exist_ok=True)
        report_to.write_text(out, encoding='utf-8')


if __name__ == '__main__':
    main()
