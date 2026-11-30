"""hand.py: apply .work/madana/hand.tsv to progress.json after `lec.py plan madana` (plan resets hand starts), then print
the ids ready for prep in listing order (status tail, not skipped). Run from the repo root."""
import json
P = json.load(open('.work/madana/progress.json', encoding='utf-8')); R = P['recordings']
H = [l.rstrip('\n').split('\t') for l in open('.work/madana/hand.tsv', encoding='utf-8') if l.strip() and not l.startswith('#')]
skip = set()
for v, verdict, why in H:
    r = R[v]
    if r.get('status') in ('scouting', 'written', 'empty') or verdict == 'keep': continue
    if verdict == 'skip': skip.add(v)
    elif verdict.startswith('dup:'): r.update(status='duplicate', dup_of=verdict[4:])
    elif r.get('status') in ('tail', 'none'): r.update(status='tail', why='hand'); r['from'] = int(verdict)
json.dump(P, open('.work/madana/progress.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(' '.join(v for v, r in sorted(R.items(), key=lambda x: x[1]['order']) if r.get('status') == 'tail' and v not in skip))
