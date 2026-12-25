import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def find(d,nm):
    for i,t in d.items():
        if t['name'].split('.')[-1]==nm: return i,t
    return None,None
for nm in ['wby','wqz']:
    i,t=find(new,nm); print('NEW',nm,i,'base=',t['base'] if t else None,'nf=',len(t['fields']) if t else 0)
    if t:
        for k,f in enumerate(t['fields'][:8]): print('   %2d %-6s %-40s %s' % (k,hex(f['off']),f['type'][:40],f['name']))