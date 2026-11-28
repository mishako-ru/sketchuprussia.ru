"""Проверка текста на «пластмассовость»: штампы ИИ, канцелярит, ровный ритм, перебор тире, эмодзи и списков.

  python -X utf8 tools/text_check.py файл.md [--section "Текст (ВК)"]   проверить файл (или раздел ## …)
  python -X utf8 tools/text_check.py - < текст                          проверить текст из stdin

Правила — docs/voice.md. Оценка 0–100: 80+ живой текст, 60–79 поправить, <60 переписать.
Это эвристика, а не детектор ИИ: финальная проверка — прочитать вслух.
"""
import re
import statistics
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

STAMPS = {
    'нейроканцелярит': [
        r'в современном мире', r'давайте разбер[её]м', r'важно отметить', r'стоит отметить', r'стоит подчеркнуть',
        r'не просто \w+, а', r'это не только', r'не только \w+(?: \w+)?, но и', r'погрузимся', r'откройте для себя',
        r'в этой статье мы', r'подводя итог', r'таким образом', r'в заключение', r'играет ключевую роль',
        r'давайте посмотрим', r'нельзя не отметить', r'как известно', r'на самом деле', r'в мире \w+',
        r'добро пожаловать в мир', r'позволяет (?:легко|быстро|эффективно)', r'открывает (?:новые )?возможности'],
    'пустые оценки': [
        r'(?<!Сделать )(?<!сделать )уникальн\w+', r'революционн\w+', r'незаменим\w+', r'идеально подход\w+', r'ключев\w+', r'мощн\w+ инструмент\w*',
        r'широки\w+ возможност\w+', r'максимально удобн\w+', r'настоящ\w+ прорыв\w*', r'потрясающ\w+', r'невероятн\w+',
        r'инновационн\w+', r'эффективн\w+ решени\w+', r'удобн\w+ и интуитивн\w+', r'кардинально'],
    'самопрезентация': [
        r'без воды', r'по делу', r'без маркетинга', r'коротко и по делу', r'полезн\w+ контент\w*', r'только самое важное',
        r'собрали главное', r'всё самое интересное'],
    'канцелярит': [
        r'\bявляется\b', r'\bявляются\b', r'осуществля\w+', r'\bданн(?:ый|ая|ое|ые|ого|ой|ом|ых)\b', r'в рамках',
        r'\bс целью\b', r'на сегодняшний день', r'производится', r'в целях', r'в связи с тем', r'вышеуказанн\w+',
        r'посредством', r'в случае необходимости'],
    'призывы-шаблоны': [r'подписывайтесь', r'ставьте лайк\w*', r'не забудьте', r'(?<![А-Яа-яЁё])жмите', r'переходите по ссылке'],
}
EMOJI = re.compile('[\U0001F300-\U0001FAFF☀-➿⭐✅❌]')


def get_text(args):
    if not args or args[0] == '-':
        return sys.stdin.read()
    text = Path(args[0]).read_text('utf-8')
    if '--section' in args:
        name = args[args.index('--section') + 1]
        m = re.search(rf'^## {re.escape(name)}\s*\n(.*?)(?=^## |\Z)', text, re.S | re.M)
        text = m.group(1) if m else ''
    text = re.sub(r'^---\n.*?\n---\n', '', text, flags=re.S)   # шапка статьи
    text = re.sub(r'```.*?```', '', text, flags=re.S)           # код
    text = re.sub(r'https?://\S+', '', text)                    # ссылки
    text = re.sub(r'<!--.*?-->', '', text, flags=re.S)          # ТЗ картинок и заметки — не текст для читателя
    return text


def clean(text):
    """Убрать шапку, код, ссылки и комментарии — оставить текст для читателя."""
    text = re.sub(r'^---\n.*?\n---\n', '', text.replace('\r\n', '\n'), flags=re.S)
    text = re.sub(r'```.*?```', '', text, flags=re.S)
    text = re.sub(r'https?://\S+', '', text)
    return re.sub(r'<!--.*?-->', '', text, flags=re.S)


def analyze(text):
    """Вернуть (оценка, вердикт, слов, предложений, замечания) для уже очищенного текста."""
    plain = re.sub(r'[#*_>`|]', ' ', text)
    words = re.findall(r'[A-Za-zА-Яа-яЁё0-9]+', plain)
    sents = [s for s in re.split(r'(?<=[.!?…])\s+|\n{2,}', plain) if len(re.findall(r'\w+', s)) >= 3]
    lens = [len(re.findall(r'\w+', s)) for s in sents]
    score, notes = 100, []

    hits = []
    for kind, pats in STAMPS.items():
        for p in pats:
            for m in re.finditer(p, text, re.I):
                hits.append((kind, m.group(0)))
    if hits:
        score -= min(40, 6 * len(hits))
        notes.append('Штампы: ' + '; '.join(f'«{h}» ({k})' for k, h in hits[:15]))

    n = max(1, len(words))
    dashes = text.count('—')
    dash_rate = dashes / n * 100
    if dash_rate > 2.5:
        score -= min(15, int((dash_rate - 2.5) * 4))
        notes.append(f'Длинных тире много: {dashes} на {n} слов ({dash_rate:.1f} на 100 слов) — у ИИ это частая примета.')

    if len(lens) >= 5:
        mean, sd = statistics.mean(lens), statistics.pstdev(lens)
        cv = sd / mean if mean else 0
        if cv < 0.38:
            score -= 12
            notes.append(f'Ровный ритм: предложения почти одной длины (среднее {mean:.0f} слов, разброс {cv:.2f}). '
                         'Добавьте короткие фразы.')
        if mean > 22:
            score -= 8
            notes.append(f'Длинные предложения: в среднем {mean:.0f} слов — режьте.')

    emo = len(EMOJI.findall(text))
    if emo > 3:
        score -= min(10, 2 * (emo - 3))
        notes.append(f'Эмодзи: {emo} — оставьте 1–2 по смыслу.')
    excl = text.count('!')
    if excl > 1:
        score -= min(10, 3 * (excl - 1))
        notes.append(f'Восклицательных знаков: {excl} — максимум один.')

    lines = [l.strip() for l in text.splitlines() if l.strip()]
    bullets = [l for l in lines if re.match(r'^([-•*]|\d+[.)])\s', l)]
    if lines and len(bullets) / len(lines) > 0.5 and len(bullets) > 6:
        score -= 8
        notes.append(f'Текст почти целиком из списков ({len(bullets)} из {len(lines)} строк) — превратите часть в живые фразы.')

    openers = {}
    for s in sents:
        w = re.findall(r'\w+', s.lower())[:1]
        if w:
            openers[w[0]] = openers.get(w[0], 0) + 1
    rep = [f'«{k}» ×{v}' for k, v in openers.items() if v >= 3 and k not in ('и', 'а', 'в', 'на')]
    if rep:
        score -= 5
        notes.append('Повторяются начала предложений: ' + ', '.join(rep))

    score = max(0, score)
    verdict = 'живой текст' if score >= 80 else 'поправить' if score >= 60 else 'переписать'
    return score, verdict, n, len(sents), notes


def main():
    score, verdict, n, ns, notes = analyze(get_text(sys.argv[1:]))
    print(f'Оценка: {score}/100 — {verdict}. Слов: {n}, предложений: {ns}.')
    for x in notes:
        print(' •', x)
    if not notes:
        print(' • Замечаний нет. Прочитайте вслух — если звучит как человек, публикуйте.')


if __name__ == '__main__':
    main()
