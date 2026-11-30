"""yy.py [--reset] [--dry]: --reset (before plan) drops the cached headings of recordings not yet scouted; otherwise (after plan)
sets date/iso from title dates heading() does not read: 14.09.21, 10.2017, 2021.01, 2014 07 17, 23 02 2014, 16.10. 2022, 27.04 2015."""
import json, re, sys
R = '/Users/div/projects/@krishnized/questions'; P = f'{R}/.work/vatsala/progress.json'
MON = 'января февраля марта апреля мая июня июля августа сентября октября ноября декабря'.split()
MNOM = 'январь февраль март апрель май июнь июль август сентябрь октябрь ноябрь декабрь'.split()
pr = json.load(open(P, encoding='utf-8')); n = 0
for vid, r in pr['recordings'].items():
    if '--reset' in sys.argv:
        if r.get('status') not in ('scouting', 'written', 'empty', 'duplicate'): r.pop('heading', None)
        continue
    t = r['title']
    if re.search(r'(?<!\d)(?:\d{1,2}[./]\d{1,2}[./]\d{4}|\d{4}[-.]\d\d[-.]\d\d)(?!\d)', t): continue    # heading() read it
    ymd = dmy = my = None
    if m := re.search(r'([(,]\s*)(\d{1,2})\.(\d{1,2})\.(\d{2})(?=\s*[,)])', t): dmy = (m[2], m[3], '20' + m[4])
    elif m := re.search(r'\b(20[0-2]\d) (\d\d) (\d\d)\b', t): ymd = (m[1], m[2], m[3])
    elif m := re.search(r'\b(\d\d)(?: |\.\s?)(\d\d)\.? (20[0-2]\d)\b', t): dmy = (m[1], m[2], m[3])
    elif m := re.search(r'(?<![\d.])(0?[1-9]|1[0-2])\.(20[0-2]\d)(?![\d.])', t): my = (m[1], m[2])
    elif m := re.search(r'(?<![\d.])(20[0-2]\d)\.(0[1-9]|1[0-2])(?![\d.])', t): my = (m[2], m[1])
    if ymd: dmy = (ymd[2], ymd[1], ymd[0])
    if dmy:
        d, mo, y = map(int, dmy)
        if not (1 <= mo <= 12 and 1 <= d <= 31): continue
        date, iso = f'{d} {MON[mo-1]} {y}', f'{y}-{mo:02d}-{d:02d}'
    elif my:
        mo, y = map(int, my); date, iso = f'{MNOM[mo-1]} {y}', f'{y}-{mo:02d}-00'
    else: continue
    if r.get('upload') and (r.get('date'), r.get('iso')) != (date, iso):
        n += 1; print(vid, r.get('date'), '->', date, '|', t[:80])
        if '--dry' not in sys.argv: r['date'], r['iso'] = date, iso
if '--dry' not in sys.argv: json.dump(pr, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(n, 'dates set')
