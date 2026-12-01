# addpack.py file ...: insert addendum.txt (beside this script) before the line of dashes in each scout file (once)
import os, sys
A = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'addendum.txt'), encoding='utf-8').read()
for f in sys.argv[1:]:
    t = open(f, encoding='utf-8').read()
    if A in t: print(f, 'has it'); continue
    i = t.index('\n' + '-' * 60) + 1
    open(f, 'w', encoding='utf-8').write(t[:i] + A + t[i:]); print(f, 'added')
