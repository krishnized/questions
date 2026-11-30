"""Draft a batch edits file: ctx that failed the caption check -> null (except «Записка» on read rows),
every unverified name -> rejected unless listed as accepted. usage: autoedit.py <cccp> <batch> <accepted.json> <out.json>
accepted.json: {"accept": [[vid, sec, why]], "rows": {vid: {sec: edit}}, "notes": [...]}"""
import json, sys
C, B, A, O = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
a = json.load(open(A, encoding='utf-8'))
tok = json.load(open(f'{C}/bedits/tokens-b{B}.json'))
acc = {(v, int(s)): why for v, s, why in a['accept']}
rows, names = {}, []
for vid in tok:
    for r in json.load(open(f'{C}/checked2/{vid}.json', encoding='utf-8'))['rows']:
        bad = any(f.startswith('ctx') for f in r['flags'])
        if bad and not (r['ctx'] == 'Записка' and r['source'] == 'read'):
            rows.setdefault(vid, {})[str(r['sec'])] = {'ctx': None}
        if r['name']:
            k = (vid, r['sec'])
            names.append([vid, r['sec'], 'accepted' if k in acc else 'rejected',
                          acc.get(k) or f"«{r['name']}»: not confirmed by a second recognizer (no clip, limit 3 per recording, or Whisper skipped it)"])
for vid, ed in a.get('rows', {}).items():
    for s, e in ed.items(): rows.setdefault(vid, {}).setdefault(s, {}).update(e)
json.dump({'tokens': tok, 'rows': rows, 'names': names, 'notes': a.get('notes', [])}, open(O, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ctx nulled', sum(1 for v in rows.values() for e in v.values() if 'ctx' in e and e['ctx'] is None), 'names', len(names), 'accepted', sum(n[2] == 'accepted' for n in names))
