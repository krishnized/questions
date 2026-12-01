"""op.py W id:sec ...: q of a checked row and the caption text from 1 line before its sec through the next 2 lines, W chars per line"""
import json, os, re, sys
S = os.environ['S']; W = int(sys.argv[1])
for x in sys.argv[2:]:
    i, s = x.split(':'); s = int(s)
    r = next((r for r in json.load(open(f'{S}/sagara/checked/{i}.json', encoding='utf-8'))['rows'] if r['sec'] == s), None)
    if not r: print('NO ROW', x); continue
    L = [(int(m[1]), m[2]) for m in (re.match(r'\[(\d+)\] (.*)', l) for l in open(f'{S}/sagara/tx2/{i}.txt', encoding='utf-8')) if m]
    k = max([j for j, (t, _) in enumerate(L) if t <= s] or [0])
    print(f'== {i} {s} Q: {r["q"]}')
    for t, l in L[max(0, k - 1):k + 2]: print(f'   {t} {l[:W]}')
