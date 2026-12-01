"""How well tail.py finds where the questions begin, measured on what the leads have already decided.

  S=<scratch> python3 -I .work/lectures/tail-eval.py [path to a tail.py] [--turns slug,slug] [-v] [--save f.json] [--base f.json]

Three groups, by a recording's status in progress.json (recordings titled as Q&A go whole and are left out):
- written: its first row's second is where the questions begin at the latest. `missed` when tail.py says 'none', `late`
  when it starts after that row. A start much earlier than the one the scout was sent is not counted here and may hold
  questions no scout has read: `lec.py again` queues those.
- empty: a scout read it and found no audience question, so whatever tail.py sends of it is waste.
- none: tail.py found nothing at the time and no scout read it. Sending one is not known waste: of 22 such recordings
  that the rule of 2026-12-01 newly sent, read at the new start, 12 held audience questions.
Compare two versions by running each with --save, then the second with --base <the first's file>: every recording whose
start changed is listed. Fewer missed and late at a bearable rise in characters is better; read a sample of the 'none'
recordings a version newly sends before judging it. -v lists the missed and the late."""
import glob, importlib.util, json, os, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); S = os.environ['S']
opt = lambda k: sys.argv.pop(sys.argv.index(k) + 1) if k in sys.argv else None
turns, save, base = set((opt('--turns') or 'dayavan').split(',')), opt('--save'), opt('--base')
V = '-v' in sys.argv; args = [a for a in sys.argv[1:] if not a.startswith('-')]
spec = importlib.util.spec_from_file_location('tail', args[0] if args else f'{R}/.work/lectures/tail.py'); T = importlib.util.module_from_spec(spec)
sys.path.insert(0, f'{R}/.work/lectures'); sys.path.insert(0, f'{R}/.work/cccp/bin'); sys.argv = ['tail-eval']; spec.loader.exec_module(T)
K = ('written', 'found', 'missed', 'late', 'empty_left', 'empty_sent', 'none_left', 'none_sent', 'chars')
line = lambda n, c: (f"{n:10} with rows {c['written']:4}: found {c['found']:4} missed {c['missed']:3} late {c['late']:3} | empty: left {c['empty_left']:3} "
                     f"sent {c['empty_sent']:3} | never read: left {c['none_left']:4} sent {c['none_sent']:3} | chars {c['chars'] / 1e6:6.2f}M")
tot, out = dict.fromkeys(K, 0), {}
for slug in sorted(os.path.basename(os.path.dirname(p)) for p in glob.glob(f'{R}/.work/*/lecturer.json')):
    D = f'{S}/{slug}'
    if not os.path.isdir(f'{D}/subs'): continue
    recs = json.load(open(f'{R}/.work/{slug}/progress.json', encoding='utf-8'))['recordings']
    titles = {l.split('\t')[0]: l.rstrip('\n').split('\t')[3] for l in open(f'{D}/subs/meta.tsv', encoding='utf-8') if l.count('\t') >= 3} if os.path.exists(f'{D}/subs/meta.tsv') else {}
    T.TURNS = slug in turns; c, bad = dict.fromkeys(K, 0), []
    for v, r in recs.items():
        f = f'{D}/subs/{v}.ru-orig.json3'; st = r.get('status')
        if st not in ('written', 'none', 'empty') or not os.path.exists(f) or T.QA.search(titles.get(v, '')): continue
        t = T.tail(f, titles.get(v, ''))
        if t is None: continue
        first = None
        if st == 'written':
            rows = json.load(open(f'{R}/.work/{slug}/rows/{v}.json', encoding='utf-8'))['rows']
            if not rows: continue
            first = min(x['sec'] for x in rows); c['written'] += 1
            if t['from'] is None: c['missed'] += 1; bad.append(f'missed {v} first row {first // 60}:{first % 60:02d}')
            elif t['from'] > first: c['late'] += 1; bad.append(f"late   {v} by {(t['from'] - first) // 60} min ({t['why']})")
            else: c['found'] += 1
        else: c[f"{st}_{'left' if t['from'] is None else 'sent'}"] += 1
        c['chars'] += t['chars']; out[f'{slug} {v}'] = [st, first, t['from'], t['chars'], t['why']]
    if any(c.values()):
        print(line(slug, c))
        if V and bad: print('\n'.join('    ' + b for b in bad))
    for k in K: tot[k] += c[k]
print(line('all', tot))
if save: json.dump(out, open(save, 'w'))
if base:
    old, m = json.load(open(base)), lambda x: 'none' if x is None else x // 60
    for k, (st, first, fr, ch, why) in out.items():
        o = old.get(k)
        if o and o[2] != fr: print(f"  {k} [{st}{'' if first is None else f', first row at {first // 60}'}] start {m(o[2])} -> {m(fr)} min ({why}), chars {o[3]} -> {ch}")
