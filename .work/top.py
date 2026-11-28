"""Build top.md: what people ask most often, with every time it was asked and what the books say.

    python3 .work/top.py          (run from the repository root; rerun after adding episodes)

A topic is a set of tags plus a text pattern, so new rows join it automatically once they are tagged
(.work/tags.md is the tag vocabulary). Quotes come from .work/quotes.json: each was copied verbatim
from vedabase.io/ru and carries its link. Add a quote there only after reading it on that page.
"""
import os, re, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUTHORS = [('vrajendra.md', 'Враджендра Кумар', 'выпуск')]         # file, name shown under a row, what its sections are called

SUICIDE = r'самоубий|суицид|эвтаназ|покончи\w+ с собой'
THE_DEAD = r'умерш|усопш|покойн|ушедш\w+ (родствен|близк|человек)|предк|шраддх|поминк|пинд|кремац|похорон|прах'
# id, heading, tags (any), pattern the text must match (None = the tag is enough), pattern it must not match
TOPICS = [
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
]

HEAD = re.compile(r'^## \[(?:Выпуск )?(\d+)')
ROW = re.compile(r'^(\* \[[\d:]+\]\([^)]+\))\s*(?:[—–−-]\s*)?(?:_[^_]+_:\s*)?(.*)$')
TAG = re.compile(r'\s*\[#([^\]]+)\]\(#[^)]+\)')


def plain(body):
    """Question text as matched by the patterns: no tags, no link targets, one kind of space, е for ё."""
    text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', TAG.sub('', body))
    return re.sub(r'\s+', ' ', text).lower().replace('ё', 'е')        # \s also folds the non-breaking spaces after short prepositions


def rows():
    for file, who, unit in AUTHORS:
        n = None
        for line in open(os.path.join(ROOT, file), encoding='utf-8'):
            head, row = HEAD.match(line), ROW.match(line.rstrip('\n'))
            if head: n = int(head.group(1))
            elif row and n: yield n, f'{who}, {unit} {n}', row.group(1), row.group(2), set(TAG.findall(row.group(2)))


def count(n, one='вопрос', few='вопроса', many='вопросов'):
    d, h = n % 10, n % 100
    return f'{n} {one if d == 1 and h != 11 else few if 2 <= d <= 4 and not 12 <= h <= 14 else many}'


quotes = json.load(open(os.path.join(ROOT, '.work', 'quotes.json'), encoding='utf-8'))
every = list(rows())
front, body = [], []
for key, title, tags, must, never in TOPICS:
    must, never = must and re.compile(must), never and re.compile(never)
    hit = [r for r in every if r[4] & set(tags) and (not must or must.search(plain(r[3]))) and not (never and never.search(plain(r[3])))]
    hit.sort(key=lambda r: -r[0])                                      # newest issue first; rows inside an issue keep their order
    front.append(f'  - {{ id: {key}, q: "{title}", n: "{count(len(hit))}" }}')
    body.append(f'## {title} {{#{key}}}\n')
    for q in quotes.get(key, []):
        book, verse = q['ref'].rsplit(' ', 1)
        body.append(f'> {q["text"]}\n>\n> {book} [{verse}]({q["url"]})\n')
    body += [f'{head} — _{who}_: {text}' for _, who, head, text, _ in hit]
    body.append('\n')
    print(f'{len(hit):4d}  {title}')

page = ['---', 'title: Частые вопросы', 'questions:', *front, '---', '', *body]
open(os.path.join(ROOT, 'top.md'), 'w', encoding='utf-8').write('\n'.join(page).rstrip('\n') + '\n')
