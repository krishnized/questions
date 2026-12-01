"""hnote.py N id ...: after `lec.py prep sadhu N`, put the lead's line under each named recording's header in batch N's scout files.
For his conversations with a host (online broadcasts, a dialogue on air): the host's own questions count, as the runbook's first part
decided for host-led interviews; brief.md is shared and says a host's question is no row. Running it twice changes nothing."""
import glob, os, sys
N, ids = sys.argv[1], set(sys.argv[2:])
L = ("Lead's note: a host talks with him throughout this recording. The host's own questions to him are rows, as the hall's and the chat's are "
     "(ctx null), as long as he is the one who answers; the host's remarks and summaries are not. On air he is often called by his civil name, "
     "Энвер Хаджи-Муратович (Измайлов), which the captions garble («Гаджимурадович», «хаджи-мурата вичем»): that is him.")
for f in sorted(glob.glob(f"{os.environ['S']}/sadhu/scout/b{N}-*.txt")):
    ls, out, n = open(f, encoding='utf-8').read().split('\n'), [], 0
    for k, l in enumerate(ls):
        out.append(l)
        if l.startswith('# Recording ') and l.split()[2] in ids and (k + 1 == len(ls) or ls[k + 1] != L): out.append(L); n += 1
    if n: open(f, 'w', encoding='utf-8').write('\n'.join(out)); print(os.path.basename(f), n)
