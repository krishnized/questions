import json, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from rows import parse, vis
repo, D, LIM, N = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
pick = []
for i, l in enumerate(open(f'{repo}/vrajendra.md', encoding='utf-8').read().split('\n'), 1):
    p = parse(l) if l.startswith('* [') else None
    if p and len(vis(p[1])) > LIM: pick.append({'n': i, 'q': p[1]})
json.dump(pick, open(f'{D}/picked.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
brief = open(f'{D}/brief.md', encoding='utf-8').read()
k = -(-len(pick) // N)
for c in range(k):
    part = pick[c * N:(c + 1) * N]
    with open(f'{D}/in/{c:02d}.txt', 'w', encoding='utf-8') as f:
        f.write(brief.replace('OUT', f'{D}/out/{c:02d}.json') + '\n')
        for r in part: f.write(f"{r['n']}\t{r['q']}\n")
print(len(pick), 'rows', k, 'chunks', sum(len(r['q']) for r in pick), 'chars')
