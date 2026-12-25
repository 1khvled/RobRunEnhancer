import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
for d,tag,names in [(old,'OLD',['LootNodeLootDescriptions','LocationLootNodeDescription','LootObjectItemDescriptions']),]:
    for i,t in d.items():
        if any(t['name'].split('.')[-1]==n or t['name']==n for n in names): print(tag,i,t['name'],t['kind'],'f',len(t['fields']))
print('NEW candidates with single field at 0x10 type vee:')
for i,t in new.items():
    fs=t['fields']
    if len(fs)==1 and fs[0]['off']==0x10 and fs[0]['type']=='vee': print(' ',i,t['name'],t['kind'],t['base'])
print('NEW types containing zcm/zcu/vee closure-like:')
for i,t in new.items():
    fs=t['fields']
    if len(fs)<=5 and any(f['off']==0x10 and f['type'] in ('vee','zcm','zcu','zcv') for f in fs) and len(fs)>0:
        print(' ',i,t['name'],'f=',[(hex(f['off']),f['type'],f['name']) for f in fs])