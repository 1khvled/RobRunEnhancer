import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
for i,t in old.items():
    refs=[f for f in t['fields'] if 'CinemachineThirdPersonFollow' in f['type'] or 'Cinemachine' in f['type']]
    if refs:
        print('OLD',t['name'],'nf=',len(t['fields']),[(hex(f['off']),f['type'][:44],f['name']) for f in t['fields'][:18]])
for nm in ['pjm']:
    for i,t in new.items():
        if t['name'].split('.')[-1]==nm:
            print('NEW',t['name'],'base=',t.get('base'),'nf=',len(t['fields']),[(hex(f['off']),f['type'][:44],f['name']) for f in t['fields'][:14]])