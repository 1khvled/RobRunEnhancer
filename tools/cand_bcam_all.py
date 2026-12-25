import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def listc(tbl,label):
    print('===',label)
    for i,t in sorted(tbl.items()):
        if t['kind']!='class' or t['base']: continue
        flds=t['fields']
        nq=sum(1 for f in flds if f['type'] in ('Vector3','Quaternion'))
        nv=sum(1 for f in flds if f['type']=='Vector3')
        nqu=sum(1 for f in flds if f['type']=='Quaternion')
        if nqu>=2 and nv>=3 and len(flds)<=16:
            print('#%d %s f%d m%d p%d nv=%d nq=%d %s'%(i,t['name'],len(flds),len(t['methods']),len(t['props']),nv,nqu,[(hex(f['off']),f['type']) for f in flds]))
listc(old,'OLD'); listc(new,'NEW')
