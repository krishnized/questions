"""Print transcript lines of tx2/<vid>.txt between two seconds. usage: win2.py <cccp dir> <vid> <a> <b> [<vid> <a> <b> ...]"""
import re, sys
C, args = sys.argv[1], sys.argv[2:]
for vid, a, b in zip(args[::3], args[1::3], args[2::3]):
    print(f'== {vid} {a}-{b}')
    for l in open(f'{C}/tx2/{vid}.txt', encoding='utf-8'):
        m = re.match(r'\[(\d+)\]', l)
        if m and int(a) <= int(m[1]) <= int(b): print(l.rstrip()[:400])
