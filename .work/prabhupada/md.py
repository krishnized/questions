"""Writes prabhupada.md from book.json and rows/<book>/<n>.json. Never edit the page by hand: change the rows and run this.

usage: python3 -I md.py
Books in book.json's order, each under a `# ` line with its name, chapters in each book's order. A chapter with no question put to him (an essay, a lecture,
chapter 8 of the first book: two letters) has no section.
"""
import json
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).parent
PAGE = HERE.parent.parent / 'prabhupada.md'


def frag(start, prefix=''):
    """A text fragment (#:~:text=) that makes the browser scroll to these words; '-' , '&' and ',' are its syntax."""
    enc = lambda s: quote(s, safe='').replace('-', '%2D')
    return '#:~:text=' + (enc(prefix) + '-,' if prefix else '') + enc(start)


def dash(s):
    """The page's dash: the source's long dash, and the spaced hyphen some books type for it («Путешествие вглубь себя»)."""
    return s.replace('—', '–').replace(' - ', ' – ')


def answer(a):
    """His words in «…»; quotes inside them become „…“."""
    return '«' + dash(a.replace('«', '„').replace('»', '“')) + '»'


def row(r, url):
    who = f"_{r['who']}_: " if r.get('who') else ''
    tags = ' '.join(f'[#{t}](#{t})' for t in r['tags'])
    line = f"* [{r['n']}]({url}{frag(r['start'], r.get('prefix', ''))}) — {who}{dash(r['q'])} {tags}"
    return line + (f"\n  _{answer(r['a'])}_" if r.get('a') else '')


def head(bk, ch):
    """The chapter by its title, then the part as the book numbers it; the book is the `# ` line above its chapters.
    The FAQ (top.py) cites a row as «Book», глава N: the book from that line, the part from after the last ', ' here."""
    date = f" {ch['date']}" if ch.get('date') else ''
    return f"## [{dash(ch['title'])}, {bk['unit']} {ch['n']}]({ch['url']}){date}"


def rows_of(bk, ch):
    f = HERE / 'rows' / bk['id'] / f"{ch['n']}.json"
    return json.loads(f.read_text(encoding='utf-8'))['rows'] if f.exists() else []


def main():
    book = json.loads((HERE / 'book.json').read_text(encoding='utf-8'))
    out = ['---', *book['front'], '---']
    n_rows = 0
    for bk in book['books']:
        out += ['', f"# {bk['short']}"]              # the layout groups the sidebar by these
        for ch in bk['chapters']:
            rows = rows_of(bk, ch)
            if not rows:
                continue
            n_rows += len(rows)
            out += ['', head(bk, ch), '']
            out += [row(r, ch['url']) for r in rows]
    PAGE.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print(f'{PAGE.name}: {len(book["books"])} books, {sum(1 for x in out if x.startswith("## "))} sections, {n_rows} rows')


if __name__ == '__main__':
    main()
