"""The only YouTube worker: serves $Y/queue/*.job in name order, one request per 40-50 s, at most CAP a day (then it waits
for the next day), and exits when the queue is empty. The pace was 18-24 s with no cap until 2026-11-30, when about 2,860
requests in a day ended in a bot check.
usage: worker.py <yt dir>
A job is JSON: {"kind": "caps", "vid": id, "dir": folder}   Russian auto-captions (ru-orig only) into folder, json3
               {"kind": "list", "url": channel tab, "out": file}   id, duration, upload date, title per line
               {"kind": "audio", "vid": id, "dir": folder}  lowest-bitrate audio into folder, for a recording without captions (Whisper reads it)
               {"kind": "json", "url": channel or watch URL, "out": file}   the channel's own record (title, followers, avatar) or one video's (its channel)
On HTTP 429: pause 10 min and widen the gap to 60-75 s. On a bot check: write STOP and exit; nobody works around it."""
import glob, json, os, random, subprocess, sys, time
Y = sys.argv[1]
LOG, GAP, CAP = f'{Y}/log.txt', 40, 1000
def spent(add=0):
    """requests made today, kept in $Y/day as '2026-12-01 412'"""
    d, n = (open(f'{Y}/day').read().split() + ['', '0'])[:2] if os.path.exists(f'{Y}/day') else ('', '0')
    n = (int(n) if d == time.strftime('%Y-%m-%d') else 0) + add
    open(f'{Y}/day', 'w').write(time.strftime('%Y-%m-%d ') + str(n))
    return n
def log(m):
    open(LOG, 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + m + '\n')
def run(args, cwd=None):
    global GAP
    spent(1)
    p = subprocess.run(['yt-dlp', '--no-warnings'] + args, cwd=cwd, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    out = p.stdout + p.stderr
    if 'not a bot' in out or 'confirm you' in out:
        log('BOT-CHECK: stopping'); open(f'{Y}/STOP', 'w').write(out[-400:]); sys.exit(2)
    if 'HTTP Error 429' in out:
        log('429 seen: pausing 10 min, gap now 60-75 s'); GAP = 60; time.sleep(600)
    return p.stdout, out
if os.path.exists(f'{Y}/lock') and time.time() - os.path.getmtime(f'{Y}/lock') < 120: sys.exit('another worker is running')
waiting = False
while not os.path.exists(f'{Y}/STOP') and not os.path.exists(f'{Y}/QUIT'):
    open(f'{Y}/lock', 'w').write(str(os.getpid()))
    if spent() >= CAP:                              # the day's share is used: wait, keeping the lock fresh
        if not waiting: log(f'{CAP} requests today: waiting for tomorrow'); waiting = True
        time.sleep(60); continue
    waiting = False
    jobs = sorted(glob.glob(f'{Y}/queue/*.job'))
    if not jobs: break
    j = json.load(open(jobs[0], encoding='utf-8'))
    if j['kind'] == 'caps':
        dst = f"{j['dir']}/{j['vid']}.ru-orig.json3"
        if not os.path.exists(dst):
            os.makedirs(j['dir'], exist_ok=True)
            _, out = run(['--no-simulate', '--skip-download', '--write-auto-subs', '--sub-langs', 'ru-orig', '--sub-format', 'json3',
                          '--extractor-args', 'youtube:lang=ru', '--print-to-file', '%(id)s\t%(upload_date)s\t%(duration)s\t%(title)s', f"{j['dir']}/meta.tsv",
                          '-o', f"{j['dir']}/%(id)s.%(ext)s", f"https://www.youtube.com/watch?v={j['vid']}"])
            log(f"caps {j['vid']} -> " + ('ok' if os.path.exists(dst) else 'NOCAPS | ' + (out.strip().splitlines() or [''])[-1][:140]))
            time.sleep(GAP + random.random() * GAP / 4)
    elif j['kind'] == 'list':
        std, out = run(['--flat-playlist', '--extractor-args', 'youtube:lang=ru', '--print', '%(id)s\t%(duration)s\t%(upload_date)s\t%(title)s', j['url']])
        open(j['out'], 'w', encoding='utf-8').write(std)
        log(f"list {j['url']} -> {len(std.splitlines())} rows" + ('' if std.strip() else ' | ' + (out.strip().splitlines() or [''])[-1][:160]))
        time.sleep(GAP + random.random() * GAP / 4)
    elif j['kind'] == 'audio':
        have = lambda: [f for f in glob.glob(f"{j['dir']}/{j['vid']}.*") if not f.endswith(('.part', '.ytdl', '.log'))]
        if not have():
            os.makedirs(j['dir'], exist_ok=True)
            _, out = run(['-f', 'worstaudio[language=ru]/worstaudio', '-o', f"{j['dir']}/%(id)s.%(ext)s", f"https://www.youtube.com/watch?v={j['vid']}"])
            log(f"audio {j['vid']} -> " + ('ok' if have() else 'FAIL | ' + (out.strip().splitlines() or [''])[-1][:140]))
            time.sleep(GAP + random.random() * GAP / 4)
    elif j['kind'] == 'json':
        std, out = run((['--skip-download'] if 'watch?v=' in j['url'] else ['--flat-playlist', '--playlist-items', '0']) + ['--extractor-args', 'youtube:lang=ru', '-J', j['url']])
        open(j['out'], 'w', encoding='utf-8').write(std)
        log(f"json {j['url']} -> {len(std)} chars" + ('' if std.strip() else ' | ' + (out.strip().splitlines() or [''])[-1][:160]))
        time.sleep(GAP + random.random() * GAP / 4)
    os.replace(jobs[0], f"{Y}/done/" + os.path.basename(jobs[0]))
os.path.exists(f'{Y}/lock') and os.remove(f'{Y}/lock')
log('worker exits: ' + ('STOP' if os.path.exists(f'{Y}/STOP') else 'QUIT' if os.path.exists(f'{Y}/QUIT') else 'queue empty'))
