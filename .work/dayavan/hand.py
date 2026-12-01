"""hand.py: re-apply .work/dayavan/hand.json ({id: [from, why]}, from null = leave out of prep) to recordings not yet
scouting/written/empty/duplicate and not queued for a second look (lec.py plan resets them), then print the ids ready for
prep: 'tail', in no pack or a second look (lec.py again), not null."""
import json
R = '/Users/div/projects/@krishnized/questions'; P = f'{R}/.work/dayavan/progress.json'
H = json.load(open(f'{R}/.work/dayavan/hand.json', encoding='utf-8')); pr = json.load(open(P, encoding='utf-8')); rec = pr['recordings']
n = 0
for v, (fr, why) in H.items():
    r = rec.get(v)
    if not r or fr is None or r.get('status') in ('scouting', 'written', 'empty', 'duplicate') or 'again' in r: continue   # a second look keeps its window
    if r.get('status') == 'waiting': continue
    if r.get('from') != fr or r.get('status') != 'tail': n += 1
    r.update(status='tail', why='title' if fr == 0 and v == 'Jvc4oTgbmPY' else 'hand'); r['from'] = fr
json.dump(pr, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
packed = {i for p in pr['packs'].values() for i in p['ids']}
import sys; print('re-applied', n, file=sys.stderr)
print(' '.join(v for v, r in rec.items() if r.get('status') == 'tail' and (v not in packed or 'again' in r) and H.get(v, [0])[0] is not None))   # a second look sits in its old pack
