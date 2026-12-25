import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def show(d, pats):
    for i,t in d.items():
        n=t['name'].split('.')[-1]
        if any(n==p or n.startswith(p+'<') for p in pats):
            print(' ', i, t['name'], t['kind'], 'base=%r' % t['base'], 'f%d m%d'%(len(t['fields']),len(t['methods'])))
            for k,f in enumerate(t['fields']): print('    f%d %-6s %-36s %s' % (k, hex(f['off']), f['type'][:36], f['name']))
            for m in t['methods'][:12]: print('    m', m)
print('OLD:'); show(old, ['ReferenceData','PrimitiveModel','Enum','IPrimitiveData','IPrimitiveModel'])
print('NEW:'); show(new, ['aae','nfa','acw','ard','nfc'])