"""Validate scout output of one batch and write checked rows.
usage: check2.py <cccp dir> <repo> <batch no>
Per row: t is a transcript line; sec refined from `first`; q 1..250 chars with '?', no em-dash; ctx at most 4 words,
no '_', its stems in the captions -20..+150 s; tags in vocabulary (1-3); name stem near name_t; key-word ratio
(q stems in captions -5..+60 s); 'answer words': at least 3 and 35% of q stems absent from t-5..t+100 but present
in t+100..t+340 (words that may come from his answer). Writes checked2/<id>.json and prints flags."""
import glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from j3 import words, label
C, R, B = sys.argv[1], sys.argv[2], int(sys.argv[3])
VOCAB = set(re.findall(r'^- ([^:\s]+):', open(f'{R}/.work/tags.md', encoding='utf-8').read(), re.M))
fold = lambda s: re.sub(r'[^\w]+', ' ', s.lower().replace('ё', 'е')).split()
stem = lambda w: w[:5] if len(w) >= 6 else w[:3]
STOP = set('вопрос вопросы который которая которые может можно нужно если когда почему потому также только этого этому '
           'этот этой этих такой такая такие очень всегда сейчас какой какая какие своей своих чтобы через после быть будет '
           'было были есть себя ведь тогда этом того всего всех'.split())
prog = json.load(open(f'{R}/.work/cccp/progress.json', encoding='utf-8'))
os.makedirs(f'{C}/checked2', exist_ok=True)
for rec in [r for r in prog['recordings'] if r.get('batch') == B]:
    vid = rec['id']
    p = f'{C}/out2/{vid}.json'
    if not os.path.exists(p): print(vid, 'NO OUTPUT'); continue
    try: d = json.load(open(p, encoding='utf-8'))
    except Exception as e: print(vid, 'BAD JSON', e); continue
    ws = words(f"{C}/subs/{rec['caps']}")
    toks = [(t, x) for t, w in ws for x in fold(w)]
    marks = [t for t, w in ws if w.startswith('>>')]
    starts = {int(m) for m in re.findall(r'^\[(\d+)\]', open(f'{C}/tx2/{vid}.txt', encoding='utf-8').read(), re.M)}
    near = lambda a, b: {stem(x) for t, x in toks if a <= t <= b}
    def find(seq, a, b):
        sub = [(t, x) for t, x in toks if a <= t <= b]
        for i in range(len(sub) - len(seq) + 1):
            if all(sub[i + k][1] == seq[k] for k in range(len(seq))): return sub[i][0]
    rows, flags = [], []
    for r in d.get('rows', []):
        f = []
        t = int(r.get('t', -1))
        if t not in starts: f.append('t not a line')
        tf = find(fold(r.get('first', ''))[:3], t - 3, t + 25) if r.get('first') else None
        sec = max(0, int(tf if tf is not None else t) - 1)
        q, ctx, name = r.get('q', ''), r.get('ctx'), r.get('name')
        if not 1 <= len(q) <= 250: f.append(f'q {len(q)} chars')
        if '?' not in q: f.append('no ?')
        if '—' in q or (ctx and '—' in ctx): f.append('em-dash')
        tags = r.get('tags') or []
        if not 1 <= len(tags) <= 3 or set(tags) - VOCAB: f.append(f'tags {tags}')
        if ctx:
            miss = [x for x in fold(ctx) if len(x) >= 3 and stem(x) not in near(t - 20, t + 150)]
            if len(ctx.split()) > 4 or '_' in ctx or not ctx[0].isupper(): f.append(f'ctx form «{ctx}»')
            if miss: f.append(f'ctx not in captions {miss}')
        if name:
            nt = r.get('name_t')
            if nt is None or stem(fold(name)[0]) not in near(nt - 5, nt + 25): f.append(f'name «{name}» not near name_t')
        kw = [x for x in dict.fromkeys(fold(q)) if len(x) >= 5 and x not in STOP and not x.isdigit()]
        ratio = sum(stem(x) in near(sec - 5, sec + 60) for x in kw) / len(kw) if kw else 0
        if ratio < 0.35: f.append(f'keywords {ratio:.2f}')
        ask, ans = near(t - 5, t + 100), near(t + 100, t + 340)
        aw = [x for x in kw if stem(x) not in ask and stem(x) in ans]
        if len(aw) >= 3 and len(aw) >= 0.35 * len(kw): f.append(f'answer words {aw}')
        rows.append({'sec': sec, 'label': label(sec), 'q': q, 'ctx': ctx, 'name': name, 'name_t': r.get('name_t'), 'tags': tags,
                     'source': r.get('source'), 'note': r.get('note'), 'kw': round(ratio, 2), 'flags': f})
        if f: flags.append(f"  {label(sec)} [{sec}] {' | '.join(f)} :: {q[:110]}")
    rows.sort(key=lambda r: r['sec'])
    json.dump({'id': vid, 'rows': rows, 'dropped': d.get('dropped', []), 'format': d.get('format', '')},
              open(f'{C}/checked2/{vid}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    L = sorted(len(r['q']) for r in rows) or [0]
    print(f"{vid} {rec['date']}: rows {len(rows)} dropped {len(d.get('dropped', []))} named {sum(bool(r['name']) for r in rows)} "
          f"ctx {sum(bool(r['ctx']) for r in rows)} median {L[len(L) // 2]} max {L[-1]} flagged {len(flags)}")
    print('\n'.join(flags)) if flags else None
