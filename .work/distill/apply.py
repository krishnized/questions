"""Check the distilled rows against their originals and, with --write, put them into vrajendra.md.
usage: apply.py <repo> <distill dir> [--write]
Flags (written to flags.txt for reading): words whose stem the original lacks, dropped names/numbers/links, lost question mark,
long dash, longer than the original, over 200 visible characters, missing rows."""
import glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from rows import parse, vis
from nbsp import nbsp, NB
R, D, WRITE = sys.argv[1], sys.argv[2], '--write' in sys.argv
norm = lambda w: w.lower().replace('ё', 'е')
stem = lambda w: norm(w)[:4]
W = re.compile(r'[A-Za-zА-Яа-яЁё]{4,}')
LINK = re.compile(r'\[[^\]]*\]\([^)]*\)')
GLUE = {stem(w) for w in 'если когда почему зачем какой какая какие каким каких можно нужно должен должна должны ' 'ли или либо тоже также этот этого этом этой этих который которая которые которых того чтобы есть быть было будет ' 'здесь тогда ведь разве стоит значит между после перед через такой такая такие таких свой своих своей своего ' 'может могут делать поступать относиться понимать понять объяснить объясните проясните прокомментируйте как нами ними него нее них'.split()}
old = {r['n']: r['q'] for r in json.load(open(f'{D}/picked.json', encoding='utf-8'))}
new = {}
for f in sorted(glob.glob(f'{D}/out/*.json')):
    for k, v in json.load(open(f, encoding='utf-8')).items(): new[int(k)] = v
# the reviewers' rewrites replace the writers' (rout/*.json: {line: {fix, why}}), then my own (mine.json: {line: text})
fixed = {}
for f in sorted(glob.glob(f'{D}/rout/*.json')):
    for k, v in json.load(open(f, encoding='utf-8')).items():
        if int(k) in new and v.get('fix'): new[int(k)] = v['fix'].strip(); fixed[int(k)] = v.get('why', '')
if os.path.exists(f'{D}/mine.json'):
    for k, v in json.load(open(f'{D}/mine.json', encoding='utf-8')).items(): new[int(k)] = v
print('reviewers rewrote', len(fixed), 'rows; by rule:', sorted(__import__('collections').Counter(w.strip()[:1] for w in fixed.values()).items()))
flags, lens_o, lens_n, same = [], [], [], 0
def keys(t):
    """names and numbers: capitalised words not opening a sentence, and anything with a digit"""
    out = set()
    for m in re.finditer(r'[A-Za-zА-Яа-яЁё-]*\d[\w.:-]*|(?<![.?!»"«:]\s)(?<!^)\b[А-ЯЁA-Z][а-яёa-z]{3,}', vis(t)):
        out.add(stem(m.group(0)) if not any(c.isdigit() for c in m.group(0)) else re.sub(r'\D+$', '', m.group(0)))
    return out
done_chunks = {int(os.path.basename(f)[:2]) for f in glob.glob(f'{D}/out/*.json')}
order = sorted(old)
for i, n in enumerate(order):
    if i // 100 not in done_chunks: continue
    o = old[n]
    if n not in new: flags.append((n, 'MISSING', o, '')); continue
    t = new[n].strip(); f = []
    if t.replace(NB, ' ') == o.replace(NB, ' ').strip(): t = o          # nothing but spacing differs: the original stays
    elif NB in o: t = nbsp(t.replace(NB, ' '))                            # the row keeps the page's non-breaking spaces
    new[n] = t
    lens_o.append(len(vis(o))); lens_n.append(len(vis(t)))
    if '<' in o: new[n] = t = o   # rows with the owner's own markup (a quoted verse, a note after <br>) stay as they are
    if t == o: same += 1; continue
    if t != t.strip() or '\n' in t or '\t' in t: f.append('whitespace')
    if '—' in t: f.append('long dash')
    if len(vis(t)) > len(vis(o)): new[n] = t = o; same += 1; continue   # never longer: the original stays
    if len(vis(t)) > 200: f.append(f'{len(vis(t))} chars')
    if '?' in o and '?' not in t: f.append('no ?')
    sp = lambda x: x.replace(NB, ' ')
    if any(sp(l) not in sp(o) for l in LINK.findall(t)): f.append('link changed')
    lost_l = [l for l in LINK.findall(o) if sp(l) not in sp(t)]
    if lost_l: f.append('link dropped: ' + ' '.join(re.sub(r'\(.*', '', l) for l in lost_l))
    so = {stem(w) for w in W.findall(vis(o))}
    novel = sorted({w for w in W.findall(vis(t)) if stem(w) not in so and stem(w) not in GLUE})
    if novel: f.append('new: ' + ', '.join(novel))
    lost = sorted(keys(o) - keys(t) - {stem(w) for w in W.findall(vis(t))})
    if lost: f.append('lost: ' + ', '.join(lost))
    if re.search(r'_|\*\*', t) and not re.search(r'_|\*\*', o): f.append('emphasis')
    if f: flags.append((n, '; '.join(f), o, t))
with open(f'{D}/flags.txt', 'w', encoding='utf-8') as fh:
    for n, why, o, t in flags: fh.write(f'{n} [{why}]\n  было: {o}\n  стало: {t}\n\n')
q = lambda a, p: sorted(a)[int(len(a) * p)] if a else 0
print(f'rows {len(lens_n)} unchanged {same} flagged {len(flags)}; visible length median {q(lens_o,.5)} -> {q(lens_n,.5)}, p90 {q(lens_o,.9)} -> {q(lens_n,.9)}, max {max(lens_o or [0])} -> {max(lens_n or [0])}')
import collections
print(collections.Counter(re.split(r'[:;]', w)[0].strip() if not w[0].isdigit() else 'over 200' for _, why, _, _ in flags for w in why.split('; ')).most_common())
if WRITE:
    hard = [x for x in flags if x[1] == 'MISSING' or re.search(r'whitespace|long dash|link changed|emphasis', x[1])]
    if hard: sys.exit(f'{len(hard)} hard problems, nothing written: ' + ', '.join(str(x[0]) for x in hard[:20]))
    L = open(f'{R}/vrajendra.md', encoding='utf-8').read().split('\n'); k = 0
    for n, t in new.items():
        h, body, tail = parse(L[n - 1])
        if body != old[n]: sys.exit(f'line {n} changed since prep, nothing written')
        if t != body: L[n - 1] = h + t + tail; k += 1
    open(f'{R}/vrajendra.md', 'w', encoding='utf-8').write('\n'.join(L))
    print('written', k)
