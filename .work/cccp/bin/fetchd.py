"""The only YouTube worker: one request at a time, 15-20 s apart, stops for good at the first bot check.
usage: python3 -I fetchd.py <cccp dir>   (run in the background; touch q/QUIT to end it)
Jobs: q/*.job (JSON {"vid":..., "spans": [[a, b], ...]}) are served first, one yt-dlp call per job, audio sections
to clips/<vid>/; otherwise the next event in events.json without captions gets ru-orig, else its ЗАПИСЬ copy's ru-orig.
Only ru-orig is asked for: without it the 'ru' track is a machine translation (YouTube answers those with 429).
On any HTTP 429 the worker pauses 10 minutes and widens the gap to 30-40 s.
Log: subs/fetchd.log. On a bot check it writes q/STOP and exits."""
import glob, json, os, random, subprocess, sys, time
C = sys.argv[1]
Q, LOG = f'{C}/q', f'{C}/subs/fetchd.log'
os.makedirs(f'{Q}/done', exist_ok=True)
GAP = 15


def log(s):
    with open(LOG, 'a', encoding='utf-8') as f: f.write(time.strftime('%H:%M:%S ') + s + '\n')


def have(v): return any(os.path.getsize(p) > 0 for p in glob.glob(f'{C}/subs/{v}.ru-orig.json3') + glob.glob(f'{C}/subs/{v}.ru.json3'))


def run(args, cwd=None):
    p = subprocess.run(['yt-dlp', '--no-warnings'] + args, cwd=cwd, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    out = p.stdout + p.stderr
    if 'not a bot' in out:
        log('BOT-CHECK ' + ' '.join(args[-1:])); open(f'{Q}/STOP', 'w').write(out[-2000:]); sys.exit(2)
    global GAP
    if 'HTTP Error 429' in out:
        log('429 seen: pausing 10 min, gap now 30-40 s'); GAP = 30; time.sleep(600)
    time.sleep(GAP + random.random() * (5 if GAP == 15 else 10))
    return out


def caption(v, lang):
    out = run(['--no-simulate', '--skip-download', '--write-auto-subs', '--sub-langs', lang, '--sub-format', 'json3',
               '--extractor-args', 'youtube:lang=ru', '--print-to-file', '%(id)s\t%(upload_date)s\t%(duration)s', f'{C}/subs/meta.tsv',
               '-o', f'{C}/subs/%(id)s.%(ext)s', f'https://www.youtube.com/watch?v={v}'])
    log(f'caption {v} {lang} -> {"ok" if have(v) else "none"}' + ('' if have(v) else ' | ' + out.strip().splitlines()[-1][:160] if out.strip() else ''))


while not os.path.exists(f'{Q}/QUIT'):
    jobs = sorted(glob.glob(f'{Q}/*.job'), key=os.path.getmtime)
    if jobs:
        j = json.load(open(jobs[0], encoding='utf-8'))
        d = f"{C}/clips/{j['vid']}"; os.makedirs(d, exist_ok=True)
        args = ['-f', 'worstaudio[language=ru]/worstaudio']
        for a, b in j['spans']: args += ['--download-sections', f'*{a}-{b}']
        out = run(args + ['-o', '%(id)s_%(section_start)d.%(ext)s', f"https://www.youtube.com/watch?v={j['vid']}"], cwd=d)
        log(f"clips {j['vid']} {j['spans']} -> {len(glob.glob(d + '/*'))} files")
        os.replace(jobs[0], f'{Q}/done/' + os.path.basename(jobs[0])); continue
    seen = open(LOG, encoding='utf-8').read() if os.path.exists(LOG) else ''
    ev = next((e for e in json.load(open(f'{C}/events.json', encoding='utf-8'))
               if not have(e['id']) and not (e['alt'] and have(e['alt'])) and f"NOCAPS {e['id']}" not in seen), None)
    if not ev: time.sleep(20); continue
    caption(ev['id'], 'ru-orig')
    if not have(ev['id']) and ev['alt']: caption(ev['alt'], 'ru-orig')
    if not have(ev['id']) and not (ev['alt'] and have(ev['alt'])): log(f"NOCAPS {ev['id']} {ev['alt']}")
log('QUIT')
