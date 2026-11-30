"""Question intros in the captions of Vrajendra's episodes that have no row near them. usage: missing.py <scratch> [-v]"""
import json, re, os, sys, bisect, collections
S = sys.argv[1]
L = open('vrajendra.md', encoding='utf-8').read().split('\n')
R = re.compile(r'^\* \[([^\]]*)\]\(https://youtu\.be/([\w-]{11})\?t=[^)]*\)')
lab = lambda s: sum(int(x) * 60 ** k for k, x in enumerate(reversed(s.split(':'))))
rows, order = collections.defaultdict(list), []
for l in L:
    m = R.match(l)
    if m and re.fullmatch(r'\d+(:\d+)+', m[1]): rows[m[2]].append(lab(m[1]))
    h = re.match(r'^## \[([^\]]*)\]\(https://youtu\.be/([\w-]{11})\)', l)
    if h: order.append((h[2], h[1]))
INTRO = re.compile(r'(?:(?:далее|дальше|затем|следующий вопрос|ещ[её] вопрос|вопрос от)\W+(?:\w+\W+){0,6}?(?:спрашива\w+|пиш\w+|зада[её]т\w* вопрос|задал\w* вопрос)|(?:\w+\W+){1,3}(?:спрашивает|спрашивают|зада[её]т вопрос|интересуется)\s*:?|следующий вопрос)', re.I)
ROWTXT = collections.defaultdict(list)
RT = re.compile(r'^\* \[[^\]]*\]\(https://youtu\.be/([\w-]{11})\?t=[^)]*\)(.*)$')
for l in L:
    m = RT.match(l)
    if m: ROWTXT[m[1]].append(re.sub(r'\[#[^\]]*\]\([^)]*\)', '', m[2]).replace('\xa0', ' '))
STOP = set('далее дальше спрашивает спрашивают пишет вопрос который которая также может можно если когда чтобы этого этот есть было быть очень просто тогда потому значит такой такая следующий задает задаёт'.split())
st = lambda x: {w.lower().replace('ё', 'е')[:5] for w in re.findall(r'[А-Яа-яЁё]{5,}', x) if w.lower() not in STOP}
out = []
for v, title in order:
    p = f'{S}/vraj/subs/{v}.ru-orig.json3'
    if not os.path.exists(p): continue
    txt, pos = '', []
    for e in json.load(open(p))['events']:
        for s in e.get('segs') or []:
            if s.get('utf8', '').strip(): pos.append((len(txt), (e.get('tStartMs', 0) + s.get('tOffsetMs', 0)) / 1000)); txt += s['utf8'].strip() + ' '
    starts, last = [x for x, _ in pos], -99
    for m in INTRO.finditer(txt):
        t = pos[bisect.bisect_right(starts, m.start()) - 1][1]
        if t - last < 25: continue
        last = t
        if not any(-75 <= r - t <= 45 for r in rows[v]) and max((len(st(txt[m.start():m.start() + 330]) & st(r)) for r in ROWTXT[v]), default=0) < 4:
            near = min(rows[v], key=lambda r: abs(r - t)) if rows[v] else None
            out.append((title, v, int(t), near, txt[m.start():m.start() + 230]))
print(len(out), 'intros with no row within 45 s before or 75 s after')
for title, v, t, near, s in out: print(f'{title} {v} {t//3600}:{t%3600//60:02d}:{t%60:02d} (nearest row {abs(near-t) if near is not None else "-"} s away) | {s[:int(sys.argv[2]) if len(sys.argv)>2 else 140]}')
