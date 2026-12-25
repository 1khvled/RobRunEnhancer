import pickle, re, difflib, collections, os, sys
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types.pkl','rb'))
out = open(root + r'\recon\resolve_all.txt', 'w', encoding='utf-8')
def P(*a): print(*a, file=out)

# --- collect class names referenced in overlay C sources ---
ovdir = os.path.join(root, 'vendor', 'RobRunExternal', 'src', 'overlay')
names = collections.Counter()
call_re = re.compile(r'\b(?:u_is|class_named|resolve_class|resolve_camera_class|collect_hits|collect_candidates|find_class|class_has)\s*\(\s*[^,()]+,\s*"([^"]+)"')
call_re2 = re.compile(r'\b(?:resolve_class|resolve_camera_class|collect_hits|collect_candidates|find_class)\s*\(\s*"([^"]+)"')
for fn in os.listdir(ovdir):
    if not fn.endswith(('.c','.h')): continue
    txt = open(os.path.join(ovdir, fn), encoding='utf-8', errors='replace').read()
    for m in call_re.finditer(txt): names[m.group(1)] += 1
    for m in call_re2.finditer(txt): names[m.group(1)] += 1
P("=== class-name strings in overlay ===")
for nm, c in sorted(names.items()): P(f"  {nm} x{c}")

# --- old name -> idx ---
old_by_name = collections.defaultdict(list)
for i, t in old.items():
    old_by_name[t['name'].split('.')[-1]].append(i)
new_by_name = {}
for i, t in new.items():
    new_by_name.setdefault(t['name'], []).append(i)

def sig(t):
    return (len(t['fields']), tuple(f[0] for f in t['fields']), len(t['props']), len(t['methods']))
def tok(t):
    return f"{len(t['fields'])}:{tuple(f[0] for f in t['fields'])}:{len(t['props'])}"

# alignment blocks old -> new (same logic as align_types.py)
maxo, maxn = max(old), max(new)
ol = [tok(old[i]) if i in old else 'MISSING' for i in range(maxo+1)]
nl = [tok(new[i]) if i in new else 'MISSING' for i in range(maxn+1)]
sm = difflib.SequenceMatcher(None, ol, nl, autojunk=False)
blocks = [b for b in sm.get_matching_blocks() if b.size >= 3]
o2n = {}
for b in blocks:
    for k in range(b.size):
        o2n[b.a + k] = b.b + k
P(f"\n=== alignment blocks: {len(blocks)} big; mapped old->new: {len(o2n)} ===")

P("\n=== overlay-referenced names: old idx/sig -> alignment candidate / name-search ===")
for nm in sorted(names):
    oidxs = old_by_name.get(nm, [])
    if not oidxs:
        P(f"## {nm}: NOT IN OLD DUMP (probably BCL/other)"); continue
    for oi in oidxs:
        o = old[oi]
        cand = o2n.get(oi)
        cs = f"align->#{cand} {new[cand]['name']}" if cand in new else "no-align"
        # structural candidates: same offsets tuple
        offs = tuple(f[0] for f in o['fields'])
        same = [i for i, t in new.items() if tuple(f[0] for f in t['fields']) == offs and len(t['fields']) == len(o['fields'])]
        samep = [i for i in same if len(new[i]['props']) == len(o['props'])]
        samem = [i for i in same if len(new[i]['methods']) == len(o['methods'])]
        P(f"## {nm} old#{oi} f{len(o['fields'])} m{len(o['methods'])} p{len(o['props'])} | {cs} | sameoffs={len(same)} sameoffs+p={len(samep)} sameoffs+m={len(samem)}")
        if not (cand in new and new[cand]['name'] == (new.get(cand) or {}).get('name')):
            pass
        if len(samep) <= 8:
            P("     samep: " + ", ".join(f"#{i}:{new[i]['name']}[m{len(new[i]['methods'])}]" for i in samep))
        elif len(samem) <= 8:
            P("     samem: " + ", ".join(f"#{i}:{new[i]['name']}[p{len(new[i]['props'])}]" for i in samem))
        # name still present in new?
        if new_by_name.get(nm):
            P("     NAME STILL EXISTS IN NEW: " + ", ".join(f"#{i}" for i in new_by_name[nm]))
out.close()
print("written", os.path.getsize(root + r'\recon\resolve_all.txt'))
