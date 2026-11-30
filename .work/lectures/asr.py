"""Whisper transcript of a whole recording, written in the captions' json3 shape so the pipeline reads it unchanged.
usage: asr.py <audio dir> <captions dir> <video id> ...   (run with the asr venv's python, HF_HUB_OFFLINE=1)
The audio comes from the worker's `audio` jobs. Any lecturer. The language is Russian unless ASR_LANG names another
(`uk`) or is `auto`: then it is the one Whisper hears in most of three clips from the middle of the recording (an opening
kirtan misleads its own guess). The file keeps the captions' name, <id>.ru-orig.json3, and says its language in `lang`."""
import collections, glob, json, os, subprocess, sys, time
import mlx_whisper
A, D = sys.argv[1], sys.argv[2]
MODEL, LANG = 'mlx-community/whisper-large-v3-turbo', os.environ.get('ASR_LANG', 'ru')


def heard(wav):
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', wav], capture_output=True, text=True, check=True).stdout)
    seen, clip = collections.Counter(), wav[:-4] + '.clip.wav'
    for at in (.3, .5, .7):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(int(dur * at)), '-t', '40', '-i', wav, clip], check=True)
        seen[mlx_whisper.transcribe(clip, path_or_hf_repo=MODEL, temperature=0.0)['language']] += 1
    os.remove(clip)
    return seen.most_common(1)[0][0]


for v in sys.argv[3:]:
    dst = f'{D}/{v}.ru-orig.json3'
    if os.path.exists(dst): print('have', v); continue
    src = [p for p in glob.glob(f'{A}/{v}.*') if not p.endswith(('.log', '.wav', '.part', '.ytdl'))][0]
    wav = f'{A}/{v}.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-ac', '1', '-ar', '16000', wav], check=True)
    t = time.time()
    lang = heard(wav) if LANG == 'auto' else LANG
    r = mlx_whisper.transcribe(wav, path_or_hf_repo=MODEL, language=lang, temperature=0.0,
                               condition_on_previous_text=False, word_timestamps=True)
    ev = []
    for s in r['segments']:
        ws = s.get('words') or [{'start': s['start'], 'word': s['text']}]
        t0 = int(ws[0]['start'] * 1000)
        ev.append({'tStartMs': t0, 'dDurationMs': int(s['end'] * 1000) - t0,
                   'segs': [{'utf8': w['word'].strip(), 'tOffsetMs': int(w['start'] * 1000) - t0} for w in ws if w['word'].strip()]})
    json.dump({'source': 'mlx-whisper large-v3-turbo, not YouTube captions', 'lang': lang, 'events': ev}, open(dst, 'w', encoding='utf-8'), ensure_ascii=False)
    os.remove(wav)
    print(v, lang, len(ev), 'segments', round(time.time() - t), 's', flush=True)
