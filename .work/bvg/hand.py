"""hand.py: re-apply .work/bvg/hand.json ({id: [from, why] or [from, why, to]}, from null = leave out) after `lec.py plan bvg`
(and `again bvg`), before prep: plan resets 'from' and 'status' of every recording not scouting/written/empty/duplicate.
A recording carrying 'again' (a second look) keeps 'again' and 'to': a number sets the look's start, null cancels the look
(back to its old start and status). Prints the ids ready for prep: status 'tail', without the null ones."""
import json
R = '/Users/div/projects/@krishnized/questions'; P = f'{R}/.work/bvg/progress.json'
H = json.load(open(f'{R}/.work/bvg/hand.json', encoding='utf-8')); pr = json.load(open(P, encoding='utf-8')); rec = pr['recordings']
for v, h in H.items():
    fr, why, to = (h + [None])[:3]; r = rec.get(v)
    if not r: continue
    if 'again' in r:
        if r.get('status') != 'tail': continue                     # being scouted: leave it alone
        if fr is None: r['from'] = r.pop('again'); r.pop('to', None); r['status'] = 'written' if r.get('rows') else 'empty'
        else: r['from'] = fr
        continue
    if r.get('status') in ('scouting', 'written', 'empty', 'duplicate'): continue
    if fr is None: r['status'] = 'none'; continue
    r.update(status='tail', why='hand'); r['from'] = fr
    if to: r['to'] = to
json.dump(pr, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(' '.join(v for v, r in sorted(rec.items(), key=lambda x: x[1]['order']) if r.get('status') == 'tail'))
