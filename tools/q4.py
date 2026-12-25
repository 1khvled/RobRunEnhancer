import pickle
old,new=pickle.load(open(r'C:\Users\Abdelli\Projects\RobRunEnhancer\tools\types2.pkl','rb'))
def show(tbl,i,maxf=30):
    t=tbl[i]
    print(f"#{i} {t['name']} {t['kind']} base={t['base']} f{len(t['fields'])} m{len(t['methods'])} p{len(t['props'])} ifaces={t['ifaces'][:5]}")
    for k,f in enumerate(t['fields'][:maxf]): print(f'  f{k:2d} +0x{f["off"]:x} {f["type"]} {f["name"]}')
print('=== old GameModel'); show(old,27673,24)
print('=== new yim'); show(new,5856,24)
print('=== new yxt'); show(new,{i for i,t in new.items() if t['name']=='yxt'}.pop() if any(t['name']=='yxt' for t in new.values()) else -1) if False else None
for i,t in new.items():
    if t['name']=='yxt': show(new,i,20); print('methods:', [m['name'] for m in t['methods'][:10]])
print('=== old BattleModel first fields'); show(old,5556,20)
# search new types with name yxt / old name with same shape
