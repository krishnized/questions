"""A chapter's text from its saved page: heading, date, paragraphs with their speaker, and the pieces it is made of.

usage: python3 -I text.py <src>/<book> [n...]   writes <src>/<book>/<n>.txt: line 1 "# title | date", then one paragraph
       per line: "12 Боб: …" where the book names the speaker, "13 (Шрила Прабхупада) …" where the paragraph goes on his
       turn, "14 _: …" where no one speaks (an essay, a lecture, the editor's note); "## heading" (unnumbered) where a piece
       or a topic of the chapter begins.
The page is ahakimov.com's chapter page, fetched once into <src>/<book>/<n>.html (bin/get2.js in the scratch folder);
the text is inside <section class="read-online">. A book's page may hold several pieces (an interview, a lecture, an
essay), each under its own heading: a speaker's turn never runs across a heading, and a paragraph set in italics (the
editor's introduction, a verse reference, a stage direction) is nobody's turn.
"""
import html, re, sys
from pathlib import Path


def chapter(path):
    """(title, date, paras, pieces): paras [(speaker, text)], the speaker as printed or the one whose turn goes on, None
    where no one speaks; pieces [(p, heading)], p the number of the piece's first paragraph."""
    t = Path(path).read_text(encoding='utf-8')
    i = t.index('<section class="read-online">')
    s = t[i:t.index('</section>', i)]
    # The page's <h1> names the chapter («Кришна — всепривлекающий», «Познание науки о душе. Глава первая»); inside the
    # text the same title may follow the book's title or the part's number («Глава первая»): the text begins after it
    h1 = re.search(r'<h1[^>]*>(.*?)</h1>', t, re.S)
    name = re.sub(r'\. Глава \w+$', '', clean(h1.group(1))) if h1 else None
    heads = list(re.finditer(r'<h([1-6])[^>]*>(.*?)</h\1>', s, re.S))
    bare = lambda h: re.sub(r'\s*\([^)]*\)\s*$', '', clean(h.group(2))).lower()
    head = next((h for h in heads if name and bare(h) == name.lower()), heads[0])
    title = clean(head.group(2))
    # "(28 февраля 1972 года, продолжение)", "(29 февраля, вечер)", "(Нью-Йорк, 4 июля 1972 года)"
    m = re.search(r'\(([^)]*)\)\s*$', title)
    title = name if name and bare(head) == name.lower() else re.sub(r'\s*\([^)]*\)\s*$', '', title)  # «Пребывают В Его Имени»
    body = s[head.end():]
    known = {x for x in (bold(r) for r in re.findall(r'<p[^>]*>(.*?)</p>', body, re.S)) if x}
    paras, pieces, who = [], [], None
    for x in re.finditer(r'<h([1-6])[^>]*>(.*?)</h\1>|<p([^>]*)>(.*?)</p>', body, re.S):
        if x.group(2) is not None:
            pieces.append((len(paras) + 1, clean(x.group(2))))
            who = None
            continue
        attrs, raw = x.group(3), x.group(4)
        text = clean(raw)
        if not text:
            continue
        if 'font-italic' in attrs or re.fullmatch(r'\s*<span class="font-italic">.*</span>\s*', raw, re.S):
            paras.append((None, text))
            continue
        # The label: a name, maybe a note in brackets, a colon («Гость (индиец):», «Боб (смеясь):»). The name is in bold,
        # or in plain type where the same name is in bold elsewhere on the page («Шрила Прабхупада: (Джону Леннону)…»)
        n = bold(raw) or next((k for k in known if text.startswith(k)), None)
        k = n and re.match(re.escape(n) + r'\s*(\([^)]*\))?\s*:\s*', text)
        if k:
            who, text = n + (' ' + k.group(1) if k.group(1) else ''), text[k.end():]
        paras.append((who, text))
    # The date as the book prints it: in the heading's brackets, or a walk's «Записано 18 апреля 1973 года в …»
    w = m.group(1) if m else next((x for _, x in paras[:3] if re.match(r'Записан', x)), '')
    d = re.search(r'(\d+ [а-я]+)(?: (\d{4}))?', w)
    date = ' '.join(x for x in d.groups() if x) if d else ''
    return title, date, paras, pieces


def bold(raw):
    """The speaker's name a paragraph opens with in bold, or None. A name is a few words: «Сначала мы должны рассмотреть
    вопрос:» in bold is his own sentence (Наука самоосознания, 5); «Ученик(читает»: the bracket closes outside the bold."""
    b = re.match(r'\s*<span class="f-w-b">(.*?)</span>', raw, re.S)
    n = b and clean(b.group(1)).rstrip(':').split('(')[0].strip()
    return n if n and len(n.split()) <= 4 else None


def piece(pieces, p):
    """The index of the piece paragraph p belongs to (-1 before the first heading)."""
    return sum(1 for k, _ in pieces if k <= p) - 1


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


def order(n):
    return (0, int(n), '') if n.isdigit() else (1, 0, n)


if __name__ == '__main__':
    src = Path(sys.argv[1])
    for n in sys.argv[2:] or sorted((p.stem for p in src.glob('*.html')), key=order):
        title, date, paras, pieces = chapter(src / f'{n}.html')
        out, prev, at = [f'# {title} | {date}'], None, dict(pieces)
        for i, (who, text) in enumerate(paras, 1):
            if i in at:
                out.append(f'## {at[i]}')
            out.append(f'{i} _: {text}' if who is None else f'{i} {who}: {text}' if who != prev or i in at else f'{i} ({who}) {text}')
            prev = who
        (src / f'{n}.txt').write_text('\n'.join(out) + '\n', encoding='utf-8')
        print(n, title, '|', date, '|', len(paras), 'paragraphs', len(pieces), 'headings', sum(len(p) for _, p in paras), 'chars')
