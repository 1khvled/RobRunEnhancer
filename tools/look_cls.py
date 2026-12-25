import pickle
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types.pkl','rb'))
def show(newlo, newhi):
    for i in range(newlo, newhi+1):
        t = new.get(i)
        if t:
            foff = [hex(f[0]) for f in t['fields']]
            print(i, t['name'], f"f{len(t['fields'])} m{len(t['methods'])} p{len(t['props'])}", foff[:12])
print('=== NEW 6540..6575 ===')
show(6540, 6575)
print('=== OLD 5530..5560 ===')
for i in range(5530, 5560):
    t = old.get(i)
    if t: print(i, t['name'], f"f{len(t['fields'])} m{len(t['methods'])} p{len(t['props'])}")
print('=== NEW 7955..7975 ===')
show(7955, 7975)
print('=== search new classes whose fields contain 0x3C,0x48,0x54,0x60 ===')
for i,t in new.items():
    offs = tuple(f[0] for f in t['fields'])
    if len(offs)<=10 and all(x in offs for x in (0x3C,0x48,0x54,0x60)):
        print(i, t['name'], f"f{len(t['fields'])} p{len(t['props'])}", [hex(x) for x in offs])
print('=== search new classes with 29 fields like old BattleEntitiesModel ===')
for i,t in new.items():
    if len(t['fields'])==29 and len(t['props'])==9:
        offs=[hex(f[0]) for f in t['fields']]
        print(i, t['name'], f"m{len(t['methods'])}", offs[:8])
