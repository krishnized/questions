"""winprep.py N id:a-b[,c-d ...] ...: one scout pack of recordings cut to windows (seconds; b may be 'end'). lec.py prep sends a
recording from one start to its end; his recordings need more: questions left from the day before answered in the first
minutes (festival seminar days, the 2015 online series), then the closing questions, with a talk between; and the
compilations of many lectures in one upload («Лекции по Шримад Бхагаватам и Бхагавад Гите || Храм "Новая Навадвипа"»,
11-12 hours), whose questions follow each lecture. Writes $S/brijabasi/scout/bN-KK.txt (the next free KK in batch N) with
lec.py's brief and registers the pack as prep does (status 'scouting', `from` = the first window's start, why 'hand'), so
`lec.py check / apply / md` work unchanged. Keep a pack under about 120K characters. Do not run `lec.py prep` for the same N
afterwards: it deletes batch N's packs. Run from the repo root with S exported."""
import json, os, re, subprocess, sys
R = '/Users/div/projects/@krishnized/questions'; S = os.environ['S']; D, W = f'{S}/brijabasi', f'{R}/.work/brijabasi'
N = sys.argv[1]
LEC = json.load(open(f'{W}/lecturer.json', encoding='utf-8')); PROG = f'{W}/progress.json'; P = json.load(open(PROG, encoding='utf-8'))
lab = lambda s: f'{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}' if s >= 3600 else f'{s // 60}:{s % 60:02d}'
parts = []
for item in sys.argv[2:]:
    vid, ws = item.split(':'); rec = P['recordings'][vid]
    wins = [(int(a), rec['sec'] + 1 if b == 'end' else int(b)) for a, b in (w.split('-') for w in ws.split(','))]
    if not os.path.exists(f'{D}/tx2/{vid}.txt'): subprocess.run([sys.executable, '-I', f'{R}/.work/cccp/bin/tx2.py', D, vid], check=True, capture_output=True)
    L = [(int(m[1]), m[2]) for m in (re.match(r'\[(\d+)\] (.*)', l) for l in open(f'{D}/tx2/{vid}.txt', encoding='utf-8')) if m]
    L = [(t, l) for t, l in L if re.search(r'[А-Яа-яЁёA-Za-z]{3}', l)]
    if len(wins) == 1 and wins[0][1] > rec['sec']: head = f"from {wins[0][0]} ({lab(wins[0][0])}) to the end"
    else: head = ('windows ' + ', '.join(f'{lab(a)}-{lab(min(b, rec["sec"]))}' for a, b in wins) + ': the talk between the windows is cut '
                  'out; a window may open inside the talk; the first window may hold questions left from an earlier session that he answers first')
    body = [f"\n# Recording {vid} | {rec['title']} | {head}"]
    for k, (a, b) in enumerate(wins):
        if k: body.append(f'(… cut: the talk from {lab(wins[k - 1][1])} to {lab(a)} …)')
        body += [f'[{t}] {l}' for t, l in L if a <= t < b]
    parts.append((vid, wins, '\n'.join(body)))
tags = ''.join(f'{t} ({d}); ' for t, d in re.findall(r'^- ([^:\s]+): (.+)$', open(f'{R}/.work/tags.md', encoding='utf-8').read(), re.M))
brief = open(f'{R}/.work/lectures/brief.md', encoding='utf-8').read().replace('LECTURER', LEC['who']).replace('ADDRESS', LEC['address']).replace('TAGS', tags.strip())
k = sum(1 for pk in P['packs'].values() if pk['batch'] == N); name = f'b{N}-{k:02d}'
f, o = f'{D}/scout/{name}.txt', f'{D}/out/{name}.json'
for d in ('scout', 'out', 'checked'): os.makedirs(f'{D}/{d}', exist_ok=True)
open(f, 'w', encoding='utf-8').write(brief.replace('OUT', o) + '\n'.join(x[2] for x in parts) + '\n')
P['packs'][name] = {'batch': N, 'file': f, 'out': o, 'ids': [x[0] for x in parts], 'chars': sum(len(x[2]) for x in parts),
                    'windows': {x[0]: x[1] for x in parts}}
for vid, wins, text in parts:
    rec = P['recordings'][vid]; rec.update(status='scouting', batch=N, pack=name, part=len(text), why='hand'); rec['from'] = wins[0][0]
json.dump(P, open(PROG, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(name, len(parts), 'recordings', P['packs'][name]['chars'], 'chars')
