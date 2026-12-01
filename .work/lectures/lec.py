"""Questions with answers in brief from the ends of lectures, for one lecturer. Needs S = the scratch root.

  lec.py plan   <slug>                      progress.json from the listing, meta.tsv, tails.json and the worker's log
  lec.py prep   <slug> <N> [--full] [id ...]   scout files of tails, packed up to ~120K characters (default: every
                                             recording with a tail and captions that is in no batch yet; --full keeps
                                             only packs of 100K or more, the rest stay queued; a recording's tail
                                             runs from its 'from' to the end, or to its 'to' when set by hand)
  lec.py check  <slug> <N>                  validate the scouts' outputs -> $S/<slug>/checked/<id>.json; print flags
  lec.py win    <slug> <id> <sec> [before after]   the transcript around a second
  lec.py show   <slug> <id> <sec> [before after]   a checked row (q, ctx, a) and the transcript around it
  lec.py tok    <slug> <pack>=<tokens> ...  record scout tokens
  lec.py apply  <slug> <N> [edits.json]     rows/<id>.json, progress, unsure.txt; edits = {id: {sec: {"drop": why} or
                                             {"q"|"a"|"ctx"|"tags": new}}, "notes": [..]}
  lec.py again  <slug> [id ...]             a second look: every scouted recording whose tail (tails.json, after tail.py
                                             has changed) now starts five minutes or more before the start its scout was
                                             sent is queued once more, for the part before that start only (prep takes it
                                             with the other tails); apply adds the rows that begin before the old start
                                             (from there on the first scout's rows stand; what the second scout finds there
                                             goes to unsure.txt) and may be run again. Its section stays on the page
                                             meanwhile. A recording whose
                                             start a lead set in .work/<slug>/hand.json is left alone: a reading outranks
                                             the tool's guess
  lec.py md     <slug>                      write <slug>.md from every written recording, newest first
  lec.py status <slug>                      counts

Files: work folder .work/<slug>/ (lecturer.json, progress.json, rows/, unsure.txt), page <slug>.md, scratch $S/<slug>/
(subs/ from the YouTube worker, tails.json from tail.py, tx2/, scout/, out/, checked/). Run tail.py before plan."""
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, f'{R}/.work/cccp/bin'); sys.path.insert(0, HERE)
from j3 import words, label
import tail as T

cmd, slug = sys.argv[1], sys.argv[2]
S = os.environ['S']; D, W = f'{S}/{slug}', f'{R}/.work/{slug}'
LEC = json.load(open(f'{W}/lecturer.json', encoding='utf-8'))
PROG = f'{W}/progress.json'
VOCAB = set(re.findall(r'^- ([^:\s]+):', open(f'{R}/.work/tags.md', encoding='utf-8').read(), re.M))
MON = 'января февраля марта апреля мая июня июля августа сентября октября ноября декабря'.split()
MNOM = 'январь февраль март апрель май июнь июль август сентябрь октябрь ноябрь декабрь'.split()
fold = lambda s: re.sub(r'[^\w]+', ' ', s.lower().replace('ё', 'е')).split()
stem = lambda w: w[:5] if len(w) >= 6 else w[:3]
STOP = set('вопрос вопросы который которая которые может можно нужно если когда почему потому также только этого этому '
           'этот этой этих такой такая такие очень всегда сейчас какой какая какие своей своих чтобы через после быть будет '
           'было были есть себя ведь тогда этом того всего всех'.split())
ASKER = re.compile(T.CUE.pattern + r'|\bхаре кришна\b|\bмахара|\bпоклон|\bспасибо\b|\bзачита|\bспрашива|\bвопрос|\bскажите|\bподскажите'
                   r'|\bдополн|\bуточн|\bсвятейшеств|\bпросит\b|\bмикрофон|\bпытаюсь понять|\bвы сказали|\bвы говорили')
load = lambda p, d=None: json.load(open(p, encoding='utf-8')) if os.path.exists(p) else d
save = lambda p, x: json.dump(x, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def heading(title, upload):
    """('Лекция на Радхаштами, Томск', '4 сентября 2022', '2022-09-04') from 'Лекция на Радхаштами (2022-09-04, Томск)'"""
    t = title.replace('—', '–').replace('\\', '/')
    t = re.sub(r'"([^"]+)"', r'«\1»', t)
    date = iso = None
    if m := re.search(r'(\d{4})([-.])(\d{2})\2(\d{2})', t):                # 2022-09-04 or 2022.09.04
        y, mo, d = int(m[1]), int(m[3]), int(m[4])
        if mo > 12 >= d: mo, d = d, mo                                  # «2023-15-01»: the day and the month changed places
        date, iso = f'{d} {MON[mo - 1]} {y}', f'{y:04d}-{mo:02d}-{d:02d}'
    elif m := re.search(r'(\d{1,2}) (' + '|'.join(MON) + r') (\d{4})', t):
        date, iso = f'{int(m[1])} {m[2]} {m[3]}', f'{m[3]}-{MON.index(m[2]) + 1:02d}-{int(m[1]):02d}'
    elif m := re.search(r'(' + '|'.join(MNOM) + r') (\d{4})', t, re.I):
        date, iso = f'{m[1].lower()} {m[2]}', f'{m[2]}-{MNOM.index(m[1].lower()) + 1:02d}-00'
    elif m := re.search(r'(?<!\d)(0?[1-9]|[12]\d|3[01])[./](0?[1-9]|1[0-2])[./](\d{4})(?!\d)\.?', t):   # 21/11/2026, 11.08.2020: day first
        d, mo, y = int(m[1]), int(m[2]), int(m[3]); date, iso = f'{d} {MON[mo - 1]} {y}', f'{y:04d}-{mo:02d}-{d:02d}'
    if m: t = t[:m.start()] + t[m.end():]
    elif not LEC.get('undated'):                                       # "undated": true: uploaded years after the talk, so no date
        date, iso = f'{int(upload[6:])} {MON[int(upload[4:6]) - 1]} {upload[:4]}', f'{upload[:4]}-{upload[4:6]}-{upload[6:]}'
    for p in LEC.get('strip', []): t = re.sub(*p, t) if isinstance(p, list) else re.sub(p, '', t)   # a pattern, or [pattern, replacement]
    t = re.sub(r'\s*#\d+\b(?=[^()]*\))', '', t)                       # '#2' inside the parenthesis: a part already named
    t = re.sub(r'\[#?([^\]]*)\]', r'\1', t)                             # '[#8/8]' -> '8/8': no brackets in a link text
    t = re.sub(r'\(\s*[,;]?\s*([^()]*?)\s*[,;]?\s*\)', lambda m: ', ' + m[1] if m[1] else '', t)
    t = re.sub(r'\s+,', ',', t); t = re.sub(r',(\s*,)+', ',', t); t = re.sub(r'\s{2,}', ' ', t).strip(' ,.-–')
    t = re.sub(r'([?!]),', r'\1', t)                                   # «Как понять Бога? (Гоа)»: no comma after the title's own mark
    return t, date, iso


def lines(vid):
    """the compact transcript [(sec, text)], built by tx2.py; lines with no word of three letters (chant noise) dropped"""
    if not os.path.exists(f'{D}/tx2/{vid}.txt'):
        subprocess.run([sys.executable, '-I', f'{R}/.work/cccp/bin/tx2.py', D, vid], check=True, capture_output=True)
    ls = [(int(m[1]), m[2]) for m in (re.match(r'\[(\d+)\] (.*)', l) for l in open(f'{D}/tx2/{vid}.txt', encoding='utf-8')) if m]
    return [(t, l) for t, l in ls if re.search(r'[А-Яа-яЁёA-Za-z]{3}', l)]


def seen(vid, rec):
    """the lines a scout reads: from rec['from'], up to rec['to'] when a lead set one by hand (a notes session inside a talk)"""
    return [(t, l) for t, l in lines(vid) if t >= (rec['from'] or 0) and t < (rec.get('to') or 10**9)]


if cmd == 'plan':
    P = load(PROG, {'recordings': {}, 'packs': {}})
    meta = {l.split('\t')[0]: l.rstrip('\n').split('\t') for l in open(f'{D}/subs/meta.tsv', encoding='utf-8')} if os.path.exists(f'{D}/subs/meta.tsv') else {}
    tails = load(f'{D}/tails.json', {})
    log = open(f'{S}/yt/log.txt', encoding='utf-8').read() if os.path.exists(f'{S}/yt/log.txt') else ''
    nocaps = set(re.findall(r'caps ([\w-]{11}) -> NOCAPS', log))
    for k, l in enumerate(open(f"{S}/{LEC['listing']}", encoding='utf-8')):
        vid, sec, _, title = l.rstrip('\n').split('\t')[:4]
        rec = P['recordings'].setdefault(vid, {})
        rec.update(order=k, title=title, sec=int(sec))
        if rec.get('status') in ('scouting', 'written', 'empty', 'duplicate') or 'again' in rec: continue   # 'duplicate': set by hand or a lecturer's script
        up = meta.get(vid, [vid, ''])[1]
        if 'heading' not in rec or not rec.get('upload') and up:
            rec['heading'], rec['date'], rec['iso'] = heading(title, up or '19700101'); rec['upload'] = up
        tl = tails.get(vid)
        rec['status'] = 'nocaps' if vid in nocaps and not tl else 'waiting' if not tl else 'none' if tl['from'] is None else 'tail'
        rec['from'] = tl and tl['from']; rec['chars'] = tl and tl['chars']; rec['why'] = tl and tl['why']
    save(PROG, P)
    from collections import Counter
    print(dict(Counter(r['status'] for r in P['recordings'].values())))
    for vid, r in sorted(P['recordings'].items(), key=lambda x: x[1]['order']):
        if len(sys.argv) > 3: print(vid, r['status'], '|', r['heading'], '|', r['date'], '|', r['title'][:70])

elif cmd == 'again':
    P, tails, hand = load(PROG), load(f'{D}/tails.json', {}), load(f'{W}/hand.json', {})
    for vid, rec in sorted(P['recordings'].items(), key=lambda x: x[1]['order']):
        tl = tails.get(vid)
        if rec.get('status') not in ('written', 'empty') or not tl or tl['from'] is None or not rec.get('from') or rec.get('to') or vid in hand: continue
        if tl['from'] > rec['from'] - 300 or sys.argv[3:] and vid not in sys.argv[3:]: continue
        rec.update(again=rec['from'], to=rec['from'] + T.LEAD, status='tail', why=tl['why']); rec['from'] = tl['from']
        print(vid, f"again from {label(rec['from'])} to {label(rec['to'])} | {rec['heading']}")
    save(PROG, P)

elif cmd == 'prep':
    full = '--full' in sys.argv; sys.argv = [a for a in sys.argv if a != '--full']
    N, P = sys.argv[3], load(PROG)
    redo = lambda r: r['status'] == 'scouting' and r.get('batch') == N           # prep again a batch not yet scouted
    ids = sys.argv[4:] or [v for v, r in sorted(P['recordings'].items(), key=lambda x: x[1]['order']) if r['status'] == 'tail' or redo(r)]
    for name in [k for k, pk in P['packs'].items() if pk['batch'] == N]: del P['packs'][name]
    tags = ''.join(f'{t} ({d}); ' for t, d in re.findall(r'^- ([^:\s]+): (.+)$', open(f'{R}/.work/tags.md', encoding='utf-8').read(), re.M))
    brief = open(f'{HERE}/brief.md', encoding='utf-8').read().replace('LECTURER', LEC['who']).replace('ADDRESS', LEC['address']).replace('TAGS', tags.strip())
    parts = []
    for vid in ids:
        rec = P['recordings'][vid]
        end = f"{rec['to']} ({label(rec['to'])})" if rec.get('to') else 'the end'
        part = 'whole' if rec['why'] == 'title' and not rec.get('to') else f"from {rec['from']} ({label(rec['from'])}) to {end}"
        parts.append((vid, '\n'.join([f"\n# Recording {vid} | {rec['title']} | {part}"] + [f'[{t}] {l}' for t, l in seen(vid, rec)])))
    packs = []                                          # first fit, longest first: a scout's fixed cost is larger than one tail
    for p in sorted(parts, key=lambda x: -len(x[1])):
        pk = next((pk for pk in packs if sum(len(x[1]) for x in pk) + len(p[1]) <= 120000), None)
        pk.append(p) if pk is not None else packs.append([p])
    packs = [sorted(pk, key=lambda x: ids.index(x[0])) for pk in packs]
    if full: packs = [pk for pk in packs if sum(len(x[1]) for x in pk) >= 100000]   # the rest waits for more captions
    for d in ('scout', 'out', 'checked'): os.makedirs(f'{D}/{d}', exist_ok=True)
    for k, pk in enumerate(packs):
        name = f'b{N}-{k:02d}'; f, o = f'{D}/scout/{name}.txt', f'{D}/out/{name}.json'
        open(f, 'w', encoding='utf-8').write(brief.replace('OUT', o) + '\n'.join(x[1] for x in pk) + '\n')
        P['packs'][name] = {'batch': N, 'file': f, 'out': o, 'ids': [x[0] for x in pk], 'chars': sum(len(x[1]) for x in pk)}
        for x in pk: P['recordings'][x[0]].update(status='scouting', batch=N, pack=name, part=len(x[1]))
        print(name, f, len(pk), 'recordings', P['packs'][name]['chars'], 'chars')
    save(PROG, P)

elif cmd == 'check':
    N, P = sys.argv[3], load(PROG)
    for name, pk in P['packs'].items():
        if pk['batch'] != N: continue
        try: o = load(pk['out'])
        except Exception as e: print(name, 'BAD JSON', e); continue
        if o is None: print(name, 'NO OUTPUT'); continue
        sample, unflagged = [], []
        for vid in pk['ids']:
            rec, got = P['recordings'][vid], o.get(vid)
            if got is None: print(vid, 'MISSING RECORDING'); continue
            ls = seen(vid, rec); starts = {t for t, _ in ls}; lo, hi = ls[0][0] if ls else 0, rec['sec']
            toks = [(t, x) for t, w in words(f'{D}/subs/{vid}.ru-orig.json3') if not w.startswith('[') for x in fold(w)]
            near = lambda a, b: {stem(x) for t, x in toks if a <= t <= b}
            text = lambda a, b: ' '.join(x for t, x in toks if a <= t <= b)
            def find(seq, a, b):
                sub = [(t, x) for t, x in toks if a <= t <= b]
                return next((sub[i][0] for i in range(len(sub) - len(seq) + 1) if all(sub[i + k][1] == seq[k] for k in range(len(seq)))), None)
            rs = sorted(got.get('rows', []), key=lambda r: int(r.get('t', -1))); out = []
            for r in rs:
                t = int(r.get('t', -1)); f = []
                if not lo <= t <= hi: f.append('outside the text the scout saw')
                elif t not in starts: f.append('t not a line')
                tf = find(fold(r.get('first', ''))[:3], t - 3, t + 25) if r.get('first') else None
                sec = max(0, int(tf if tf is not None else t) - 1)
                q, ctx, tags = r.get('q') or '', r.get('ctx'), r.get('tags') or []
                if not 1 <= len(q) <= 250: f.append(f'q {len(q)} chars')
                if '?' not in q: f.append('no ?')
                if not 1 <= len(tags) <= 3 or set(tags) - VOCAB: f.append(f'tags {tags}')
                if ctx:
                    miss = [x for x in fold(ctx) if len(x) >= 3 and stem(x) not in near(t - 20, t + 150)]
                    if len(ctx.split()) > 4 or '_' in ctx or not ctx[0].isupper(): f.append(f'ctx form «{ctx}»')
                    if miss: f.append(f'ctx not in captions {miss}')
                kw = [x for x in dict.fromkeys(fold(q)) if len(x) >= 5 and x not in STOP and not x.isdigit()]
                ratio = sum(stem(x) in near(sec - 5, sec + 150) for x in kw) / len(kw) if kw else 0   # a lecture asker's turn can run minutes
                if ratio < 0.35: f.append(f'keywords {ratio:.2f}')
                aw = [x for x in kw if stem(x) not in near(t - 5, t + 100) and stem(x) in near(t + 100, t + 340)]
                if len(aw) >= 3 and len(aw) >= 0.35 * len(kw): f.append(f'answer words {aw}')
                if not ASKER.search(text(sec - 40, sec + 40)): f.append('no asker sign')   # a tail, or a Q&A-titled recording, can begin with a talk
                out.append({'sec': sec, 'label': label(sec), 'q': q, 'ctx': ctx, 'tags': tags, 'source': r.get('source'),
                            'a': (r.get('a') or None) and r['a'].strip(), 'a_at': r.get('a_at'), 'why': r.get('why'), 'note': r.get('note'), 'kw': round(ratio, 2), 'flags': f})
            for k, x in enumerate(out):
                if any('—' in (x[y] or '') for y in ('q', 'ctx', 'a')): x['flags'].append('long dash')
                if k and x['sec'] <= out[k - 1]['sec']: x['flags'].append('not after the previous row')
                nxt = out[k + 1]['sec'] if k + 1 < len(out) else hi
                if x['a']:
                    a, s = x['a'], {stem(w) for w in fold(x['a']) if len(w) >= 5}
                    miss = sorted(w for w in s if w not in near(x['sec'] - 15, nxt + 10))
                    if s and len(miss) / len(s) > 0.4: x['flags'].append('answer words not in its stretch: ' + ' '.join(miss))
                    if len(a) > 220: x['flags'].append(f'answer {len(a)} chars')
                    if '_' in a or '\n' in a: x['flags'].append('answer underscore or break')
                    if re.search(r'(?i)(?<![\w-])(?:я|меня|мне|мной|мой|моя|моё|мои)(?![\w-])|\bон (?:считает|говорит|советует|отвечает|объясняет|подчёркивает)', a): x['flags'].append('answer in his first person or about him')
                    if not isinstance(x['a_at'], int) or not x['sec'] - 15 <= x['a_at'] <= nxt + 10: x['flags'].append(f"a_at {x['a_at']} outside its stretch")
                elif not x['why']: x['flags'].append('null answer without why')
            save(f'{D}/checked/{vid}.json', {'id': vid, 'rows': out, 'dropped': got.get('dropped', []), 'format': got.get('format', '')})
            L = sorted(len(x['q']) for x in out) or [0]
            print(f"{vid} {rec['date']}: rows {len(out)} answers {sum(bool(x['a']) for x in out)} dropped {len(got.get('dropped', []))} "
                  f"median {L[len(L) // 2]} max {L[-1]} flagged {sum(bool(x['flags']) for x in out)} | {got.get('format', '')[:110]}")
            for x in out:
                if x['flags']: print(f"  {x['label']} [{x['sec']}] {' | '.join(x['flags'])[:150]} :: {x['q'][:90]}")
                elif not x['flags']: unflagged.append((vid, x['sec']))
            for x in out:
                if not x['a']: print(f"  {x['label']} [{x['sec']}] null: {str(x['why'])[:100]}")
        step = max(1, len(unflagged) // 2)
        print(f'{name} sample to read:', ' '.join(f'{v}:{s}' for v, s in unflagged[step // 2::step][:2]))

elif cmd == 'win':
    vid, sec = sys.argv[3], int(sys.argv[4])
    b, a = (int(sys.argv[5]), int(sys.argv[6])) if len(sys.argv) > 6 else (20, 60)
    for t, l in lines(vid):
        if sec - b <= t < sec + a: print(t, l[:260])

elif cmd == 'show':                                     # a checked row beside its captions, for the lead's review
    vid, sec = sys.argv[3], int(sys.argv[4])
    x = next(r for r in load(f'{D}/checked/{vid}.json')['rows'] if r['sec'] == sec)
    print(f"Q {x['q']} | ctx {x['ctx']}\nA {x['a']} @{x['a_at']}")
    b, a = (int(sys.argv[5]), int(sys.argv[6])) if len(sys.argv) > 6 else (25, 30)
    for t, l in lines(vid):
        if sec - b <= t < sec + a: print(t, l[:200])

elif cmd == 'tok':
    P = load(PROG)
    for x in sys.argv[3:]:
        name, n = x.split('='); P['packs'][name]['tokens'] = int(n)
    save(PROG, P)

elif cmd == 'apply':
    N, P = sys.argv[3], load(PROG)
    E = load(sys.argv[4], {}) if len(sys.argv) > 4 else {}
    os.makedirs(f'{W}/rows', exist_ok=True); block = []
    for vid, rec in sorted(P['recordings'].items(), key=lambda x: x[1]['order']):
        if rec.get('batch') != N: continue
        c = load(f'{D}/checked/{vid}.json')
        if c is None: print('not checked:', vid); continue
        ed, rows = E.get(vid, {}), []
        for s in set(ed) - {str(x['sec']) for x in c['rows']}: print('EDIT MATCHES NO ROW:', vid, s, '(use the checked sec, not the scout t)')
        for d in c['dropped']: block.append(f"{vid} {label(int(d.get('t', 0)))} scout: {d.get('why')}")
        for x in c['rows']:
            e = ed.get(str(x['sec']), {})
            if 'drop' in e: block.append(f"{vid} {x['label']} lead: {e['drop']} :: {x['q']}"); continue
            r = {k: e.get(k, x[k]) for k in ('sec', 'label', 'q', 'ctx', 'tags', 'a', 'a_at', 'source')}
            if 'ctx' not in e and any(f.startswith('ctx not in captions') for f in x['flags']): r['ctx'] = None   # only what the captions say
            rows.append(r)
        pk = P['packs'][rec['pack']]; part = rec.get('part') or len('\n'.join(f'[{t}] {l}' for t, l in seen(vid, rec)))
        drops, tokens = len(c['dropped']) + sum('drop' in e for e in ed.values()), round(pk['tokens'] * part / pk['chars']) if pk.get('tokens') else None
        fmt = c['format']
        if 'again' in rec:                              # a second look: only rows before the old start are new, the counts add up
            old = load(f'{W}/rows/{vid}.json', {'rows': []})
            was = rec.setdefault('was', {'secs': [r['sec'] for r in old['rows']], 'drops': rec.get('drops') or 0, 'tokens': rec.get('tokens') or 0})   # kept, so that apply can be run again
            new = [r for r in rows if r['sec'] < rec['again'] - 1 and r['sec'] not in was['secs']]
            block += [f"{vid} {r['label']} second look: at or after the old start, left to the first scout :: {r['q']}" for r in rows if r not in new]
            rows = new + [r for r in old['rows'] if r['sec'] in was['secs']]
            drops += was['drops']; tokens = (tokens or 0) + was['tokens'] or None; fmt = old.get('format', fmt)
        save(f'{W}/rows/{vid}.json', {'id': vid, 'rows': rows, 'format': fmt})
        rec.update(status='written' if rows else 'empty', rows=len(rows), answers=sum(bool(r['a']) for r in rows),
                   nulls=sum(not r['a'] for r in rows), drops=drops, tokens=tokens)
    block += [f'note: {n}' for n in E.get('notes', [])]
    U = f'{W}/unsure.txt'; old = open(U, encoding='utf-8').read() if os.path.exists(U) else ''
    keep = re.split(r'(?m)^(?=## batch )', old); keep = [b for b in keep if b.strip() and not b.startswith(f'## batch {N}\n')]
    open(U, 'w', encoding='utf-8').write(''.join(keep) + f'## batch {N}\n' + '\n'.join(block) + '\n')
    save(PROG, P)
    print('batch', N, 'rows', sum(r.get('rows', 0) for r in P['recordings'].values() if r.get('batch') == N), '| unsure lines', len(block))

elif cmd == 'md':
    P = load(PROG); out = ['---'] + LEC['front'] + ['---', '']
    recs = [(v, r) for v, r in P['recordings'].items() if r.get('status') == 'written' or 'again' in r and r.get('rows')]   # a second look keeps its section
    recs.sort(key=lambda x: x[1]['order']); recs.sort(key=lambda x: x[1]['iso'] or '', reverse=True)   # undated last, in listing order
    n = 0
    for vid, rec in recs:
        out += [f"## [{rec['heading']}](https://youtu.be/{vid})" + (f" {rec['date']}" if rec['date'] else ''), '']
        for r in sorted(load(f'{W}/rows/{vid}.json')['rows'], key=lambda r: r['sec']):
            tags = ' '.join(f'[#{t}](#{t})' for t in r['tags'])
            out.append(f"* [{r['label']}](https://youtu.be/{vid}?t={r['sec']}s) — {'_' + r['ctx'] + '_: ' if r['ctx'] else ''}{r['q']} {tags}")
            if r['a']: out.append(f"  _{r['a']}_")
            n += 1
        out.append('')
    while out[-1] == '': out.pop()
    open(f'{R}/{slug}.md', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    print(f'{slug}.md: sections', len(recs), 'rows', n)

elif cmd == 'status':
    P = load(PROG); rs = P['recordings'].values()
    from collections import Counter
    print(dict(Counter(r['status'] for r in rs)))
    w = [r for r in rs if r['status'] in ('written', 'empty')]
    tok = sum(p.get('tokens', 0) for p in P['packs'].values())
    h = sum(r['sec'] for r in w) / 3600
    print(f"scouted {len(w)} recordings, {h:.1f} h; rows {sum(r['rows'] for r in w)}, answers {sum(r['answers'] for r in w)}, "
          f"nulls {sum(r['nulls'] for r in w)}, drops {sum(r['drops'] for r in w)}; scout tokens {tok}, "
          f"{tok / max(1, len(w)):.0f} per recording, {tok / max(h, 0.01):.0f} per hour")
    tails = load(f'{D}/tails.json', {}); out = []
    for st, what in (('none', 'no tail found: not sent to a scout'), ('nocaps', 'no Russian captions (NOCAPS in the worker log)'), ('empty', 'scouted, no audience question')):
        rs = [(v, r) for v, r in sorted(P['recordings'].items(), key=lambda x: x[1]['order']) if r['status'] == st]
        out += [f'## {what}: {len(rs)}'] + [f"{v} {r['sec'] // 60} min" + (f", {tails[v]['hits']} hits" if v in tails else '') + f" | {r['title']}" for v, r in rs] + ['']
        print(st, len(rs), ' '.join(v for v, _ in rs))
    open(f'{W}/skipped.txt', 'w', encoding='utf-8').write('\n'.join(out))
