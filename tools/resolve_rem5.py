import pickle
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types.pkl','rb'))
def pnew(i):
    t=new[i]; print(f"NEW #{i} {t['name']} ns={t['ns']} f{len(t['fields'])} m{len(t['methods'])} p{len(t['props'])} hdr={t['header'][:90]}")
    for f in t['fields'][:14]: print("   ", hex(f[0]), f[1], f[2])
    if len(t['props']): print("    props:", t['props'][:12])
def pold(i):
    t=old[i]; print(f"OLD #{i} {t['name']} ns={t['ns']} f{len(t['fields'])} m{len(t['methods'])} p{len(t['props'])} hdr={t['header'][:90]}")
    for f in t['fields'][:14]: print("   ", hex(f[0]), f[1], f[2])
    if len(t['props']): print("    props:", t['props'][:12])
print("== orq 9782 =="); pnew(9782)
print("== old BattleCameraModel 7965 =="); pold(7965)
print("== yim 5856 =="); pnew(5856)
print("== old GameModel 27673 =="); pold(27673)
print("== classes with field type yim (GameModel) =="); 
for i,t in new.items():
    hits=[hex(f[0]) for f in t['fields'] if f[1]=='yim']
    if hits: print("  ", i, t['name'], 'f',len(t['fields']),'m',len(t['methods']),'p',len(t['props']),'at',hits, 'props', t['props'][:5])
print("== fzg 6568 selected fields ==")
for f in new[6568]['fields']:
    if f[0] in (0x90,0x198,0x358,0x4d0,0x540,0x630): print("   ", hex(f[0]), f[1], f[2])
print("== new fxm header/fields ==")
for i,t in new.items():
    if t['name'] in ('fxm','qfa','bvp','tzn','ozj','ppi','mwt'):
        print("  ", i, t['name'], 'f',len(t['fields']),'m',len(t['methods']),'p',len(t['props']), t['header'][:80])
print("== old ClientCharacterSlotsModel idx/name; new candidate ==")
for i,t in old.items():
    if 'CharacterSlotsModel' in t['name'] and 'Battle' not in t['name']: print("  OLD", i, t['name'], 'f',len(t['fields']),'m',len(t['methods']),'p',len(t['props']), [hex(f[0]) for f in t['fields']])
print("== old IBattleEntitiesModel & new fxm ==")
for i,t in old.items():
    if 'IBattleEntitiesModel' in t['name']: print("  OLD", i, t['name'], t['header'][:100], 'm',len(t['methods']),'p',len(t['props']))
pnew(6564) if False else None
print("== old BattleAimTargetUpdater 7828 methods names; ood 9578 methods; fxm ==")
for r,mn,ps,raw in old[7828]['methods']: print("  OLD m", mn, ps)
for r,mn,ps,raw in new[9578]['methods']: print("  NEW m", mn, ps)
for i,t in new.items():
    if t['name']=='fxm':
        print("  fxm", i, t['header'][:100], 'f',len(t['fields']),'m',len(t['methods']),'p',len(t['props']))
        for r,mn,ps,raw in t['methods'][:10]: print("     m", mn, ps)
