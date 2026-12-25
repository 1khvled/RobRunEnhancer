import pickle, collections
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types.pkl','rb'))
newn = {t['name']: i for i,t in new.items()}
old_by_offs = collections.defaultdict(list)
for i,t in old.items(): old_by_offs[(len(t['fields']), tuple(f[0] for f in t['fields']))].append(i)
def info(nm):
    i = newn.get(nm)
    if i is None: print(nm, "MISSING"); return
    t = new[i]
    key = (len(t['fields']), tuple(f[0] for f in t['fields']))
    cands = old_by_offs.get(key, [])
    cm = [c for c in cands if len(old[c]['props'])==len(t['props']) and abs(len(old[c]['methods'])-len(t['methods']))<=4]
    cm2 = [c for c in cands if len(old[c]['props'])==len(t['props'])]
    print(f"NEW {nm} #{i} f{len(t['fields'])} m{len(t['methods'])} p{len(t['props'])} hdr={t['header'][:85]} base={t.get('base','')[:20]}")
    print("   fields: " + "; ".join(f"{hex(f[0])}:{f[1]} {f[3][:52]}" for f in t['fields'][:14]))
    print("   props: " + str(t['props'][:20]))
    print("   old same-offs p+m:", ", ".join(f"#{c}:{old[c]['name']}[f{len(old[c]['fields'])} m{len(old[c]['methods'])} p{len(old[c]['props'])}]" for c in cm[:5]), "| p-only:", ", ".join(f"#{c}:{old[c]['name']}" for c in cm2[:5]))
for nm in "muy tbm tbu fse npq sfo cxa qfa fir orq fzf zfh nsh nyz nct bmd xpdu".split():
    info(nm)
