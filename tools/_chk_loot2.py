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
    print('==',nm,'base=',t.get('base'),'nf=',len(t['fields']))
    for f in t['fields']: print('  ',hex(f['off']),f['type'][:55],f['name'])
for d,lbl,nms in [
 (old,'OLD',['RandomLootObjectModel','RandomLootObjectDescription','LootNodeModel','LootNodeLootDescription','LocationLootNodeDescription','LootObjectItemDescription','InventoryItemDescription']),
 (new,'NEW',['nwv','zcn','nwx','zcm','zct','zcv','vee','nfa<e>','iy`1','zcd','ipa']),
]:
    for nm in nms: show(d,nm)
print('--- delegate value helper usage?')
print('--- old/new ReferenceData/prim classes')
for d,lbl,nms in [(old,'OLD',['ReferenceData`1','PrimitiveModel`1','BoolData','IPrimitiveData`1','IPrimitiveModel`1']),(new,'NEW',['aae`1','nfa`1','arw','ard`1','nfc`1'])]:
    for nm in nms: show(d,nm)
# find creators of zcm/zct code? skip