"""Whisper large-v3-turbo on the clips of finished jobs; prints Whisper and captions for each span.
usage: <venv python> -I asr3.py <cccp dir> <job glob, e.g. 'b1-*'>   (results cached in clips/whisper.json)"""
import glob, json, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mlx_whisper
from j3 import words
C, pat = sys.argv[1], sys.argv[2]
out = f'{C}/clips/whisper.json'
done = json.load(open(out, encoding='utf-8')) if os.path.exists(out) else {}
wav = os.path.join(tempfile.mkdtemp(dir=C), 'c.wav')
for jf in sorted(glob.glob(f'{C}/q/done/{pat}.job')):
    j = json.load(open(jf, encoding='utf-8'))
    vid = j['vid']
    ws = words((glob.glob(f'{C}/subs/{vid}.ru-orig.json3') + glob.glob(f'{C}/subs/{vid}.ru.json3'))[0])
    for a, b in j['spans']:
        key = f'{vid}_{a}'
        f = [p for p in glob.glob(f'{C}/clips/{vid}/{key}.*') if not p.endswith('.part')]
        if not f: print(f'MISSING {key}'); continue
        if key not in done:
            subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', f[0], '-ac', '1', '-ar', '16000', wav], check=True)
            r = mlx_whisper.transcribe(wav, path_or_hf_repo='mlx-community/whisper-large-v3-turbo', language='ru', temperature=0.0, condition_on_previous_text=False)
            done[key] = ' '.join(f"⟨{a + int(s['start'])}⟩{s['text'].strip()}" for s in r['segments'])
            json.dump(done, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        cap = ' '.join(w for t, w in ws if a <= t <= b)
        print(f'## {key} {a}-{b}\n  W: {done[key][:400]}\n  C: {cap[:400]}')
