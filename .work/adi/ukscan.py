"""ukscan.py <S> [id ...]: where the questions may begin in his Ukrainian transcripts (tail.py knows Russian cues only).
Prints, for each transcript whose `lang` is not 'ru' (default: every such one without an entry in hand.json), its length and the
lines after 40% of it that carry an invitation (I: «Чи є якісь запитання?», «Питання, коментарі?») or an asker's phrase
(A: «хочу запитати», «дякую за лекцію», «у мене питання»), Ukrainian or Russian. Read them, then put [from, why] in hand.json:
from = about 120 s before the first real one, or null with why when there are no questions."""
import glob, json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, f'{R}/.work/lectures'); sys.path.insert(0, f'{R}/.work/cccp/bin')
import tail as T
from j3 import words
Q = r'(?:за)?питанн?я'
INV = re.compile(rf'\b(?:чи )?(?:є|будуть|залишились|залишилися) (?:ще |якісь |які-небудь |які |у вас |може |в когось )*(?:{Q}|коментар|доповненн)'
                 rf'|\b(?:які|якісь) (?:є |ще )?{Q}\b|\b{Q},? (?:коментар|доповненн|є\b)|\bхто (?:хоче|бажає) (?:за|с|по)питати'
                 rf'|\bдозвольте (?:до )?{Q}|\bвопрос\w*,? (?:коментар|дополнен|есть)')
ASK = re.compile(rf'\b(?:хочу|хотів|хотіла|хотілося б|хотел\w*|можна|можно|дозвольте|можу|могу) (?:\w+ )?(?:за|с|роз|по)питати'
                 rf'|\bу мене (?:[\w-]+ ){{0,2}}{Q}|\bдякую за (?:лекцію|відповідь|заняття|клас|{Q})'
                 rf'|\b(?:гарне|хороше|цікаве|важливе|глибоке|правильне|наступне|ще одне|моє|останнє) {Q}|\bприйміть (?:\w+ )?поклон|' + T.CUE.pattern)
S = sys.argv[1]; D = f'{S}/adi'
H = json.load(open(f'{R}/.work/adi/hand.json', encoding='utf-8')) if os.path.exists(f'{R}/.work/adi/hand.json') else {}
ids = sys.argv[2:] or [os.path.basename(f)[:11] for f in sorted(glob.glob(f'{D}/subs/*.ru-orig.json3'))
                       if json.load(open(f, encoding='utf-8')).get('lang') != 'ru' and os.path.basename(f)[:11] not in H]
for v in ids:
    f = f'{D}/subs/{v}.ru-orig.json3'
    lang = json.load(open(f, encoding='utf-8')).get('lang')
    ev = json.load(open(f, encoding='utf-8'))['events']
    lines = [(e['tStartMs'] // 1000, ' '.join(s['utf8'] for s in e.get('segs', []))) for e in ev]
    end = lines[-1][0] if lines else 0
    print(f'== {v} {lang} {end // 60} min')
    n = 0
    for t, l in lines:
        if t < 0.4 * end: continue
        x = re.sub(r'[^\w\s-]', '', l.lower().replace('ё', 'е'))
        k = 'I' if INV.search(x) else 'A' if ASK.search(x) else None
        if k and n < 14: print(f'  {k} {t // 60}:{t % 60:02d} [{t}] {l[:150]}'); n += 1
