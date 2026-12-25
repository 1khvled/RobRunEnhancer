import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def find(d,nm):
    for i,t in d.items():
        if t['name'].split('.')[-1]==nm: return i,t
    return None,None
def show(d,nm,showfields=True):
    i,t=find(d,nm)
    if not t: print('MISSING',nm); return
    print('==',nm,i,t['name'],'kind=',t['kind'],'base=',t['base'],'nf=',len(t['fields']))
    if showfields:
        for k,f in enumerate(t['fields'][:14]): print('   %2d %-6s %-44s %s' % (k,hex(f['off']),f['type'][:44],f['name']))
show(old,'IWeaponModel',False); show(old,'WeaponModel'); show(new,'ney',False); show(new,'nef',False)
show(old,'BattleModel',False)
show(old,'BattleEntitiesModel'); show(new,'fxm',False); show(new,'fzy')
show(old,'BattleCharacterStateModel'); show(new,'sfc'); show(new,'sfk')
show(old,'InVehicleModel'); show(old,'BattleCharacterModel')
# find old sqq fields by name matching types
i,t=find(old,'BattleCharacterModel')
for f in t['fields']:
    if any(x in f['type'] for x in ('InVehicleModel','StateModel','BattleStanceModel','PlayerBattleModel','Weapon','Crouch','Transform')) or f['off']>=0x1c0 and f['off']<=0x270:
        print('OLDCHAR',hex(f['off']),f['type'],f['name'])
# new ney kind details
for nm in ['ney','nef','nqe','nvy']:
    i,t=find(new,nm); print('NEW',nm,'kind=',t['kind'] if t else None,'base=',t['base'] if t else None,'nf=',len(t['fields']) if t else None)