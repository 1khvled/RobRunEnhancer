import pickle, collections
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types2.pkl','rb'))
def dump(tbl,i,label,n=200):
    t=tbl[i]
    print(f"=== {label} #{i} {t['name']} f{len(t['fields'])} m{len(t['methods'])} p{len(t['props'])} base={t['base']} ifaces={t['ifaces']}")
    for k,f in enumerate(t['fields'][:n]):
        print(f"  [{k:3}] {hex(f['off']):>7} {f['type'][:44]:44} {f['name'][:30]}{' S' if f['static'] else ''}")
ops=True
def P(s):
    print(s)
for oi,ni,name in [(27672,5855,'Game'),(27673,5856,'GameModel')]:
    dump(old,oi,'OLD '+name); dump(new,ni,'NEW '+name)
