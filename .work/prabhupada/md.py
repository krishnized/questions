"""Writes prabhupada.md from book.json and rows/<n>.json. Never edit the page by hand: change the rows and run this.

usage: python3 -I md.py
A chapter with no question put to him (chapter 8, two letters) has no section.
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


def answer(a):
    """His words in «…»; quotes inside them become „…“. The source's long dash is written as the page's dash."""
    return '«' + a.replace('«', '„').replace('»', '“').replace('—', '–') + '»'


def row(r, url):
    who = f"_{r['who']}_: " if r.get('who') else ''
    tags = ' '.join(f'[#{t}](#{t})' for t in r['tags'])
    line = f"* [{r['n']}]({url}{frag(r['start'], r.get('prefix', ''))}) — {who}{r['q']} {tags}"
    return line + (f"\n  _{answer(r['a'])}_" if r.get('a') else '')


def main():
    book = json.loads((HERE / 'book.json').read_text(encoding='utf-8'))
    out = ['---', *book['front'], '---']
    n_rows = 0
    for ch in book['chapters']:
        f = HERE / 'rows' / f"{ch['n']}.json"
        rows = json.loads(f.read_text(encoding='utf-8'))['rows'] if f.exists() else []
        if not rows:
            continue
        n_rows += len(rows)
        date = f" {ch['date']}" if ch.get('date') else ''
        # the chapter first, so the sidebar tells one conversation from another; then the book
        out += ['', f"## [{ch['title'].replace('—', '–')}. «{book['short']}», глава {ch['n']}]({ch['url']}){date}", '']
        out += [row(r, ch['url']) for r in rows]
    PAGE.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print(f'{PAGE.name}: {sum(1 for x in out if x.startswith("## "))} chapters, {n_rows} rows')


if __name__ == '__main__':
    main()
