"""Build top.md: what people ask most often, with every time it was asked and what the books say.

    python3 .work/top.py          (run from the repository root; rerun after adding episodes)

A topic is a set of tags plus a text pattern, so new rows join it automatically once they are tagged
(.work/tags.md is the tag vocabulary). Quotes come from .work/quotes.json: each was copied verbatim
from vedabase.io/ru and carries its link. Add a quote there only after reading it on that page.
"""
import os, re, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUTHORS = [('vrajendra.md', 'Враджендра Кумар'), ('cccp.md', 'Чайтанья Чандра Чаран')]      # file, name shown under a row
MONTHS = 'января февраля марта апреля мая июня июля августа сентября октября ноября декабря'.split()

SUICIDE = r'самоубий|суицид|эвтаназ|покончи\w+ с собой'
THE_DEAD = r'умерш|усопш|покойн|ушедш\w+ (родствен|близк|человек)|предк|шраддх|поминк|пинд|кремац|похорон|прах'
# id, heading, tags (any), pattern the text must match (None = the tag is enough), pattern it must not match
TOPICS = [
    # the first twelve came from what Vrajendra Kumar's viewers ask most; the seven after 'fall' from what Chaitanya Chandra
    # Charan's listeners ask most (2026-11-29). The page lists topics by the number of questions, whatever their order here.
    ('death', 'Смерть и что после неё', ['Смерть'], None, SUICIDE + '|' + THE_DEAD),
    ('guru', 'Духовный учитель: как найти и зачем', ['Гуру'], None, None),
    ('astro', 'Астрология: верить ли ей', ['Джйотиш'], None, None),
    ('jesus', 'Иисус и христианство', ['Религии', 'Гита', 'Прабхупада', 'Писания', 'Проповедь', 'Семья', 'Вера'],
     r'иисус|христ(?!е\b)|библи|православ|евангел|\bцеркв|\bцерков|католи|ветх\w+ завет|нов\w+ завет', None),
    ('science', 'Веды и наука', ['Наука'], None, None),
    ('food', 'Что можно и нельзя есть', ['Питание', 'РегулирующиеПринципы', 'Прасад', 'Грех', 'Животные'],
     r'\bмяс|мясоед|вегетариан|веган|\bлук\b|чеснок|гриб|яйц|яиц|\bрыб[ауые]\b', None),
    ('japa', 'Как повторять маха-мантру', ['Джапа'], None, None),
    ('suffering', 'Почему Бог допускает зло', ['Страдание'], None, None),
    ('offenses', 'Оскорбления и их последствия', ['Грех', 'Харинама', 'Этикет', 'ИСККОН', 'Гуру'], r'апарадх|оскорбл|оскорби|оскорбит', None),
    ('shiva', 'Кто такой Шива', ['Полубоги', 'Поклонение', 'Аватары', 'Мантра', 'Религии'], r'\bшив[аеуыой]+\b|шиваит|махадев|шива-|рудр', None),
    ('islam', 'Ислам и пророк Мухаммед', ['Религии', 'Прабхупада', 'Писания', 'Проповедь'], r'ислам|мусульман|коран|мухаммед|мухаммад|магомет|аллах', None),
    ('fall', 'Откуда душа попала в этот мир', ['Душа', 'Духовныймир', 'Освобождение', 'Свобода-выбора', 'Майя'],
     r'(пал[аи]?|упал[аи]?|паден\w+|пада[ею]т|попал[аи]?|попада\w+|оказал[аи]сь|пришл[аи]|уш[её]?л[аи]?|покину\w+).{0,70}(из духовного мира|в материальн\w+ мир)'
     r'|из духовного мира|изначальн\w+ положени|джая и виджая|откуда (мы|душа|дживы?)|зависть к (кришн|бог)|захотел\w+ (наслажд|стать бог)|татастх|пограничн', None),
    ('service', 'Преданное служение: чем и как служить', ['Служение'], None, None),
    ('preaching', 'Проповедь: как рассказывать другим', ['Проповедь'], None, None),
    ('marriage', 'Муж и жена: выбор, отношения, развод', ['Брак'], None, None),
    ('work', 'Работа, деньги и духовная жизнь', ['Работа'], None, None),
    ('children', 'Дети: рождение и воспитание', ['Дети'], None, None),
    ('mind', 'Ум: как им управлять', ['Ум'], None, None),
    ('diksha', 'Инициация: когда и зачем', ['Дикша'], None, None),
]

HEAD = re.compile(r'^## \[([^\]]+)\]\([^)]*\)(?: (\d{1,2}) ([а-я]+) (\d{4}))?')
ANSWER = re.compile(r'^  _.+_$')
ROW = re.compile(r'^(\* \[[\d:]+\]\([^)]+\))\s*(?:[—–−-]\s*)?(?:_[^_]+_:\s*)?(.*)$')
TAG = re.compile(r'\s*\[#([^\]]+)\]\(#[^)]+\)')


def plain(body):
    """Question text as matched by the patterns: no tags, no link targets, one kind of space, е for ё."""
    text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', TAG.sub('', body))
    return re.sub(r'\s+', ' ', text).lower().replace('ё', 'е')        # \s also folds the non-breaking spaces after short prepositions


def rows():
    """Every question row: (when, source label, time link, text, tags, answer line or None).
    A numbered issue is named by its number, any other recording by its date. `when` orders rows across lecturers:
    an undated section takes the date of the newer section above it."""
    for file, who in AUTHORS:
        when, unit, last = (0, 0, 0), None, None
        for line in open(os.path.join(ROOT, file), encoding='utf-8'):
            line = line.rstrip('\n')
            head, row = HEAD.match(line), ROW.match(line)
            if head:
                title, d, m, y = head.groups()
                if d: when = (int(y), MONTHS.index(m) + 1, int(d))
                unit = title.lower() if re.fullmatch(r'Выпуск \d+', title) else f'{d} {m} {y}' if d else title
                last = None
            elif row and unit:
                last = [when, f'{who}, {unit}', row.group(1), row.group(2), set(TAG.findall(row.group(2))), None]
                yield last
            elif last and ANSWER.match(line): last[5] = line
            elif line.strip(): last = None


def count(n, one='вопрос', few='вопроса', many='вопросов'):
    d, h = n % 10, n % 100
    return f'{n} {one if d == 1 and h != 11 else few if 2 <= d <= 4 and not 12 <= h <= 14 else many}'


quotes = json.load(open(os.path.join(ROOT, '.work', 'quotes.json'), encoding='utf-8'))
every = list(rows())          # materialised first: an answer line is attached to its row while the file is read
def hits(tags, must, never):
    must, never = must and re.compile(must), never and re.compile(never)
    hit = [r for r in every if r[4] & set(tags) and (not must or must.search(plain(r[3]))) and not (never and never.search(plain(r[3])))]
    return sorted(hit, key=lambda r: r[0], reverse=True)               # newest recording first; the sort is stable, so rows inside one keep their order


front, body = [], []
for key, title, hit in sorted(((k, t, hits(*rest)) for k, t, *rest in TOPICS), key=lambda x: -len(x[2])):
    front.append(f'  - {{ id: {key}, q: "{title}", n: "{count(len(hit))}" }}')
    body.append(f'## {title} {{#{key}}}\n')
    for q in quotes.get(key, []):
        book, verse = q['ref'].rsplit(' ', 1)
        body.append(f'> {q["text"]}\n>\n> {book} [{verse}]({q["url"]})\n')
    for _, who, head, text, _, answer in hit: body += [f'{head} — _{who}_: {text}'] + ([answer] if answer else [])
    body.append('\n')
    print(f'{len(hit):4d}  {title}')

page = ['---', 'title: Частые вопросы', 'questions:', *front, '---', '', *body]
open(os.path.join(ROOT, 'top.md'), 'w', encoding='utf-8').write('\n'.join(page).rstrip('\n') + '\n')
