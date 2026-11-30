"""hdtest.py lecturer.json [all|diff|grep REGEX]: headings of the listing's long titles under a candidate strip list, via lec.py's own heading()"""
import ast, json, os, re, sys
R = '/Users/div/projects/@krishnized/questions'; S = os.environ['S']
src = open(f'{R}/.work/lectures/lec.py', encoding='utf-8').read(); tree = ast.parse(src)
g = {'re': re}
for n in tree.body:
    if isinstance(n, ast.Assign) and any(getattr(t, 'id', '') in ('MON', 'MNOM') for t in n.targets): exec(ast.get_source_segment(src, n), g)
    if isinstance(n, ast.FunctionDef) and n.name == 'heading': exec(ast.get_source_segment(src, n), g)
g['LEC'] = json.load(open(sys.argv[1], encoding='utf-8'))
L = [l.rstrip('\n').split('\t') for l in open(f'{S}/yt/lists/brijabasi.tsv', encoding='utf-8')]
mode = sys.argv[2] if len(sys.argv) > 2 else 'all'
for v, sec, _, t in L:
    if not sec.isdigit() or int(sec) < 1200: continue
    h, d, iso = g['heading'](t, '19700101')
    if mode == 'grep' and not re.search(sys.argv[3], h): continue
    print(v, '|', h, '|', d, '||', t[:110])
