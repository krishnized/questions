"""dup.py id ...: each transcript against every other in $S/brijabasi/subs/ by 5-word shingles: the share of its shingles found in
the other, and how many of those agree on one time shift (a duplicate: one constant shift). Prints the best 3 per id as
`other share mN shift+S:K` (N shared shingles, K of them within 10 s of the shift S in seconds).
dup.py -c a b shift: per 2 minutes of a, how many of its shingles meet b's at that shift (+-20 s), against all of a's.
A recording inside another is covered in every 2 minutes (2026-12-01: 30-70% for the same audio heard twice by Whisper; a session
on a second microphone 5-25% with gaps). Then read aligned lines with rng.py before marking it 'duplicate'. Run from the repo root."""
import os, re, subprocess, sys
from collections import Counter
S = os.environ['S']; D = f'{S}/brijabasi'; R = '/Users/div/projects/@krishnized/questions'


def shingles(v):
    f = f'{D}/tx2/{v}.txt'
    if not os.path.exists(f): subprocess.run([sys.executable, '-I', f'{R}/.work/cccp/bin/tx2.py', D, v], check=True, capture_output=True)
    L = [(int(m[1]), m[2]) for m in (re.match(r'\[(\d+)\] (.*)', l) for l in open(f, encoding='utf-8')) if m]
    ws = [(t, w) for t, l in L for w in re.sub(r'[^\w]+', ' ', l.lower().replace('ё', 'е')).split()]
    out = {}
    for i in range(len(ws) - 4): out.setdefault(' '.join(w for _, w in ws[i:i + 5]), ws[i][0])
    return out


if sys.argv[1] == '-c':
    a, b, sh = sys.argv[2], sys.argv[3], int(sys.argv[4]); A, B = shingles(a), shingles(b); tot, hit = Counter(), Counter()
    for k, t in A.items():
        tot[t // 120] += 1
        if k in B and abs(B[k] - t - sh) <= 20: hit[t // 120] += 1
    print(a, b, ' '.join(f'{m * 2}:{hit[m]}/{tot[m]}' for m in sorted(tot)))
    sys.exit()
ids = sorted({f.split('.')[0] for f in os.listdir(f'{D}/subs') if f.endswith('.json3')})
SH = {v: shingles(v) for v in ids}
for a in sys.argv[1:]:
    A, res = SH[a], []
    for b in ids:
        m = [SH[b][k] - t for k, t in A.items() if k in SH[b]] if b != a else []
        if not m: continue
        c = Counter(round(x / 10) for x in m); mode, n = c.most_common(1)[0]
        res.append((len(m) / max(1, len(A)), b, len(m), n + c[mode - 1] + c[mode + 1], mode * 10))
    res.sort(reverse=True)
    print(a, len(A), ' | '.join(f'{b} {s:.3f} m{k} shift{sh:+d}:{nr}' for s, b, k, nr, sh in res[:3]))
