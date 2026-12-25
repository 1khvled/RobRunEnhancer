import pickle, collections
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types.pkl','rb'))
old_by_offs = collections.defaultdict(list)
for i,t in old.items():
    old_by_offs[(len(t['fields']), tuple(f[0] for f in t['fields']))].append(i)
newn = {}
for i,t in new.items(): newn[t['name']] = i
def info(nm):
    i = newn.get(nm)
    if i is None: print(nm, "MISSING"); return
    t = new[i]
    key = (len(t['fields']), tuple(f[0] for f in t['fields']))
    cands = old_by_offs.get(key, [])
    cm = [c for c in cands if len(old[c]['props'])==len(t['props']) and abs(len(old[c]['methods'])-len(t['methods']))<=3]
    cm2 = [c for c in cands if len(old[c]['props'])==len(t['props'])]
    print(f"NEW {nm} #{i} f{len(t['fields'])} m{len(t['methods'])} p{len(t['props'])} base={t.get('base','')[:30]} hdr={t['header'][:80]}")
    print(f"   old same-offs={len(cands)} p-match={len(cm2)} p+m-match={len(cm)}: " + ", ".join(f"#{c}:{old[c]['name']}[f{len(old[c]['fields'])} m{len(old[c]['methods'])} p{len(old[c]['props'])}]" for c in (cm or cm2 or cands)[:6]))
for nm in "lgg nsw zbp mwt ndi qb bvp tzn nbc tzv njv pzt tqf ozj ppi nww lgp tbt nbg zrp zjx llh wwo fzy fxm fir orq ood yim fzg fzc mas dfc wyf trh".split():
    info(nm)
