import pickle,sys
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def show(tbl,name,ids=None):
    for i,t in tbl.items():
        if (ids and i in ids) or (not ids and (t['name']==name or t['name'].split('.')[-1]==name)):
            print(f"#{i} {t['name']} kind={t['kind']} base={t['base']} f{len(t['fields'])} m{len(t['methods'])} p{len(t['props'])}")
            for k,f in enumerate(t['fields']): print(f"  f{k} +0x{f['off']:x} {f['type']} {f['name']}")
            print('  PROPS',[(p['type'],p['name']) for p in t['props']])
print('OLD InventoryModels:'); show(old,'InventoryModels')
print('OLD WorldSettingsOverrideModel:'); show(old,'WorldSettingsOverrideModel')
print('OLD PhysicsBodiesModel:'); show(old,'PhysicsBodiesModel')
print(); print('NEW fxm:'); show(new,'fxm')
print(); print('OLD IBattleEntitiesModel:'); show(old,'IBattleEntitiesModel')
