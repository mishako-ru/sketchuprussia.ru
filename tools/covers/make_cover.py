"""Обложки статей 1200×630: SVG-макет -> PNG через PhotoCraft на Media Studio (запасной вариант — Inkscape).

  python tools/covers/make_cover.py content/obuchenie/goryachie-klavishi.md [--style N] [--title "Короткий заголовок"]
  python tools/covers/make_cover.py --missing        # обложки для всех статей без поля cover
  python tools/covers/make_cover.py --svg-only ...   # только SVG (без рендера), для проверки

Разнообразие: мотив зависит от раздела, а палитра и композиция идут по кругу (state.json), поэтому две обложки подряд
не повторяются. Результат: static/covers/<раздел>-<slug>.png и поле `cover:` в шапке статьи.
Текст на обложке — короткий заголовок (cover_title из шапки или h1).
"""
import hashlib
import html
import json
import math
import re
import subprocess
import sys
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding='utf-8', errors='replace')
    except (AttributeError, ValueError):
        pass

ROOT = Path(__file__).resolve().parents[2]
CONTENT = ROOT / 'content'
COVERS = ROOT / 'static' / 'covers'
WORK = ROOT / 'tools' / 'covers' / '_work'
STATE = ROOT / 'tools' / 'covers' / 'state.json'
HOSTS = ['kaliningradpro-media-studio', 'kaliningradpro-media-studio-ts']
REMOTE_DIR = r'C:\media\sketchuprussia\out\covers'
PHOTOCRAFT = r'C:\media\tools\artcraft\photocraft\photocraft-cli.exe'
INKSCAPE = r'C:\Program Files\Inkscape\bin\inkscape.com'

W, H = 1200, 630
R, G, B = '#d6453d', '#3f9d4d', '#3b6fd6'
PALETTES = [  # фон, текст, вторичный, линия, грань светлая, грань тёмная, акцент
    dict(name='paper', bg='#f4f1ea', ink='#1d1f22', mute='#6b6f76', line='#1d1f22', f1='#fbfaf6', f2='#e6e0d4', acc=R),
    dict(name='night', bg='#1b1e23', ink='#f1efe9', mute='#a3a7ae', line='#f1efe9', f1='#2a2e35', f2='#22262c', acc='#ef6a61'),
    dict(name='blueprint', bg='#1e3a5f', ink='#ffffff', mute='#b9c9de', line='#ffffff', f1='#2a4a74', f2='#24426a', acc='#ffd166'),
    dict(name='red', bg='#c93d35', ink='#ffffff', mute='#ffd9d5', line='#ffffff', f1='#d65a52', f2='#b8362f', acc='#1d1f22'),
    dict(name='green', bg='#2f6f3e', ink='#ffffff', mute='#cfe8d4', line='#ffffff', f1='#3d8250', f2='#2a6337', acc='#ffd166'),
    dict(name='sand', bg='#e9dfcc', ink='#1d1f22', mute='#6b5f4f', line='#1d1f22', f1='#f7f1e6', f2='#d9cdb6', acc=B),
]
LAYOUTS = ['text-left', 'text-right', 'grid', 'band']
SECTION_LABEL = {
    'obuchenie': 'Обучение', 'plaginy': 'Плагины', 'mebel': 'Мебель', 'dom': 'Дом и участок',
    'vizualizaciya': 'Визуализация', 'chertezhi': 'Чертежи', 'avtomatizaciya': 'Автоматизация',
    'sketchup-2027': 'SketchUp 2027', 'sravneniya': 'Сравнения', 'voprosy': 'Вопросы и ответы',
}


# ---------- изометрия ----------

def iso(cx, cy, s):
    c, k = math.cos(math.radians(30)), math.sin(math.radians(30))
    return lambda x, y, z: (cx + (x - y) * c * s, cy + (x + y) * k * s - z * s)


def poly(pts, fill, line, sw=3):
    d = ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts)
    return f'<polygon points="{d}" fill="{fill}" stroke="{line}" stroke-width="{sw}" stroke-linejoin="round"/>'


def box(P, x, y, z, dx, dy, dz, pal, sw=3):
    """Видимые грани параллелепипеда: верх, левая (по y), правая (по x)."""
    top = [P(x, y, z + dz), P(x + dx, y, z + dz), P(x + dx, y + dy, z + dz), P(x, y + dy, z + dz)]
    left = [P(x, y + dy, z), P(x + dx, y + dy, z), P(x + dx, y + dy, z + dz), P(x, y + dy, z + dz)]
    right = [P(x + dx, y, z), P(x + dx, y + dy, z), P(x + dx, y + dy, z + dz), P(x + dx, y, z + dz)]
    return poly(left, pal['f1'], pal['line'], sw) + poly(right, pal['f2'], pal['line'], sw) + poly(top, pal['bg'] if pal['name'] == 'paper' else pal['f1'], pal['line'], sw)


def axes(P, n=2.2):
    o = P(0, 0, 0)
    out = ''
    for (x, y, z), col in (((n, 0, 0), R), ((0, n, 0), G), ((0, 0, n), B)):
        e = P(x, y, z)
        out += f'<line x1="{o[0]:.1f}" y1="{o[1]:.1f}" x2="{e[0]:.1f}" y2="{e[1]:.1f}" stroke="{col}" stroke-width="5" stroke-linecap="round"/>'
    return out


def line(P, a, b, col, sw=3, dash=None):
    p, q = P(*a), P(*b)
    d = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" stroke="{col}" stroke-width="{sw}" stroke-linecap="round"{d}/>'


def motif(section, cx, cy, s, pal):
    P = iso(cx, cy, s)
    L = pal['line']
    if section == 'mebel':  # тумба с ящиками
        out = box(P, 0, 0, 0, 1.6, 1.0, 1.4, pal)
        for z in (0.47, 0.94):
            out += line(P, (0, 1.0, z), (1.6, 1.0, z), L, 3)
        for z in (0.23, 0.70, 1.17):
            out += line(P, (0.65, 1.0, z), (0.95, 1.0, z), pal['acc'], 5)
        return out
    if section == 'dom':  # дом со скатной крышей
        out = box(P, 0, 0, 0, 1.6, 1.2, 1.0, pal)
        a, b, c, d = P(0, 0, 1.0), P(0, 1.2, 1.0), P(0, 0.6, 1.7), P(1.6, 0.6, 1.7)
        e, f = P(1.6, 0, 1.0), P(1.6, 1.2, 1.0)
        out += poly([b, f, d, c], pal['f1'], L) + poly([a, b, c], pal['f2'], L)
        out += line(P, (1.6, 0.4, 0.0), (1.6, 0.4, 0.55), pal['acc'], 4) + line(P, (1.6, 0.75, 0.0), (1.6, 0.75, 0.55), pal['acc'], 4)
        return out
    if section == 'chertezhi':  # лист с размерной линией
        sheet = [P(0, 0, 0), P(2.2, 0, 0), P(2.2, 1.6, 0), P(0, 1.6, 0)]
        out = poly(sheet, pal['f1'], L)
        out += box(P, 0.6, 0.45, 0, 0.9, 0.6, 0.6, pal, 2)
        out += line(P, (0.3, 1.35, 0), (1.9, 1.35, 0), pal['acc'], 3) + line(P, (0.3, 1.25, 0), (0.3, 1.45, 0), pal['acc'], 3)
        out += line(P, (1.9, 1.25, 0), (1.9, 1.45, 0), pal['acc'], 3)
        return out
    if section == 'plaginy':  # куб с «подключённым» модулем
        out = box(P, 0, 0, 0, 1.3, 1.3, 1.3, pal) + box(P, 0.35, 0.35, 1.3, 0.6, 0.6, 0.45, pal)
        out += line(P, (1.3, 0.65, 0.65), (2.0, 0.65, 0.65), pal['acc'], 6) + line(P, (0.65, 1.3, 0.65), (0.65, 2.0, 0.65), pal['acc'], 6)
        return out
    if section == 'vizualizaciya':  # куб и лучи света
        sun = P(-0.4, -0.4, 2.6)
        rays = ''.join(
            f'<line x1="{sun[0]:.1f}" y1="{sun[1]:.1f}" x2="{sun[0] + 60 * math.cos(a):.1f}" y2="{sun[1] + 60 * math.sin(a):.1f}" stroke="{pal["acc"]}" stroke-width="4" stroke-linecap="round"/>'
            for a in [i * math.pi / 4 for i in range(8)])
        return rays + f'<circle cx="{sun[0]:.1f}" cy="{sun[1]:.1f}" r="22" fill="{pal["acc"]}"/>' + box(P, 0, 0, 0, 1.4, 1.4, 1.4, pal)
    if section == 'avtomatizaciya':  # куб и скобки кода
        o = P(0.7, 0.7, 2.3)
        txt = f'<text x="{o[0]:.1f}" y="{o[1]:.1f}" text-anchor="middle" font-family="Consolas, monospace" font-size="{int(s * 0.9)}" font-weight="700" fill="{pal["acc"]}">&lt;/&gt;</text>'
        return box(P, 0, 0, 0, 1.4, 1.4, 1.4, pal) + txt
    if section == 'sravneniya':  # два объекта и vs
        out = box(P, 0, 0, 0, 1.0, 1.0, 1.0, pal) + box(P, 1.8, -0.6, 0, 1.0, 1.0, 1.4, pal)
        m = P(1.4, 0.2, 1.9)
        return out + f'<text x="{m[0]:.1f}" y="{m[1]:.1f}" text-anchor="middle" font-family="Segoe UI, Arial" font-size="{int(s * 0.7)}" font-weight="700" fill="{pal["acc"]}">vs</text>'
    if section == 'voprosy':  # куб и знак вопроса
        m = P(0.7, 0.7, 2.6)
        return box(P, 0, 0, 0, 1.4, 1.4, 1.4, pal) + f'<text x="{m[0]:.1f}" y="{m[1]:.1f}" text-anchor="middle" font-family="Segoe UI, Arial" font-size="{int(s * 1.4)}" font-weight="700" fill="{pal["acc"]}">?</text>'
    if section == 'sketchup-2027':  # куб на осях и бейдж 2027 (справа от синей оси, чтобы не касаться её)
        m = P(1.9, 0.1, 2.15)
        badge = f'<text x="{m[0]:.1f}" y="{m[1]:.1f}" text-anchor="middle" font-family="Segoe UI, Arial" font-size="{int(s * 0.75)}" font-weight="800" fill="{pal["acc"]}">2027</text>'
        return axes(P) + box(P, 0, 0, 0, 1.4, 1.4, 1.4, pal) + badge
    return axes(P) + box(P, 0, 0, 0, 1.4, 1.4, 1.4, pal)  # обучение и прочее


# ---------- текст ----------

def wrap(text, size, max_w):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if len(t) * size * 0.54 > max_w and cur:
            lines.append(cur)
            cur = w
        else:
            cur = t
    if cur:
        lines.append(cur)
    return lines


def text_block(title, label, x, y, max_w, pal, anchor='start', max_lines=4):
    for size in (68, 60, 54, 48, 42, 38):
        lines = wrap(title, size, max_w)
        if len(lines) <= max_lines:
            break
    out = (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Consolas, monospace" font-size="24" letter-spacing="3" '
           f'fill="{pal["mute"]}">{html.escape(label.upper())}</text>')
    ty = y + 36 + size
    for i, ln in enumerate(lines):
        out += (f'<text x="{x}" y="{ty + i * size * 1.12:.0f}" text-anchor="{anchor}" font-family="Segoe UI, Arial, sans-serif" '
                f'font-size="{size}" font-weight="700" fill="{pal["ink"]}">{html.escape(ln)}</text>')
    return out


def svg(title, section, style_idx):
    pal = PALETTES[style_idx % len(PALETTES)]
    layout = LAYOUTS[(style_idx // len(PALETTES)) % len(LAYOUTS)]
    label = SECTION_LABEL.get(section, 'SketchUp Russia')
    foot = (f'<text x="{{fx}}" y="585" text-anchor="{{fa}}" font-family="Segoe UI, Arial" font-size="24" fill="{pal["mute"]}">'
            f'<tspan font-weight="700" fill="{pal["ink"]}">SketchUp</tspan> Russia · sketchuprussia.ru</text>')
    body = ''
    if pal['name'] == 'blueprint' or layout == 'grid':
        grid_col = 'rgba(255,255,255,.08)' if pal['name'] in ('night', 'blueprint', 'red', 'green') else 'rgba(29,31,34,.06)'
        body += ''.join(f'<line x1="{x}" y1="0" x2="{x}" y2="{H}" stroke="{grid_col}"/>' for x in range(0, W, 40))
        body += ''.join(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="{grid_col}"/>' for y in range(0, H, 40))
    if layout == 'text-left':
        body += motif(section, 900, 330, 92, pal) + text_block(title, label, 80, 110, 640, pal)
        body += foot.format(fx=80, fa='start')
    elif layout == 'text-right':
        body += motif(section, 300, 330, 92, pal) + text_block(title, label, 560, 110, 580, pal)
        body += foot.format(fx=560, fa='start')
    elif layout == 'grid':
        body += motif(section, 960, 390, 70, pal) + text_block(title, label, 80, 100, 760, pal)
        body += foot.format(fx=80, fa='start')
    else:  # band: мотив сверху по центру, текст в 2 строки на плашке снизу
        body += motif(section, 560, 190, 62, pal)
        body += f'<rect x="0" y="330" width="{W}" height="300" fill="{pal["f2"]}" opacity=".55"/>'
        body += f'<rect x="0" y="330" width="{W}" height="6" fill="{pal["acc"]}"/>'
        body += text_block(title, label, 80, 382, 1040, pal, max_lines=2)
        body += foot.format(fx=80, fa='start')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            f'<rect width="{W}" height="{H}" fill="{pal["bg"]}"/>{body}</svg>'), f'{pal["name"]}/{layout}'


# ---------- рендер ----------

def pick_host():
    for h in HOSTS:
        r = subprocess.run(['ssh', '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=4', h, 'hostname'], capture_output=True,
                           timeout=15, stdin=subprocess.DEVNULL)
        if r.returncode == 0:
            return h
    raise SystemExit('Media Studio недоступна ни по локальной сети, ни по Tailscale')


def render(svg_files):
    host = pick_host()
    subprocess.run(['ssh', host, f"New-Item -ItemType Directory -Force '{REMOTE_DIR}' | Out-Null"], check=True,
                   capture_output=True)
    subprocess.run(['scp', '-q'] + [str(f) for f in svg_files] + [f'{host}:{REMOTE_DIR.replace(chr(92), "/")}/'], check=True)
    cmds = []
    for f in svg_files:
        src, dst = f'{REMOTE_DIR}\\{f.name}', f'{REMOTE_DIR}\\{f.stem}.png'
        cmds.append(f"& '{PHOTOCRAFT}' convert '{src}' '{dst}' 2>$null | Out-Null; "
                    f"if (-not (Test-Path '{dst}')) {{ & '{INKSCAPE}' '{src}' --export-type=png --export-filename='{dst}' 2>$null | Out-Null }}")
    subprocess.run(['ssh', host, '; '.join(cmds)], check=True, capture_output=True)
    COVERS.mkdir(parents=True, exist_ok=True)
    subprocess.run(['scp', '-q'] + [f'{host}:{REMOTE_DIR.replace(chr(92), "/")}/{f.stem}.png' for f in svg_files] + [str(COVERS)],
                   check=True)


def read_meta(path):
    text = path.read_text('utf-8-sig')
    m = re.match(r'^---\s*\n(.*?)\n---\s*\n', text.replace('\r\n', '\n'), re.S)
    meta = {}
    if m:
        for ln in m.group(1).split('\n'):
            if ':' in ln:
                k, v = ln.split(':', 1)
                meta[k.strip()] = v.strip()
    return meta


def set_cover(path, url):
    text = path.read_text('utf-8-sig').replace('\r\n', '\n')
    head, sep, rest = text[4:].partition('\n---\n')
    lines = [ln for ln in head.split('\n') if not ln.startswith('cover:')]
    lines.append(f'cover: {url}')
    path.write_text('---\n' + '\n'.join(lines) + '\n---\n' + rest, encoding='utf-8', newline='\n')


def main():
    args = sys.argv[1:]
    svg_only = '--svg-only' in args
    style = int(args[args.index('--style') + 1]) if '--style' in args else None
    title_override = args[args.index('--title') + 1] if '--title' in args else None
    if '--missing' in args:
        files = [p for p in sorted(CONTENT.rglob('*.md')) if p.parent != CONTENT and p.name != '_index.md'
                 and not read_meta(p).get('cover')]
    else:
        files = [Path(a) if Path(a).is_absolute() else ROOT / a for a in args if a.endswith('.md')]
    if not files:
        print('нечего делать')
        return
    state = json.loads(STATE.read_text('utf-8')) if STATE.exists() else {'next': 0}
    WORK.mkdir(parents=True, exist_ok=True)
    jobs = []
    for f in files:
        meta = read_meta(f)
        section, slug = f.parent.name, f.stem
        title = title_override or meta.get('cover_title') or meta.get('h1') or meta.get('title', slug)
        idx = style if style is not None else state['next']
        if style is None:
            state['next'] += 7  # шаг 7 при 24 сочетаниях обходит все палитры и композиции, не повторяя соседей
        code, name = svg(title, section, idx)
        out = WORK / f'{section}-{slug}.svg'
        out.write_text(code, encoding='utf-8')
        jobs.append((f, out, name))
    if not svg_only:
        render([j[1] for j in jobs])
        for f, out, name in jobs:
            set_cover(f, f'/covers/{out.stem}.png')
    STATE.write_text(json.dumps(state), encoding='utf-8')
    for f, out, name in jobs:
        print(f'{f.relative_to(ROOT)} -> {"SVG " + str(out) if svg_only else "/covers/" + out.stem + ".png"} ({name})')


if __name__ == '__main__':
    main()
