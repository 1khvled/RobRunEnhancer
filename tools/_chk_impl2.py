import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
print('OLD EquipItemModel ifaces', [t for t in old.values() if t['name'].split('.')[-1]=='EquipItemModel'][0].get('ifaces'))
for d,lbl,tok in [(new,'NEW','nkf')]:
    for i,t in d.items():
        ifs=[str(x) for x in (t.get('ifaces') or [])]
        if tok in ifs or t.get('base')==tok:
            print(lbl,t['name'],'base=',t.get('base'),'ifaces=',ifs[:3],'fields=',[(hex(f['off']),f['type'][:44],f['name']) for f in t['fields'][:8]])
# also ney implementers
for i,t in new.items():
    ifs=[str(x) for x in (t.get('ifaces') or [])]
    if 'ney' in ifs or t.get('base')=='ney':
        print('NEY',t['name'],'base=',t.get('base'),'fields=',[(hex(f['off']),f['type'][:44],f['name']) for f in t['fields'][:8]])