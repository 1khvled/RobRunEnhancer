import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def find(d,nm):
    for i,t in d.items():
        if t['name'].split('.')[-1]==nm: return i,t
    return None,None
for nm in ['ozj','ppi','nww','zbp','bvp','tzn','nsw','tqf','lgp','tbt','zrp','zjx','llh','wwo','zbp']:
    i,t=find(new,nm); print('NEW',nm,i,'base=',t['base'] if t else None,'f=',[(hex(f['off']),f['type'][:34],f['name']) for f in (t['fields'][:6] if t else [])])
print('--- OLD ClientCharacterSlotsModel / BattleCharacterSlotsModel:')
for nm in ['ClientCharacterSlotsModel','BattleCharacterSlotsModel']:
    i,t=find(old,nm); print('OLD',nm,i,'base=',t['base'] if t else None,'nf=',len(t['fields']) if t else 0,'f=',[(hex(f['off']),f['type'][:40],f['name']) for f in (t['fields'][:8] if t else [])])
print('--- NEW fzc all:')
i,t=find(new,'fzc'); [print('  ',k,hex(f['off']),f['type'][:46],f['name']) for k,f in enumerate(t['fields'])]
print('--- OLD BattleModel fields 0x30-0x50,0x490-0x4b0,0x530-0x560,0x630-0x660,0x240-0x250,0x350-0x360,0x4c0-0x4e0,0x510-0x520:')
i,t=find(old,'BattleModel')
for f in t['fields']:
    if f['off'] in (0x38,0x4a0,0x540,0x630,0x248,0x358,0x4d0,0x518) or f['name'] in ('Time','PlayerBattleModel','BattleEntitiesModel','VoiceChatBattleRoomModel','BattleCharacterSlotsModel','WorldEntitiesModel','BattleCameraModel'):
        print('  old',hex(f['off']),f['type'][:44],f['name'])
print('--- NEW fzg fields matching key types/offsets:')
i,t=find(new,'fzg')
for f in t['fields']:
    if f['off'] in (0x180,0x198,0x248,0x358,0x4a0,0x4d0,0x518,0x540,0x650): print('  new',hex(f['off']),f['type'][:44],f['name'])