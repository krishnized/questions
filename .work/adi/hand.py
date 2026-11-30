"""hand.py: run after `lec.py plan adi`, before prep. Re-applies .work/adi/hand.json ({id: [from, why]}; from null = leave out;
a why starting 'whole' sends it whole), which plan resets, to recordings not yet scouting/written/empty/duplicate; dates the titles
heading() cannot read (DATES, from the title itself); prints the ids ready for prep: 'tail', in no pack, not null.
Ukrainian transcripts get their starts here (tail.py knows Russian cues only): find them with ukscan.py."""
import json
R = '/Users/div/projects/@krishnized/questions'; P = f'{R}/.work/adi/progress.json'
DATES = {'ooOYXiX3pV4': ('23 июля 2016', '2016-07-23')}         # «ШБ 4 8 78 Ади Пуруша пр 23 07 2016»
H = json.load(open(f'{R}/.work/adi/hand.json', encoding='utf-8')); pr = json.load(open(P, encoding='utf-8')); rec = pr['recordings']
for v, (d, i) in DATES.items():
    if v in rec: rec[v]['date'], rec[v]['iso'] = d, i
for v, (fr, why) in H.items():
    r = rec.get(v)
    if not r or r.get('status') in ('scouting', 'written', 'empty', 'duplicate'): continue
    if fr is None: r['status'] = 'none'; continue
    r.update(status='tail', why='title' if why.startswith('whole') else 'hand'); r['from'] = fr
json.dump(pr, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
packed = {i for p in pr['packs'].values() for i in p['ids']}
print(' '.join(v for v, r in sorted(rec.items(), key=lambda x: x[1]['order'])
               if r.get('status') == 'tail' and v not in packed and H.get(v, [0])[0] is not None))
