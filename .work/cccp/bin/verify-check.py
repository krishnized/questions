"""Independent check of the pilot rows in cccp.md: format, times, tags, dashes, and words against the captions."""
import re, json, sys, os, glob
ROOT, S = sys.argv[1], sys.argv[2]
vocab = set(re.findall(r'^- ([^:\s]+):', open(ROOT + '/.work/tags.md', encoding='utf-8').read(), re.M))
lines = open(ROOT + '/cccp.md', encoding='utf-8').read().split('\n')
HEAD = re.compile(r'^## \[([^\]]+)\]\(https://youtu\.be/([\w-]{11})\) (\d{1,2} [а-я]+ \d{4})$')
ROW = re.compile(r'^\* \[((?:\d+:)?\d{1,2}:\d{2})\]\(https://youtu\.be/([\w-]{11})\?t=(\d+)s\) — (?:_([^_]+)_: )?(.+?)((?: \[#[^\]]+\]\(#[^)]+\))*)$')
def secs(label):
    p = [int(x) for x in label.split(':')]
    return p[0] * 3600 + p[1] * 60 + p[2] if len(p) == 3 else p[0] * 60 + p[1]
def caps(vid):
    f = (glob.glob(f'{S}/cccp/subs/{vid}*.json3') + glob.glob(f'{S}/cccp/lsubs/{vid}*.json3') or [None])[0]
    if not f: return None
    out = []
    for e in json.load(open(f, encoding='utf-8'))['events']:
        t = ''.join(s.get('utf8', '') for s in e.get('segs', []))
        if t.strip(): out.append((e['tStartMs'] / 1000, t))
    return out
norm = lambda s: re.sub(r'[^а-яa-z0-9 ]', ' ', s.lower().replace('ё', 'е'))
stem = lambda w: w[:5]
start = next(i for i, l in enumerate(lines) if l.startswith('## '))
vid, cap, n, bad, low, prev = None, None, 0, [], [], -1
OWN = {'NTBed78dqdc'}   # the owner's own section: his answer wording is kept as he wrote it
ANS = re.compile(r'^  _(.+)_$')
pend, na, alow = None, 0, []
def answer(until):
    # the answer in brief must rest on the captions between its question and the next one
    global pend
    if pend and cap:
        i, a, t = pend
        win = norm(' '.join(x for s, x in cap if t - 15 <= s <= (until + 10 if until else t + 900)))
        ws = {stem(w) for w in norm(a).split() if len(w) >= 5}
        if ws and sum(1 for w in ws if w in win) / len(ws) < 0.6: alow.append((i, vid, a[:80]))
    pend = None
names, tagc, sent = [], {}, {}
for i, l in enumerate(lines[start:], start + 1):
    if l.startswith('## '):
        answer(None)
        h = HEAD.match(l)
        if not h: bad.append((i, 'heading', l[:80])); continue
        vid, cap, prev = h.group(2), caps(h.group(2)), -1
        if cap is None: bad.append((i, 'no captions on disk', vid))
        continue
    if not l.strip(): continue
    a = ANS.match(l)
    if a:
        na += 1
        if prev < 0 or pend: bad.append((i, 'answer line without its question', l[:60]))
        if vid not in OWN and '—' in a[1]: bad.append((i, 'em-dash in answer', a[1][:60]))
        if len(a[1]) > 260 or '_' in a[1]: bad.append((i, 'answer length or emphasis', len(a[1])))
        pend = (i, a[1], prev); continue
    r = ROW.match(l)
    if not r: bad.append((i, 'row format', l[:90])); continue
    n += 1
    label, rid, t, name, text, tags = r.groups()
    t = int(t)
    answer(t)
    if rid != vid: bad.append((i, 'video id differs from heading', rid))
    if secs(label) != t: bad.append((i, 'label and t differ', f'{label} {t}'))
    if t <= prev: bad.append((i, 'not ascending', label))
    prev = t
    tl = re.findall(r'\[#([^\]]+)\]\(#([^)]+)\)', tags)
    if not 1 <= len(tl) <= 3: bad.append((i, 'tag count', len(tl)))
    for a, b in tl:
        if a != b: bad.append((i, 'tag link differs', a))
        if a not in vocab: bad.append((i, 'tag not in vocabulary', a))
        tagc[a] = tagc.get(a, 0) + 1
    if '—' in text: bad.append((i, 'em-dash in text', label))
    if '  ' in text or text != text.strip(): bad.append((i, 'spacing', label))
    k = len(re.findall(r'[.?!…](?:\s|$)', text)); sent[k] = sent.get(k, 0) + 1
    if '?' not in text: bad.append((i, 'no question mark', label + ' ' + text[:60]))
    if name: names.append((vid, label, name))
    if cap:
        win = norm(' '.join(x for s, x in cap if t - 20 <= s <= t + 150))
        ws = {stem(w) for w in norm(text).split() if len(w) >= 5}
        hit = sum(1 for w in ws if w in win)
        ratio = hit / max(1, len(ws))
        if ratio < 0.5: low.append((round(ratio, 2), vid, label, text[:70]))
        if cap[-1][0] < t: bad.append((i, 'time after end of captions', label))
answer(None)
print(n, 'rows;', na, 'answers;', len(vocab), 'tags in vocabulary')
print('answers resting on under 60% of their word stems:', len(alow)); [print('  ', b) for b in alow]
print('problems:', len(bad)); [print('  ', b) for b in bad]
print('sentences per row:', dict(sorted(sent.items())))
print('names:', names)
print('rows with under half of their word stems in captions (-20s..+150s):', len(low)); [print('  ', x) for x in sorted(low)]
print('top tags:', sorted(tagc.items(), key=lambda x: -x[1])[:12])
