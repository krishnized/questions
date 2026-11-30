"""Headings and dates of radha's recordings. Run from the repo root with S exported.
  hd.py test [REGEX]   heading() of lec.py (via ast, as sagara's hdtest.py) under lecturer.json over every long title
  hd.py                after every `lec.py plan radha`: sets date/iso from title dates heading() cannot read
                       («2023 11 04», «10-09-2022»); lecturer.json's strip removes them from the heading
  hd.py --reset        after a change to strip: drops the cached headings of recordings not yet scouted (then plan, then hd.py)"""
import ast, json, os, re, sys
R = '/Users/div/projects/@krishnized/questions'; S = os.environ['S']
MON = 'января февраля марта апреля мая июня июля августа сентября октября ноября декабря'.split()
RX = [(r'\b(\d{4}) (\d{2}) (\d{2})\b', 'ymd'), (r'\b(\d{2})-(\d{2})-(\d{4})\b', 'dmy')]


def when(t):
    for rx, kind in RX:
        if m := re.search(rx, t):
            y, mo, d = (int(m[1]), int(m[2]), int(m[3])) if kind == 'ymd' else (int(m[3]), int(m[2]), int(m[1]))
            return f'{d} {MON[mo - 1]} {y}', f'{y:04d}-{mo:02d}-{d:02d}'
    return None, None


if sys.argv[1:2] == ['test']:
    src = open(f'{R}/.work/lectures/lec.py', encoding='utf-8').read(); g = {'re': re}
    for n in ast.parse(src).body:
        if isinstance(n, ast.Assign) and any(getattr(t, 'id', '') in ('MON', 'MNOM') for t in n.targets): exec(ast.get_source_segment(src, n), g)
        if isinstance(n, ast.FunctionDef) and n.name == 'heading': exec(ast.get_source_segment(src, n), g)
    g['LEC'] = json.load(open(f'{R}/.work/radha/lecturer.json', encoding='utf-8'))
    for l in open(f'{S}/yt/lists/radha.tsv', encoding='utf-8'):
        v, sec, _, t = l.rstrip('\n').split('\t')[:4]
        if int(sec) < 1200: continue
        h, d, iso = g['heading'](t, '19700101')
        d = when(t)[0] or d
        if len(sys.argv) < 3 or re.search(sys.argv[2], h): print(v, '|', h, '|', d)
    sys.exit()
p = f'{R}/.work/radha/progress.json'; P = json.load(open(p, encoding='utf-8')); n = 0
for vid, r in P['recordings'].items():
    if r.get('status') in ('scouting', 'written', 'empty', 'duplicate'): continue
    if '--reset' in sys.argv: n += r.pop('heading', None) is not None; continue
    d, iso = when(r['title'])
    if d and r.get('iso') != iso: r['date'], r['iso'] = d, iso; n += 1
json.dump(P, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('headings dropped:' if '--reset' in sys.argv else 'dates set from the title:', n)
