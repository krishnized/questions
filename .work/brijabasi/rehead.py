"""rehead.py: after a change to `strip` in lecturer.json, recompute the heading text (not the date) of every recording in
progress.json with lec.py's own heading(), print what changes and save. plan keeps a heading once set, and never touches
scouted ones. Then `lec.py md brijabasi`. Run from the repo root."""
import ast, json, re
R = '/Users/div/projects/@krishnized/questions'; W = f'{R}/.work/brijabasi'
src = open(f'{R}/.work/lectures/lec.py', encoding='utf-8').read(); g = {'re': re}
for n in ast.parse(src).body:
    if isinstance(n, ast.Assign) and any(getattr(t, 'id', '') in ('MON', 'MNOM') for t in n.targets): exec(ast.get_source_segment(src, n), g)
    if isinstance(n, ast.FunctionDef) and n.name == 'heading': exec(ast.get_source_segment(src, n), g)
g['LEC'] = json.load(open(f'{W}/lecturer.json', encoding='utf-8'))
P = json.load(open(f'{W}/progress.json', encoding='utf-8'))
for v, r in P['recordings'].items():
    if 'heading' not in r: continue
    h = g['heading'](r['title'], r.get('upload') or '19700101')[0]
    if h != r['heading']: print(v, '|', r['heading'], '->', h); r['heading'] = h
json.dump(P, open(f'{W}/progress.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
