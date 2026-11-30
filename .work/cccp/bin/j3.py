"""Caption helpers. As a script: j3.py <json3> <out.txt> [from_sec to_sec]
writes the transcript as lines '[h:mm:ss|Ns] words', a new line every ~12 s or after a 4 s pause."""
import json, sys


def words(path):
    """[(sec_float, word)] in time order, bracketed sound tags like [музыка] kept."""
    j = json.load(open(path, encoding='utf-8'))
    out = []
    for e in j.get('events', []):
        t0 = e.get('tStartMs', 0)
        for s in e.get('segs', []):
            w = s.get('utf8', '').strip()
            if w: out.append(((t0 + s.get('tOffsetMs', 0)) / 1000, w))
    return sorted(out, key=lambda x: x[0])


def label(sec):
    sec = int(sec); h, m, s = sec // 3600, sec % 3600 // 60, sec % 60
    return f'{h}:{m:02d}:{s:02d}' if h else f'{m}:{s:02d}'


def lines(ws, step=12, gap=4):
    out, cur, t0, prev = [], [], None, None
    for t, w in ws:
        if cur and (t - t0 >= step or t - prev >= gap):
            out.append((t0, ' '.join(cur))); cur = []
        if not cur: t0 = t
        cur.append(w); prev = t
    if cur: out.append((t0, ' '.join(cur)))
    return out


if __name__ == '__main__':
    src, dst = sys.argv[1], sys.argv[2]
    a, b = (float(sys.argv[3]), float(sys.argv[4])) if len(sys.argv) > 4 else (0, 1e9)
    ls = [(t, l) for t, l in lines(words(src)) if a <= t < b]
    with open(dst, 'w', encoding='utf-8') as f:
        for t, l in ls: f.write(f'[{label(t)}|{int(t)}s] {l}\n')
    print(dst, len(ls), 'lines', sum(len(l) for _, l in ls), 'chars')
