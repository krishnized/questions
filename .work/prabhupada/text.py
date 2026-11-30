"""A chapter's text from its saved page: heading, date and paragraphs with their speaker, as the reader sees them.

usage: python3 -I text.py <src> [n...]   writes <src>/<n>.txt: line 1 "# title | date", then one paragraph per line,
       "12 Боб: …" where the book names the speaker, "13 (Бхактиведанта Свами) …" where the paragraph goes on his turn.
The page is ahakimov.com's chapter page, fetched once into <src>/<n>.html; the text is inside <section class="read-online">.
"""
import html, re, sys
from pathlib import Path

ME = 'Бхактиведанта Свами'  # how the book names him


def chapter(path):
    """(title, date, [(speaker, text)]): speaker as printed, or the previous one's for a paragraph that goes on a turn."""
    t = Path(path).read_text(encoding='utf-8')
    i = t.index('<section class="read-online">')
    s = t[i:t.index('</section>', i)]
    head = re.search(r'<h2[^>]*>(.*?)</h2>', s, re.S)
    title = clean(head.group(1))
    # "(28 февраля 1972 года, продолжение)", "(29 февраля, вечер)", "(Нью-Йорк, 4 июля 1972 года)"
    m = re.search(r'\(([^)]*)\)\s*$', title)
    d = re.search(r'(\d+ \w+)(?: (\d{4}))?', m.group(1)) if m else None
    date = ' '.join(x for x in d.groups() if x) if d else ''
    title = re.sub(r'\s*\([^)]*\)\s*$', '', title)
    paras, who = [], None
    for raw in re.findall(r'<p[^>]*>(.*?)</p>', s[head.end():], re.S):
        text = clean(raw)
        if not text:
            continue
        # The label is the bold name, then maybe a note in brackets, then a colon: «Гость (индиец):», «Боб (смеясь):»
        b = re.match(r'\s*<span class="f-w-b">(.*?)</span>', raw, re.S)
        name = b and clean(b.group(1)).rstrip(':').strip()
        k = name and re.match(re.escape(name) + r'\s*(\([^)]*\))?\s*:\s*', text)
        if k:
            who, text = name + (' ' + k.group(1) if k.group(1) else ''), text[k.end():]
        paras.append((who, text))
    return title, date, paras


def page_text(path):
    """Everything a reader's browser can search on the page: the body without scripts and styles."""
    t = Path(path).read_text(encoding='utf-8')
    t = re.sub(r'(?s)<(script|style|noscript)\b.*?</\1>', ' ', t)
    return clean(t[t.find('<body'):])


def clean(x):
    x = re.sub(r'<br\s*/?>', ' ', x)
    x = re.sub(r'<[^>]+>', ' ', x)
    x = re.sub(r'\s+', ' ', html.unescape(x).replace('\xa0', ' ')).strip()
    return re.sub(r'\s+([,.:;!?»)])', r'\1', re.sub(r'([«(])\s+', r'\1', x))


if __name__ == '__main__':
    src = Path(sys.argv[1])
    for n in sys.argv[2:] or sorted((p.stem for p in src.glob('*.html')), key=int):
        title, date, paras = chapter(src / f'{n}.html')
        out, prev = [f'# {title} | {date}'], None
        for i, (who, text) in enumerate(paras, 1):
            out.append(f'{i} {who}: {text}' if who != prev or who is None else f'{i} ({who}) {text}')
            prev = who
        (src / f'{n}.txt').write_text('\n'.join(out) + '\n', encoding='utf-8')
        print(n, title, '|', date, '|', len(paras), 'paragraphs', sum(len(p) for _, p in paras), 'chars')
