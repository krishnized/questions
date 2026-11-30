# latin.py S [id ...]: per transcript, its lang and the share of lines with Latin words (Whisper translating into English)
import glob, json, os, re, sys
S = sys.argv[1]
fs = [f'{S}/adi/subs/{v}.ru-orig.json3' for v in sys.argv[2:]] or sorted(glob.glob(f'{S}/adi/subs/*.json3'))
for f in fs:
    d = json.load(open(f, encoding='utf-8')); ev = d['events']
    n = sum(1 for e in ev if re.search(r'[a-zA-Z]{3,} [a-zA-Z]{2,}', ' '.join(s['utf8'] for s in e.get('segs', []))))
    print(os.path.basename(f)[:11], d.get('lang'), f'{n}/{len(ev)}', 'BAD' if n > 0.05 * len(ev) or d.get('lang') not in ('ru', 'uk') else '')
