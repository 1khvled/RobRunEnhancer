import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
for d,lbl in [(old,'OLD'),(new,'NEW')]:
    for i,t in d.items():
        nm=t['name'].split('.')[-1]
        if (lbl=='NEW' and nm in ('zcd','ipa','iy<e>')) or (lbl=='OLD' and nm in ('<>c__DisplayClass46_0','<>c__DisplayClass3_0','<>c__DisplayClass5_0<T>')):
            print(lbl,t['name'],'base=',t.get('base'),'nf=',len(t['fields']),[(hex(f['off']),f['type'],f['name']) for f in t['fields']])
# old RandomLootObjectModel / LootObjectItemDescription closures refs
for nm in ['RandomLootObjectModel','LootNodeModel','LootNodeLootDescription','LocationLootNodeDescription','LootObjectItemDescription']:
    for i,t in old.items():
        if t['name'].split('.')[-1]==nm:
            print('OLD',nm,[(hex(f['off']),f['type'],f['name']) for f in t['fields'][:12]])