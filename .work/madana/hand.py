"""hand.py: apply .work/madana/hand.tsv to progress.json after `lec.py plan madana` (plan resets hand starts), then print
the ids ready for prep in listing order (status tail, not skipped). A recording that carries `again` (a second look queued
by `lec.py again`) is left as it is, its `from` and `to` being the window of that look, unless its verdict is `noagain`
(the lead read the new start and it is talk): then the look is undone before it is prepped. Run from the repo root."""
import json
P = json.load(open('.work/madana/progress.json', encoding='utf-8')); R = P['recordings']
H = [l.rstrip('\n').split('\t') for l in open('.work/madana/hand.tsv', encoding='utf-8') if l.strip() and not l.startswith('#')]
skip = set()
for v, verdict, why in H:
    r = R[v]
    if verdict == 'noagain':
        if 'again' in r and r.get('status') == 'tail':
            r['from'] = r.pop('again'); r.pop('to', None); r['status'] = 'written' if r.get('rows') else 'empty'
        continue
    if r.get('status') in ('scouting', 'written', 'empty') or 'again' in r or verdict == 'keep': continue
    if verdict == 'skip': skip.add(v)
    elif verdict.startswith('dup:'): r.update(status='duplicate', dup_of=verdict[4:])
    elif r.get('status') in ('tail', 'none'): r.update(status='tail', why='hand'); r['from'] = int(verdict)
json.dump(P, open('.work/madana/progress.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(' '.join(v for v, r in sorted(R.items(), key=lambda x: x[1]['order']) if r.get('status') == 'tail' and v not in skip))
