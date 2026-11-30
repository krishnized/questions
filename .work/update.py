"""What is new on the lecturers' channels, and the queue jobs that fetch it. The manual is .work/update.md.

  S=<scratch dir> python3 -I .work/update.py sources              the registry (.work/sources.json) as a table
  S=...           python3 -I .work/update.py list [slug ...]      queue a listing job per channel tab
  S=...           python3 -I .work/update.py new  [slug ...]      merge the fetched listings into $S/yt/lists/<slug>.tsv
                                                                  and print the recordings the page's store does not know
  S=...           python3 -I .work/update.py caps <slug> [count]  queue caption jobs for unknown-to-disk recordings of
                                                                  20 minutes or more, newest first, interleaved with the queue

Jobs go to $S/yt/queue; the single worker serves them: `python3 -I .work/lectures/yt-worker.py $S/yt` (one process, ever).
A listing row is: id, seconds, upload date or NA, title. S is any working folder (a session scratchpad): nothing in it is
kept by the repository, captions and listings can be fetched again."""
import glob, json, os, re, sys, time
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = os.environ.get('S') or sys.exit('set S to a scratch folder')
Y, LISTS = f'{S}/yt', f'{S}/yt/lists'
SRC = json.load(open(f'{R}/.work/sources.json', encoding='utf-8'))
ID = re.compile(r'^[\w-]{11}$')
MON = 'января февраля марта апреля мая июня июля августа сентября октября ноября декабря'.split()


def known(src):
    """ids the page already accounts for: in its headings, or anywhere in its progress files (written, empty, skipped alike)"""
    ids = set()
    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if ID.match(k): ids.add(k)
                if k in ('id', 'alt', 'caps') and isinstance(v, str) and ID.match(v): ids.add(v)
                walk(v)
        elif isinstance(x, list):
            for v in x: walk(v) if isinstance(v, (dict, list)) else (isinstance(v, str) and ID.match(v) and ids.add(v))
    for p in src['known']:
        if not os.path.exists(f'{R}/{p}'): continue
        if p.endswith('.md'): ids |= set(re.findall(r'^## \[[^\]]*\]\(https://youtu\.be/([\w-]{11})\)', open(f'{R}/{p}', encoding='utf-8').read(), re.M))
        else: walk(json.load(open(f'{R}/{p}', encoding='utf-8')))
    return ids


def when(title):
    """(y, m, d) from a title: 2026.11.22, 2026-11-22, 21/11/2026, 03.02.2024, 12 сентября 2024"""
    if m := re.search(r'(?<!\d)(20\d\d)[.-](\d{2})[.-](\d{2})(?!\d)', title): return int(m[1]), int(m[2]), int(m[3])
    if m := re.search(r'(?<!\d)(\d{1,2})[./](\d{1,2})[./](20\d\d)(?!\d)', title): return int(m[3]), int(m[2]), int(m[1])
    if m := re.search(r'(\d{1,2}) (' + '|'.join(MON) + r') (20\d\d)', title): return int(m[3]), MON.index(m[2]) + 1, int(m[1])


def merged(src):
    """every tab's rows, one per id, newest first by the date in the title (a row without one keeps its neighbour's)"""
    rows, files = {}, sorted(glob.glob(f"{LISTS}/{src['slug']}-*.tsv"))
    for f in files:
        last = None
        for l in open(f, encoding='utf-8'):
            r = l.rstrip('\n').split('\t')
            if len(r) < 4 or not ID.match(r[0]) or r[0] in rows: continue
            if src.get('only') and not re.search(src['only'], r[3], re.I): continue   # a shared archive channel: only his recordings
            r[3] = re.sub(r'\s+', ' ', r[3]).strip()                    # «11 января  2020»: one kind of space, so dates parse
            last = when(r[3]) or (r[2] != 'NA' and (int(r[2][:4]), int(r[2][4:6]), int(r[2][6:]))) or last
            rows[r[0]] = (last or (0, 0, 0), len(rows), r)
    out = [r for _, _, r in sorted(rows.values(), key=lambda x: (tuple(-v for v in x[0]), x[1]))]
    if out: open(f"{LISTS}/{src['slug']}.tsv", 'w', encoding='utf-8').write(''.join('\t'.join(r) + '\n' for r in out))
    return out, files


def secs(r): return float(r[1]) if r[1] not in ('NA', '') else 0


cmd, args = (sys.argv[1] if len(sys.argv) > 1 else 'sources'), sys.argv[2:]
for d in ('queue', 'done', 'lists'): os.makedirs(f'{Y}/{d}', exist_ok=True)
if cmd == 'sources':
    for s in SRC: print(f"{s['slug']:10} {s['page']:13} {s['who']}\n{'':10} {', '.join(s['channels'])}\n{'':10} {s['how']}")
elif cmd == 'list':
    for s in SRC:
        if args and s['slug'] not in args: continue
        for k, ch in enumerate(s['channels']):
            for tab in s.get('tabs', ['videos', 'streams']):
                name = f"{s['slug']}-{k}-{tab}"
                json.dump({'kind': 'list', 'url': f'{ch}/{tab}', 'out': f'{LISTS}/{name}.tsv'}, open(f'{Y}/queue/06-list-{name}.job', 'w'))
                print('queued', name)
        for k, pl in enumerate(s.get('playlists', [])):                # his playlist on someone else's channel, taken whole
            name = f"{s['slug']}-p{k}"
            json.dump({'kind': 'list', 'url': pl, 'out': f'{LISTS}/{name}.tsv'}, open(f'{Y}/queue/06-list-{name}.job', 'w'))
            print('queued', name)
elif cmd == 'new':
    for s in SRC:
        if args and s['slug'] not in args: continue
        rows, files = merged(s)
        if not rows: print(f"{s['slug']}: no listing fetched yet (update.py list {s['slug']})"); continue
        have = known(s); new = [r for r in rows if r[0] not in have]
        age = (time.time() - max(os.path.getmtime(f) for f in files)) / 3600
        print(f"{s['slug']}: {len(rows)} recordings listed {age:.0f} h ago, {len(new)} not known to {s['page']}"
              f" ({sum(secs(r) >= 1200 for r in new)} of 20 minutes or more)")
        for r in new[:int(os.environ.get('SHOW', 12))]: print(f"   {r[0]}  {int(secs(r) // 60):4d} min  {r[3][:100]}")
elif cmd == 'caps':
    s = next(x for x in SRC if x['slug'] == args[0]); count = int(args[1]) if len(args) > 1 else 10 ** 6
    rows, _ = merged(s); sub = f"{S}/{s['subs']}"
    log = open(f'{Y}/log.txt', encoding='utf-8').read() if os.path.exists(f'{Y}/log.txt') else ''
    skip = re.compile(s['skip'], re.I) if s.get('skip') else None      # titles that are not talks (chanting sessions)
    todo = [r for r in rows if secs(r) >= 1200 and not (skip and skip.search(r[3])) and not os.path.exists(f'{sub}/{r[0]}.ru-orig.json3')
            and f'caps {r[0]} -> NOCAPS' not in log and not glob.glob(f'{Y}/queue/*-{r[0]}.job')][:count]
    nums = [int(m[1]) for f in os.listdir(f'{Y}/queue') if (m := re.match(r'30-(\d{5})-', f))]
    start = min(nums) if nums else 0
    for k, r in enumerate(todo):
        json.dump({'kind': 'caps', 'vid': r[0], 'dir': sub}, open(f"{Y}/queue/30-{start + k:05d}-{s['slug']}-{r[0]}.job", 'w'))
    print(f"{s['slug']}: {len(todo)} caption jobs queued into {sub}, numbered from {start}")
else: sys.exit(__doc__)
