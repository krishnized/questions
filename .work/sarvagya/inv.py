"""inv.py [--set] [id ...]: his invitation to questions before tail.py's start, for recordings not yet scouted.
In his long classes he asks «может быть, есть какие-то вопросы?» at 35-70% of the recording, and the questions follow; tail.py
counts an invitation only in the last 40%, so it starts late or finds nothing. Here an invitation (tail.py's INV) after the first
ten minutes, earlier than tail.py's start (or with no start), with another cue (CUE) within ten minutes after it, is printed;
--set writes [invitation - 120 s, why] into .work/sarvagya/hand.json for those not already there. Read each one before --set:
he also says «есть вопросы?» inside a talk. Run from the repo root with S set, after tail.py and plan."""
import bisect, json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); S = os.environ['S']
sys.path.insert(0, f'{R}/.work/lectures'); sys.path.insert(0, f'{R}/.work/cccp/bin'); import tail as T
SET = '--set' in sys.argv; args = [a for a in sys.argv[1:] if a != '--set']
P = json.load(open(f'{R}/.work/sarvagya/progress.json', encoding='utf-8'))['recordings']
H = json.load(open(f'{R}/.work/sarvagya/hand.json', encoding='utf-8'))
INV = re.compile(T.INV)
ids = args or [v for v, r in P.items() if r.get('status') in ('tail', 'none') and r.get('why') != 'title' and v not in H]
for v in ids:
    f = f'{S}/sarvagya/subs/{v}.ru-orig.json3'
    if not os.path.exists(f): continue
    ws = [(t, w) for t, w in T.words(f) if not w.startswith('[')]
    text, at = '', []
    for t, w in ws: at.append((len(text), t)); text += re.sub(r'[^\w\s-]', '', w.lower().replace('ё', 'е')).strip() + ' '
    offs, end = [o for o, _ in at], ws[-1][0]
    hits = [(int(at[bisect.bisect_right(offs, m.start()) - 1][1]), m[0].strip()) for m in T.CUE.finditer(text)]
    fr = P[v].get('from')
    for t, p in hits:
        if t < min(600, 0.1 * end) or fr is not None and t >= fr + 120 or not INV.fullmatch(p) and not INV.search(p): continue
        nxt = [(x, q) for x, q in hits if t < x <= t + 600]
        if not nxt: continue
        print(f"{v} {int(end) // 60}m tail {fr and fr // 60}: invitation {t // 60}:{t % 60:02d} «{p}», then {nxt[0][0] // 60}:{nxt[0][0] % 60:02d} «{nxt[0][1]}»")
        if SET: H[v] = [max(0, t - 120), f'hand: his invitation «{p}» at {t // 60}:{t % 60:02d}, before tail.py\'s start']
        break
if SET: json.dump(H, open(f'{R}/.work/sarvagya/hand.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
