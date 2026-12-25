import pickle
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types.pkl','rb'))

def brief(i, tab=new):
    t = tab.get(i)
    if not t: return None
    return f"#{i} {t['name']} ns={t['ns']} f{len(t['fields'])} m{len(t['methods'])} p{len(t['props'])} offs={[hex(f[0]) for f in t['fields']][:12]}"

def full(i, tab=new):
    t = tab[i]
    print(brief(i, tab), '|', t['header'][:110])
    for f in t['fields']: print("   ", hex(f[0]), f[1], '|', f[3][:80])
    print("    props:", t['props'])
    for r,mn,ps,raw in t['methods']: print("    m:", r, mn, ps)

print("=== IMAGES old vs new ===")
import re
for label, path in [('OLD', root + r'\vendor\robrun-external-reader\dump\dump.cs'), ('NEW', root + r'\dump_new\dump.cs')]:
    print('---', label)
    with open(path, 'r', encoding='utf-8', errors='replace') as fh:
        for line in fh:
            if line.startswith('// Image'):
                print(line.strip())
            elif 'TypeDefIndex' in line:
                break

print("\n=== BattleEntitiesModel -> fzy 6552 ===")
full(6552)

print("\n=== search BattleCameraModel by fields offsets 0x10,0x1c,0x2c,0x3c,0x48,0x54,0x60 ===")
for i,t in new.items():
    offs = tuple(f[0] for f in t['fields'])
    if len(offs) in (7,8) and all(x in offs for x in (0x10,0x1c,0x2c,0x3c,0x48,0x54,0x60)):
        print(brief(i))
print("--- search BattleCameraModel by props count 7 + fields 0x10 Vector3 etc (any offsets) ---")
for i,t in new.items():
    if len(t['props'])==7 and len(t['fields']) in (7,8) and len(t['methods'])>=10 and len(t['methods'])<=30:
        if any(f[0]==0x60 and f[1]=='float' for f in t['fields']) and any(f[1]=='Vector3' for f in t['fields']):
            print(brief(i))

print("\n=== search AimTargetModel: f3 offsets 0x10,0x14,0x18 p5 m14 ===")
for i,t in new.items():
    offs = [f[0] for f in t['fields']]
    if len(offs)==3 and offs==[0x10,0x14,0x18] and len(t['props'])==5:
        print(brief(i))
        print("     ", [(hex(f[0]), f[1], f[3][:60]) for f in t['fields']], t['props'])

print("\n=== search BattleAimTargetUpdater: f10, CinemachineBrain @0x48 ===")
for i,t in new.items():
    for f in t['fields']:
        if f[0]==0x48 and f[1]=='CinemachineBrain':
            print(brief(i))
            print("     ", [(hex(x[0]), x[1]) for x in t['fields']])

print("\n=== search Game: f28, p5, m17 ===")
for i,t in new.items():
    if len(t['fields'])==28 and len(t['props'])==5:
        print(brief(i), t['props'])
print("--- relax p5 m17 f>=20 ---")
for i,t in new.items():
    if len(t['props'])==5 and len(t['methods'])==17 and len(t['fields'])>=15:
        print(brief(i), t['props'])

print("\n=== search UnityEntry: f2 offsets 0x20,0x28 p2 ===")
for i,t in new.items():
    offs=[f[0] for f in t['fields']]
    if len(offs)==2 and offs==[0x20,0x28] and len(t['props'])==2 and len(t['methods'])>=5:
        print(brief(i), t['props'])
