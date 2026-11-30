"""Compact transcript for a single-Read scout: '[N] words' lines (N = second), a new line every ~20 s or after
a 4 s pause, sound tags and non-Cyrillic/Latin script dropped, kirtan runs collapsed to one '[N] (киртан до M)' line.
usage: tx2.py <cccp dir> <vid> ...   -> <cccp>/tx2/<vid>.txt, prints lines and chars"""
import glob, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from j3 import words
C = sys.argv[1]
K = set('харе хари хare кришна кришну кришны кришнa рама рам рама рамa ре рема рами рамо хоре харэ гаура нитай нитаи '
        'джая джай джей шри шрила говинда гопала мукунда хари бол харибол бол радхе радха гаурахари нрисимха '
        'кришна кришно кришной ом намо бхагавате васудевая музыка пение колокольчик рек рашна'.split())
os.makedirs(f'{C}/tx2', exist_ok=True)
for vid in sys.argv[2:]:
    f = (glob.glob(f'{C}/subs/{vid}.ru-orig.json3') + glob.glob(f'{C}/subs/{vid}.ru.json3'))[0]
    ws = [(t, re.sub(r'[^\w\s>«»"\'.,:;!?()\-–]|[^Ѐ-ӿa-zA-Z0-9\s>«»"\'.,:;!?()\-–]', '', w))
          for t, w in words(f) if not w.startswith('[')]
    ws = [(t, w) for t, w in ws if w.strip()]
    lines, cur, t0, prev = [], [], None, None
    for t, w in ws:
        if cur and (t - t0 >= 20 or t - prev >= 4): lines.append((t0, ' '.join(cur))); cur = []
        if not cur: t0 = t
        cur.append(w); prev = t
    if cur: lines.append((t0, ' '.join(cur)))
    def kind(l):
        cw = re.findall(r'[а-яё]+', l.lower())
        if cw and sum(x in K for x in cw) / len(cw) >= 0.6: return 'K'
        return 'N' if len(cw) <= 2 and len(l) <= 15 else 'S'
    out, kir, held = [], None, []
    for t, l in lines:
        k = kind(l)
        if k == 'K': kir = (kir[0] if kir else t, t); held = []; continue
        if k == 'N' and kir: held.append((t, l)); continue
        if kir: out.append(f'[{int(kir[0])}] (киртан до {int(kir[1])})'); kir = None
        out += [f'[{int(a)}] {b}' for a, b in held]; held = []
        out.append(f'[{int(t)}] {l}')
    if kir: out.append(f'[{int(kir[0])}] (киртан до {int(kir[1])})')
    out += [f'[{int(a)}] {b}' for a, b in held]
    open(f'{C}/tx2/{vid}.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    print(vid, len(out), 'lines', sum(map(len, out)), 'chars')
