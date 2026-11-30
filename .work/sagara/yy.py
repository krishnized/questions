"""yy.py [--reset] [--dry]: before plan, --reset drops the cached headings headings of recordings not yet scouted ; otherwise (after plan) set date/iso from a title's
two-digit-year date ('Москва 18.07.21') or month.year ('Mumbai. 12.2024'), which lec.py's heading() does not read."""
import json, re, sys
R = '/Users/div/projects/@krishnized/questions'; P = f'{R}/.work/sagara/progress.json'
MON = 'января февраля марта апреля мая июня июля августа сентября октября ноября декабря'.split()
MNOM = 'январь февраль март апрель май июнь июль август сентябрь октябрь ноябрь декабрь'.split()
BOOK = r'(?<!ШБ )(?<!БГ )(?<!SB )(?<!BG )(?<!ЧЧ )(?<!CC )'
END = r'(?=\s*(?:\||$|,|Бхакти|Bhakti|Сагар|ЕС|Е\.С))'
pr = json.load(open(P, encoding='utf-8')); n = 0
for vid, r in pr['recordings'].items():
    if '--reset' in sys.argv and r.get('status') not in ('scouting', 'written', 'empty', 'duplicate'):
        r.pop('heading', None); continue
    t = r['title']
    if re.search(r'(?<!\d)(?:\d{1,2}[./]\d{1,2}[./]\d{4}|\d{4}[-.]\d\d[-.]\d\d)', t): continue    # heading() read it
    D = r'(?<![\d.])(0?[1-9]|[12]\d|3[01])\.(0?[1-9]|1[0-2])\.([12]\d)(?![\d.])'
    if m := re.search(BOOK + D + END, t) or re.search(r'(?<=, )' + D, t):
        d, mo, y = int(m[1]), int(m[2]), 2000 + int(m[3]); date, iso = f'{d} {MON[mo-1]} {y}', f'{y}-{mo:02d}-{d:02d}'
    elif m := re.search(r'(?<![\d.])(0?[1-9]|1[0-2])\.(20[0-2]\d)\b', t):
        mo, y = int(m[1]), int(m[2]); date, iso = f'{MNOM[mo-1]} {y}', f'{y}-{mo:02d}-00'
    else: continue
    if r.get('upload') and (r.get('date'), r.get('iso')) != (date, iso):
        n += 1; print(vid, r.get('date'), '->', date, '|', t[:80])
        if '--dry' not in sys.argv: r['date'], r['iso'] = date, iso
if '--dry' not in sys.argv: json.dump(pr, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(n, 'dates set')
