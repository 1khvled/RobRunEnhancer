import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
for d,tag in [(old,'OLD'),(new,'NEW')]:
    for i,t in d.items():
        nm=t['name']
        if 'ReadOnly' in nm and 'Dictionary' in nm or nm.endswith('ReferenceMapData<TKey, TValue>') or nm.endswith('ReferenceMapData`2'):
            print(tag,i,repr(nm),t['kind'],'base=',repr(t['base']),'f=',[(hex(f['off']),f['type'],f['name']) for f in t['fields'][:8]])