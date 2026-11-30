"""Review files: 200 rewritten rows each, original beside rewrite. usage: rprep.py <distill dir>"""
import glob, json, sys
D = sys.argv[1]
old = {r['n']: r['q'] for r in json.load(open(f'{D}/picked.json', encoding='utf-8'))}
new = {}
for f in sorted(glob.glob(f'{D}/out/*.json')):
    for k, v in json.load(open(f, encoding='utf-8')).items(): new[int(k)] = v
todo = [n for n in sorted(old) if n in new and '<' not in old[n] and new[n] != old[n]]
brief = open(f'{D}/rbrief.md', encoding='utf-8').read()
k = -(-len(todo) // 200)
for c in range(k):
    with open(f'{D}/rin/{c:02d}.txt', 'w', encoding='utf-8') as f:
        f.write(brief.replace('OUT', f'{D}/rout/{c:02d}.json') + '\n')
        for n in todo[c * 200:(c + 1) * 200]: f.write(f'{n}\nБЫЛО: {old[n]}\nСТАЛО: {new[n]}\n\n')
print(len(todo), 'rows to review in', k, 'files; missing rewrites:', len([n for n in old if n not in new]))
