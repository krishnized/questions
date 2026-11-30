"""Check answer summaries against the captions of their stretch.
usage: check.py <ans dir> <vid> <rows.json> <transcript>   -> prints flagged rows; word stems of the summary must occur in the stretch"""
import json, re, sys
A, vid, rows, tx = sys.argv[1:5]
rs = sorted(json.load(open(rows, encoding='utf-8')), key=lambda r: r['sec'])
ls = [(int(m[1]), m[2]) for m in (re.match(r'\[(\d+)\] (.*)', l) for l in open(tx, encoding='utf-8')) if m]
out = json.load(open(f'{A}/out/{vid}.json', encoding='utf-8'))
st = lambda s: {w.lower().replace('ё', 'е')[:5] for w in re.findall(r'[А-Яа-яЁёA-Za-z]{5,}', s)}
n = nul = 0; bad = []; lens = []
for r, nxt in zip(rs, rs[1:] + [None]):
    o = out.get(str(r['sec']))
    if o is None: bad.append((r['sec'], 'MISSING', '')); continue
    if o['a'] is None: nul += 1; bad.append((r['sec'], 'null: ' + o.get('why', ''), '')); continue
    n += 1; a = o['a']; lens.append(len(a))
    win = ' '.join(l for t, l in ls if r['sec'] - 15 <= t < (nxt['sec'] if nxt else r['sec'] + 900))
    s, w = st(a), st(win)
    miss = sorted(x for x in s if x not in w)
    f = []
    if s and len(miss) / len(s) > 0.4: f.append(f'{len(s) - len(miss)}/{len(s)} stems, not in captions: ' + ' '.join(miss))
    if '—' in a or '\n' in a: f.append('dash or break')
    if len(a) > 220: f.append(f'{len(a)} chars')
    if not (r['sec'] - 15 <= o.get('at', r['sec']) <= (nxt['sec'] if nxt else 10**9)): f.append('at outside stretch')
    if f: bad.append((r['sec'], '; '.join(f), a))
lens.sort()
print(vid, 'answers', n, 'nulls', nul, 'flagged', sum(1 for b in bad if not b[1].startswith('null')), 'median len', lens[len(lens) // 2] if lens else 0, 'max', lens[-1] if lens else 0)
for b in bad: print(' ', *b)
