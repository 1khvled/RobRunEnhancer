import pickle
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types.pkl','rb'))
o = {f[0]:f for f in old[5556]['fields']}
n = {f[0]:f for f in new[6568]['fields']}
for off in (0x10,0x18,0x20,0x38,0x40,0x48,0x90,0x198,0x358,0x4d0,0x630,0x540,0x550,0x6d0):
    fo = o.get(off); fn = n.get(off)
    print(hex(off), '| OLD:', (fo[1] if fo else None), (fo[3][:70] if fo else ''))
    print(hex(off), '| NEW:', (fn[1] if fn else None), (fn[3][:70] if fn else ''))
# map new names at those offsets to indices/classes
nbn = {t['name']: i for i,t in new.items()}
for nm in ['qfa','fir','orq','sfg','mas']:
    i=nbn.get(nm); print(nm, i)
print("fzg 0x90 raw:", n[0x90][3])
print("all fzg fields whose type in (fxm,qfa,fir,orq):", [(hex(f[0]),f[1],f[3][:60]) for f in new[6568]['fields'] if f[1] in ('fxm','qfa','fir','orq')])
print("fzg 0x4d0,0x630:", hex(0x4d0), n.get(0x4d0)[3][:80], '|', hex(0x630), n.get(0x630)[3][:80])
