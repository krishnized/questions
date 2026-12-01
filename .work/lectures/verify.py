"""Independent check of a finished lecturer page: format, order, times, tags, dashes, lengths, and words against the captions.
usage: verify.py <repo> <scratch root S> <slug>      reads <repo>/<slug>.md and S/<slug>/subs/<id>.ru-orig.json3
It shares no code with lec.py on purpose. Prints 'problems: N' (must be 0) and lists rows worth reading."""
import glob, json, re, sys
ROOT, S, SLUG = sys.argv[1:4]
vocab = set(re.findall(r'^- ([^:\s]+):', open(f'{ROOT}/.work/tags.md', encoding='utf-8').read(), re.M))
lines = open(f'{ROOT}/{SLUG}.md', encoding='utf-8').read().split('\n')
MON = 'января февраля марта апреля мая июня июля августа сентября октября ноября декабря'.split()
MNOM = 'январь февраль март апрель май июнь июль август сентябрь октябрь ноябрь декабрь'.split()
HEAD = re.compile(r'^## \[([^\[\]]+)\]\(https://youtu\.be/([\w-]{11})\)(?: ((?:\d{1,2} )?[а-я]+ \d{4}|\d{4}))?$')
# A lecturer whose recordings were uploaded years after the talks (`"undated": true` in lecturer.json) may have sections with
# a year alone or with no date; they follow the dated ones. Everyone else must date every section.
UNDATED = json.load(open(f'{ROOT}/.work/{SLUG}/lecturer.json', encoding='utf-8')).get('undated', False)
ROW = re.compile(r'^\* \[((?:\d+:)?\d{1,2}:\d{2})\]\(https://youtu\.be/([\w-]{11})\?t=(\d+)s\) — (?:_([^_]+)_: )?(.+?)((?: \[#[^\]]+\]\(#[^)]+\))+)$')
ANS = re.compile(r'^  _(.+)_$')
norm = lambda s: re.sub(r'[^а-яa-z0-9 ]', ' ', s.lower().replace('ё', 'е'))
stem = lambda w: w[:5]


def secs(label):
    p = [int(x) for x in label.split(':')]
    return p[0] * 3600 + p[1] * 60 + p[2] if len(p) == 3 else p[0] * 60 + p[1]


def iso(d):
    p = d.split()
    if len(p) == 1: return (int(p[0]), 0, 0)                 # a year alone
    return (int(p[2]), MON.index(p[1]) + 1, int(p[0])) if len(p) == 3 else (int(p[1]), MNOM.index(p[0]) + 1, 0)


def caps(vid):
    f = (glob.glob(f'{S}/{SLUG}/subs/{vid}*.json3') or [None])[0]
    if not f: return None
    line = lambda e: ' '.join(w for s in e.get('segs', []) if (w := s.get('utf8', '').strip()))   # YouTube's words carry a leading space, Whisper's (asr.py) none
    return [(e['tStartMs'] / 1000, line(e)) for e in json.load(open(f, encoding='utf-8'))['events'] if line(e)]


bad, low, alow, qlen, alen, seen = [], [], [], [], [], set()
if lines[0] != '---' or not any(l.startswith('author: ') for l in lines[1:8]): bad.append((1, 'front matter', lines[0]))
start = next(i for i, l in enumerate(lines) if l.startswith('## '))
vid, cap, prev, pend, last_date, rows = None, None, -1, None, None, 0


def answer(until):
    """the answer in brief must rest on the captions between its question and the next one"""
    global pend
    if pend and cap:
        i, a, t = pend
        win = norm(' '.join(x for s, x in cap if t - 15 <= s <= (until + 10 if until is not None else t + 900)))
        ws = {stem(w) for w in norm(a).split() if len(w) >= 5}
        if ws and sum(w in win for w in ws) / len(ws) < 0.6: alow.append((i, vid, a[:90]))
    pend = None


for i, l in enumerate(lines[start:], start + 1):
    if l.startswith('## '):
        answer(None)
        h = HEAD.match(l)
        if not h: bad.append((i, 'heading', l[:90])); vid = None; continue
        vid, cap, prev = h[2], caps(h[2]), -1
        if vid in seen: bad.append((i, 'section repeated', vid))
        seen.add(vid)
        if '—' in h[1]: bad.append((i, 'long dash in heading', h[1]))
        if h[3] is None or len(h[3]) == 4:
            if not UNDATED: bad.append((i, 'heading without a full date', l[:90]))
        if h[3] is None: last_date = (0, 0, 0)               # undated sections come last; nothing dated may follow one
        else:
            d = iso(h[3])
            if last_date and d > last_date: bad.append((i, 'not newest first', h[3]))
            last_date = d
        if cap is None: bad.append((i, 'no captions on disk', vid))
        continue
    if not l.strip(): continue
    a = ANS.match(l)
    if a:
        if prev < 0 or pend: bad.append((i, 'answer line without its question', l[:60]))
        if '—' in a[1]: bad.append((i, 'long dash in answer', a[1][:60]))
        if len(a[1]) > 220 or '_' in a[1]: bad.append((i, 'answer length or underscore', len(a[1])))
        alen.append(len(a[1])); pend = (i, a[1], prev); continue
    r = ROW.match(l)
    if not r: bad.append((i, 'row format', l[:90])); continue
    rows += 1
    lab, rid, t, ctx, text, tags = r.groups(); t = int(t)
    answer(t)
    if rid != vid: bad.append((i, 'video id differs from heading', rid))
    if secs(lab) != t: bad.append((i, 'label and t differ', f'{lab} {t}'))
    if t <= prev: bad.append((i, 'not ascending', lab))
    prev = t
    tl = re.findall(r'\[#([^\]]+)\]\(#([^)]+)\)', tags)
    if not 1 <= len(tl) <= 3: bad.append((i, 'tag count', len(tl)))
    for x, y in tl:
        if x != y or x not in vocab: bad.append((i, 'tag', x))
    if '—' in text or (ctx and '—' in ctx): bad.append((i, 'long dash in question', lab))
    if '  ' in text or text != text.strip(): bad.append((i, 'spacing', lab))
    if '?' not in text: bad.append((i, 'no question mark', lab))
    if len(text) > 250: bad.append((i, 'question over 250', len(text)))
    if ctx and len(ctx.split()) > 4: bad.append((i, 'context over four words', ctx))
    qlen.append(len(text))
    if cap:
        if cap[-1][0] < t: bad.append((i, 'time after end of captions', lab))
        win = norm(' '.join(x for s, x in cap if t - 20 <= s <= t + 150))
        ws = {stem(w) for w in norm(text).split() if len(w) >= 5}
        ratio = sum(w in win for w in ws) / max(1, len(ws))
        if ratio < 0.5: low.append((round(ratio, 2), vid, lab, text[:70]))
answer(None)
med = lambda v: sorted(v)[len(v) // 2] if v else 0
print(f'{rows} rows, {len(alen)} answers, {len(seen)} sections; question median {med(qlen)} max {max(qlen or [0])}; answer median {med(alen)} max {max(alen or [0])}')
print('problems:', len(bad)); [print('  ', b) for b in bad]
print('answers resting on under 60% of their word stems:', len(alow)); [print('  ', b) for b in alow]
print('rows with under half of their word stems in captions (-20s..+150s):', len(low)); [print('  ', x) for x in sorted(low)]
