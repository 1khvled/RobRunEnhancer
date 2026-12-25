import pickle
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types2.pkl','rb'))
o=old[5556]; n=new[6568]
print('old BattleModel fields with TimeModel/BattleEntities/Camera/Aim/Slots/Voice:')
for k,f in enumerate(o['fields']):
    if f['type'] in ('TimeModel','IBattleEntitiesModel','BattleCameraModel','AimTargetModel','BattleCharacterSlotsModel','VoiceChatBattleRoomModel','BattleEntitiesModel'):
        print('  old f%d +0x%x %s %s' % (k,f['off'],f['type'],f['name']))
print('new BattleModel fields with pzt/fxm/qfa/fzy/orq/fir/sfg/fwu:')
for k,f in enumerate(n['fields']):
    if f['type'] in ('pzt','fxm','qfa','fzy','orq','fir','sfg','fwu'):
        print('  new f%d +0x%x %s %s' % (k,f['off'],f['type'],f['name']))
print('--- new classes/interfaces named qfa / check what qfa is')
for i,t in new.items():
    if t['name'].split('.')[-1]=='qfa': print(' qfa:', i, t['kind'], 'f%d m%d p%d base=%r'%(len(t['fields']),len(t['methods']),len(t['props']),t['base']))
print('--- old classes with names similar to qfa? none')
print('--- idx 40..50 old/new fzg')
for k in range(40,51):
    of=o['fields'][k] if k<len(o['fields']) else None
    nf=n['fields'][k] if k<len(n['fields']) else None
    print(' %3d old +0x%-4x %-34s %-38s | new +0x%-4x %-30s %s' % (k, of['off'], of['type'], of['name'], nf['off'], nf['type'], nf['name']))
print('--- lgg old/new first 15 fields')
for k in range(15):
    of=old[3364]['fields'][k]; nf=new[3365]['fields'][k]
    print(' %3d old +0x%-4x %-46s | new +0x%-4x %-44s %s' % (k, of['off'], of['type']+' '+of['name'], nf['off'], nf['type'], nf['name']))
print('--- lgg old/new fields with type containing Container or BattleCharacterModel or 0x3a0')
for k,f in enumerate(old[3364]['fields']):
    if 'ContainerModel' in f['type'] or 'BattleCharacterModel' in f['type']: print(' OLD', k, hex(f['off']), f['type'], f['name'])
for k,f in enumerate(new[3365]['fields']):
    if 'sip' in f['type'] or 'sqq' in f['type'] or f['off']==0x3a0: print(' NEW', k, hex(f['off']), f['type'], f['name'])
print('--- old/new ContainerModel (sip) fields already listed same order: check old ContainerModel 0x20/0x28 names: InteractPositionModel then PositionModel')
print('--- new 9783 fields/methods')
t=new[9783]; print(t['name'], t['kind'], 'f%d m%d p%d base=%r'%(len(t['fields']),len(t['methods']),len(t['props']),t['base']), [(hex(f['off']),f['type'],f['name']) for f in t['fields']])
for m in t['methods']: print('   ', m)