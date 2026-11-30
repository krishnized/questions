# ed.py N id sec key value  -> set edits/bN.json[id][sec][key] = value (key 'drop' = why; 'a' value 'null' -> None); 'note' id text -> append a note
import sys, os, json
S = os.environ['S']; N = sys.argv[1]; f = f'{S}/brijabasi/edits/b{N}.json'
d = json.load(open(f, encoding='utf-8')) if os.path.exists(f) else {'notes': []}
if sys.argv[2] == 'note': d['notes'].append(sys.argv[3])
else:
    i, sec, k, v = sys.argv[2:6]
    d.setdefault(i, {}).setdefault(sec, {})[k] = None if v == 'null' else v
json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len([1 for i in d if i != 'notes' for s in d[i]]), 'rows edited,', len(d['notes']), 'notes')
