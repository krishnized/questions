"""Whisper transcript of a whole recording, written in the captions' json3 shape so the pipeline reads it unchanged.
usage: asr.py <audio dir> <captions dir> <video id> ...   (run with the asr venv's python, HF_HUB_OFFLINE=1)
The audio comes from the worker's `audio` jobs. Any lecturer. The language is Russian unless ASR_LANG names another
(`uk`), or several to choose among by ear (`ru,uk`). The file keeps the captions' name, <id>.ru-orig.json3, and says its
language in `lang`."""
import collections, glob, json, os, subprocess, sys, time
import mlx_whisper
A, D = sys.argv[1], sys.argv[2]
MODEL, LANG = 'mlx-community/whisper-large-v3-turbo', os.environ.get('ASR_LANG', 'ru').split(',')


def heard(wav):
    """The one of LANG that Whisper hears in most of five clips from across the recording; a tie goes to the first named.
    Its own guess is not asked: it listens to the opening, often a kirtan, and a wrong language makes it translate."""
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', wav], capture_output=True, text=True, check=True).stdout)
    seen, clip = collections.Counter(), wav[:-4] + '.clip.wav'
    for at in (.2, .35, .5, .65, .8):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(int(dur * at)), '-t', '40', '-i', wav, clip], check=True)
        seen[mlx_whisper.transcribe(clip, path_or_hf_repo=MODEL, temperature=0.0)['language']] += 1
    os.remove(clip)
    return max(LANG, key=lambda l: seen[l])


for v in sys.argv[3:]:
    dst = f'{D}/{v}.ru-orig.json3'
    # only Whisper's own transcript counts as done: YouTube captions under this name are replaced (the audio was asked for
    # because they would not do)
    if os.path.exists(dst) and '"source": "mlx-whisper' in open(dst, encoding='utf-8').read(300): print('have', v); continue
    src = [p for p in glob.glob(f'{A}/{v}.*') if not p.endswith(('.log', '.wav', '.part', '.ytdl'))][0]
    wav = f'{A}/{v}.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-ac', '1', '-ar', '16000', wav], check=True)
    t = time.time()
    lang = heard(wav) if len(LANG) > 1 else LANG[0]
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
