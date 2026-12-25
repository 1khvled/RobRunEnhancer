import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def find(d,nm):
    for i,t in d.items():
        if t['name'].split('.')[-1]==nm: return t
    return None
for nm in ['BattleCameraModel','CharacterHideObjectStateModel','BattleCharacterStateModel']:
    t=find(old,nm)
    print('OLD',nm,'base=',t.get('base'),'ifaces=',t.get('ifaces'),[(hex(f['off']),f['type'][:44],f['name']) for f in t['fields']])
for nm in ['svj','svb','svs','sqd','nuw','vwi']:
    t=find(new,nm)
    if t: print('NEW',nm,'base=',t.get('base'),'nf=',len(t['fields']),[(hex(f['off']),f['type'][:44],f['name']) for f in t['fields'][:12]])
    else: print('NEW',nm,'MISS')