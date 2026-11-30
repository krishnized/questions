"""Answers in brief, one batch at a time. Run from the repository root.

  batch.py prep  <N> <cccp|vraj> <video id> ...   scout files for these recordings, packed up to ~120K characters each
  batch.py check <N>                              split the scouts' outputs per recording and print what needs reading
  batch.py win   <N> <video id> <second> [before after]   captions around a second, for reading an answer beside them
  batch.py apply <N> [edits.json]                 write the answers: rows JSON + md.py (cccp) or lines into vrajendra.md (vraj)
  batch.py ready <mode> [count]                   recordings of the page with no answer yet whose captions are on disk

Scratch: $ANS (scout files in/, outputs out/, batch state batches/). Captions: cccp from $CCCP/subs, vraj from $VRAJ/subs
(json3) or $VRAJ/txt/<id>.txt ('[m:ss | Ns] words'). edits.json = {video id: {second: "text" or null}} overrides a scout.
A row that already has an answer is left out at prep and never overwritten at apply."""
import glob, json, os, re, subprocess, sys
R = os.getcwd(); HERE = os.path.dirname(os.path.abspath(__file__))
A, C, V = os.environ['ANS'], os.environ['CCCP'], os.environ['VRAJ']
WHO = {'cccp': 'Чайтанья Чандра Чаран прабху (Александр Хакимов)', 'vraj': 'Враджендра Кумар прабху'}
ROW = re.compile(r'^\* \[[^\]]*\]\(https://(?:youtu\.be/|www\.youtube\.com/(?:live/|watch\?v=))([\w-]{11})\?t=(?:(\d+)h)?(?:(\d+)m)?(\d+)s?\)\s*(?:[—–−-]\s*)?(?:_[^_\n]*_\s*:\s*)?(.*?)((?:\s*\[#[^\]]*\]\(#[^)]*\))*\s*)$')
vis = lambda s: re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', s).replace(' ', ' ')
sec_of = lambda m: int(m[2] or 0) * 3600 + int(m[3] or 0) * 60 + int(m[4])
FIRST = re.compile(r'(?<![А-Яа-яЁё])(я|мне|меня|мной|мой|моя|мо[её]|мои|моего|моей|моих|моим|ему неизвестн|он не знает|он считает|по его мнению)(?![А-Яа-яЁё])', re.I)
stems = lambda s: {w.lower().replace('ё', 'е')[:5] for w in re.findall(r'[А-Яа-яЁёA-Za-z]{5,}', s)}


def md_rows(vid):
    """[(index of the row's last line, second, question, has answer)] of one recording in vrajendra.md.
    A question may continue as plain text on the lines under the bullet: the answer line goes under all of it.
    A numbered list of sub-questions under the bullet comes after the answer line (markdown would glue the line to the last item); the layout shows it first."""
    L = open(f'{R}/vrajendra.md', encoding='utf-8').read().split('\n'); out = []
    more = lambda l: bool(l.strip()) and not l.startswith(('* ', '- ', '## ', '  _', '<')) and not re.match(r'\d+\. ', l)
    for i, l in enumerate(L):
        m = ROW.match(l)
        if not (m and m[1] == vid): continue
        j = i
        while j + 1 < len(L) and more(L[j + 1]): j += 1
        out.append((j, sec_of(m), vis(' '.join([m[5]] + [x.strip() for x in L[i + 1:j + 1]])), j + 1 < len(L) and L[j + 1].startswith('  _')))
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


def transcript(mode, vid):
    D = C if mode == 'cccp' else V
    f = f'{D}/tx2/{vid}.txt'
    if not os.path.exists(f):
        if glob.glob(f'{D}/subs/{vid}.ru-orig.json3'): subprocess.run([sys.executable, '-I', f'{R}/.work/cccp/bin/tx2.py', D, vid], check=True, capture_output=True)
        else:                                   # a saved text transcript: '[m:ss | Ns] words'
            os.makedirs(f'{D}/tx2', exist_ok=True)
            ls = [f'[{m[1]}] {m[2]}' for m in (re.match(r'\[[\d:]+ \| (\d+)s\] (.*)', l) for l in open(f'{D}/txt/{vid}.txt', encoding='utf-8')) if m]
            open(f, 'w', encoding='utf-8').write('\n'.join(ls) + '\n')
    return [(int(m[1]), m[2]) for m in (re.match(r'\[(\d+)\] (.*)', l) for l in open(f, encoding='utf-8')) if m]


def stretch(ls, rs, k):
    a = rs[k]['sec'] - 15
    b = rs[k + 1]['sec'] - 5 if k + 1 < len(rs) else rs[k]['sec'] + 900
    return [(t, l) for t, l in ls if a <= t < b]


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
cmd, N = sys.argv[1], sys.argv[2]
state = f'{A}/batches/{N}.json'
for d in ('in', 'out', 'batches', 'packed'): os.makedirs(f'{A}/{d}', exist_ok=True)

if cmd == 'prep':
    mode, ids = sys.argv[3], sys.argv[4:]
    brief = open(f'{HERE}/brief.md', encoding='utf-8').read().replace('LECTURER', WHO[mode])
    parts, skipped = [], []
    for vid in ids:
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
    for k, pk in enumerate(packs):
        f, o = f'{A}/in/b{N}-{k:02d}.txt', f'{A}/packed/b{N}-{k:02d}.json'
        open(f, 'w', encoding='utf-8').write(brief.replace('OUT', o) + '\n'.join(x[1] for x in pk) + '\n')
        st['packs'].append({'file': f, 'out': o, 'ids': [x[0] for x in pk], 'chars': sum(len(x[1]) for x in pk)})
        print(f, [x[0] for x in pk], st['packs'][-1]['chars'], 'chars')
    json.dump(st, open(state, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(len(parts), 'recordings in', len(packs), 'scout files; nothing to do for:', skipped)

elif cmd == 'check':
    st = json.load(open(state, encoding='utf-8')); tot = nul = flg = 0
    for pk in st['packs']:
        if not os.path.exists(pk['out']): print('NO OUTPUT', pk['out']); continue
        o = json.load(open(pk['out'], encoding='utf-8'))
        for vid in pk['ids']:
            got = o.get(vid)
            if got is None: print('MISSING RECORDING', vid); continue
            json.dump(got, open(f'{A}/out/{vid}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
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
