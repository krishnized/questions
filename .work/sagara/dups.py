"""dups.py [id=keep ...]: pairs of captioned recordings within 3 days of each other (title or upload date) sharing over 10% of the
smaller one's 5-word shingles (a session uploaded twice: bvg measured 36-41% for a pair, 0.1% for two lectures of a series).
With id=keep arguments: mark id 'duplicate' with dup_of=keep in progress.json (plan keeps that status)."""
import json, os, re, sys, datetime
sys.path.insert(0, '/Users/div/projects/@krishnized/questions/.work/cccp/bin'); from j3 import words
S = os.environ['S']; P = '/Users/div/projects/@krishnized/questions/.work/sagara/progress.json'
pr = json.load(open(P, encoding='utf-8')); R = pr['recordings']
if len(sys.argv) > 1:
    for a in sys.argv[1:]:
        d, k = a.split('='); R[d].update(status='duplicate', dup_of=k); print('marked', d, 'duplicate of', k)
    json.dump(pr, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); sys.exit()
def day(r):
    i = r.get('iso') or ''
    try: return datetime.date(int(i[:4]), int(i[5:7]), max(1, int(i[8:10])))
    except ValueError: return None
C = f'{S}/sagara/subs'; sh = {}
for f in os.listdir(C):
    if not f.endswith('.json3'): continue
    v = f.split('.')[0]
    if v not in R: continue
    w = [re.sub(r'[^а-яёa-z]', '', x.lower()) for _, t in words(f'{C}/{f}') for x in t.split()]
    w = [x for x in w if x]; sh[v] = {' '.join(w[i:i + 5]) for i in range(len(w) - 4)}
ids = sorted(sh)
for i, a in enumerate(ids):
    for b in ids[i + 1:]:
        da, db = day(R[a]), day(R[b])
        if not da or not db or abs((da - db).days) > 3 or not sh[a] or not sh[b]: continue
        s = len(sh[a] & sh[b]) / min(len(sh[a]), len(sh[b]))
        if s > 0.10: print(f'{s:.0%}', a, R[a].get('status'), R[a]['sec'], R[a]['title'][:60], '||', b, R[b].get('status'), R[b]['sec'], R[b]['title'][:60])
