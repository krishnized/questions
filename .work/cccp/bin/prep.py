"""Prepare one batch of Task B: scout files and progress entries.
usage: prep.py <cccp dir> <repo> <batch no> <first event index> <count> [<events file, default <cccp>/events.json>]
For each event (events.json order): take the stream's captions, else the ЗАПИСЬ copy's; skip (and record) when
neither has captions or when it duplicates a recording already planned (same date, >50% shared 8-word shingles).
Writes scout/<id>.txt = brief2.md + tags + header + compact transcript (tx2.py), and adds the recording to
progress.json with a drafted heading (rule 3) and status 'scouting'. A transcript whose json3 names a Whisper
'source' (audio transcribed locally, no captions) gets whisper.md after the header and 'source': 'whisper'."""
import json, os, re, subprocess, sys, glob
sys.path.insert(0, os.path.dirname(__file__))
from j3 import words
C, R, B, a, n = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
EV = sys.argv[6] if len(sys.argv) > 6 else f'{C}/events.json'
W = f'{R}/.work/cccp'
MON = 'января февраля марта апреля мая июня июля августа сентября октября ноября декабря'.split()
ev = json.load(open(EV, encoding='utf-8'))[a:a + n]
prog = json.load(open(f'{W}/progress.json', encoding='utf-8'))
known = {r['id'] for r in prog['recordings']} | {x['id'] for x in prog.get('skipped', [])}
meta = {l.split('\t')[0]: l.rstrip('\n').split('\t') for l in open(f'{C}/subs/meta.tsv', encoding='utf-8')}
tags = ''.join(f"{t} ({d}); " for t, d in re.findall(r'^- ([^:\s]+): (.+)$', open(f'{R}/.work/tags.md', encoding='utf-8').read(), re.M))
brief = open(f'{C}/brief2.md', encoding='utf-8').read().replace('TAGS', tags.strip())
caps = lambda v: (glob.glob(f'{C}/subs/{v}.ru-orig.json3') + glob.glob(f'{C}/subs/{v}.ru.json3') or [None])[0]
NAME = r'(Е\.?\s?М\.?\s*Ча[йя]т[ая]нья\s+Чандра\s+Чаран\s+[Пп]рабху|Александр\s+Хакимов|Е\.?\s?М\.?\s*Чайтанья Чандра Чаран прабху)'


def heading(t):
    t = re.sub(r'^\s*\(?ЗАПИСЬ\)?\s*', '', t)
    part = re.match(r'\s*ЧАСТЬ\s+(\d+)\.\s*', t)
    if part: t = t[part.end():]
    t = re.sub(r'^\s*\d{1,2}[/.]\d{1,2}[/.]\d{2,4}\.?\s*', '', t)
    t = re.sub(NAME + r'\s*[.,]?', '|', t)
    t = re.sub(r'(Киртан и )?[Оо]тветы на вопросы\s*:\s*', '', t)
    t = re.sub(r'(Киртан и )?[Оо]тветы на вопросы[^.|]*[.]?|[Вв]опросы и ответы[.]?|Киртан[.]?', '', t)
    bits = [x.strip(' .,-') for x in re.split(r'[|]|\.\s', t) if x.strip(' .,-')]
    h = ', '.join(bits) or '?'
    h = h.replace(', День ', ', день ').replace('Вриндаван парк', 'Вриндаван Парк')
    return h + (f', часть {part[1]}' if part else '')


def shingles(v):
    w = [x.lower() for _, x in words(caps(v))]
    return {' '.join(w[i:i + 8]) for i in range(0, max(0, len(w) - 8), 3)}


new = []
for e in ev:
    vid = e['id'] if caps(e['id']) else (e['alt'] if e['alt'] and caps(e['alt']) else None)
    if e['id'] in known or (vid and vid in known): continue
    if not vid:
        prog.setdefault('skipped', []).append({'id': e['id'], 'alt': e['alt'], 'title': e['title'], 'why': 'no Russian captions'}); continue
    d = e['date'] or f"{meta[vid][1][:4]}-{meta[vid][1][4:6]}-{meta[vid][1][6:]}"
    y, m, dd = d.split('-')
    twin = next((r for r in prog['recordings'] + new if r.get('iso') == d), None)
    if twin:
        s1, s2 = shingles(vid), shingles(twin['id'])
        ov = len(s1 & s2) / max(1, min(len(s1), len(s2)))
        if ov > 0.5:
            prog.setdefault('skipped', []).append({'id': vid, 'title': e['title'], 'why': f"duplicates {twin['id']} ({ov:.0%} shared text)"}); continue
    secs = int(meta.get(vid, [0, 0, e['secs']])[2] or e['secs'])
    tx = subprocess.run([sys.executable, '-I', f'{C}/bin/tx2.py', C, vid], capture_output=True, text=True, check=True).stdout
    body = open(f'{C}/tx2/{vid}.txt', encoding='utf-8').read()
    nl = body.count('\n')
    asr = 'whisper' in json.load(open(caps(vid), encoding='utf-8')).get('source', '').lower()
    os.makedirs(f'{C}/scout', exist_ok=True)
    head = (f"Video {vid}. Title: {e['title']}. Length {secs // 3600}:{secs % 3600 // 60:02d}:{secs % 60:02d}.\n\n"
            + (open(f'{C}/whisper.md', encoding='utf-8').read().strip() + '\n\n' if asr else '') + "## Transcript\n\n")
    open(f'{C}/scout/{vid}.txt', 'w', encoding='utf-8').write(brief + head + body)
    rec = {'id': vid, 'secs': secs, 'title': e['title'], 'heading': heading(e['title']), 'date': f'{int(dd)} {MON[int(m) - 1]} {y}',
           'iso': d, 'alt': e['alt'] if vid == e['id'] else e['id'], 'caps': os.path.basename(caps(vid)), 'status': 'scouting', 'batch': B,
           'tx_lines': nl, 'tx_chars': len(body), **({'source': 'whisper'} if asr else {})}
    new.append(rec)
    print(f"{vid} {rec['date']:>18} {secs // 60:4d} min {nl:4d} lines {len(body):6d} ch | {rec['heading']}" + (' | whisper' if asr else '')
          + ('  !! >2000 lines' if nl >= 2000 else ''))
prog['recordings'] += new
json.dump(prog, open(f'{W}/progress.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('batch', B, 'recordings', len(new), 'skipped so far', len(prog.get('skipped', [])))
