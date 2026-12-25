import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
for i,t in new.items():
    nm=t['name'].split('.')[-1]
    if nm in ('zcd','ipa') or nm.startswith('iy'):
        print('NEW',t['name'],'base=',t.get('base'),'nf=',len(t['fields']),[(hex(f['off']),f['type'],f['name']) for f in t['fields']])
# find old exact closures
for i,t in old.items():
    nm=t['name']
    if nm.endswith('<>c__DisplayClass46_0') and ('LootNodeLoot' in nm or 'RandomLoot' in nm):
        print('OLD',nm,[(hex(f['off']),f['type'],f['name']) for f in t['fields']])
    if nm.endswith('<>c__DisplayClass5_0`1') and 'SerializeReferences' in nm:
        print('OLD',nm,[(hex(f['off']),f['type'],f['name']) for f in t['fields']])
for i,t in old.items():
    nm=t['name'].split('.')[-1]
    if nm in ('LootNodeLootDescriptions','LootObjectItemDescriptions') and '<>c__DisplayClass3_0' in t['name']:
        print('OLD3',t['name'],'nf=',len(t['fields']),[(hex(f['off']),f['type'],f['name']) for f in t['fields'][:6]])