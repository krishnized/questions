"""Distinct Q&A events from the two channel listings, newest first.
usage: events.py <cccp dir> <repo dir>  -> writes <cccp>/events.json, prints a summary
A ЗАПИСЬ entry is a copy of the longest non-ЗАПИСЬ entry with the same date and is kept as its fallback (alt);
with no such entry it is an event of its own. "ЧАСТЬ N" entries are separate parts, not copies."""
import json, re, sys
C, R = sys.argv[1], sys.argv[2]
Q = re.compile(r'Вопросы и ответы|Ответы на вопросы', re.I)
DATE = re.compile(r'(\d{1,2})[/.](\d{1,2})[/.](\d{2,4})')
done = {r['id'] for r in json.load(open(f'{R}/.work/cccp/progress.json', encoding='utf-8'))['recordings']}


def rest(t):
    """title after the leading markers and date, folded, for copy matching"""
    t = re.sub(r'^\s*(ЗАПИСЬ\s*)', '', t)
    t = DATE.sub('', t, count=1)
    return re.sub(r'[^\w]+', ' ', t.lower()).strip()


ents = []
for f in ('live-streams.tsv', 'live-videos.tsv'):
    for l in open(f'{C}/{f}', encoding='utf-8'):
        i, s, t = l.rstrip('\n').split('\t', 2)
        if not Q.search(t): continue
        m = DATE.search(t)
        d = None
        if m:
            dd, mm, yy = int(m[1]), int(m[2]), int(m[3])
            d = f'{yy + 2000 if yy < 100 else yy:04d}-{mm:02d}-{dd:02d}'
        ents.append({'id': i, 'secs': int(s) if s.isdigit() else 0, 'title': t, 'date': d,
                     'copy': 'ЗАПИСЬ' in t[:12].upper(), 'rest': rest(t)})
main = [e for e in ents if not e['copy']]
events = []
for e in main: events.append({**e, 'alt': None})
for c in (e for e in ents if e['copy']):
    twins = [m for m in events if m['date'] and m['date'] == c['date'] and not m['copy']]
    twin = max(twins, key=lambda m: m['secs']) if twins else None
    if twin: twin['alt'] = twin['alt'] or c['id']
    else: events.append({**c, 'alt': None})
events = [e for e in events if e['id'] not in done and e['alt'] not in done]
events.sort(key=lambda e: (e['date'] or '0000', e['secs']), reverse=True)
json.dump(events, open(f'{C}/events.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('entries', len(ents), 'events left', len(events), 'with ЗАПИСЬ fallback', sum(bool(e['alt']) for e in events),
      'undated', sum(not e['date'] for e in events), 'hours', round(sum(e['secs'] for e in events) / 3600, 1))
for e in events[:16]: print(e['date'], e['id'], e['secs'], e['alt'], e['title'][:80])
print('...'); [print(e['date'], e['id'], e['title'][:80]) for e in events if not e['date']]
