"""Scout file for the answers of one recording: brief + each question with the captions up to the next question.
usage: prep.py <ans dir> <lecturer> <vid> <rows.json: [{sec, q}]> <transcript: '[sec] words' lines>"""
import json, re, sys
A, who, vid, rows, tx = sys.argv[1:6]
rs = sorted(json.load(open(rows, encoding='utf-8')), key=lambda r: r['sec'])
ls = [(int(m[1]), m[2]) for m in (re.match(r'\[(\d+)\] (.*)', l) for l in open(tx, encoding='utf-8')) if m]
out = [open(f'{A}/brief.md', encoding='utf-8').read().replace('LECTURER', who).replace('OUT', f'{A}/out/{vid}.json')]
for r, nxt in zip(rs, rs[1:] + [None]):
    a, b = r['sec'] - 15, (nxt['sec'] - 5 if nxt else r['sec'] + 900)
    out.append(f"\n## {r['sec']} | {r['q']}")
    out += [f'[{t}] {l}' for t, l in ls if a <= t < b]
open(f'{A}/in/{vid}.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print(vid, len(rs), 'questions', sum(map(len, out)), 'chars')
