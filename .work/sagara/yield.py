"""yield.py: lectures by year of the recording (Q&A-titled, duplicates, NOCAPS and uncaptioned left out): captioned, with a tail
(hand-set starts count), written, empty, rows; and scout tokens per scouted lecture. Run from the repo root after apply."""
import json, collections
P = json.load(open('.work/sagara/progress.json', encoding='utf-8'))['recordings']
Y = collections.defaultdict(collections.Counter)
for i, r in P.items():
    st, y = r.get('status'), (r.get('iso') or r.get('upload') or '????')[:4]
    if st in ('waiting', 'nocaps', 'duplicate') or r.get('why') == 'title': continue
    c = Y[y]; c['caps'] += 1; c['tail'] += st != 'none'; c['s_' + st] += 1; c['rows'] += r.get('rows') or 0
    if st in ('written', 'empty'): c['tok'] += r.get('tokens') or 0
T = collections.Counter()
for y in sorted(Y, reverse=True):
    c = Y[y]; T.update(c); s = c['s_written'] + c['s_empty']
    print(y, f"captioned {c['caps']} tail {c['tail']} ({100 * c['tail'] // max(c['caps'], 1)}%) written {c['s_written']} empty {c['s_empty']} "
          f"queued {c['tail'] - s} rows {c['rows']} tokens/scouted {c['tok'] // max(s, 1)}")
s = T['s_written'] + T['s_empty']
print('all', f"captioned {T['caps']} tail {T['tail']} written {T['s_written']} empty {T['s_empty']} rows {T['rows']} tokens/scouted {T['tok'] // max(s, 1)}")
