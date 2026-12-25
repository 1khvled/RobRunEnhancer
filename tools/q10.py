import re,pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
for tbl,lbl in [(old,'OLD'),(new,'NEW')]:
    for nm in ['EntitiesParamsModel','SecurityAlarmModel','LocationSecurityAlarmDescription','WorldSettingsOverrideModel','PhysicsBodiesModel','PlayerBattleModel','InventoryModels','SettlementModel','LocationDescriptionEntitiesModel']:
        found=False
        for i,t in tbl.items():
            if t['name']==nm or t['name'].split('.')[-1]==nm:
                print(lbl,i,t['name'],t['kind'],'base',t['base'],'f',len(t['fields']),'m',len(t['methods'])); found=True
        if not found: print(lbl,'MISSING',nm)
