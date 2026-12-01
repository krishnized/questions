"""Lectures of Чайтанья Чандра Чаран прабху into the store of cccp.md, so that .work/cccp/bin/md.py stays its only writer.
Needs S = the scratch root. Run from the repo root.

  export.py dups      mark as 'duplicate' every recording with a tail that repeats, by date and text, a recording on the
                      page or an earlier one of this listing (run after lec.py plan, before prep)
  export.py <N> ...   copy the written recordings of lecture batches N: .work/cccpl/rows/<id>.json -> .work/cccp/rows/<id>.json
                      (rows gain 'name': null, the scout's drops kept), and append each recording to .work/cccp/progress.json
                      with status 'written', 'source': 'lecture'. An entry of an earlier export of the same recording is
                      replaced (a second look, lec.py again: the rows as apply joined them, the drops of both looks kept,
                      and `dups` leaves it alone); any other existing entry is never touched, and a recording already there from Q&A is refused,
                      as is one whose section md.py keeps as it is (in cccp.md, not in progress.json: the 2024 interview).
Then: python3 -I .work/cccp/bin/md.py . and python3 -I $S/cccp/verify/check.py . $S

Same event twice (a stream and its copy, a Q&A clip cut from a lecture): the same date and over half of the smaller
recording's 8-word shingles shared, as cccp/bin/prep.py tests Q&A recordings. Of two lectures the longer one is kept."""
import glob, json, os, re, sys
R = os.getcwd(); S = os.environ['S']
sys.path.insert(0, f'{R}/.work/cccp/bin')
from j3 import words
CP, LP = f'{R}/.work/cccp/progress.json', f'{R}/.work/cccpl/progress.json'
load = lambda p: json.load(open(p, encoding='utf-8'))
save = lambda p, x: json.dump(x, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
MON = 'января февраля марта апреля мая июня июля августа сентября октября ноября декабря'.split()


def caps(vid):
    return (glob.glob(f'{S}/cccp/subs/{vid}.ru-orig.json3') + glob.glob(f'{S}/cccp/lsubs/{vid}.ru-orig.json3')
            + glob.glob(f'{S}/cccp/subs/{vid}*.json3') or [None])[0]


SH = {}
def shingles(vid):
    if vid not in SH:
        f = caps(vid); w = [x.lower() for _, x in words(f) if not x.startswith('[')] if f else []
        SH[vid] = {' '.join(w[i:i + 8]) for i in range(0, max(0, len(w) - 8), 3)}
    return SH[vid]


def twin(vid, iso, others):
    """the first of others [(id, iso)] on the same date sharing over half of the smaller text, with the share"""
    for o, d in others:
        if o == vid or d != iso: continue
        a, b = shingles(vid), shingles(o)
        ov = len(a & b) / max(1, min(len(a), len(b)))
        if ov > 0.5: return o, ov
    return None, 0


page = lambda C: [(r['id'], r.get('iso') or iso_of(r['date'])) for r in C['recordings'] if r.get('source') != 'lecture']
hand = lambda C: {m[1] for m in re.finditer(r'^## \[.*\]\(https://(?:youtu\.be/|www\.youtube\.com/live/)([\w-]{11})\)',
                                            open(f'{R}/cccp.md', encoding='utf-8').read(), re.M)} - {r['id'] for r in C['recordings']}   # sections md.py keeps as they are (the 2024 interview)
iso_of = lambda d: (lambda p: f'{int(p[2]):04d}-{MON.index(p[1]) + 1:02d}-{int(p[0]):02d}')(d.split())

if sys.argv[1] == 'dups':
    C, L = load(CP), load(LP); recs = L['recordings']
    keep = sorted(((v, r) for v, r in recs.items() if r['status'] in ('tail', 'scouting', 'written', 'empty')),
                  key=lambda x: (x[1]['status'] == 'tail' and 'again' not in x[1], -x[1]['sec']))   # scouted first (a second look too), then the longer
    seen, H = [], hand(C)
    for v, r in keep:
        o, ov = (v, 1.0) if v in H else twin(v, r['iso'], page(C))
        where = 'cccp.md'
        if not o: (o, ov), where = twin(v, r['iso'], seen), 'this listing'
        if o and r['status'] == 'tail' and 'again' not in r:
            r.update(status='duplicate', dup_of=o); print(v, r['date'], f'duplicates {o} on {where} ({ov:.0%})', '|', r['title'][:60])
        elif o: print(v, 'SCOUTED, yet repeats', o, f'({ov:.0%}): decide by hand')
        else: seen.append((v, r['iso']))
    save(LP, L)
    sys.exit()

C, L = load(CP), load(LP); have, H = {r['id']: k for k, r in enumerate(C['recordings'])}, hand(C)
for vid, rec in sorted(L['recordings'].items(), key=lambda x: x[1]['order']):
    if rec.get('batch') not in sys.argv[1:]: continue
    k = have.get(vid)
    if rec['status'] == 'empty' and k is not None and C['recordings'][k].get('source') == 'lecture':   # every row dropped since
        C['recordings'][k]['status'] = 'empty'   # md.py keeps a section it does not write, so the old one must go by hand
        print(vid, 'NOW EMPTY: delete its section from cccp.md by hand, md.py will not'); continue
    if rec['status'] != 'written': continue
    h, d = rec['heading'], rec['date']
    bad = [w for w, x in (('no heading', not h.strip()), ('«Ответы на вопросы» in heading', re.search(r'(?i)ответы на вопросы', h)),
                          ('a date left in heading', re.search(r'\d{1,2}/\d{1,2}/\d{2,4}|(?<![\d.])\d{1,2}\.\d{1,2}\.\d{4}(?![\d.])', h)),   # not a verse 1.3.28
                          ('date not «D месяца YYYY»', not re.fullmatch(r'\d{1,2} (?:' + '|'.join(MON) + r') \d{4}', d))) if x]
    if k is not None and C['recordings'][k].get('source') != 'lecture': bad.append('already on the page as a Q&A recording')
    if vid in H: bad.append('a section kept by hand on the page, outside .work/cccp/progress.json')
    o, ov = twin(vid, rec['iso'], page(C))
    if o: bad.append(f'repeats {o} on the page ({ov:.0%} shared text)')
    if bad: print(vid, 'NOT EXPORTED:', '; '.join(bad)); continue
    src, chk = load(f'{R}/.work/cccpl/rows/{vid}.json'), load(f'{S}/cccpl/checked/{vid}.json')
    rows = [{'sec': r['sec'], 'label': r['label'], 'q': r['q'], 'name': None, 'tags': r['tags'], 'source': r['source'],
             'ctx': r['ctx'], 'a': r['a'], 'a_at': r['a_at']} for r in src['rows']]
    new, prev = [dict(x, by='scout') for x in chk.get('dropped', [])], f'{R}/.work/cccp/rows/{vid}.json'
    old = load(prev)['dropped'] if k is not None and os.path.exists(prev) else []   # a second look's check holds only its own drops
    save(prev, {'id': vid, 'heading': h, 'date': d, 'rows': rows, 'dropped': new + [x for x in old if x not in new], 'format': src['format']})
    e = {'id': vid, 'secs': rec['sec'], 'title': rec['title'], 'heading': h, 'date': d, 'iso': rec['iso'], 'alt': None,
         'caps': f'{vid}.ru-orig.json3', 'status': 'written', 'source': 'lecture', 'batch': f"L{rec['batch']}", 'from': rec['from'],
         'rows': len(rows), 'answers': sum(bool(r['a']) for r in rows), 'dropped': rec.get('drops', 0), 'named': 0,
         'ctx': sum(bool(r['ctx']) for r in rows), 'read': sum(r['source'] == 'read' for r in rows),
         'paraphrase': sum(r['source'] == 'paraphrase' for r in rows), 'scout_tokens': rec.get('tokens')}
    if k is None: C['recordings'].append(e); have[vid] = len(C['recordings']) - 1
    else: C['recordings'][k] = e
    print(vid, d, len(rows), 'rows |', h)
save(CP, C)
