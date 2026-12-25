import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def fields(d,idx): return d[idx]['fields']
print('OLD WorldEntitiesModel 0x00-0xc8:')
for k,f in enumerate(fields(old,3364)):
    if f['off']<=0xd0: print(' o%3d %-6s %-55s %s' % (k, hex(f['off']), f['type'][:55], f['name']))
print('NEW WorldEntitiesModel 0x00-0xc8:')
for k,f in enumerate(fields(new,3365)):
    if f['off']<=0xd0: print(' n%3d %-6s %-55s %s' % (k, hex(f['off']), f['type'][:55], f['name']))
print('NEW InventoryItemDescription vee first 12:')
for k,f in enumerate(fields(new,2012)[:12]): print(' n%3d %-6s %-45s %s' % (k, hex(f['off']), f['type'][:45], f['name']))
print('OLD InventoryItemDescription first 12:')
for k,f in enumerate(fields(old,2011)[:12]): print(' o%3d %-6s %-45s %s' % (k, hex(f['off']), f['type'][:45], f['name']))
for nm,oid,nid in [('CarDescription',2666,2667),('HelicopterDescription',2085,2086),('DoorStateDescription',2155,2156),('VehicleSeatsModel',3405,3406),('BattleCharacterPublicData',None,None)]:
    if oid is None: continue
    print('===',nm)
    print(' OLD:'); [print('  o%2d %-6s %-38s %s' % (k,hex(f['off']),f['type'][:38],f['name'])) for k,f in enumerate(fields(old,oid)[:10])]
    print(' NEW:'); [print('  n%2d %-6s %-38s %s' % (k,hex(f['off']),f['type'][:38],f['name'])) for k,f in enumerate(fields(new,nid)[:10])]