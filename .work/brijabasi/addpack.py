# addpack.py [-a addendum] file ...: insert addendum.txt (beside this script; -a names another, e.g. addendum-caps.txt for YouTube
# captions) before the line of dashes in each scout file (once)
import os, sys
here, args = os.path.dirname(os.path.abspath(__file__)), sys.argv[1:]
name = 'addendum.txt'
if args[:1] == ['-a']: name, args = args[1], args[2:]
A = open(os.path.join(here, name), encoding='utf-8').read()
for f in args:
    t = open(f, encoding='utf-8').read()
    if A in t: print(f, 'has it'); continue
    i = t.index('\n' + '-' * 60) + 1
    open(f, 'w', encoding='utf-8').write(t[:i] + A + t[i:]); print(f, 'added')
