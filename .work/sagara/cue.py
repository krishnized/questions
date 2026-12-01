"""cue.py id [from to] [W]: lines of $S/sagara/tx2/<id>.txt with an asker cue (>> then a greeting/question word, 'Махарадж',
'вопрос из', 'записк') or one of his invitations ('Вопросы, комментарии…', 'какие(-то) вопросы', 'вопросы у нас'); makes tx2 if missing"""
import re, sys, os
D = f"{os.environ['S']}/sagara"; v = sys.argv[1]
a, b = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, 10**6); W = int(sys.argv[4]) if len(sys.argv) > 4 else 140
P = re.compile(r'>>\s*(?:\S+\s){0,3}?(?:[Хх]а?[ре]и?\s?[Кк]ри|спасибо|[Мм]ахар|у меня|вопрос|скажите|подскажите|можно)|[Мм]ахарадж|вопрос из|в чате|записк|следующий вопрос|ещё вопрос|еще вопрос|есть вопрос|какие(?:-то)? вопрос|[Вв]опросы,? коммент|вопросы у нас')
if not os.path.exists(f'{D}/tx2/{v}.txt'):
    import subprocess; subprocess.run([sys.executable, '-I', '/Users/div/projects/@krishnized/questions/.work/cccp/bin/tx2.py', D, v], check=True, capture_output=True)
for l in open(f'{D}/tx2/{v}.txt', encoding='utf-8'):
    m = re.match(r'\[(\d+)\] (.*)', l)
    if m and a <= int(m[1]) <= b and (x := P.search(m[2])):
        s = max(0, x.start() - 40); print(m[1], f'{int(m[1])//60}:{int(m[1])%60:02d}', m[2][s:s + W])
