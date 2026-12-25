import pickle
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types.pkl','rb'))
def brief(t):
    return f"#{t['idx']} {t['name']} ns=[{t['ns']}] f{len(t['fields'])} m{len(t['methods'])} p{len(t['props'])} offs={[hex(f[0]) for f in t['fields']]}"
print('=== OLD 7950..7975 ===')
for i in range(7950,7976):
    if i in old: print(brief(old[i]))
print('=== NEW 8960..9010 ===')
for i in range(8960,9011):
    if i in new: print(brief(new[i]))
print('=== NEW orq (9782) fields ===')
t=new[9782]
for f in t['fields']: print(' ', hex(f[0]), f[1], f[2], '|', f[3])
print(' props:', t['props'])
print('=== OLD search BattleCameraModel name at any idx ===')
for i,t in old.items():
    if t['name'].endswith('BattleCameraModel'):
        print(brief(t))
        for f in t['fields']: print(' ', hex(f[0]), f[1], f[2], '|', f[3])
print('=== NEW classes near 8000..8050? ===')
for i in range(7950, 8100):
    t=new.get(i)
    if t and (len(t['props']) in (7,8,9,10) or 'Camera' in t['name']):
        print(brief(t))
