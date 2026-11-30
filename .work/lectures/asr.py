"""Whisper transcript of a whole recording, written in the captions' json3 shape so the pipeline reads it unchanged.
usage: asr.py <audio dir> <captions dir> <video id> ...   (run with the asr venv's python, HF_HUB_OFFLINE=1)
The audio comes from the worker's `audio` jobs. Any lecturer."""
import glob, json, os, subprocess, sys, time
import mlx_whisper
A, D = sys.argv[1], sys.argv[2]
for v in sys.argv[3:]:
    dst = f'{D}/{v}.ru-orig.json3'
    if os.path.exists(dst): print('have', v); continue
    src = [p for p in glob.glob(f'{A}/{v}.*') if not p.endswith(('.log', '.wav', '.part', '.ytdl'))][0]
    wav = f'{A}/{v}.wav'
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
