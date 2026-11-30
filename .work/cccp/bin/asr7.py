"""Whisper transcript of a whole recording, written in the captions' json3 shape so the pipeline reads it unchanged.
usage: asr7.py <cccp dir> <video id> ...   (run with the asr venv's python, HF_HUB_OFFLINE=1)"""
import glob, json, os, subprocess, sys, time
import mlx_whisper
C = sys.argv[1]
for v in sys.argv[2:]:
    dst = f'{C}/subs/{v}.ru-orig.json3'
    if os.path.exists(dst): print('have', v); continue
    src = [p for p in glob.glob(f'{C}/audio7/{v}.*') if not p.endswith(('.log', '.wav', '.part'))][0]
    wav = f'{C}/audio7/{v}.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-ac', '1', '-ar', '16000', wav], check=True)
    t = time.time()
    r = mlx_whisper.transcribe(wav, path_or_hf_repo='mlx-community/whisper-large-v3-turbo', language='ru', temperature=0.0,
                               condition_on_previous_text=False, word_timestamps=True)
    ev = []
    for s in r['segments']:
        ws = s.get('words') or [{'start': s['start'], 'word': s['text']}]
        t0 = int(ws[0]['start'] * 1000)
        ev.append({'tStartMs': t0, 'dDurationMs': int(s['end'] * 1000) - t0,
                   'segs': [{'utf8': w['word'].strip(), 'tOffsetMs': int(w['start'] * 1000) - t0} for w in ws if w['word'].strip()]})
    json.dump({'source': 'mlx-whisper large-v3-turbo, not YouTube captions', 'events': ev}, open(dst, 'w', encoding='utf-8'), ensure_ascii=False)
    os.remove(wav)
    print(v, len(ev), 'segments', round(time.time() - t), 's', flush=True)
