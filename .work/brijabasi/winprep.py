"""winprep.py N id a-b [c-d ...]: one scout pack of a long recording cut to windows (seconds), for the compilations of many
lectures in one upload («Лекции по Шримад Бхагаватам и Бхагавад Гите || Храм "Новая Навадвипа" || № 1-4», 11-12 hours each),
whose questions come after each lecture: lec.py prep sends a recording from its start to the end, too long for one scout.
Writes $S/brijabasi/scout/bN-KK.txt (the next free KK in batch N) with lec.py's brief, registers the pack in progress.json
as prep does (status 'scouting', `from` = the first window's start), so `lec.py check / apply / md` work unchanged.
The windows together should stay under about 120K characters. Run from the repo root with S exported."""
import json, os, re, subprocess, sys
R = '/Users/div/projects/@krishnized/questions'; S = os.environ['S']; D, W = f'{S}/brijabasi', f'{R}/.work/brijabasi'
N, vid, wins = sys.argv[1], sys.argv[2], [tuple(map(int, w.split('-'))) for w in sys.argv[3:]]
LEC = json.load(open(f'{W}/lecturer.json', encoding='utf-8')); PROG = f'{W}/progress.json'; P = json.load(open(PROG, encoding='utf-8'))
rec = P['recordings'][vid]
if not os.path.exists(f'{D}/tx2/{vid}.txt'): subprocess.run([sys.executable, '-I', f'{R}/.work/cccp/bin/tx2.py', D, vid], check=True, capture_output=True)
L = [(int(m[1]), m[2]) for m in (re.match(r'\[(\d+)\] (.*)', l) for l in open(f'{D}/tx2/{vid}.txt', encoding='utf-8')) if m]
L = [(t, l) for t, l in L if re.search(r'[А-Яа-яЁёA-Za-z]{3}', l)]
lab = lambda s: f'{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}'
part = ', '.join(f'{lab(a)}-{lab(b)}' for a, b in wins)
body = [f"\n# Recording {vid} | {rec['title']} | windows {part}: a compilation of several lectures; each window is the end of one "
        f"lecture, where questions may come; the talk between the windows is cut out, so a window may open inside a talk"]
for k, (a, b) in enumerate(wins):
    if k: body.append(f'(… cut: the talk from {lab(wins[k - 1][1])} to {lab(a)} …)')
    body += [f'[{t}] {l}' for t, l in L if a <= t < b]
text = '\n'.join(body)
tags = ''.join(f'{t} ({d}); ' for t, d in re.findall(r'^- ([^:\s]+): (.+)$', open(f'{R}/.work/tags.md', encoding='utf-8').read(), re.M))
brief = open(f'{R}/.work/lectures/brief.md', encoding='utf-8').read().replace('LECTURER', LEC['who']).replace('ADDRESS', LEC['address']).replace('TAGS', tags.strip())
k = sum(1 for pk in P['packs'].values() if pk['batch'] == N); name = f'b{N}-{k:02d}'
f, o = f'{D}/scout/{name}.txt', f'{D}/out/{name}.json'
for d in ('scout', 'out', 'checked'): os.makedirs(f'{D}/{d}', exist_ok=True)
open(f, 'w', encoding='utf-8').write(brief.replace('OUT', o) + text + '\n')
P['packs'][name] = {'batch': N, 'file': f, 'out': o, 'ids': [vid], 'chars': len(text), 'windows': wins}
rec.update(status='scouting', batch=N, pack=name, part=len(text), why='hand'); rec['from'] = wins[0][0]
json.dump(P, open(PROG, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(name, f, len(text), 'chars')
