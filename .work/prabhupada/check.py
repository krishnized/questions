"""Proves the rows against the fetched book: every answer is his own words, every link lands on its question.

usage: python3 -I check.py <src> [rows-dir] [n...]
  <src>       the chapter pages fetched once (<n>.html, see text.py)
  rows-dir    default: rows/ beside this script
A row: {"n": 1, "p": 5, "who": "Боб", "start": "Кого можно назвать", "q": "…", "tags": [...], "a": "…" | null, "a_p": [6]}
  p      the paragraph (numbered as text.py numbers them) where the question is asked
  start  the first words of the question as printed: the link's text fragment
  a      his words, verbatim, «…» marking an omission; a_p the paragraphs it is taken from, all his, after p and before the next row
Prints every problem and `problems: N`.
"""
import json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from text import chapter, page_text  # noqa: E402

HERE = Path(__file__).parent
ME = {'Бхактиведанта Свами', 'Ирма Прабхупада'}  # the second is a typo in the site's markup (chapter 7, paragraph 74)
TYPOS = {'Шйамасудара': 'Шйамасундара'}  # a speaker label misprinted once; the row gives the book's spelling
base = lambda who: (who or '').split(' (')[0]  # «Бхактиведанта Свами (смеясь)», «Боб (смеясь)»: a stage direction, not another speaker
TAGS = set(re.findall(r'^- ([^:]+):', (HERE.parent / 'tags.md').read_text(encoding='utf-8'), re.M))


def fold(s):
    """Typographic variants that are the same text to a reader: quotes, dashes, ellipsis, ё, spaces."""
    s = s.replace('...', '…').replace('ё', 'е').replace('Ё', 'Е').replace('\xa0', ' ')
    s = re.sub(r'[«»„“”"‘’]', '"', s)
    s = re.sub(r'[—–‒]', '-', s)
    return re.sub(r'\s+', ' ', s).strip()


def pieces(a):
    """The answer split at its omissions, each a run of words that must be in the source as is."""
    return [x for x in (p.strip(' ,;:') for p in fold(a).split('…')) if re.search(r'\w', x)]


def check(src, rows_dir, only):
    book = json.loads((HERE / 'book.json').read_text(encoding='utf-8'))
    problems, notes, n_rows, n_ans = [], [], 0, 0
    for ch in book['chapters']:
        f = rows_dir / f"{ch['n']}.json"
        if only and str(ch['n']) not in only or not f.exists():
            continue
        title, date, paras = chapter(src / f"{ch['n']}.html")
        page = fold(page_text(src / f"{ch['n']}.html")).lower()
        if title != ch['title']:
            problems.append(f"{ch['n']}: title on the page is «{title}», book.json has «{ch['title']}»")
        rows = json.loads(f.read_text(encoding='utf-8'))['rows']
        n_rows += len(rows)
        for i, r in enumerate(rows):
            at = f"{ch['n']}.{r.get('n')}"
            bad = lambda m: problems.append(f'{at}: {m}')
            if r.get('n') != i + 1:
                bad(f'numbered {r.get("n")}, expected {i + 1}')
            p = r.get('p')
            if not isinstance(p, int) or not 1 <= p <= len(paras):
                bad(f'paragraph {p} is not in the chapter')
                continue
            who, text = paras[p - 1]
            if base(who) in ME:
                bad(f'paragraph {p} is his own turn, not a question put to him')
            if r.get('who') not in (TYPOS.get(who, who), base(who)):
                bad(f'asker «{r.get("who")}», the book prints «{who}» at paragraph {p}')
            nxt = rows[i + 1]['p'] if i + 1 < len(rows) and isinstance(rows[i + 1].get('p'), int) else len(paras) + 1
            if isinstance(nxt, int) and nxt <= p:
                bad(f'paragraph {p} is not before the next row\'s {nxt}')

            # The link: its words begin in this paragraph, and nowhere earlier on the page.
            # A question too short to be unique takes the words printed just before it as a prefix (the speaker's label)
            s, pre = fold(r.get('start') or ''), fold(r.get('prefix') or '')
            if not 1 <= len(s.split()) <= 10:
                bad(f'start «{s}» should be up to 10 words')
            if s not in fold(text):
                bad(f'start «{s}» is not in paragraph {p}')
            else:
                k = page.find(fold(text).lower())
                first = page.find(((pre + ' ' if pre else '') + s).lower()) + (len(pre) + 1 if pre else 0)
                if k < 0 or not k <= first < k + len(text):
                    bad(f'start «{s}» occurs on the page before paragraph {p}: the link would land there')

            q = r.get('q') or ''
            if not q:
                bad('no question')
            if '—' in q:
                bad('em-dash in the question')
            if len(q) > 300:
                bad(f'question is {len(q)} characters')
            elif len(q) > 220:
                notes.append(f'{at}: question is {len(q)} characters')
            if len(re.findall(r'[.?!…]+(?=\s|$)', q)) > 3:
                bad('question is more than three sentences')
            tags = r.get('tags') or []
            if not 1 <= len(tags) <= 3 or len(set(tags)) < len(tags) or set(tags) - TAGS:
                bad(f'tags {tags}: 1 to 3 from tags.md')

            a = r.get('a')
            if a is None:
                if r.get('a_p'):
                    bad('a_p without an answer')
                continue
            n_ans += 1
            if not a.strip() or a.strip()[0] in '«"' and a.strip()[-1] in '»"':
                bad('answer is empty or carries its own outer quotes')
            if len(a) > 280:
                bad(f'answer is {len(a)} characters')
            ap = r.get('a_p') or []
            if not ap or any(not isinstance(x, int) or not p < x < nxt or x > len(paras) for x in ap) or ap != sorted(set(ap)):
                bad(f'a_p {ap}: his paragraphs after {p} and before {nxt}, in order')
                continue
            if any(base(paras[x - 1][0]) not in ME for x in ap):
                bad(f'a_p {ap}: a paragraph that is not his ({", ".join(str(paras[x - 1][0]) for x in ap)})')
            hay, pos = ' ¶ '.join(fold(paras[x - 1][1]) for x in ap), 0
            for piece in pieces(a):
                k = hay.find(piece, pos)
                if k < 0:
                    bad(f'not in his words, in order: «{piece[:80]}»' + (' (it is there, out of order)' if piece in hay else ''))
                    break
                pos = k + len(piece)
    for n in notes:
        print('note', n)
    for m in problems:
        print(m)
    print(f'rows: {n_rows}, with an answer: {n_ans}')
    print(f'problems: {len(problems)}')
    return len(problems)


if __name__ == '__main__':
    a = sys.argv[1:]
    src = Path(a[0])
    rows_dir = Path(a[1]) if len(a) > 1 and not a[1].isdigit() else HERE / 'rows'
    only = [x for x in a[1:] if x.isdigit()]
    sys.exit(1 if check(src, rows_dir, only) else 0)
