import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
for i in range(9450,10400):
    t=new.get(i)
    if not t or t['kind']!='class' or t['base']: continue
    flds=t['fields']
    nq=sum(1 for f in flds if f['type'] in ('Vector3','Quaternion'))
    if nq>=3 and len(flds)<=16:
        print('NEW#%d %s f%d m%d p%d base=%r nq=%d fields=%s'%(i,t['name'],len(flds),len(t['methods']),len(t['props']),t['base'],nq,[(hex(f['off']),f['type'],f['name']) for f in flds]))
print('--- old around 7965 similar ---')
for i in range(7900,8050):
    t=old.get(i)
    if not t: continue
    flds=t['fields']; nq=sum(1 for f in flds if f['type'] in ('Vector3','Quaternion'))
    if nq>=3 and len(flds)<=16:
        print('OLD#%d %s f%d m%d p%d base=%r nq=%d'%(i,t['name'],len(flds),len(t['methods']),len(t['props']),t['base'],nq))
