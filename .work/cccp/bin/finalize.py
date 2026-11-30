"""Finish one batch: apply the lead's edits to checked2 rows, write .work/cccp/rows/<id>.json, update progress.json
and append to unsure.txt. Then run md.py.
usage: finalize.py <cccp dir> <repo> <batch no> <edits.json>
edits: {"tokens": {vid: n}, "rows": {vid: {sec: {"q"?, "ctx"?, "name"?, "tags"?, "drop"?: why}}},
        "names": [[vid, sec, "accepted"|"rejected", "captions «…», Whisper «…»"]], "notes": ["free line", ...]}
Refuses on: unknown row, q over 250 or without '?', em-dash, a name with no audio verdict."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from j3 import label
C, R, B, E = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
W = f'{R}/.work/cccp'
ed = json.load(open(E, encoding='utf-8'))
prog = json.load(open(f'{W}/progress.json', encoding='utf-8'))
verd = {(v, int(s)): (k, why) for v, s, k, why in ed.get('names', [])}
probs, done, lines = [], [], []
for rec in [r for r in prog['recordings'] if r.get('batch') == B and r['status'] == 'scouting']:
    vid = rec['id']
    d = json.load(open(f'{C}/checked2/{vid}.json', encoding='utf-8'))
    re_ = ed.get('rows', {}).get(vid, {})
    unknown = set(re_) - {str(r['sec']) for r in d['rows']}
    if unknown: probs.append(f'{vid}: edits for unknown rows {sorted(unknown)}')
    rows, dropped = [], [dict(x, by='scout') for x in d['dropped']]
    for r in d['rows']:
        e = re_.get(str(r['sec']), {})
        if 'drop' in e: dropped.append({'t': r['sec'], 'why': e['drop'], 'by': 'lead', 'q': r['q']}); continue
        r = {**r, **{k: v for k, v in e.items() if k in ('q', 'ctx', 'name', 'tags')}}
        if r.get('name') and 'name' not in e:
            k = verd.get((vid, r['sec']))
            if not k: probs.append(f"{vid} {r['sec']}: name «{r['name']}» has no audio verdict")
            elif k[0] != 'accepted': r['name'] = None
        if len(r['q']) > 250 or '?' not in r['q'] or '—' in r['q'] or (r.get('ctx') and '—' in r['ctx']): probs.append(f"{vid} {r['sec']}: q/ctx rule")
        rows.append({'sec': r['sec'], 'label': label(r['sec']), 'q': r['q'], 'ctx': r.get('ctx'), 'name': r.get('name'),
                     'tags': r['tags'], 'source': r.get('source')})
    rows.sort(key=lambda r: r['sec'])
    done.append((rec, rows, dropped, d['format']))
if probs: sys.exit('REFUSED\n' + '\n'.join(probs))
for rec, rows, dropped, fmt in done:
    vid = rec['id']
    json.dump({'id': vid, 'heading': rec['heading'], 'date': rec['date'], 'rows': rows, 'dropped': dropped, 'format': fmt},
              open(f'{W}/rows/{vid}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    rec.update(status='written' if rows else 'empty', rows=len(rows), dropped=len(dropped), named=sum(bool(r['name']) for r in rows),
               ctx=sum(bool(r['ctx']) for r in rows), read=sum(r['source'] == 'read' for r in rows),
               paraphrase=sum(r['source'] == 'paraphrase' for r in rows), scout_tokens=ed.get('tokens', {}).get(vid))
    for x in dropped:
        lines.append(f"{vid} {label(x['t'])} ?t={x['t']}s: dropped ({x['by']}): {x['why']}" + (f" | was: {x['q']}" if x.get('q') else ''))
    if not rows: lines.append(f"{vid}: no audience question found; no section written ({rec['title']})")
for v, s, k, why in ed.get('names', []):
    lines.append(f"{v} {label(int(s))} ?t={s}s: name {k}: {why}")
lines += ed.get('notes', [])
json.dump(prog, open(f'{W}/progress.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
with open(f'{W}/unsure.txt', 'a', encoding='utf-8') as f:
    f.write(f'\nBatch {B}:\n' + '\n'.join(lines) + '\n')
print('batch', B, 'written', sum(1 for r, *_ in done if r['status'] == 'written'), 'rows', sum(len(x[1]) for x in done),
      'dropped', sum(len(x[2]) for x in done), 'owner lines', len(lines))
