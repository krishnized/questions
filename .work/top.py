"""Build top.md: the questions people ask most often, each with every time it was asked and the answer in brief.
And faq/<id>.md, a page for each question: it holds only the question, the site cuts its rows out of top.md at every build.

    python3 .work/top.py        rewrite top.md and faq/ from the pages as they are now (Python 3.11+, nothing to install)
    python3 .work/top.py new    list rows of recordings added since the last review that a question's patterns catch, to judge
    python3 .work/top.py seen   record every recording now on the pages as reviewed (.work/faq/seen.txt), after judging

The questions are in .work/faq/questions.toml. A row sits under a question when .work/faq/judged.tsv says Y for that pair
(a reader decided it asks that question); a row the file does not list joins when it matches the question's patterns.
The answer line is never read. Quotes come from .work/quotes.json by reference: each was copied verbatim from vedabase.io/ru.
"""
import os, re, sys, json, tomllib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAQ = os.path.join(ROOT, '.work', 'faq')
# page, name shown under a row, whether it is a book: its rows lead every question (Srila Prabhupada's own answers) and are
# named by the book (the `# ` line above its chapters) and the chapter (what a heading says after its last comma). A missing page is skipped.
PAGES = [('prabhupada.md', 'Шрила Прабхупада', True), ('vrajendra.md', 'Враджендра Кумар', False),
         ('cccp.md', 'Чайтанья Чандра Чаран', False), ('sadhu.md', 'Бхактиведанта Садху Свами', False),
         ('bvg.md', 'Бхакти Вигьяна Госвами', False), ('sagara.md', 'Бхакти Расаяна Сагара Свами', False),
         ('madana.md', 'Мадана-мохан дас', False), ('dayavan.md', 'Даяван Свами', False),
         ('vatsala.md', 'Ватсала дас', False), ('radha.md', 'Радха Говинда дас', False), ('sarvagya.md', 'Сарвагья дас', False),
         ('lakshmi.md', 'Лакшми Нараяна', False), ('adi.md', 'Ади Пуруша дас', False), ('brijabasi.md', 'Бриджабаси дас', False)]
# A page joins when it is published: a question must not cite a page the site does not have
# what search engines and chats show under the page's name
DESC = 'Сто вопросов, которые слушатели чаще всего задают вайшнавским наставникам, и как на каждый отвечают разные наставники.'
MONTHS = 'января февраля марта апреля мая июня июля августа сентября октября ноября декабря'.split()

HEAD = re.compile(r'^## \[([^\]]+)\]\([^)]*\)(?: (\d{1,2}) ([а-я]+) (\d{4}))?')
ROW = re.compile(r'^(\* \[[^\]]+\]\(([^)]+)\))\s*(?:[—–−-]\s*)?(?:_[^_]+_:\s*)?(.*)$')
ANSWER = re.compile(r'^  _.+_$')
TAG = re.compile(r'\s*\[#([^\]]+)\]\(#[^)]+\)')


def plain(text):
    """The question as patterns see it: no tags, no link targets, lower case, е for ё, one kind of space."""
    text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', TAG.sub('', text))
    return re.sub(r'\s+', ' ', text).lower().replace('ё', 'е').strip()


def rows():
    """Every question row of every page, with its answer line. A numbered issue is named by its number, a book's chapter
    by the book and chapter, any other recording by its date; an undated section takes the date of the newer section above it.
    A row's key is its link without https://youtu.be/ (e.g. `uHdd1VuOEQo?t=3877s`)."""
    out = []
    for file, who, book in PAGES:
        path = os.path.join(ROOT, file)
        if not os.path.exists(path): continue
        when, unit, last, shelf = (0, 0, 0), None, None, None
        for line in open(path, encoding='utf-8'):
            line = line.rstrip('\n')
            head, row = HEAD.match(line), ROW.match(line)
            if line.startswith('# '): shelf = line[2:].strip()
            elif head:
                title, d, m, y = head.groups()
                if d: when = (int(y), MONTHS.index(m) + 1, int(d))
                unit = (f'«{shelf}», {title.rsplit(", ", 1)[-1]}' if book else title.lower() if re.fullmatch(r'Выпуск \d+', title)
                        else f'{d} {m} {y}' if d else title)
                last = None
            elif row and unit:
                last = {'first': book, 'when': when, 'src': f'{who}, {unit}', 'who': who, 'head': row.group(1),
                        'key': row.group(2).replace('https://youtu.be/', ''), 'text': row.group(3), 'q': plain(row.group(3)), 'answer': None}
                out.append(last)
            elif last and ANSWER.match(line): last['answer'] = line
            elif line.strip(): last = None
    return out


def load():
    """The questions with their patterns compiled, and the judged pairs. A bad pattern or an unknown id fails here."""
    qs = tomllib.load(open(os.path.join(FAQ, 'questions.toml'), 'rb'))['q']
    for q in qs:
        try:
            for f in ('any', 'all', 'not', 'wide'): q[f] = [re.compile(p) for p in q.get(f, [])]
        except re.error as e: sys.exit(f'questions.toml: {q["id"]}: {e}')
    ids = {q['id'] for q in qs}
    if len(ids) != len(qs): sys.exit('questions.toml: an id is used twice')
    if taken := [i for i in ids if os.path.exists(os.path.join(ROOT, i + '.md'))]: sys.exit(f'questions.toml: a page has this address: {taken}')
    judged = {}
    for n, line in enumerate(open(os.path.join(FAQ, 'judged.tsv'), encoding='utf-8'), 1):
        if not line.strip() or line.startswith('#'): continue
        q, k, v = line.rstrip('\n').split('\t')
        if q not in ids or v not in 'YN': sys.exit(f'judged.tsv:{n}: unknown question or verdict: {line.strip()}')
        judged[q, k] = v == 'Y'
    return qs, judged


def ruled(q, r):
    t = r['q']
    return any(p.search(t) for p in q['any']) and all(p.search(t) for p in q['all']) and not any(p.search(t) for p in q['not'])


def count(n, one='вопрос', few='вопроса', many='вопросов'):
    d, h = n % 10, n % 100
    return f'{n} {one if d == 1 and h != 11 else few if 2 <= d <= 4 and not 12 <= h <= 14 else many}'


def build(qs, judged, every):
    """Each question's rows, the book first, then newest recording first (the sort is stable: a recording keeps its order).
    Questions most asked first, by the count the page shows; of two asked equally often, the one put to more lecturers."""
    for q in qs:
        take = [r for r in every if judged.get((q['id'], r['key']), ruled(q, r))]
        q['rows'] = sorted(take, key=lambda r: (r['first'], r['when']), reverse=True)
    return sorted(qs, key=lambda q: (-len(q['rows']), -len({r['who'] for r in q['rows']})))


def page(qs):
    quotes = {x['ref']: x for v in json.load(open(os.path.join(ROOT, '.work', 'quotes.json'), encoding='utf-8')).values() for x in v}
    front, body = [], []
    for q in qs:
        front.append(f'  - {{ id: {q["id"]}, q: "{q["q"]}", n: "{count(len(q["rows"]))}" }}')
        body.append(f'## {q["q"]} {{#{q["id"]}}}\n')
        for ref in q.get('quotes', []):
            if ref not in quotes: sys.exit(f'questions.toml: {q["id"]}: no quote {ref!r} in .work/quotes.json')
            book, verse = ref.rsplit(' ', 1)
            body.append(f'> {quotes[ref]["text"]}\n>\n> {book} [{verse}]({quotes[ref]["url"]})\n')
        for r in q['rows']: body += [f'{r["head"]} — _{r["src"]}_: {r["text"]}'] + ([r['answer']] if r['answer'] else [])
        body.append('\n')
    return '\n'.join(['---', 'title: Частые вопросы', f'description: {DESC}', 'questions:', *front, '---', '', *body]).rstrip('\n') + '\n'


def stubs(qs):
    """faq/<id>.md for every question. A page whose question is gone is removed."""
    folder = os.path.join(ROOT, 'faq')
    os.makedirs(folder, exist_ok=True)
    for f in set(os.listdir(folder)) - {q['id'] + '.md' for q in qs}:
        if f.endswith('.md'): os.remove(os.path.join(folder, f))
    for q in qs: open(os.path.join(folder, q['id'] + '.md'), 'w', encoding='utf-8').write(f'---\ntitle: "{q["q"]}"\n---\n')


def recording(key):
    """The recording a row belongs to: a YouTube id, or a page's address without its #fragment."""
    return re.split(r'[?#]', key)[0]


def new(qs, judged, every):
    """Rows of recordings not yet reviewed (not in seen.txt) that a question's patterns or wide net catch and no one has judged,
    in the form a reader judges: append `id<TAB>key<TAB>Y|N` to judged.tsv, then run `seen`."""
    seen = set(open(os.path.join(FAQ, 'seen.txt'), encoding='utf-8').read().split())
    fresh = [r for r in every if recording(r['key']) not in seen]
    n = 0
    for q in qs:
        hit = [r for r in fresh if (q['id'], r['key']) not in judged and (ruled(q, r) or any(p.search(r['q']) for p in q['wide']))]
        if not hit: continue
        print(f'\n### {q["id"]} :: {q["q"]}\nDEFINITION: {q["means"]}')
        for r in hit: print(f'{r["key"]} | {TAG.sub("", r["text"])}')
        n += len(hit)
    print(f'\n{n} rows to judge', file=sys.stderr)


def main(args):
    every, (qs, judged) = rows(), load()
    if args == ['new']: return new(qs, judged, every)
    if args == ['seen']:
        seen = set(open(os.path.join(FAQ, 'seen.txt'), encoding='utf-8').read().split()) | {recording(r['key']) for r in every}
        return open(os.path.join(FAQ, 'seen.txt'), 'w', encoding='utf-8').write('\n'.join(sorted(seen)) + '\n')
    if args: sys.exit(__doc__)
    qs = build(qs, judged, every)
    open(os.path.join(ROOT, 'top.md'), 'w', encoding='utf-8').write(page(qs))
    stubs(qs)
    keys = {r['key'] for r in every}
    lost = sum(1 for q, k in judged if k not in keys)
    for q in qs: print(f'{len(q["rows"]):4d} {len({r["who"] for r in q["rows"]})}  {q["id"]:18} {q["q"]}')
    print(f'{len(qs)} questions, {len({r["key"] for q in qs for r in q["rows"]})} of {len(every)} rows'
          + (f'; {lost} judged keys no longer on the pages' if lost else ''))


if __name__ == '__main__': main(sys.argv[1:])
