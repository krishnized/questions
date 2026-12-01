"""Where the questions begin in a lecture recording, from its captions alone (no model call).
usage: tail.py <dir with subs/*.ru-orig.json3> [-v] [--turns] [video id ...]   (-v: print every hit, its second and phrase)
  -> <dir>/tails.json {id: {from, end, chars, hits, why}}, one line printed per recording
  --turns (off by default): a third candidate for captions with speaker marks, an invitation («какие будут вопросы?») that
  TURN_MIN or more `>>` follow within BIN seconds, wherever it falls after the skip ('invited'). Without it an invitation
  counts only in the last 40%, and one caught inside a longer phrase («у нас будут ли вопросы») counts as a plain hit.

A lecture runs: chanting, the talk, then questions from the hall. The bare word «вопрос» does not mark the turn: a talk is
full of «вопрос в том», «вопросы экономики». What marks it are phrases in the asker's or the host's voice: «у меня такой
вопрос», «вопрос из интернета», «спасибо за вопрос», «примите мои поклоны», «есть вопросы?». Hits less than GAP apart form
a chain; the questions begin at the first hit of the earliest chain with at least MIN hits of two or more different
phrases (in the last 40% of the
recording two hits or one invitation suffice), after the first ten minutes or tenth, whichever is less (chanting, the
host's opening, «вопросы оставьте на конец»). Captions that carry speaker marks (`>>`) get a second
candidate: four or more changes in each of three five-minute stretches after a quiet stretch; the earlier one wins.
A title that names the recording a Q&A (subs/meta.tsv, 4th column) sends it whole. The scout sees the recording from
LEAD seconds before the point, so an early guess costs only text and a late one loses questions: the rule leans early.
A recording with no sign is reported as 'none' and is not sent to a scout."""
import bisect, glob, json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cccp', 'bin'))
from j3 import words

BIN, GAP, MIN, SKIP, LEAD, TURN_MIN = 300, 720, 3, 600, 120, 3
VERBOSE = TURNS = False
QA = re.compile(r'вопрос\w*\s*[-/\\,и ]+\s*ответ|ответы? на вопрос|отвеча\w+ на вопрос|q\s*&\s*a', re.I)
W = r'(?:[\w-]+ )'                                       # one word and its space
# an invitation or a read-out: qualifies a chain of any length in the last 40% of a recording (one question, then «время вышло»)
NOUN = r'(?:дополнени\w+|комментари\w+|замечани\w+|возражени\w+|пожелани\w+|предложени\w+|жалоб\w*|вдохновени\w+|реализаци\w+|сомнени\w+)'
INV = (r'\b(?:есть|будут|остались|имеются) (?:ли |еще |у вас |у кого-то |какие-то |какие то |какие-нибудь |какие |какое-то |несколько |пару |пара |парочку |вайшнавы |преданные |друзья |дополнения |дополнение |комментарии |замечания |возражения )*вопрос|\bвопросы (?:есть|будут|у вас|у нас будут|комментарии|замечания|дополнения)'   # «есть ли у вас дополнения, вопросы?»
       rf'|\b(?:задавайте|задайте|позадавать) {W}{{0,2}}вопрос|\b(?:пришел|пришло|поступил|поступило|прислали|пишут) {W}{{0,2}}вопрос'
       rf'|\b(?:пойдем|перейдем|переходим|давайте|приступим) {W}{{0,2}}(?:к|по) вопрос|\bв чате\b'
       r'|\b(?:слышали|повторю|повторить) (?:\w+ )?вопрос'
       r'|\bкакие(?:-то| то|-нибудь| нибудь)? вопросы (?:(?:может|быть|еще) )*(?:есть|будут|остались|друзья|дорогие|или дополнения|или комментарии|и дополнения)'
       r'|\b(?:может|может быть|если) (?:(?:есть|у вас|у кого-то|какие-то|какие то|какое-то|несколько|вайшнавы|преданные|еще) )+(?:вопрос|дополнени|несогласи|сомнени|протест|возражени)'
       # a list of three or more with «вопросы» in it: «дополнения, вдохновения, вопросы», «вопросы, пожелания, жалобы, предложения»
       rf'|\b(?:{NOUN} )+вопросы(?: {NOUN})+|\b(?:{NOUN} ){{2,}}вопросы\b|\bвопросы(?: {NOUN}){{2,}}'
       r'|\bу вас вопрос (?:или|и) (?:комментари|дополнени|замечани)'     # «у вас вопрос или комментарий?»
       r'|\b(?:пожалуйста|теперь) (?:ваши )?вопросы\b')                  # «Пожалуйста, вопросы.», «Теперь вопросы.»   # «какие-то вопросы, может, есть?», «какие вопросы, друзья мои?»                     # he repeats a hall question for the room
CUE = re.compile('|'.join([
    rf'\bу (?:меня|нас) {W}{{0,3}}вопрос',       # у меня (такой, простой, возникает) вопрос; у нас вопрос из интернета
    rf'\bу (?:него|нее) (?!(?:(?!вопрос)[\w-]+ ){{0,3}}?(?:возник|должн)){W}{{0,3}}вопрос',   # not the talk's «у него возникают вопросы»
    r'\bу (?:вас|тебя) (?:был |были |есть |какие-то |какие то |какие |еще |такой |у )+вопрос',   # not «у вас может возникнуть вопрос»: the talk
    r'\b(?:мой|моя|свой|ваш|твой|следующий|последний|еще один|первый вопрос от) вопрос',
    r'\bвопрос\w* (?:из|от|с|в) (?:интернет|чат|зал|записк|ютуб|телеграм|комментари|онлайн|трансляци|эфир)',
    rf'\bспасибо {W}{{0,2}}за {W}{{0,2}}(?:вопрос|лекци|семинар|урок|ответ|занятие)',
    r'\b(?:хороший|интересный|важный|глубокий|замечательный|прекрасный|правильный|практичный) вопрос',
    rf'\bзадать {W}{{0,2}}вопрос',
    rf'\b(?:можно|могу|хочу|хотел\w*|разрешите) {W}{{0,2}}(?:спросить|задать)',
    rf'\b(?:примите|прими) {W}{{0,2}}поклон',
    r'\bмои (?:\w+ )?поклоны',
    r'\bвопрос такой\b',
    r'\bвот первый вопрос\b',                    # he opens the notes: «давайте посмотрим, вот первый вопрос»
    r'\bвопрос (?:номер|под номером) ',
    rf'\b(?:зачитаю|зачитаем|прочитаю|прочитаем) {W}{{0,2}}вопрос',
    INV,
]))


def tail(f, title=''):
    ws = [(t, w) for t, w in words(f) if not w.startswith('[')]
    if not ws: return None
    end = ws[-1][0]
    chars = lambda t0: sum(len(w) + 1 for t, w in ws if t >= t0)
    if QA.search(title): return {'from': 0, 'end': int(end), 'chars': chars(0), 'hits': 0, 'why': 'title'}
    # text with each word's start offset, so that a phrase match maps back to a second
    text, at = '', []
    for t, w in ws:
        w = re.sub(r'[^\w\s-]', '', w.lower().replace('ё', 'е')).strip()
        if w.startswith('-') and text: text = text[:-1]           # Whisper writes «какие -то», «что -нибудь»: the particle joins its word
        at.append((len(text), t)); text += w + ' '
    offs, inv, hits, invited = [o for o, _ in at], re.compile(INV), [], []
    for m in CUE.finditer(text):
        t = at[bisect.bisect_right(offs, m.start()) - 1][1]       # the second of the word the match starts in
        if t < min(SKIP, 0.1 * end): continue
        hits.append((t, bool(inv.fullmatch(m[0])), m[0].strip())); VERBOSE and print(f'  {int(t) // 60}:{int(t) % 60:02d} {m[0]}')
        if inv.search(m[0]): invited.append(t)
    chains, cur = [], []
    for h in hits:
        if cur and h[0] - cur[-1][0] > GAP: chains.append(cur); cur = []
        cur.append(h)
    if cur: chains.append(cur)
    # early in a recording a chain needs MIN hits of two phrases at least (a story repeats one line: «не хочешь отвечать на
    # мой вопрос» three times); in its last 40% two hits, or one invitation, are enough
    c = next((ch[0][0] for ch in chains if len(ch) >= MIN and len({p for *_, p in ch}) >= 2
              or ch[0][0] >= 0.6 * end and (len(ch) >= 2 or any(i for _, i, _ in ch))), None)
    # speaker marks, where the captions have them (YouTube's recognizer adds them from about 2023)
    n = int(end // BIN) + 1; marks = [0] * n
    for t, w in ws: marks[int(t // BIN)] += '>>' in w
    first = int(min(SKIP, 0.1 * end) // BIN)
    quiet = next((b for b in range(first, n - 1) if marks[b] + marks[b + 1] <= 1), None) if sum(marks) else None
    m = next((b * BIN for b in range(quiet + 2, n - 2) if min(marks[b:b + 3]) >= 4), None) if quiet is not None else None
    mk = [t for t, w in ws if '>>' in w] if TURNS else []
    v = next((t for t in invited if sum(t < x <= t + BIN for x in mk) >= TURN_MIN), None)   # an invitation, then speakers
    cand = [x for x in (c, m, v) if x is not None]
    if not cand: return {'from': None, 'end': int(end), 'chars': 0, 'hits': len(hits), 'why': 'none'}
    b = min(cand); t0 = int(max(0, b - LEAD))
    return {'from': t0, 'end': int(end), 'chars': chars(t0), 'hits': sum(h[0] >= b for h in hits),
            'why': ('phrases' if c == b else 'turns' if m == b else 'invited') + ('+both' if c is not None and m is not None else '')}


if __name__ == '__main__':
    VERBOSE, TURNS = '-v' in sys.argv, '--turns' in sys.argv; sys.argv = [a for a in sys.argv if a not in ('-v', '--turns')]
    D = sys.argv[1]
    titles = {l.split('\t')[0]: l.rstrip('\n').split('\t')[3] for l in open(f'{D}/subs/meta.tsv', encoding='utf-8')
              if l.count('\t') >= 3} if os.path.exists(f'{D}/subs/meta.tsv') else {}
    ids = sys.argv[2:] or [os.path.basename(f)[:11] for f in sorted(glob.glob(f'{D}/subs/*.ru-orig.json3'))]
    out = json.load(open(f'{D}/tails.json', encoding='utf-8')) if os.path.exists(f'{D}/tails.json') else {}
    for v in ids:
        f = f'{D}/subs/{v}.ru-orig.json3'
        if not os.path.exists(f): continue
        r = tail(f, titles.get(v, ''))
        if r is None: continue
        out[v] = r
        print(v, 'none' if r['from'] is None else f"from {r['from'] // 60} of {r['end'] // 60} min, {r['chars']} chars, {r['hits']} hits, {r['why']}")
    json.dump(out, open(f'{D}/tails.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    t = [r for r in out.values() if r['from'] is not None]
    tot = sum(sum(len(w) + 1 for _, w in words(f'{D}/subs/{v}.ru-orig.json3') if not w.startswith('[')) for v in out)
    print(len(out), 'recordings;', len(t), 'with a tail;', sum(r['chars'] for r in t), 'chars to scouts of', tot)
