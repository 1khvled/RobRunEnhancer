import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def find(d,nm):
    for i,t in d.items():
        if t['name'].split('.')[-1]==nm: return t
    return None
print('OLD BattleEntitiesModel all:')
t=find(old,'BattleEntitiesModel'); [print(' ',k,hex(f['off']),f['type'],f['name']) for k,f in enumerate(t['fields'])]
print('OLD ClientCharacterSlotsModel:'); t=find(old,'ClientCharacterSlotsModel'); print(t['base'],len(t['fields'])); [print(' ',k,hex(f['off']),f['type'],f['name']) for k,f in enumerate(t['fields'][:10])]
print('NEW ppi:'); t=find(new,'ppi'); print(t['base'],len(t['fields'])); [print(' ',k,hex(f['off']),f['type'],f['name']) for k,f in enumerate(t['fields'][:10])]
print('OLD BattleCharacterSlotModel/slots model:')
for nm in ['BattleCharacterSlotModel','BattleCharacterSlotsModel','BattleCharacterSlotData']:
    t=find(old,nm); print(nm,[(hex(f['off']),f['type'],f['name']) for f in t['fields']])
print('OLD BattleEntitiesModel field 0x80 type:', [f for f in find(old,'BattleEntitiesModel')['fields'] if f['off']==0x80])