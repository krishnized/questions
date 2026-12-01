"""hand.py: re-apply .work/sagara/hand.json ({id: [from, why]}, from null = leave out) to recordings not yet scouting/written/empty/duplicate
and not carrying 'again' (lec.py plan resets them), then print the ids ready for prep: 'tail' and in no pack (or carrying 'again': a second look), without the null ones. Run after plan, before prep."""
import json
R = '/Users/div/projects/@krishnized/questions'; P = f'{R}/.work/sagara/progress.json'
H = json.load(open(f'{R}/.work/sagara/hand.json', encoding='utf-8')); pr = json.load(open(P, encoding='utf-8')); rec = pr['recordings']
for v, (fr, why) in H.items():
    r = rec.get(v)
    if not r or r.get('status') in ('scouting', 'written', 'empty', 'duplicate') or 'again' in r: continue   # a second look keeps its window
    if fr is None: r['status'] = 'none'; continue
    r.update(status='tail', why='hand'); r['from'] = fr
json.dump(pr, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
packed = {i for p in pr['packs'].values() for i in p['ids']}
print(' '.join(v for v, r in rec.items() if r.get('status') == 'tail' and (v not in packed or 'again' in r) and H.get(v, [0])[0] is not None))   # a second look sat in an old pack
