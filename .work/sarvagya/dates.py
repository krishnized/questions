"""dates.py [--print [regex]]: run after every `lec.py plan sarvagya`; sets each recording's heading, date and iso from its title.
His titles date a talk in many forms: 30.09.2026, 21.06.26 (two-digit year), 2022.11.20, 2022.5.6, 12.03 2025, glued to the
place (8.11.24.Вриндаван), a year typed wrong (28.12.2028). heading() in lec.py reads only four-digit years and keeps glued
dates in the text. Here the date is found (the last one in the title that a calendar and the upload date allow: a talk is
not after its upload, and a two-digit year is not more than three years before it; otherwise the upload date is the date),
cut out with its punctuation, and the place that follows it is joined with commas («ШБ 3.5.18. Вопросы на благо всех,
Астана»); the rest goes through heading() for lecturer.json's `strip`. A recording whose upload date is not known yet
(no captions) keeps plan's heading until it is. --print: every long title of the listing, nothing written."""
import datetime as dt, importlib.util, json, os, re, sys
S, R = os.environ['S'], os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PR = '--print' in sys.argv; RX = re.compile(sys.argv[2]) if PR and len(sys.argv) > 2 else None
sys.argv = ['lec.py', 'noop', 'sarvagya']
spec = importlib.util.spec_from_file_location('lec', f'{R}/.work/lectures/lec.py'); L = importlib.util.module_from_spec(spec); spec.loader.exec_module(L)
NOT = r'(?<!ШБ )(?<!ШБ)(?<!БГ )(?<!БГ)(?<!ЧЧ )(?<!\d)(?<!\d\.)'           # a verse is not a date: ШБ 1.9.24
PATS = [(re.compile(r'(?<!\d)(?<!\d\.)(\d{4})[.-](\d{1,2})[.-](\d{1,2})(?![\d])'), 'ymd'),
        (re.compile(r'(?<!\d)(?<!\d\.)(\d{1,2})[./](\d{1,2})[./ ](\d{4})(?!\d)'), 'dmy'),
        (re.compile(NOT + r'(\d{1,2})\.(\d{1,2})\.(\d{2})(?![\d])'), 'dmyy')]


def when(title, up):
    """(start, end, date or None) of the title's date token; date None: a token that cannot be the date (cut, upload used)"""
    u = dt.date(int(up[:4]), int(up[4:6]), int(up[6:])) if up else None
    best = None
    for rx, kind in PATS:
        for m in rx.finditer(title):
            a, b, c = (int(x) for x in m.groups())
            y, mo, d = (a, b, c) if kind == 'ymd' else (c if kind == 'dmy' else 2000 + c, b, a)
            if kind == 'ymd' and mo > 12 >= d: mo, d = d, mo
            try: x = dt.date(y, mo, d)
            except ValueError: continue
            if kind == 'dmyy' and not (2010 <= y <= 2026 and (u is None or u - dt.timedelta(3 * 366) <= x)): continue
            ok = u is None or x <= u + dt.timedelta(2)
            if kind != 'dmyy' or ok:                                       # a four-digit token is a date even when typed wrong
                if best is None or m.start() > best[0]: best = (m.start(), m.end(), x if ok else None)
    return best


def head(title, up):
    w = when(title, up)
    if w:
        a, b, x = w
        left, right = title[:a].rstrip(' .,:;–-'), title[b:].lstrip(' .,:;–-')
        if left and right: right = re.sub(r'\.\s+(?=\S)', ', ', right)   # after the date: the place and the audience
        elif left and (m := re.search(r'^(.+\S)\.\s+([^.\d#]+)$', left)) and len(m[2].split()) <= 3:
            left = f'{m[1]}, {m[2]}'                                   # a date at the end: a short last part is the place
        title = left + (', ' if left and right else '') + right
    h = L.heading(title, up or '19700101')[0]
    x = w and w[2] or (dt.date(int(up[:4]), int(up[4:6]), int(up[6:])) if up else None)
    return h, x and f'{x.day} {L.MON[x.month - 1]} {x.year}', x and x.isoformat()


if PR:
    meta = {l.split('\t')[0]: l.split('\t')[1] for l in open(f'{S}/sarvagya/subs/meta.tsv', encoding='utf-8')}
    for l in open(f'{S}/{L.LEC["listing"]}', encoding='utf-8'):
        vid, sec, _, title = l.rstrip('\n').split('\t')[:4]
        if int(sec) < 1200: continue
        line = f'{vid} | ' + ' | '.join(str(x) for x in head(title, meta.get(vid))) + f' | {title}'
        if not RX or RX.search(line): print(line)
    sys.exit()
P = L.load(L.PROG); n = 0
for vid, rec in P['recordings'].items():
    if not rec.get('upload') or rec.get('upload') == 'hand': continue
    h, d, iso = head(rec['title'], rec['upload'])
    if (rec.get('heading'), rec.get('date'), rec.get('iso')) != (h, d, iso): rec.update(heading=h, date=d, iso=iso); n += 1
L.save(L.PROG, P)
print('dates.py: headings set', n)
