import pickle, re
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types.pkl','rb'))
# type name map old -> new via +1 in Models image (0..5452)
tmap = {}
for i in range(0, 5453):
    o = old.get(i); n = new.get(i+1)
    if o and n:
        tmap[o['name'].split('.')[-1]] = n['name'].split('.')[-1]
def inv(v):
    rev = {}
    for k, val in tmap.items(): rev.setdefault(val, k)
    return rev.get(v, '?')
def show_old(i):
    t = old[i]; print(f"OLD #{i} {t['name']} f{len(t['fields'])} m{len(t['methods'])} p{len(t['props'])}")
    for f in t['fields']: print("   ", hex(f[0]), f[1], f[2], '|', f[3][:60])
    print("    props:", t['props'])
def show_new(i):
    t = new[i]; print(f"NEW #{i} {t['name']} f{len(t['fields'])} m{len(t['methods'])} p{len(t['props'])}")
    for f in t['fields']: print("   ", hex(f[0]), f[1], inv(f[1]), f[2])
    print("    props:", t['props'])
show_old(5546); show_new(6552)
print("\n=== BattleAimTargetUpdater old 7828 vs ood 9578 ===")
show_old(7828); show_new(9578)
print("\n=== AimTargetModel old 5536 vs wxn 11411 ===")
show_old(5536); show_new(11411)
