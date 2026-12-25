import pickle
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def find(d,nm):
    for i,t in d.items():
        if t['name'].split('.')[-1]==nm: return i,t
    return None,None
for nm in ['wyx','wde','nwi','nhb','dfc','trh']:
    i,t=find(new,nm); print('NEW',nm,i,'base=',t['base'] if t else None,'nf=',len(t['fields']) if t else 0)
    if t:
        for k,f in enumerate(t['fields'][:12]): print('   %2d %-6s %-40s %s' % (k,hex(f['off']),f['type'][:40],f['name']))
print('--- OLD head/torso view classes:')
for nm in ['CharacterHeadManualControlView','CharacterTorsoDeformationView','BattleCharacterEntityView','CarEntityView','HelicopterEntityView']:
    i,t=find(old,nm); print('OLD',nm,i,'base=',t['base'] if t else None,'nf=',len(t['fields']) if t else 0)
    if t:
        for k,f in enumerate(t['fields'][:10]): print('   %2d %-6s %-40s %s' % (k,hex(f['off']),f['type'][:40],f['name']))
print('--- NEW classes whose field type list matches old CharacterHeadManualControlView/TorsoDeformation: need old fields first')
print('--- OLD nwi/nhb:')
for nm in ['LootObjectModel','DoorStateModel']:
    i,t=find(old,nm); print('OLD',nm,i,'f=',[(hex(f['off']),f['type'][:36],f['name']) for f in t['fields'][:6]])