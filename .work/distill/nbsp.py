"""The page's typography: a non-breaking space after a word of one or two letters (not after a particle), before the
particles ли/же/бы/б/ж/ль, before a dash, and inside «т. е.», «т. д.», «т. к.», «т. п.». Derived from the rows as the owner set them; never inside a link target."""
import re
NB = ' '
PARTICLES = {'ли', 'же', 'бы', 'ль', 'б', 'ж'}
def nbsp(s):
    parts = re.split(r'(\]\([^)]*\))', s)                      # link targets stay as they are
    for i in range(0, len(parts), 2):
        t = parts[i]
        t = re.sub(r'(?<![\w-])([A-Za-zА-Яа-яЁё]{1,2}) (?=\S)', lambda m: m[0] if m[1].lower() in PARTICLES else m[1] + NB, t)
        t = re.sub(r' (?=[—–−](?:\s|$))', NB, t)
        t = re.sub(r' (?=(?:ли|же|бы|б|ж|ль)(?![\w-]))', NB, t)
        t = re.sub(r'\b(т\.) (?=[едкп]\.)', lambda m: m[1] + NB, t)
        parts[i] = t
    return ''.join(parts)
