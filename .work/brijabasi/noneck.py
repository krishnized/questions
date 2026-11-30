"""noneck.py [frac] [id ...]: for each 'none' recording (default: all with captions), the caption lines after `frac` of its length
(default 0.5) that hold an invitation or a question word: his closing «какие-то вопросы, дополнения, возражения», a read-out, an asker.
Read each hit beside rng.py; a miss goes to hand.json. Makes tx2 if missing. Run from the repo root with S exported."""
import json, os, re, subprocess, sys
R = '/Users/div/projects/@krishnized/questions'; D = f"{os.environ['S']}/brijabasi"
a = sys.argv[1:]; fr = float(a.pop(0)) if a and a[0].replace('.', '').isdigit() else 0.5
P = json.load(open(f'{R}/.work/brijabasi/progress.json', encoding='utf-8'))['recordings']
ids = a or [v for v, r in P.items() if r.get('status') == 'none']
X = re.compile(r'вопрос|дополнени|возражени|спрашива|в чате|пишут|прабху[, ]+(?:у меня|можно|скажите)|можно спросить|харе кришна прабху')
for v in ids:
    if not os.path.exists(f'{D}/tx2/{v}.txt'): subprocess.run([sys.executable, '-I', f'{R}/.work/cccp/bin/tx2.py', D, v], check=True, capture_output=True)
    L = [(int(m[1]), m[2]) for m in (re.match(r'\[(\d+)\] (.*)', l) for l in open(f'{D}/tx2/{v}.txt', encoding='utf-8')) if m]
    end = P[v]['sec']; print(f"== {v} {end // 60} min | {P[v]['title'][:70]}")
    for t, l in L:
        if t >= fr * end and (m := X.search(l)): s = max(0, m.start() - 60); print(f'  {t} {t // 60}:{t % 60:02d} {l[s:s + 150]}')
