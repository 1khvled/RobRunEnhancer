import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def find(d,nm):
    for i,t in d.items():
        if t['name'].split('.')[-1]==nm: return t
    return None
t=find(new,'orq')
print('== NEW orq base=',t.get('base'),'nf=',len(t['fields']))
for f in t['fields']: print('  ',hex(f['off']),f['type'],f['name'])
print('props:',t.get('props'))
t=find(new,'oro'); print('== NEW oro base=',t.get('base'),'nf=',len(t['fields']))
for f in t['fields'][:20]: print('  ',hex(f['off']),f['type'],f['name'])