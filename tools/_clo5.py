import pickle,re
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
for d,tag in [(new,'NEW'),(old,'OLD')]:
    print('===',tag)
    for i,t in d.items():
        fs=t['fields']
        if len(fs)>=2 and len(fs)<=3 and any('Enum' in f['type'] or f['type'].startswith('acw') or f['type'].startswith('ack') or f['type'].startswith('acm') for f in fs):
            print(' ',i,t['name'],t['kind'],'base=',t['base'],[(hex(f['off']),f['type'],f['name']) for f in fs])