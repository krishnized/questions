# notes.py N -> every row with a note or ctx in batch N's checked files: id sec | ctx | note
import json, sys, os
S = os.environ['S']; N = sys.argv[1]
P = json.load(open('.work/brijabasi/progress.json', encoding='utf-8'))
ids = [i for p, v in P['packs'].items() if p.startswith(f'b{N}-') for i in v['ids']]
for i in ids:
    f = f'{S}/brijabasi/checked/{i}.json'
    if not os.path.exists(f): print(i, 'NO CHECKED'); continue
    for r in json.load(open(f, encoding='utf-8'))['rows']:
        if r.get('note') or r.get('ctx'):
            print(i, r['sec'], '|', r.get('ctx'), '|', (r.get('note') or '')[:230])
