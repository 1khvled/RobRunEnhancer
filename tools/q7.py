import pickle,sys
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
for tbl,lbl in [(old,'OLD'),(new,'NEW')]:
    for i,t in tbl.items():
        if t['name'] in ('WorldEntitiesModel','InventoryModels','lgg','nsw','nbc','mwt','zbp'):
            print(lbl,i,t['name'],t['kind'],'base',t['base'],'fields',len(t['fields']),'props',len(t['props']),'methods',len(t['methods']))
# print old WorldEntitiesModel and new lgg first 20 fields
for tbl,nm in [(old,'WorldEntitiesModel'),(new,'lgg'),(old,'BattleEntitiesModel'),(new,'fzy')]:
    for i,t in tbl.items():
        if t['name']==nm:
            print('---',nm,i,'first 20')
            for k,f in enumerate(t['fields'][:22]): print('  f%d +0x%x %s %s'%(k,f['off'],f['type'],f['name']))
            print('  props:',[(p.get('type'),p.get('name')) for p in t['props'][:20]])
