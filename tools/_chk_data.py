import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def find(d,nm):
    for i,t in d.items():
        if t['name'].split('.')[-1]==nm: return t
    return None
def show(d,nm,lim=12):
    t=find(d,nm)
    if not t: print('MISS',nm); return
    print('==',nm,'base=',t['base'],'nf=',len(t['fields'])); [print('  ',k,hex(f['off']),f['type'][:44],f['name']) for k,f in enumerate(t['fields'][:lim])]
show(old,'CommonData',12); show(new,'xxc',12)
show(old,'PrivateData',8); show(new,'xxh',8)
show(old,'PublicData',12); show(new,'xxg',12)
show(old,'WeaponModel',6); show(new,'nef',6)
# BattleCharacterData old/new
show(old,'BattleCharacterData',8); show(new,'xxr',8)
# old IInventoryItemModel / what implements
for i,t in old.items():
    if t['name'].split('.')[-1] in ('IInventoryItemModel',): print('OLD IFACE',t['name'],t['kind'],t['fields'])
for nm in ['xlq','xlt','xlz']: pass