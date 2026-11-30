"""rng.py W id:a-b ... : caption lines of $S/brijabasi/tx2/<id>.txt with a <= sec <= b, W chars each"""
import re, sys, os
D = f"{os.environ['S']}/brijabasi"; W = int(sys.argv[1])
for arg in sys.argv[2:]:
    vid, r = arg.split(':'); a, b = map(int, r.split('-')); print('==', arg)
    for l in open(f'{D}/tx2/{vid}.txt', encoding='utf-8'):
        m = re.match(r'\[(\d+)\] (.*)', l)
        if m and a <= int(m[1]) <= b: print(f' {m[1]} {m[2][:W]}')
