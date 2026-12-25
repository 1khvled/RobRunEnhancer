import pickle, re, sys, collections, os
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types2.pkl', 'rb'))
def base(n): return n.split('.')[-1]
old_by = collections.defaultdict(list); new_by = collections.defaultdict(list)
for i, t in old.items(): old_by[base(t['name'])].append((i, t))
for i, t in new.items(): new_by[base(t['name'])].append((i, t))

# extract string literals from overlay sources
srcfiles = []
d = root + r'\vendor\RobRunExternal\src\overlay'
for fn in os.listdir(d):
    if fn.endswith(('.c', '.h')): srcfiles.append(os.path.join(d, fn))
lits = collections.Counter()
for fn in srcfiles:
    s = open(fn, encoding='utf-8', errors='replace').read()
    for m in re.finditer(r'"((?:[^"\\]|\\.)*)"', s):
        v = m.group(1)
        if len(v) > 0 and len(v) < 80: lits[v] += 1
# all candidate class names that exist in old pkl
seen = set()
for lit in sorted(lits):
    if lit in seen: continue
    if ' ' in lit or '/' in lit or '\\' in lit: continue
    if not (old_by.get(lit) or old_by.get(base(lit))): continue
    seen.add(lit)
    print('### LITERAL', lit, 'count', lits[lit], 'inOld', len(old_by.get(lit,[])) + len(old_by.get(base(lit),[])), 'inNewExact', len(new_by.get(lit,[])) + len(new_by.get(base(lit),[])))
