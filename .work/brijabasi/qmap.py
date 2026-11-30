"""qmap.py id [W]: where questions sit in a long recording (the compilations): every caption line with an invitation or an
asker cue, as minute:kind, and the lecture openings («ом аджнана», «дорогие преданные», «тема сегодняшн», «стих …»). Read the
map, then cut windows for winprep.py: from two minutes before each invitation to the next opening. Run from the repo root."""
import os, re, subprocess, sys
R = '/Users/div/projects/@krishnized/questions'; D = f"{os.environ['S']}/brijabasi"; v = sys.argv[1]
if not os.path.exists(f'{D}/tx2/{v}.txt'): subprocess.run([sys.executable, '-I', f'{R}/.work/cccp/bin/tx2.py', D, v], check=True, capture_output=True)
INV = re.compile(r'какие-?\s?то (?:ещё |еще )?вопрос|есть (?:ли )?(?:у кого-?\s?то |у вас )?(?:какие-?\s?то )?вопрос|вопросы,? (?:или )?дополнени|дополнени\w*,? (?:или )?вопрос|возражени')
ASK = re.compile(r'можно (?:задать )?вопрос|у меня (?:такой |есть |один |ещё |еще )?вопрос|харе кришна,? прабху|прабху,? (?:у меня|можно|скажите)|спасибо (?:большое )?за лекцию|следующий вопрос|ещё вопрос|еще вопрос|последний вопрос|хотел[аи]? (?:бы )?спросить|скажите,? пожалуйста')
OPEN = re.compile(r'ом аджнана|ом аджн|аджнана тимир|тимирандхасья|джнананджана|нама ом вишну|вишну-?падая|текст номер|глава \S+ стих|песнь \S+ глава')
out = []
for l in open(f'{D}/tx2/{v}.txt', encoding='utf-8'):
    m = re.match(r'\[(\d+)\] (.*)', l)
    if not m: continue
    t, s = int(m[1]), m[2].lower()
    k = 'I' if INV.search(s) else 'a' if ASK.search(s) else 'O' if OPEN.search(s) else None
    if k and not (out and out[-1][1] == k and t - out[-1][0] < 90): out.append((t, k))
print(' '.join(f'{t // 60}{k}' for t, k in out))
