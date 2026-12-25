import pickle
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types.pkl','rb'))
print('=== OLD BattleModel fields (idx 5556) ===')
o=old[5556]
for f in o['fields']:
    if f[0] in (0x90,0x198,0x358) or 'Camera' in f[1] or 'Updater' in f[1] or 'Entity' in f[1]:
        print(' ', hex(f[0]), f[1], f[2], '|', f[3])
print('=== NEW fzg fields (idx 6568) corresponding ===')
n=new[6568]
for f in n['fields']:
    if f[0] in (0x90,0x198,0x358): print(' ', hex(f[0]), f[1], f[2], '|', f[3])
print('--- new fzg first 15 fields ---')
for f in n['fields'][:15]: print(' ', hex(f[0]), f[1], f[2])
print('=== OLD BattleCameraModel methods ===')
for rest,mn,ps,raw in old[7965]['methods']: print(' ', rest, mn, ps)
print('=== NEW orq methods ===')
for rest,mn,ps,raw in new[9782]['methods']: print(' ', rest, mn, ps)
print('=== NEW jlu (7965) methods ===')
for rest,mn,ps,raw in new[7965]['methods']: print(' ', rest, mn, ps)
print('props jlu', new[7965]['props'], 'fields:')
for f in new[7965]['fields']: print(' ', hex(f[0]), f[1], f[2], '|', f[3])
