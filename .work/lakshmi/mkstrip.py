"""Writes lecturer.json's `strip` for lakshmi and prints the headings it gives. Run from the repo root with S exported.
  mkstrip.py           write strip, print every long title's heading that is not a plain «Бхагавад-гита N.M[, place]»
  mkstrip.py all       print every long title's heading
Then `dates.py --reset`, `lec.py plan lakshmi`, `dates.py`. Rules run in this order inside heading(), after its own
four-digit date: Latin homoglyphs, marks and emoji, his names, the dates of dates.py, Bhagavad-gita verse titles,
parts, the rest, then all-caps runs turned to sentence case (generated from the titles, one literal rule each)."""
import json, os, re, sys, importlib.util
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dates
S = os.environ['S']; LJ = '.work/lakshmi/lecturer.json'; ALL = sys.argv[1:] == ['all']
CYR = 'А-Яа-яЁё'
ROMAN = 'XVIII XVII XVI XV XIV XIII XII XI X IX VIII VII VI V IV III II I'.split()
ARAB = lambda r: sum({'I': 1, 'V': 5, 'X': 10}[c] * (-1 if r[i + 1:i + 2] and 'IVX'.index(c) < 'IVX'.index(r[i + 1]) else 1) for i, c in enumerate(r))

R = []
for lat, cyr in zip('aeopcxyAEOPCXHKMBT', 'аеорсхуАЕОРСХНКМВТ'):                       # «Нараянa», «Видеo», «Oтъезд»
    R.append([rf'(?<=[{CYR}]){lat}|{lat}(?=[{CYR}])', cyr])
R += [
    [r'[\U0001F300-\U0001FAFF☀-➿️■●○]+', ' '],                           # 🔶️ 🔥 🌀 💢 📜 🙏 ❤ ■ ● ○
    [r'\[\s*Видео\s*\]|[{}]', ' '],
    [r'Лекция по Бхагаватам начинается через 30 секунд', 'Лекция по Бхагаватам'],
    [r'Лекция начинается с-00:31:30-минуты', 'Лекция'],
]
for rx, kind in dates.RX:                                                                 # the date is read by dates.py;
    if kind == 'y4' and rx.startswith(r'\('): R.append([r'\((?:19|20)\d\d\s*', '(']); continue   # before the names,
    R.append([rx, ' '])                                                                   # whose rule takes a '/' too
R += [
    [r'\s*[\[(/]?\s*(?:#?Леонид[а]?[ _]+Тугутов[а]?|Лакшми[- ]Нараян[аы]\s*(?:Прабху|прабху|Дас|дас)?)\s*[\])/]?\s*', ', '],
    [r'\(?1\+2\)?', ', части 1 и 2'],
    [r'РАССКАЗ А\. ПЛАТОНОВА «ЮШКА»', 'Рассказ А. Платонова «Юшка»'],
    [r'МАХАБХАРАТе', 'Махабхарате'], [r'воИна', 'воина'],
    [r'Культура неподвластная времени\s+(?=[А-ЯЁ])', 'Культура неподвластная времени. '],
    [r'Академии #(\d+)', r'Академии \1'],
]
for r in ROMAN: R.append([rf'(Гл(?:ава|\.)?\s*-?\s*){r}(?![IVX])', rf'\g<1>{ARAB(r)}'])
BG = r'^\s*(?:Б\.?\s?Г\.?|Бхагавад[- ][Гг]ита)\s*Гл(?:ава|\.)?\s*-?\s*(\d+)\s*,?\s*(?:т\.?|Т\.?|Текст|ТЕКСТ)\s*-?\s*#?0*(\d+)'
R += [
    [BG + r'\s*(?:-|\.|/)\s*0*(\d+)', r'Бхагавад-гита \1.\2-\3 '],                         # 45-46, 26 - 27, 16. 17, 13/14
    [BG + r'\s*(?:и|;)\s*(\d+)', r'Бхагавад-гита \1.\2 и \1.\3 '],                         # т. 9 и 21, т. 41 ; 44
    [BG, r'Бхагавад-гита \1.\2 '],
    [r'^\s*Б\.?\s?Г\.?\s*Гл(?:ава|\.)?\s*(\d+)\s+(?=[А-ЯЁа-яё])', r'Бхагавад-гита, глава \1. '],   # a chapter, no verse
    [r'^\s*Б\.?\s?Г\.?\s+(?=[А-ЯЁ])', 'Бхагавад-гита. '],
    [r'\s*\b(Иркутск|Улан-Удэ|Красноярск)\.?(?=[\s,]*$)', r', \1'],                        # a place at the end
    [r'^(Бхагавад-гита [\d.-]+(?: и [\d.]+)?)\s+(?=Иркутск|Улан-Удэ|Красноярск)', r'\1, '],
    [r'^(Бхагавад-гита [\d.-]+)\s*[-,]?\s*(?=[А-ЯЁ])', r'\1. '],                            # a topic after the verse
    [r'\s*[\[(]\s*(Улан[- ]Удэ|Иркутск|Красноярск)\s*[\])]', r', \1'],
    [r'Улан Удэ', 'Улан-Удэ'],
    [r'\(\s*part\s+([\d.]+)\s*\)|\[part (\d+)\]', r', часть \1\2'],
    [r'\(\s*part\s+III\s*\)|\(\s*III\s*\)|\s-\sIII\b|\s+III(?=[\s,]*$)|Часть III\b', ', часть 3'],
    [r'\(\s*part\s+II\s*\)|\(\s*II\s*\)|\s-\sII\b|\s+II(?=[\s,]*$)|Часть II\b', ', часть 2'],
    [r'\(\s*part\s+I\s*\)|\(\s*I\s*\)|\s-\sI\b|\s+I(?=[\s,]*$)|Часть I\b', ', часть 1'],
    [r'\(0?(\d)\)', r', часть \1'],                                                         # История Бхагавад Гиты (02)
    [r'Часть (первая|вторая)', r', часть \1'],
    [r'\.?\s*\|\s*(\d+)\s*\|\s*', r' \1. '],                                                # Лекции в Академии |10|
    [r'Вопросы Ответы', 'Вопросы и ответы'],
    [r'\.\s*#ВЕДЫ_0?(\d+)', r' \1,'],
    [r"\s*(?:''|«)Шримад[- ]Бхагаватам(?:''|»)", '. Шримад-Бхагаватам'],
    [r'Шримад Багаватам', '«Шримад-Бхагаватам»'],
    [r'Бхагавад Гит', 'Бхагавад-гит'],
    [r'^\s*«([^»]+)»(?=[\s,-]*$)', r'\1'],                                                  # a title wholly in quotes
    [r'^\s*«([^»]+)»\s*-\s*', r'\1 '],
    [r'\s+-\s+Ведические истории\s*-?|\s+-\s*$|^\s*-\s*', ' '],
]
PROPER = {w.lower(): w for w in 'Кришна Кришны Господа Господь Шри Уттару Арджуна Нараду Нарада Веданты Бхактисиддханты Сарасвати Тхакура Вед Веды'.split()}


def load(strip):
    """lec.py as a module (a command that matches no branch: nothing runs), its heading() given this strip"""
    sys.argv = ['lec.py', 'noop', 'lakshmi']
    spec = importlib.util.spec_from_file_location('lec', '.work/lectures/lec.py'); m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m); m.LEC = {**L, 'strip': strip}; return m


def case(run, first):
    ws = re.split(r'(\W+)', run.lower())
    out = ''.join(PROPER.get(w, w) for w in ws)
    return out[:1].upper() + out[1:] if first else out


L = json.load(open(LJ, encoding='utf-8'))
T = [l.rstrip('\n').split('\t') for l in open(f"{S}/{L['listing']}", encoding='utf-8')]
T = [(v, t) for v, s, _, t in T if int(s) >= 1200]
m = load(R)
CAPS = re.compile(r'(?<![\w])(?:[А-ЯЁ]+(?:-[А-ЯЁ]+)*)(?:[\s,:!?-]+(?:[А-ЯЁ]+(?:-[А-ЯЁ]+)*))*(?![\w])')
caps = {}
for v, t in T:
    h = m.heading(t, '19700101')[0]
    for c in CAPS.finditer(h):
        run = c[0].strip(' ,:-')
        ws = re.findall(r'[А-ЯЁ]{2,}', run)
        if len(ws) >= 2 or ws and len(ws[0]) >= 4:
            caps[run] = case(run, c.start() == 0 or h[:c.start()].rstrip().endswith('.'))
R += [[re.escape(k), v] for k, v in sorted(caps.items(), key=lambda x: -len(x[0]))]
m = load(R)
L['strip'] = R
json.dump(L, open(LJ, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
plain = re.compile(r'^Бхагавад-гита \d+\.\d+(?:-\d+)?(?:, (?:Иркутск|Улан-Удэ|Красноярск))?$')
for v, t in T:
    h = m.heading(t, '19700101')[0]
    if ALL or not plain.match(h): print(f'{v} {h[:80]:80} | {dates.when(t)[0]}')
print(len(R), 'rules;', len(caps), 'caps runs;', len(T), 'long titles')
