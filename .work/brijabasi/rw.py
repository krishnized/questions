"""rw.py [-q N] [-a N] id:sec ...: a checked row (q, ctx, a, note) beside the captions: the asker's turn from sec (N chars, default 500)
and the rest of the stretch up to the next row (his answer; N chars, default 2400), each joined into one line. Run from the repo root."""
import json, os, re, sys
S = os.environ['S']; a = sys.argv[1:]; Q, A = 500, 2400
while a and a[0] in ('-q', '-a'):
    if a[0] == '-q': Q = int(a[1])
    else: A = int(a[1])
    a = a[2:]
for x in a:
    i, s = x.split(':'); s = int(s)
    rows = json.load(open(f'{S}/brijabasi/checked/{i}.json', encoding='utf-8'))['rows']
    k = next((j for j, r in enumerate(rows) if r['sec'] == s), None)
    if k is None: print('NO ROW', x); continue
    r = rows[k]; nxt = rows[k + 1]['sec'] if k + 1 < len(rows) else 10**7
    L = [(int(m[1]), m[2]) for m in (re.match(r'\[(\d+)\] (.*)', l) for l in open(f'{S}/brijabasi/tx2/{i}.txt', encoding='utf-8')) if m]
    st = max([t for t, _ in L if t <= s] or [0])
    txt = ' '.join(f'[{t}] {l}' for t, l in L if st <= t < nxt)
    print(f"== {i} {s} ctx {r.get('ctx')} src {r.get('source')} a_at {r.get('a_at')}\nQ {r['q']}\nA {r.get('a')}" + (f"\nN {r['note']}" if r.get('note') else ''))
    print(' ask:', txt[:Q])
    print(' ans:', txt[Q:Q + A] + (f' …(+{len(txt) - Q - A} chars to the next row)' if len(txt) > Q + A else ''))
