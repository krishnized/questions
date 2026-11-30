"""The 2024 interview section: split each of the owner's rows into the question and his answer in brief (an italic
line below), bring the heading, links and labels to the page's format, add tags, and put the section in date order.
usage: conv.py <repo> [--write]   The answers' wording is the owner's own and is carried over unchanged."""
import re, sys
R = sys.argv[1]
VID = 'NTBed78dqdc'
HEADING = f'## [Интервью с Михаилом Медом, Вриндаван Парк](https://youtu.be/{VID}) 2 февраля 2024'
TAGS = {147: 'Питание Карма', 1440: 'Страдание Любовь', 41: 'Смысл Философия', 88: 'Питание Карма', 236: 'Мистицизм Мантра', 305: 'Садхана', 346: 'Душа Смысл', 453: 'Психология Страдание',
        556: 'Садхана', 674: 'Дети Смысл', 722: 'Садхана Мантра', 964: 'Психология Служение', 1079: 'Работа Психология', 1142: 'Смысл Психология',
        1235: 'Психология Служение', 1317: 'Работа Желания', 1454: 'Страдание Любовь', 1581: 'Брак Любовь', 1664: 'Брак Семья', 1716: 'Писания Смысл',
        1810: 'Философия Смерть', 1875: 'Реинкарнация Душа', 1952: 'Желания Общество', 2111: 'Пол Семья', 2272: 'Философия Смысл', 2311: 'Гуру'}
# Corrections from the recording's captions, each confirmed by two independent readers and then read by me:
# the meat row had no question and linked to 1:28, where the nails question is asked (meat is asked at 2:27);
# the nails answer sat inside the first row; 'meditation' is not in the 5:08 answer; the second sentence of the 17:59
# answer belonged to the next question; the follow-up at 14:28 had no row; the 24:14 question starts at 24:00.
QUESTION = {88: 'Употребление мяса: это плохо?'}
MOVE = {88: 147, 1454: 1440}
ANSWER = {305: 'Отказаться от препятствий (яма) и принять полезное (нияма): это ступени йоги, их нужно изучить.',
          1079: 'Отдавать таланты: у талантливого человека будут богатство и слава.'}
SPLIT = {41: ('Современные практики', 88, 'Считается ли стояние на гвоздях и дыхательные практики духовной практикой?', 'Мистицизм Садхана')}
ADD = [(868, 'Вы сказали, что мантра занимает у вас полтора-два часа. А как быть людям в современном мире?',
        'Не полтора часа, если это трудно: повторяйте мантру 15 минут, полчаса, сколько сможете, и сами увидите, что захочется больше.', 'Мантра Садхана')]
MON = 'января февраля марта апреля мая июня июля августа сентября октября ноября декабря'.split()
HEAD = re.compile(r'^## \[[^\]]*\]\([^)]*\)(?: (\d{1,2}) ([а-я]+) (\d{4}))?\s*$')
L = open(f'{R}/cccp.md', encoding='utf-8').read().split('\n')
idx = [i for i, l in enumerate(L) if l.startswith('## ')]
a = next(i for i in idx if VID in L[i]); b = next((i for i in idx if i > a), len(L))
rows = []
for l in L[a + 1:b]:
    m = re.match(r'\* \[[\d:]+\]\([^)]*\?t=(?:(\d+)m)?(\d+)s\) — (.*)$', l)
    if not m:
        if l.strip(): sys.exit('unparsed: ' + l[:80])
        continue
    sec = int(m[1] or 0) * 60 + int(m[2]); text = m[3].strip()
    if sec in QUESTION: q, ans = QUESTION[sec], text.split(': ', 1)[1]   # the row's topic words became the question
    else:
        k = text.find('?')
        if k < 0: sys.exit(f'no question at {sec}: {text[:60]}')
        q, ans = text[:k + 1], text[k + 1:].strip()
    ans = ANSWER.get(sec, ans[:1].upper() + ans[1:])
    if sec in SPLIT:
        cut, sec2, q2, tags2 = SPLIT[sec]; k = ans.index(cut)
        rows.append((sec2, q2, ans[k:], tags2)); ans = ans[:k].strip()
    sec = MOVE.get(sec, sec)
    rows.append((sec, q, ans, TAGS[sec]))
rows += ADD
out = [HEADING, '']
for sec, q, ans, tags in sorted(rows):
    label = f'{sec // 60}:{sec % 60:02d}'
    out.append(f"* [{label}](https://youtu.be/{VID}?t={sec}s) — {q} " + ' '.join(f'[#{t}](#{t})' for t in tags.split()))
    if ans: out.append(f'  _{ans}_')
out.append('')
rest = L[:a] + L[b:]
iso = lambda m: f'{int(m[3]):04d}-{MON.index(m[2]) + 1:02d}-{int(m[1]):02d}'
pos = next(i for i, l in enumerate(rest) if l.startswith('## ') and HEAD.match(l) and HEAD.match(l)[1] and iso(HEAD.match(l)) < '2024-02-02')
new = rest[:pos] + out + rest[pos:]
print('\n'.join(out[:10])); print('...', len([l for l in out if l.startswith('* [')]), 'rows', len([l for l in out if l.startswith('  _')]), 'answers; placed before:', rest[pos][:70], '| after:', [l for l in rest[:pos] if l.startswith('## ')][-1][:70])
if '--write' in sys.argv: open(f'{R}/cccp.md', 'w', encoding='utf-8').write('\n'.join(new))
