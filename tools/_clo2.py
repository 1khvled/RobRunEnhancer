import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
for nm in ['<>c__DisplayClass3_0','<>c__DisplayClass46_0']:
    for d,tag in [(old,'OLD'),(new,'NEW')]:
        hits=[(i,t) for i,t in d.items() if t['name'].split('.')[-1]==nm]
        print(tag,nm,len(hits))
        for i,t in hits[:40]:
            fs=[(hex(f['off']),f['type'],f['name']) for f in t['fields']]
            if any('Inventory' in x[1] or 'Loot' in x[1] or 'Func' in x[1] for x in fs): print('  ',i,t['name'],fs[:6])