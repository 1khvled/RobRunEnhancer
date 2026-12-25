import pickle, re, collections
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types2.pkl','rb'))
def find(tbl, short):
    return [(i,t) for i,t in tbl.items() if t['name'].split('.')[-1]==short]
def show(short_old, short_new):
    o = find(old, short_old); n = find(new, short_new)
    print('='*20, short_old, '->', short_new, 'oldN', [i for i,_ in o], 'newN', [i for i,_ in n])
    if not o or not n: return
    ot=o[0][1]; nt=n[0][1]
    print('OLD %s f%d m%d p%d base=%r' % (ot['name'], len(ot['fields']), len(ot['methods']), len(ot['props']), ot['base']))
    for k,f in enumerate(ot['fields']): print('  O%3d +0x%-4x %-46s %s' % (k, f['off'], f['type'], f['name']))
    print('NEW %s f%d m%d p%d base=%r' % (nt['name'], len(nt['fields']), len(nt['methods']), len(nt['props']), nt['base']))
    for k,f in enumerate(nt['fields']): print('  N%3d +0x%-4x %-46s %s' % (k, f['off'], f['type'], f['name']))
    print('  OLD methods:')
    for m in ot['methods']: print('    ', m)
    print('  NEW methods:')
    for m in nt['methods']: print('    ', m)
    print('  OLD props:', ot['props'])
    print('  NEW props:', nt['props'])
for so, sn in [('BattleCameraModel','orq'), ('BattleAimTargetUpdater','ood')]: show(so, sn)
for so, sn in [('WorldEntitiesModel','lgg'), ('BattleCharacterPrivateData','xxh'), ('BattleCharacterSlotData','xpe'), ('BattleEntitiesModel','fzy'), ('InVehicleModel','ncx'), ('VehicleSeatsModel','nio'), ('ContainerModel','sip')]:
    o=find(old,so); n=find(new,sn)
    print('='*20, so, '->', sn, 'oldN',[i for i,_ in o], 'newN',[i for i,_ in n])
    if not o or not n: continue
    ot=o[0][1]; nt=n[0][1]
    if so=='WorldEntitiesModel':
        for k,f in enumerate(ot['fields'][:15]): print('   O%3d +0x%-4x %-44s %s' % (k,f['off'],f['type'],f['name']))
        for k,f in enumerate(nt['fields'][:15]): print('   N%3d +0x%-4x %-44s %s' % (k,f['off'],f['type'],f['name']))
        for k,f in enumerate(ot['fields']):
            if f['off'] in (0x10,0x18,0x20,0x3a0) or 'ContainerModel' in f['type'] or 'BattleCharacterModel' in f['type']: print('   OLDoff', k, hex(f['off']), f['type'], f['name'])
        for k,f in enumerate(nt['fields']):
            if f['off'] in (0x10,0x18,0x20,0x3a0) or 'sip' in f['type'] or 'sqq' in f['type']: print('   NEWoff', k, hex(f['off']), f['type'], f['name'])
    elif so=='BattleCharacterPrivateData':
        for k,f in enumerate(ot['fields']):
            if f['type']=='IPrimitiveData<int>' or 'Health' in f['name']: print('   OLD cand', k, hex(f['off']), f['type'], f['name'])
        for k,f in enumerate(nt['fields']):
            if f['type']=='ard<int>': print('   NEW ard<int>', k, hex(f['off']), f['name'])
        print('   same offset order?', [f['off'] for f in ot['fields']]==[f['off'] for f in nt['fields']])
        for k in range(min(len(ot['fields']),len(nt['fields']))):
            of=ot['fields'][k]; nf=nt['fields'][k]
            print('    %2d O +0x%-4x %-38s %-24s | N +0x%-4x %-30s %s' % (k,of['off'],of['type'][:38],of['name'][:24],nf['off'],nf['type'],nf['name']))
    elif so=='BattleCharacterSlotData':
        for k,(of,nf) in enumerate(zip(ot['fields'],nt['fields'])):
            print('    %2d O +0x%-4x %-46s %-24s | N +0x%-4x %-30s %s' % (k,of['off'],of['type'],of['name'],nf['off'],nf['type'],nf['name']))
    elif so=='BattleEntitiesModel':
        for k,f in enumerate(ot['fields']):
            if f['off'] in (0x50,0x60,0x80) or 'IEntityModel' in f['type'] or 'ClientCharacterSlotsModel' in f['type']: print('   OLD', k, hex(f['off']), f['type'], f['name'])
        for k,f in enumerate(nt['fields']):
            if 'tzv' in f['type'] or 'ppi' in f['type'] or f['off'] in (0x50,0x60,0x80,0x88,0x20): print('   NEW', k, hex(f['off']), f['type'], f['name'])
    elif so=='InVehicleModel':
        for k,(of,nf) in enumerate(zip(ot['fields'],nt['fields'])):
            print('    %2d O +0x%-4x %-40s %-20s | N +0x%-4x %-30s %s' % (k,of['off'],of['type'],of['name'],nf['off'],nf['type'],nf['name']))
    elif so=='VehicleSeatsModel':
        for k,(of,nf) in enumerate(zip(ot['fields'],nt['fields'])):
            print('    %2d O +0x%-4x %-50s %-20s | N +0x%-4x %-34s %s' % (k,of['off'],of['type'],of['name'],nf['off'],nf['type'],nf['name']))
    elif so=='ContainerModel':
        for k,(of,nf) in enumerate(zip(ot['fields'],nt['fields'])):
            print('    %2d O +0x%-4x %-40s %-20s | N +0x%-4x %-30s %s' % (k,of['off'],of['type'],of['name'],nf['off'],nf['type'],nf['name']))