import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def cls(d,nm):
    return [(i,t) for i,t in d.items() if t['name'].split('.')[-1]==nm]
for nm,newnm in [('CharacterAnimationView',None),('CharacterWithWeaponAnimationView',None)]:
    o=cls(old,nm); print('OLD',nm,[(i,t['name'],t['base'],len(t['fields'])) for i,t in o])
    if o:
        for i,t in o:
            for k,f in enumerate(t['fields'][:10]): print('  o%2d %-6s %-40s %s' % (k,hex(f['off']),f['type'][:40],f['name']))
print('NEW wyx:');
for i,t in new.items():
    if t['name'].split('.')[-1] in ('wyx',):
        print(i,t['name'],t['kind'],t['base'])
        for k,f in enumerate(t['fields'][:12]): print('  n%2d %-6s %-40s %s' % (k,hex(f['off']),f['type'][:40],f['name']))