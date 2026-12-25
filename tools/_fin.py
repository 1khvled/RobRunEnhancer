import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def find(d,nm):
    for i,t in d.items():
        if t['name'].split('.')[-1]==nm: return i,t
    return None,None
pairs=[('LootObjectItemDescription','zcv'),('LootNodeModel','nwx'),('LocationLootNodeDescription','zct'),('LootNodeLootDescription','zcm'),('RandomLootObjectModel','nwv'),('RandomLootObjectDescription','zcn'),('VehicleSeatsModel','nio'),('VehicleSeatData','xof'),('BattleCharacterSlotModel','sfh'),('BattleCharacterSlotDescription','irf'),('Identified','Identified'),('LookDirectionModel','nwq'),('CarDescription','vgs'),('HelicopterDescription','vzr'),('PlayerRoleDescription','lpd'),('BattleCharacterPublicData','xxg')]
for onm,nnm in pairs:
    oi,o=find(old,onm); ni,n=find(new,nnm)
    print('=====',onm,'->',nnm, 'old#',oi,'new#',ni, ('new='+n['name']+' base='+str(n['base'])) if n else 'MISSING')
    if o:
        print(' OLD:',[(hex(f['off']),f['type'][:34],f['name']) for f in o['fields'][:12]])
    if n:
        print(' NEW:',[(hex(f['off']),f['type'][:34],f['name']) for f in n['fields'][:12]])
# find new Identified by base reference of acd
print('--- acd base lookup:', new[35265]['name'], repr(new[35265]['base']))
print('--- new type named Identified?', [(i,t['name'],t['base'],t['fields']) for i,t in new.items() if t['name'].split('.')[-1]=='Identified'][:3])