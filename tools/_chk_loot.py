import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def find(d,nm):
    for i,t in d.items():
        if t['name'].split('.')[-1]==nm: return t
    return None
def show(d,nm):
    t=find(d,nm)
    if not t: print('MISS',nm); return
    print('==',nm,'base=',t['base'],'nf=',len(t['fields'])); [print('  ',k,hex(f['off']),f['type'][:50],f['name']) for k,f in enumerate(t['fields'][:14])]
for nm in ['RandomLootObjectModel','LootObjectItemDescription','RandomLootObjectDescription','LootNodeModel','LocationLootNodeDescription','LootNodeLootDescription','InventoryItemDescription','BoolData','IntData']: show(old,nm)
for nm in ['nwv','zcv','zcn','nwx','zct','zcm','vee','arw','arc','nfc<e>','nfa<e>','aan<e>','aro<e>','art<e>','ack<e>','acw<e>','aae<e>']:
    for i,t in new.items():
        if t['name'].split('.')[-1]==nm:
            print('NEW',nm,'base=',t['base'],'nf=',len(t['fields']),'f=',[(k,hex(f['off']),f['type'][:34],f['name']) for k,f in enumerate(t['fields'][:10])]); break
    else: print('MISS',nm)