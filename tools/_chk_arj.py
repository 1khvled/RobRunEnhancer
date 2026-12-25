import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
for d,lbl in [(old,'OLD'),(new,'NEW')]:
    for i,t in d.items():
        nm=t['name'].split('.')[-1]
        if nm.startswith('ReferenceMapData') or nm.startswith('arj'):
            print(lbl,t['name'],'kind=',t.get('kind'),'base=',t.get('base'),'nf=',len(t['fields']),[(hex(f['off']),f['type'],f['name']) for f in t['fields'][:8]])
# also xof and nio and seats related
for nm in ['nio','xof','znp','zns','zny']:
    for i,t in new.items():
        if t['name'].split('.')[-1]==nm:
            print('NEW',t['name'],'kind=',t.get('kind'),'base=',t.get('base'),'nf=',len(t['fields']),[(hex(f['off']),f['type'],f['name']) for f in t['fields'][:12]])