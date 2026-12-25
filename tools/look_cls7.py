import pickle
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types.pkl','rb'))
def fs(t):
    return [(hex(f[0]), f[1], f[2]) for f in t['fields']]
print('OLD BattleEntitiesUpdater 5553:'); 
for x in fs(old[5553]): print('  ', x)
print('NEW fzc 6564:')
for x in fs(new[6564]): print('  ', x)
for i in (4925, 32135, 32138):
    t=old[i]; print('OLD', i, t['name'], 'ns', t['ns'], 'kind', t['kind'], 'header', t['header'])
    for x in fs(t): print('  ', x)
    for m in t['methods']: print('  m', m)
print('--- new classes with p0 m1 f0? name patterns near 32135? search new for f0 m1 p0 total ---')
c=0
for i,t in new.items():
    if len(t['fields'])==0 and len(t['methods'])==1 and len(t['props'])==0:
        c+=1
        if c<=40: print(' ', i, t['name'], t['ns'], t['kind'], t['header'][:100])
print('count', c)
print('--- old 32130..32145 ---')
for i in range(32130,32146):
    t=old.get(i)
    if t: print(i, t['name'], t['ns'], 'f',len(t['fields']),'m',len(t['methods']),'p',len(t['props']))
print('--- new 11400..11420 (candidates wxn etc) ---')
for i in range(11395,11425):
    t=new.get(i)
    if t: print(i, t['name'], 'f',len(t['fields']),'m',len(t['methods']),'p',len(t['props']), [hex(f[0]) for f in t['fields']][:8])
