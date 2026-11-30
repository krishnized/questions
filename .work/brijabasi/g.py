"""g.py id from to regex [ctx]: matches of regex (Python, case-insensitive) in $S/brijabasi/tx2/<id>.txt between two seconds, the lines
joined, ctx chars each side (default 160). The shell's grep (ugrep) fails silently on Cyrillic patterns with -i: use this."""
import os, re, sys
S = os.environ['S']; v, a, b, rx = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; C = int(sys.argv[5]) if len(sys.argv) > 5 else 160
L = [(int(m[1]), m[2]) for m in (re.match(r'\[(\d+)\] (.*)', l) for l in open(f'{S}/brijabasi/tx2/{v}.txt', encoding='utf-8')) if m]
txt = ' '.join(f'[{t}] {l}' for t, l in L if a <= t <= b)
for m in re.finditer(rx, txt, re.I): print('…', txt[max(0, m.start() - C):m.end() + C].replace('\n', ' '))
