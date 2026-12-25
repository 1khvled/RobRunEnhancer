import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
for nm in ['zcd','zcs','iph.ipa','ipm.ipu','zcm']:
    for d,tag in [(new,'NEW')]:
        for i,t in d.items():
            if t['name']==nm or t['name'].split('.')[-1]==nm:
                print(tag,nm,i,t['name'],t['kind'],'fields',[(hex(f['off']),f['type'],f['name']) for f in t['fields'][:8]])
print('search NEW pkl names starting with zcm or equal zcc/zcd/zce:',[(i,t['name']) for i,t in new.items() if t['name'].split('.')[-1].startswith('zcm') or t['name'].split('.')[-1] in ('zcd','zcs')])
print('OLD LootNodeLootDescriptions type / index search:')
for i,t in old.items():
    if t['name'].split('.')[-1] in ('LootNodeLootDescriptions','LootObjectItemDescriptions','LootNodeDescriptions'): print(' ',i,t['name'],t['kind'],len(t['fields']),len(t['methods']))
print('NEW pkl has nested names with dot?', [t['name'] for t in list(new.values()) if '.' in t['name'] and t['name'].split('.')[0] in ('zct','zcm','vee')][:20])