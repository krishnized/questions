"""Write cccp.md sections from .work/cccp/rows/<id>.json, in place.
usage: md.py <repo>
Every recording in progress.json with status 'written' gets its section: an existing section keeps its heading
line exactly and has its row lines replaced; a missing one is inserted before the first older section. A section
that is not in progress.json (the 2024 interview) keeps its lines as they are. Slot after the separator: the name
if it passed, else the context. A row with an answer in brief ('a') gets it as an indented italic line below."""
import json, re, sys
R = sys.argv[1]
W = f'{R}/.work/cccp'
MON = 'января февраля марта апреля мая июня июля августа сентября октября ноября декабря'.split()
HEAD = re.compile(r'^## \[[^\]]*\]\(https://(?:youtu\.be/|www\.youtube\.com/live/)([\w-]{11})\)(?: (\d{1,2}) ([а-я]+) (\d{4}))?\s*$')


def iso(d, m, y): return f'{int(y):04d}-{MON.index(m) + 1:02d}-{int(d):02d}'


def row_md(vid, r):
    slot = r.get('name') or r.get('ctx')
    tags = ' '.join(f'[#{t}](#{t})' for t in r['tags'])
    row = f"* [{r['label']}](https://youtu.be/{vid}?t={r['sec']}s) — {'_' + slot + '_: ' if slot else ''}{r['q']} {tags}"
    return [row, f"  _{r['a']}_"] if r.get('a') else [row]


lines = open(f'{R}/cccp.md', encoding='utf-8').read().split('\n')
# split into the front matter and sections [heading, body...]
idx = [i for i, l in enumerate(lines) if l.startswith('## ')]
pre, secs = lines[:idx[0]], []
for a, b in zip(idx, idx[1:] + [len(lines)]):
    m = HEAD.match(lines[a])
    if not m: sys.exit(f'unparsed heading at line {a + 1}: {lines[a]}')
    secs.append({'vid': m[1], 'date': iso(m[2], m[3], m[4]) if m[2] else '', 'lines': lines[a:b]})
have = {s['vid']: s for s in secs}
plan = json.load(open(f'{W}/progress.json', encoding='utf-8'))['recordings']
for rec in plan:
    if rec.get('status') != 'written': continue
    vid = rec['id']
    d = json.load(open(f'{W}/rows/{vid}.json', encoding='utf-8'))
    body = [l for r in sorted(d['rows'], key=lambda r: r['sec']) for l in row_md(vid, r)]
    if vid in have:
        s = have[vid]
        s['lines'] = [s['lines'][0], ''] + body + ['']
        continue
    dd, mm, yy = rec['date'].split()
    s = {'vid': vid, 'date': iso(dd, mm, yy), 'lines': [f"## [{rec['heading']}](https://youtu.be/{vid}) {rec['date']}", ''] + body + ['']}
    pos = next((i for i, x in enumerate(secs) if x['date'] and x['date'] < s['date']), len(secs))
    secs.insert(pos, s); have[vid] = s
out = pre + [l for s in secs for l in s['lines']]
while out and out[-1] == '': out.pop()
open(f'{R}/cccp.md', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('sections', len(secs), 'rows', sum(1 for l in out if l.startswith('* [') and 'youtu.be' in l))
