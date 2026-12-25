import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def find(d,nm):
    for i,t in d.items():
        if t['name'].split('.')[-1]==nm: return t
    return None
for nm in ['WeaponModel','PlayerWeaponModel','EquippedItemModel','BattleCharacterCommonData']:
    t=find(old,nm)
    if t: print('OLD',nm,'fields=',[(hex(f['off']),f['type'][:50],f['name']) for f in t['fields'][:14]])
for nm in ['vgs','vzr','foe','vee']:
    t=find(new,nm)
    if t: print('NEW',nm,'base=',t.get('base'),'fields=',[(hex(f['off']),f['type'][:50],f['name']) for f in t['fields'][:8]])
# old descriptions
for nm in ['CarDescription','HelicopterDescription','InventoryItemDescription']:
    t=find(old,nm)
    if t: print('OLD',nm,'base=',t.get('base'),'fields=',[(hex(f['off']),f['type'][:50],f['name']) for f in t['fields'][:5]])
# new implementers of nkf / ney : search fields/methods impossible; print interfaces with names