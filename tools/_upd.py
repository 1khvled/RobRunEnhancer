import pickle
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types2.pkl','rb'))
def dump(t, idx):
    print('---', idx, t['name'], t['kind'], 'f%d m%d p%d base=%r'%(len(t['fields']),len(t['methods']),len(t['props']),t['base']))
    for f in t['fields']: print('   f', hex(f['off']), f['type'], f['name'])
    for m in t['methods']: print('   m', m)
for i in range(9770, 9800):
    if i in new: dump(new[i], i)
print('=== classes with >=2 fields of type orq')
for i,t in new.items():
    n=sum(1 for f in t['fields'] if f['type']=='orq')
    if n>=2: print(i, t['name'], t['kind'], 'f%d m%d'%(len(t['fields']),len(t['methods'])))
print('=== OLD 7965/7966 surrounding indices')
for i in range(7958, 7975):
    if i in old:
        t=old[i]; print(i, t['name'], t['kind'], 'f%d m%d'%(len(t['fields']),len(t['methods'])), 'base=%r'%t['base'])