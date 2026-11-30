"""The lecture's date from a lakshmi title, which heading() cannot read (two-digit years, year first, a year alone).
  dates.py            after every `lec.py plan lakshmi`: sets date/iso of recordings whose heading() left none
  dates.py --reset    after a change to strip: drops the cached headings of recordings not yet scouted (then plan, then dates.py)
Titles were uploaded about twenty years after the talk, so lecturer.json has "undated": true: a title without a date
gives a section without one, never the upload date. A year alone gives date '1998', iso '1998-00-00'.
RX is also used by mkstrip.py, which strips the same fragments from the heading. Run from the repo root."""
import json, os, re, sys
MON = 'января февраля марта апреля мая июня июля августа сентября октября ноября декабря'.split()
D, M = r'(0?[1-9]|[12]\d|3[01])', r'(0?[1-9]|1[0-2])'
SEP = r'\s*[ ./]\s*'
RX = [  # (pattern, kind), tried in order; the first match wins
    (rf'[\[({{/]\s*{D}{SEP}{M}{SEP}(\d{{2}})\s*[\])}}/]', 'dmy'),       # [24 08 99] (03.04.98) {21/05/97} /25.07.02/ ( 28.12. 03 )
    (rf'(?<![\d.])(\d{{4}})/(\d{{2}})/(\d{{2}})(?!\d)', 'ymd'),        # 2007/11/21
    (r'\[(\d{2})(\d{2}) (\d{2})\]', 'dmy'),                            # [0112 01]
    (rf'(?<![\d.]){D}{SEP}{M}{SEP}(\d{{2}})(?![\d.])', 'dmy'),          # 27/05/99, (09.10.05 Иркутск, 16 /10/ 05
    (r"\((9\d)'?\)", 'y2'),                                             # (98') (99): the 1990s only; (01) is a part
    (r'\(((?:19|20)\d\d)(?=[) ])', 'y4'),                               # (1997) (2004 Иркутск)
    (r'(?<!\d)((?:19|20)\d\d) год\w*', 'y4'),                           # 2007 года
    (r'(?<![\d/.])((?:19|20)\d\d) (?=[IVX]+\b)', 'y4'),                 # Вечная мудрость вед 1998 II
]
CYR = 'а-яёА-ЯЁ'
LAT = str.maketrans('aeopcxyAEOPCXHKMBT', 'аеорсхуАЕОРСХНКМВТ')     # Latin homoglyphs inside Cyrillic words («Нараянa», «Видеo»)


def fix(t):
    return re.sub(rf'[{CYR}a-zA-Z]+', lambda m: m[0].translate(LAT) if re.search(f'[{CYR}]', m[0]) else m[0], t)


def when(title):
    """(date, iso) or (None, None)"""
    t = fix(title)
    for rx, kind in RX:
        m = re.search(rx, t)
        if not m: continue
        if kind == 'y2': return f'19{m[1]}', f'19{m[1]}-00-00'
        if kind == 'y4': return m[1], f'{m[1]}-00-00'
        d, mo, y = (int(m[3]), int(m[2]), int(m[1])) if kind == 'ymd' else (int(m[1]), int(m[2]), int(m[3]))
        if y < 100: y += 1900 if y >= 90 else 2000
        return f'{d} {MON[mo - 1]} {y}', f'{y:04d}-{mo:02d}-{d:02d}'
    return None, None


if __name__ == '__main__':
    p = '.work/lakshmi/progress.json'; P = json.load(open(p, encoding='utf-8'))
    n = 0
    for vid, r in P['recordings'].items():
        if r.get('status') in ('scouting', 'written', 'empty', 'duplicate'): continue
        if '--reset' in sys.argv: r.pop('heading', None); n += 1; continue
        if r.get('date') is None:
            r['date'], r['iso'] = when(r['title']); n += r['date'] is not None
    json.dump(P, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('headings dropped' if '--reset' in sys.argv else 'dates set from the title:', n)
