import pickle
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types.pkl','rb'))
def b(i):
    t=new.get(i)
    if not t: return None
    return f"#{i} {t['name']} f{len(t['fields'])} m{len(t['methods'])} p{len(t['props'])} offs={[hex(f[0]) for f in t['fields']][:14]}"
print("A) new classes with field type fzg:")
for i,t in new.items():
    hits=[hex(f[0]) for f in t['fields'] if f[1]=='fzg']
    if hits: print("  ", b(i), 'at', hits, 'props', t['props'][:6])
print("B) new classes with field type ViewContainer:")
for i,t in new.items():
    hits=[hex(f[0]) for f in t['fields'] if f[1]=='ViewContainer']
    if hits: print("  ", b(i), 'at', hits, t['props'][:4])
print("C) BattleCameraModel: new classes with offsets containing 0x1c,0x2c,0x3c,0x48,0x54,0x60:")
for i,t in new.items():
    offs=[f[0] for f in t['fields']]
    if all(x in offs for x in (0x10,0x1c,0x2c,0x3c,0x48,0x54,0x60)):
        print("  ", b(i), [f[1] for f in t['fields']][:10])
print("D) new class 'ozj' 6552's 0x80 field + old ClientCharacterSlotsModel; old class name:")
for i,t in old.items():
    if t['name'].endswith('ClientCharacterSlotsModel'):
        print("  OLD", i, t['name'], 'f',len(t['fields']),'m',len(t['methods']),'p',len(t['props']), [hex(f[0]) for f in t['fields']])
        for j,u in new.items():
            if u['name'].endswith('ozj'): print("  NEW ozj:", j, 'f',len(u['fields']),'m',len(u['methods']),'p',len(u['props']), [hex(f[0]) for f in u['fields']], u['props'][:6])
print("E) old PlayerRotationInputModel idx/name and new bmd:")
for i,t in old.items():
    if t['name'].endswith('PlayerRotationInputModel'):
        print("  OLD", i, t['name'], 'f',len(t['fields']),'m',len(t['methods']),'p',len(t['props']), [(hex(f[0]),f[1]) for f in t['fields']])
for i,t in new.items():
    if t['name']=='bmd': print("  NEW bmd", i, 'f',len(t['fields']),'m',len(t['methods']),'p',len(t['props']), [(hex(f[0]),f[1]) for f in t['fields']], t['props'][:6])
print("F) old HitBoxesModel + new nct:")
for i,t in old.items():
    if t['name'].endswith('HitBoxesModel'):
        print("  OLD", i, t['name'], 'f',len(t['fields']),'m',len(t['methods']),'p',len(t['props']), [(hex(f[0]),f[1]) for f in t['fields']][:8])
for i,t in new.items():
    if t['name']=='nct': print("  NEW nct", i, 'f',len(t['fields']),'m',len(t['methods']),'p',len(t['props']), [(hex(f[0]),f[1]) for f in t['fields']][:8], t['props'][:6])
print("G) old RaycastModel + new nyz:")
for i,t in old.items():
    if t['name'].endswith('RaycastModel'):
        print("  OLD", i, t['name'], 'f',len(t['fields']),'m',len(t['methods']),'p',len(t['props']), [(hex(f[0]),f[1]) for f in t['fields']][:8])
for i,t in new.items():
    if t['name']=='nyz': print("  NEW nyz", i, 'f',len(t['fields']),'m',len(t['methods']),'p',len(t['props']), [(hex(f[0]),f[1]) for f in t['fields']][:8], t['props'][:6])
