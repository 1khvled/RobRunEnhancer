import re, glob, pickle, collections, os
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
src = root + r'\vendor\RobRunExternal\src\overlay'
old, new = pickle.load(open(root + r'\tools\types2.pkl','rb'))
old_names = set()
for i,t in old.items():
    old_names.add(t['name'].split('.')[-1])
    # also type names in fields/methods
# strings in overlay
strings = collections.Counter()
where = collections.defaultdict(set)
for fn in glob.glob(src + r'\*.c') + glob.glob(src + r'\*.h'):
    txt = open(fn, encoding='utf-8', errors='replace').read()
    base = os.path.basename(fn)
    for m in re.finditer(r'"([^"\\]*(?:\\.[^"\\]*)*)"', txt):
        s = m.group(1)
        strings[s] += 1
        where[s].add(base)
# candidates: string is a class name in old dump OR looks like generic type name
cand = []
for s,c in sorted(strings.items()):
    if s in old_names or re.match(r'^[A-Z][A-Za-z0-9_]*$', s) and any(k in s for k in ('Model','Data','Description','Entry','Game','Updater','View','Scene','Brain','Now','Set','String','Tables','Node','Physics','Dictionary','List','Enum','Func')):
        cand.append((s, c, len(where[s]), s in old_names, ','.join(sorted(where[s]))[:60]))
print("=== candidate class strings in overlay ===")
for s,c,n,isold,w in cand:
    if not isold:
        print(f"  NOT-OLD {s} x{c} [{w}]")
print("--- old-name strings ---")
print(", ".join(s for s,c,n,isold,w in cand if isold))
print("\n=== macros ===")
macros = []
for fn in ('robrun_offsets.h','robrun_sdk_offsets.h'):
    txt = open(src + '\\' + fn, encoding='utf-8').read()
    for m in re.finditer(r'#define\s+(RR_(?:OFF|SF)_[A-Z0-9_]+)\s+(0x[0-9A-Fa-f]+)u\s*/\*\s*(.*?)\s*\*/', txt):
        macros.append((fn, m.group(1), int(m.group(2),16), m.group(3)))
# also local defines in rr_game.c
txt = open(src + r'\rr_game.c', encoding='utf-8').read()
for m in re.finditer(r'#define\s+(RR_OFF_[A-Z0-9_]+)\s+(0x[0-9A-Fa-f]+)', txt):
    if m.group(1) == 'RR_OFF_PRIM_VALUE': continue
    macros.append(('rr_game.c', m.group(1), int(m.group(2),16), '(local)'))
print("total macros", len(macros))
# find bare hex constants in code referencing classes? later
print("macro list sample:", macros[:5])
# Save old names lookup to recon
pickle.dump({'strings':dict(strings),'where':{k:sorted(v) for k,v in where.items()},'macros':macros}, open(root + r'\recon\overlay_names.pkl','wb'))
