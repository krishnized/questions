"""Answers in brief, one batch at a time. Run from the repository root.

  batch.py prep  <N> <mode> <video id> ... [--gaps]   scout files for these recordings, packed up to ~120K characters each
  batch.py check <N>                              split the scouts' outputs per recording and print what needs reading
  batch.py win   <N> <video id> <second> [before after]   captions around a second, for reading an answer beside them
  batch.py apply <N> [edits.json]                 write the answers: rows JSON + md.py (cccp), lines into vrajendra.md (vraj),
                                                  rows/<id>.json + lec.py md (a lecture slug)
  batch.py ready <mode> [count]                   recordings of the page with no answer yet whose captions are on disk
  batch.py gaps  <mode>                           recordings with rows still left without an answer, for prep --gaps

Modes: cccp, vraj, or a lecture slug (sadhu, bvg, sagara, ...: rows in .work/<slug>/rows/<id>.json, captions in
$S/<slug>/subs, the lecturer's name from .work/<slug>/lecturer.json, the page written by lec.py md <slug>).
Scratch: $ANS (scout files in/, outputs out/, batch state batches/). Captions: cccp from $CCCP/subs (its lectures from
$S/cccpl/subs, a link to $CCCP/lsubs), vraj from $VRAJ/subs (json3) or $VRAJ/txt/<id>.txt ('[m:ss | Ns] words').
edits.json = {video id: {second: "text" or null}} overrides a scout.
A row that already has an answer is left out at prep and never overwritten at apply.

The gaps pass, for the rows a first pass left without an answer (export ANS CCCP VRAJ S; first run 2026-11-30, N 400-412):
  ids=$(batch.py gaps <mode>); batch.py prep <N> <mode> $ids --gaps    brief-gaps.md (no minimum length; a null must
      say its kind); a row's stretch runs to the next row, answered or not, plus NEXT seconds, at most 900 s, each
      later question's start marked; outputs go to $ANS/out/g<N>/
  scouts as for the first pass; batch.py check <N> prints every answer (all are to be read) and every null
  read each answer beside the captions (batch.py win, lec.py win <slug> <id> <sec> 8 60), then
      batch.py apply <N> edits.json and the page's checker. edits.json: {id: {second: "text" | null | {"why": ".."}}}
  A null's why starts with its kind: none: (he gave no answer), other: (someone else answered, or with several
  speakers nothing shows it is him), broken: (captions unreadable there), cut: (it ends before he answers),
  misplaced: (no such question there); the lead adds doubt: (an answer he could not confirm; a null edit gets it)
  or a kind with «(lead)» when his reading sets it. apply writes no line for an empty row: each one is kept with
  its why in .work/answers/gaps.tsv (mode, id, second, why, question), and gaps and prep --gaps leave it alone; to
  send it again (after Whisper, say), delete its line.
  What it leaves alone: rows that have an answer (it writes only a and a_at, one read-modify-write per rows file,
  and rewrites a page only when it filled something), vrajendra.md rows that are not questions or point elsewhere
  («Приветствие», «См. …»). vrajendra.md rows whose ?t= is malformed (t=ms) are read by their time label.
  For cccp's lectures apply fills .work/cccpl/rows too, the store export.py copies from. Re-applying an old batch
  with lec.py apply rebuilds rows/ from checked/ and would drop the filled answers."""
import glob, json, os, re, subprocess, sys
R = os.getcwd(); HERE = os.path.dirname(os.path.abspath(__file__))
A, C, V = os.environ['ANS'], os.environ['CCCP'], os.environ['VRAJ']
WHO = {'cccp': 'Чайтанья Чандра Чаран прабху (Александр Хакимов)', 'vraj': 'Враджендра Кумар прабху'}
ROW = re.compile(r'^\* \[[^\]]*\]\(https://(?:youtu\.be/|www\.youtube\.com/(?:live/|watch\?v=))([\w-]{11})\?t=(?:(\d+)h)?(?:(\d+)m)?(\d+)s?\)\s*(?:[—–−-]\s*)?(?:_[^_\n]*_\s*:\s*)?(.*?)((?:\s*\[#[^\]]*\]\(#[^)]*\))*\s*)$')
LOOSE = re.compile(r'^\* \[((?:\d+:)?\d{1,2}:\d{2})\]\(https://(?:youtu\.be/|www\.youtube\.com/(?:live/|watch\?v=))([\w-]{11})\?t=[^)]*\)\s*(?:[—–−-]\s*)?(?:_[^_\n]*_\s*:\s*)?(.*?)((?:\s*\[#[^\]]*\]\(#[^)]*\))*\s*)$')
vis = lambda s: re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', s).replace(' ', ' ')
sec_of = lambda m: int(m[2] or 0) * 3600 + int(m[3] or 0) * 60 + int(m[4])
FIRST = re.compile(r'(?<![А-Яа-яЁё])(я|мне|меня|мной|мой|моя|мо[её]|мои|моего|моей|моих|моим|ему неизвестн|он не знает|он считает|по его мнению)(?![А-Яа-яЁё])', re.I)
stems = lambda s: {w.lower().replace('ё', 'е')[:5] for w in re.findall(r'[А-Яа-яЁёA-Za-z]{5,}', s)}
lecture = lambda mode: mode not in WHO                   # a lecture slug
who = lambda mode: WHO[mode] if mode in WHO else json.load(open(f'{R}/.work/{mode}/lecturer.json', encoding='utf-8'))['who']
store = lambda mode, vid: f'{R}/.work/{mode}/rows/{vid}.json'   # cccp and the lecture slugs
NEXT = 120                                               # gaps pass: seconds of captions past the next row's start
KINDS = ('none', 'other', 'broken', 'cut', 'misplaced')  # a scout's null; 'doubt' is the lead's
SKIPQ = re.compile(r'^(приветствие|поздравление|вступительное слово)|\bсм\. ', re.I)   # vrajendra.md: no question, or the answer is elsewhere
GAPS = f'{R}/.work/answers/gaps.tsv'


def md_rows(vid, loose=False):
    """[(index of the row's last line, second, question, has answer)] of one recording in vrajendra.md.
    A question may continue as plain text on the lines under the bullet: the answer line goes under all of it.
    A numbered list of sub-questions under the bullet comes after the answer line (markdown would glue the line to the last item); the layout shows it first.
    loose: a row whose ?t= is malformed (t=ms, t=125h00ms) is read by its time label."""
    L = open(f'{R}/vrajendra.md', encoding='utf-8').read().split('\n'); out = []
    more = lambda l: bool(l.strip()) and not l.startswith(('* ', '- ', '## ', '  _', '<')) and not re.match(r'\d+\. ', l)
    for i, l in enumerate(L):
        m = ROW.match(l)
        if m and m[1] == vid: s, q = sec_of(m), m[5]
        elif loose and not m and (m := LOOSE.match(l)) and m[2] == vid:
            s, q = sum(int(x) * 60 ** k for k, x in enumerate(reversed(m[1].split(':')))), m[3]
        else: continue
        j = i
        while j + 1 < len(L) and more(L[j + 1]): j += 1
        out.append((j, s, vis(' '.join([q] + [x.strip() for x in L[i + 1:j + 1]])), j + 1 < len(L) and L[j + 1].startswith('  _')))
    return out


def keyed(secs):
    """A row is known to the scout by its second; rows that share a second get a letter (518, 518b), in page order."""
    seen, out = {}, []
    for s in secs:
        seen[s] = seen.get(s, 0) + 1
        out.append(str(s) + ('' if seen[s] == 1 else chr(96 + seen[s])))
    return out


def rows(mode, vid):
    if mode == 'cccp':
        return [{'sec': r['sec'], 'key': str(r['sec']), 'q': r['q']} for r in json.load(open(f'{R}/.work/cccp/rows/{vid}.json', encoding='utf-8'))['rows'] if not r.get('a')]
    m = md_rows(vid)
    return [{'sec': s, 'key': k, 'q': q} for (_, s, q, has), k in zip(m, keyed([x[1] for x in m])) if not has]


def allrows(mode, vid):
    """the gaps pass's view: every row of a recording in page order, answered or not, keyed as the scout knows it"""
    if mode == 'vraj':
        m = md_rows(vid, loose=True)
        return [{'sec': s, 'key': k, 'q': q, 'has': has} for (_, s, q, has), k in zip(m, keyed([x[1] for x in m]))]
    rs = json.load(open(store(mode, vid), encoding='utf-8'))['rows']
    return [{'sec': r['sec'], 'key': k, 'q': r['q'], 'has': bool(r.get('a'))} for r, k in zip(rs, keyed([r['sec'] for r in rs]))]


def caps_dir(mode, vid):
    """where a lecture's captions are, as lec.py sees them: $S/<slug> (subs/, tx2/); cccp's lectures under slug cccpl"""
    if lecture(mode): return f"{os.environ['S']}/{mode}"
    if mode == 'cccp' and not any(os.path.exists(f'{C}/{d}/{vid}{x}') for d, x in (('tx2', '.txt'), ('subs', '.ru-orig.json3'), ('txt', '.txt'))) \
            and os.path.exists(f'{C}/lsubs/{vid}.ru-orig.json3'): return f"{os.environ['S']}/cccpl"
    return None


def transcript(mode, vid):
    if L := caps_dir(mode, vid):                         # lec.py's lines(): chant lines with no word of three letters dropped
        if not os.path.exists(f'{L}/tx2/{vid}.txt'): subprocess.run([sys.executable, '-I', f'{R}/.work/cccp/bin/tx2.py', L, vid], check=True, capture_output=True)
        ls = [(int(m[1]), m[2]) for m in (re.match(r'\[(\d+)\] (.*)', l) for l in open(f'{L}/tx2/{vid}.txt', encoding='utf-8')) if m]
        return [(t, l) for t, l in ls if re.search(r'[А-Яа-яЁёA-Za-z]{3}', l)]
    D = C if mode == 'cccp' else V
    f = f'{D}/tx2/{vid}.txt'
    if not os.path.exists(f):
        if glob.glob(f'{D}/subs/{vid}.ru-orig.json3'): subprocess.run([sys.executable, '-I', f'{R}/.work/cccp/bin/tx2.py', D, vid], check=True, capture_output=True)
        else:                                   # a saved text transcript: '[m:ss | Ns] words'
            os.makedirs(f'{D}/tx2', exist_ok=True)
            ls = [f'[{m[1]}] {m[2]}' for m in (re.match(r'\[[\d:]+ \| (\d+)s\] (.*)', l) for l in open(f'{D}/txt/{vid}.txt', encoding='utf-8')) if m]
            open(f, 'w', encoding='utf-8').write('\n'.join(ls) + '\n')
    return [(int(m[1]), m[2]) for m in (re.match(r'\[(\d+)\] (.*)', l) for l in open(f, encoding='utf-8')) if m]


def has_caps(mode, vid):
    if L := caps_dir(mode, vid): return os.path.exists(f'{L}/tx2/{vid}.txt') or bool(glob.glob(f'{L}/subs/{vid}.ru-orig.json3'))
    D = C if mode == 'cccp' else V
    return bool(glob.glob(f'{D}/subs/{vid}.ru-orig.json3')) or os.path.exists(f'{D}/txt/{vid}.txt') or os.path.exists(f'{D}/tx2/{vid}.txt')


def stretch(ls, rs, k):
    a = rs[k]['sec'] - 15
    b = rs[k + 1]['sec'] - 5 if k + 1 < len(rs) else rs[k]['sec'] + 900
    return [(t, l) for t, l in ls if a <= t < b]


def gstretch(ls, rs, k):
    """the gaps pass: from 15 s before the question to NEXT s past the next row's start (every row, answered or not), each
    later question's start marked, so an answer the first pass found cut off, or given after a second question, is there;
    never more than 900 s past the question (rows an hour apart in a compilation)"""
    a, b = rs[k]['sec'] - 15, min(rs[k + 1]['sec'] + NEXT if k + 1 < len(rs) else 10**9, rs[k]['sec'] + 900)
    marks = [(r['sec'], 0, f">>> next question: {r['q']}") for r in rs[k + 1:] if r['sec'] < b]
    return [f'[{t}] {l}' for t, _, l in sorted([(t, 1, l) for t, l in ls if a <= t < b] + marks)]


def judged():
    """rows the gaps pass left empty: {(mode, id, key): line}"""
    if not os.path.exists(GAPS): return {}
    return {tuple(l.split('\t')[:3]): l for l in open(GAPS, encoding='utf-8').read().splitlines() if l.strip()}


def pending(mode, vid, J):
    """indexes into sorted allrows of the rows the gaps pass sends"""
    al = sorted(allrows(mode, vid), key=lambda r: r['sec'])
    return al, [k for k, r in enumerate(al) if not r['has'] and (mode, vid, r['key']) not in J and not (mode == 'vraj' and SKIPQ.search(r['q']))]


def page_ids(mode):
    if mode == 'vraj': return re.findall(r'^## \[[^\]]*\]\(https://youtu\.be/([\w-]{11})\)', open(f'{R}/vrajendra.md', encoding='utf-8').read(), re.M)
    P = json.load(open(f'{R}/.work/{mode}/progress.json', encoding='utf-8'))['recordings']
    return [x['id'] for x in P if x.get('status') == 'written'] if mode == 'cccp' else [v for v, x in P.items() if x.get('status') == 'written']


DONE = lambda mode: f'{R}/.work/answers/' + ('done.json' if mode == 'cccp' else f'done-{mode}.json')
if sys.argv[1] == 'ready':
    mode, D = sys.argv[2], (C if sys.argv[2] == 'cccp' else V)
    done = json.load(open(DONE(mode), encoding='utf-8')) if os.path.exists(DONE(mode)) else {}
    todo = ([x['id'] for x in json.load(open(f'{R}/.work/cccp/progress.json', encoding='utf-8'))['recordings'] if x.get('status') == 'written'] if mode == 'cccp'
            else re.findall(r'^## \[[^\]]*\]\(https://youtu\.be/([\w-]{11})\)', open(f'{R}/vrajendra.md', encoding='utf-8').read(), re.M))   # the page is the list
    bare = lambda v: not any(r.get('a') for r in json.load(open(f'{R}/.work/cccp/rows/{v}.json', encoding='utf-8'))['rows']) if mode == 'cccp' else not any(x[3] for x in md_rows(v))
    left = [v for v in todo if v not in done and bare(v)]                 # a recording none of whose rows has an answer yet
    ids = [v for v in left if glob.glob(f'{D}/subs/{v}.ru-orig.json3') or os.path.exists(f'{D}/txt/{v}.txt') or os.path.exists(f'{D}/tx2/{v}.txt')]
    print(' '.join(ids[:int(sys.argv[3])] if len(sys.argv) > 3 else ids)); print(f'# ready {len(ids)} of {len(left)} not done', file=sys.stderr); sys.exit()
if sys.argv[1] == 'gaps':
    mode, J, ids, n, nc = sys.argv[2], judged(), [], 0, []
    for v in page_ids(mode):
        k = len(pending(mode, v, J)[1])
        if not k: continue
        if has_caps(mode, v): ids.append(v); n += k
        else: nc.append(v)
    print(' '.join(ids)); print(f'# {n} rows in {len(ids)} recordings; no captions on disk: {" ".join(nc) or "none"}', file=sys.stderr); sys.exit()
cmd, N = sys.argv[1], sys.argv[2]
state = f'{A}/batches/{N}.json'
for d in ('in', 'out', 'batches', 'packed'): os.makedirs(f'{A}/{d}', exist_ok=True)
outf = lambda st, vid: f'{A}/out/g{N}/{vid}.json' if 'gaps' in st else f'{A}/out/{vid}.json'

if cmd == 'prep':
    gaps = '--gaps' in sys.argv; args = [x for x in sys.argv[3:] if x != '--gaps']
    mode, ids = args[0], args[1:]
    brief = open(f"{HERE}/{'brief-gaps.md' if gaps else 'brief.md'}", encoding='utf-8').read().replace('LECTURER', who(mode))
    parts, skipped, sent, J = [], [], {}, judged()
    for vid in ids:
        if gaps:
            al, ks = pending(mode, vid, J)
            if not ks: skipped.append(vid); continue
            ls, body = transcript(mode, vid), [f'\n# Recording {vid}']
            for k in ks:
                body.append(f"\n## {al[k]['key']} | {al[k]['q']}")
                body += gstretch(ls, al, k)
            parts.append((vid, '\n'.join(body))); sent[vid] = [al[k]['key'] for k in ks]
            continue
        rs, ls = sorted(rows(mode, vid), key=lambda r: r['sec']), transcript(mode, vid)
        if not rs: skipped.append(vid); continue
        body = [f'\n# Recording {vid}']
        for k, r in enumerate(rs):
            body.append(f"\n## {r['key']} | {r['q']}")
            body += [f'[{t}] {l}' for t, l in stretch(ls, rs, k)]
        parts.append((vid, '\n'.join(body)))
    packs, cur = [], []
    for p in parts:                             # greedy packing: a scout's fixed cost is larger than one recording
        if cur and sum(len(x[1]) for x in cur) + len(p[1]) > 120000: packs.append(cur); cur = []
        cur.append(p)
    if cur: packs.append(cur)
    st = {'mode': mode, 'ids': [p[0] for p in parts], 'packs': []}
    if gaps: st['gaps'] = sent                  # the keys sent per recording
    for k, pk in enumerate(packs):
        f, o = f'{A}/in/b{N}-{k:02d}.txt', f'{A}/packed/b{N}-{k:02d}.json'
        open(f, 'w', encoding='utf-8').write(brief.replace('OUT', o) + '\n'.join(x[1] for x in pk) + '\n')
        st['packs'].append({'file': f, 'out': o, 'ids': [x[0] for x in pk], 'chars': sum(len(x[1]) for x in pk)})
        print(f, [x[0] for x in pk], st['packs'][-1]['chars'], 'chars')
    json.dump(st, open(state, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(len(parts), 'recordings in', len(packs), 'scout files; nothing to do for:', skipped)

elif cmd == 'check':
    st = json.load(open(state, encoding='utf-8')); tot = nul = flg = 0
    if 'gaps' in st: os.makedirs(f'{A}/out/g{N}', exist_ok=True)
    for pk in st['packs']:
        if not os.path.exists(pk['out']): print('NO OUTPUT', pk['out']); continue
        o = json.load(open(pk['out'], encoding='utf-8'))
        for vid in pk['ids']:
            got = o.get(vid)
            if got is None: print('MISSING RECORDING', vid); continue
            json.dump(got, open(outf(st, vid), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            if 'gaps' in st:                    # every answer is printed: each one is read beside its captions
                al, ls = sorted(allrows(st['mode'], vid), key=lambda r: r['sec']), transcript(st['mode'], vid)
                for k, r in enumerate(al):
                    if r['key'] not in st['gaps'][vid]: continue
                    x = got.get(r['key'])
                    if x is None: print(f"  {vid} {r['key']} MISSING"); flg += 1; continue
                    if x.get('a') is None:
                        w = str(x.get('why')); nul += 1; ok = w.split(':')[0] in KINDS; flg += not ok
                        print(f"  {vid} {r['key']} null {'' if ok else '[why has no kind] '}{w[:110]}"); continue
                    tot += 1; a, f = x['a'], []
                    nx = al[k + 1]['sec'] if k + 1 < len(al) else None
                    win = ' '.join(l for t, l in ls if r['sec'] - 15 <= t < min(nx + NEXT if nx is not None else 10**9, r['sec'] + 900))
                    s = stems(a); miss = sorted(w for w in s if w not in stems(win))
                    if s and len(miss) / len(s) > 0.4: f.append('words not in captions: ' + ' '.join(miss))
                    if '—' in a or '\n' in a or '_' in a: f.append('dash, break or underscore')
                    if len(a) > 220: f.append(f'{len(a)} chars')
                    if FIRST.search(re.sub(r'«[^»]*»', '', a)): f.append('first person or about him')
                    if nx is not None and isinstance(x.get('at'), int) and x['at'] >= nx: f.append('past the next question')
                    flg += bool(f); print(f"  {vid} {r['key']} @{x.get('at')} {'[' + '; '.join(f)[:110] + '] ' if f else ''}{a}")
                continue
            rs, ls = sorted(rows(st['mode'], vid), key=lambda r: r['sec']), transcript(st['mode'], vid)
            for k, r in enumerate(rs):
                x = got.get(r['key'])
                if x is None: print(f"  {vid} {r['key']} MISSING"); flg += 1; continue
                if x.get('a') is None: nul += 1; print(f"  {vid} {r['key']} null: {str(x.get('why'))[:110]}"); continue
                tot += 1; a = x['a']; f = []
                win = ' '.join(l for _, l in stretch(ls, rs, k)) + ' ' + ' '.join(l for t, l in ls if rs[k]['sec'] <= t < (rs[k + 1]['sec'] + 10 if k + 1 < len(rs) else 10**9))
                s = stems(a); miss = sorted(w for w in s if w not in stems(win))
                if s and len(miss) / len(s) > 0.4: f.append('words not in captions: ' + ' '.join(miss))
                if '—' in a or '\n' in a or '_' in a: f.append('dash, break or underscore')
                if len(a) > 220: f.append(f'{len(a)} chars')
                if FIRST.search(re.sub(r'«[^»]*»', '', a)): f.append('first person or about him')
                if f: flg += 1; print(f"  {vid} {r['key']} [{'; '.join(f)[:110]}] {a[:150]}")
    print('answers', tot, 'nulls', nul, 'flagged', flg)

elif cmd == 'win':
    st = json.load(open(state, encoding='utf-8')); vid, sec = sys.argv[3], int(sys.argv[4])
    b, a = (int(sys.argv[5]), int(sys.argv[6])) if len(sys.argv) > 6 else (20, 50)
    for t, l in transcript(st['mode'], vid):
        if sec - b <= t < sec + a: print(t, l[:260])

elif cmd == 'apply' and 'gaps' in json.load(open(state, encoding='utf-8')):
    st = json.load(open(state, encoding='utf-8')); mode = st['mode']
    E = json.load(open(sys.argv[3], encoding='utf-8')) if len(sys.argv) > 3 else {}
    got = {}                                    # {vid: {key: (answer or None, at, why)}}
    for vid in st['ids']:
        o = json.load(open(outf(st, vid), encoding='utf-8')) if os.path.exists(outf(st, vid)) else {}
        if not o: print('no output for', vid)
        got[vid] = {}
        for k in st['gaps'][vid]:
            x, e = o.get(k) or {'why': 'missing: no scout output'}, E.get(vid, {}).get(k, ...)
            if e is ...: got[vid][k] = (x.get('a'), x.get('at'), x.get('why'))
            elif isinstance(e, str): got[vid][k] = (e, x.get('at'), None)
            else: got[vid][k] = (None, None, (e or {}).get('why') or 'doubt: the lead could not confirm it')
    def fill(p, d):                             # one read-modify-write of a rows file; only a and a_at of rows without an answer
        j, c = json.load(open(p, encoding='utf-8')), 0
        for r, k in zip(j['rows'], keyed([r['sec'] for r in j['rows']])):
            a, at, _ = d.get(k, (None, None, None))
            if a and not r.get('a'): r['a'] = a.strip(); r['a_at'] = at; c += 1
        json.dump(j, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        return c
    n = 0
    if mode == 'vraj':
        L = open(f'{R}/vrajendra.md', encoding='utf-8').read().split('\n'); ins = []
        for vid, d in got.items():
            m = md_rows(vid, loose=True)
            for (i, _, _, has), k in zip(m, keyed([x[1] for x in m])):
                a = d.get(k, (None,))[0]
                if a and not has: ins.append((i, a.strip()))
        for i, a in sorted(ins, reverse=True): L.insert(i + 1, f'  _{a}_')
        open(f'{R}/vrajendra.md', 'w', encoding='utf-8').write('\n'.join(L)); n = len(ins)
    else:
        for vid, d in got.items():
            if not any(a for a, _, _ in d.values()): continue
            n += fill(store(mode, vid), d)
            if mode == 'cccp' and os.path.exists(store('cccpl', vid)): fill(store('cccpl', vid), d)   # export.py copies from there
        w = [sys.executable, '-I', f'{R}/.work/cccp/bin/md.py', R] if mode == 'cccp' else [sys.executable, '-I', f'{R}/.work/lectures/lec.py', 'md', mode]
        if n: print(subprocess.run(w, capture_output=True, text=True).stdout.strip())   # nothing filled: the page is not rewritten
    J, sent = judged(), {(mode, vid, k) for vid in got for k in got[vid]}
    keep = [l for t, l in J.items() if t not in sent]
    qs = {vid: {r['key']: r['q'] for r in allrows(mode, vid)} for vid in got}
    left = [(vid, k, why) for vid, d in got.items() for k, (a, _, why) in d.items() if not a]
    keep += ['\t'.join([mode, vid, k, re.sub(r'\s+', ' ', str(why)), qs[vid].get(k, '')]) for vid, k, why in left]
    open(GAPS, 'w', encoding='utf-8').write('\n'.join(keep) + '\n')
    from collections import Counter
    print('answers written', n, '| left empty', len(left), dict(Counter(str(w).split(':')[0] for _, _, w in left)), '| gaps.tsv', len(keep))

elif cmd == 'apply':
    st = json.load(open(state, encoding='utf-8'))
    edits = json.load(open(sys.argv[3], encoding='utf-8')) if len(sys.argv) > 3 else {}
    ans = {}
    for vid in st['ids']:
        if not os.path.exists(f'{A}/out/{vid}.json'): print('no output for', vid); continue
        ans[vid] = {str(k): (v.get('a'), v.get('at')) for k, v in json.load(open(f'{A}/out/{vid}.json', encoding='utf-8')).items()}
        for k, t in edits.get(vid, {}).items(): ans[vid][str(k)] = (t, ans[vid].get(str(k), (None, None))[1])
    n = 0
    if st['mode'] == 'cccp':
        for vid, d in ans.items():
            p = f'{R}/.work/cccp/rows/{vid}.json'; j = json.load(open(p, encoding='utf-8'))
            for r in j['rows']:
                a, at = d.get(str(r['sec']), (None, None))
                if a and not r.get('a'): r['a'] = a.strip(); r['a_at'] = at; n += 1
            json.dump(j, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(subprocess.run([sys.executable, '-I', f'{R}/.work/cccp/bin/md.py', R], capture_output=True, text=True).stdout.strip())
    else:
        L = open(f'{R}/vrajendra.md', encoding='utf-8').read().split('\n'); ins = []
        for vid in ans:
            m = md_rows(vid)
            for (i, _, _, has), k in zip(m, keyed([x[1] for x in m])):
                a = ans[vid].get(k, (None, None))[0]
                if a and not has: ins.append((i, a.strip()))            # a row with a line under it already is left alone
        ins.sort()
        for i, a in reversed(ins): L.insert(i + 1, f'  _{a}_')
        open(f'{R}/vrajendra.md', 'w', encoding='utf-8').write('\n'.join(L)); n = len(ins)
    done = DONE(st['mode'])
    D = json.load(open(done, encoding='utf-8')) if os.path.exists(done) else {}
    for vid, d in ans.items(): D[vid] = {'batch': N, 'mode': st['mode'], 'answers': sum(1 for a, _ in d.values() if a), 'nulls': sum(1 for a, _ in d.values() if not a)}
    json.dump(D, open(done, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('answer lines written', n, '| recordings done so far', len(D))
