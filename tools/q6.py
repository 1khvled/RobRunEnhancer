import pickle
old,new=pickle.load(open(r'C:\Users\Abdelli\Projects\RobRunEnhancer\tools\types2.pkl','rb'))
for lbl,tbl,nm in [('OLD',old,'BattleCharacterModel'),('NEW',new,'sqq')]:
    for i,t in tbl.items():
        if t['name']==nm:
            print(lbl,i,t['name'],len(t['fields']))
            for k in [5,6,7,9,10,12,28,37,40,42,56,59,61,74]:
                if k<len(t['fields']):
                    f=t['fields'][k]; print('  f%d +0x%x %s %s'%(k,f['off'],f['type'],f['name']))
