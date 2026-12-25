import pickle
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types2.pkl','rb'))
def show(tbl,i,nm=40):
    t=tbl[i]
    print(f"#{i} {t['name']} f{len(t['fields'])} m{len(t['methods'])} p{len(t['props'])}")
    print("  P:", "; ".join(f"{p['type']} {p['name']}" for p in t['props']))
    print("  M:", "; ".join(f"{m['ret']} {m['name']}({','.join(m['params'])}){' S' if m['static'] else ''}" for m in t['methods'][:nm]))
print("OLD BattleCameraModel"); show(old,7965)
print("NEW orq"); show(new,9782)
print()
print("OLD BattleAimTargetUpdater"); 
t=old[7828]
for f in t['fields']: print("  ",hex(f['off']),f['type'],f['name'])
print("NEW ood"); show(new,9578)
print()
print("OLD BattleEntitiesUpdater selected fields:")
t=old[5553]
for k,f in enumerate(t['fields']):
    if f['off'] in (0x18,0x70,0x110,0x118,0x120): print("  idx",k,hex(f['off']),f['type'],f['name'])
print("NEW fzc fields:")
for k,f in enumerate(new[6564]['fields']): print(f"  [{k:2}] {hex(f['off'])} {f['type']} {f['name']}")
