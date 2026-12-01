"""rd2.py W B id:sec ...: q, a of a checked row, the line at sec, and the caption lines from a_at-3 to a_at+B, W chars per line"""
import json, os, re, sys
S = os.environ['S']; W, B = int(sys.argv[1]), int(sys.argv[2])
for x in sys.argv[3:]:
    i, s = x.split(':'); s = int(s)
    r = next((r for r in json.load(open(f'{S}/sagara/checked/{i}.json', encoding='utf-8'))['rows'] if r['sec'] == s), None)
    if not r: print('NO ROW', x); continue
    L = [(int(m[1]), m[2]) for m in (re.match(r'\[(\d+)\] (.*)', l) for l in open(f'{S}/sagara/tx2/{i}.txt', encoding='utf-8')) if m]
    print(f'== {i} {s} ctx {r.get("ctx")}\nQ {r["q"]}\nA {r.get("a")} @{r.get("a_at")}')
    k = max([j for j, (t, _) in enumerate(L) if t <= s] or [0]); print(f' q {L[k][0]} {L[k][1][:W]}')
    a = r.get('a_at') or s
    for t, l in L:
        if a - 3 <= t <= a + B: print(f' a {t} {l[:W]}')
