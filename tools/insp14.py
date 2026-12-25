import pickle, collections
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types2.pkl','rb'))
def show(tbl,i,nf=24,nm=30):
    t=tbl[i]
    print(f"#{i} {t['name']} {t['kind']} ns={t['ns']!r} f{len(t['fields'])} m{len(t['methods'])} p{len(t['props'])} base={t['base']} ifaces={t['ifaces']}")
    print("  F:", "; ".join(f"{hex(f['off'])}:{f['type']} {f['name']}" for f in t['fields'][:nf]))
    print("  P:", "; ".join(f"{p['type']} {p['name']}" for p in t['props'][:20]))
    print("  M:", "; ".join(f"{m['ret']} {m['name']}({','.join(x[:18] for x in m['params'])})" for m in t['methods'][:nm]))
print("=== old IBattleEntitiesModel 5649"); show(old,5649,6,20)
print("=== new fxm 6692"); show(new,6692,6,20)
print("=== new qfa 7450"); show(new,7450,12,20)
# old classes with f6 m10 p0
print("=== old classes matching f6 m10 p0:")
for i,t in old.items():
    if len(t['fields'])==6 and 9<=len(t['methods'])<=11 and len(t['props'])==0: print("   ",i,t['name'],'f',len(t['fields']),'m',len(t['methods']),'p',len(t['props']),'base',t['base'])
print("=== old classes named *BattleEntities*:")
for i,t in old.items():
    if 'BattleEntities' in t['name']: print("   ",i,t['name'],t['kind'],'f',len(t['fields']),'m',len(t['methods']),'p',len(t['props']))
