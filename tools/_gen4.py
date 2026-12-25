import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
for d,tag,nm in [(old,'OLD','BoolData'),(old,'OLD','IntData'),(old,'OLD','PrimitiveData`1'),(new,'NEW','aan'),(new,'NEW','arw'),(new,'NEW','aak')]:
    for i,t in d.items():
        b=t['name'].split('.')[-1]
        if b==nm or b.startswith(nm+'<') or b.startswith(nm+chr(96)):
            print(tag,nm,i,t['name'],t['kind'],'base=',t['base'],'f=',[(hex(f['off']),f['type'][:36],f['name']) for f in t['fields'][:8]])
print('--- find old bool data base chain by lookup of BoolData base name')
oi,o=[(i,t) for i,t in old.items() if t['name'].split('.')[-1]=='BoolData'][0]
print('old BoolData base=',o['base'],'fields',o['fields'])
print('old types named like base:',[(i,t['name'],t['base'],t['fields']) for i,t in old.items() if t['name'].split('.')[-1].startswith(o['base'])][:6])
# new aan
for i,t in new.items():
    if t['name'].split('.')[-1]=='aan':
        print('NEW',i,t['name'],t['kind'],'base=',t['base'],'f=',[(hex(f['off']),f['type'][:40],f['name']) for f in t['fields'][:8]])
# find old equivalent of aan: search old classes with char-like 'PrimitiveData' definitions
for i,t in old.items():
    b=t['name'].split('.')[-1]
    if b in ('PrimitiveData`1','PrimitiveData<T>') or b.startswith('PrimitiveData<') or b.startswith('PrimitiveData`'):
        print('OLD',i,t['name'],t['kind'],'base=',t['base'],'f=',[(hex(f['off']),f['type'][:40],f['name']) for f in t['fields'][:8]])