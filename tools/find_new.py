import pickle, re
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types.pkl','rb'))
def decl(t): return t['header']
def fieldtypes(t): return [(hex(f[0]), f[3]) for f in t['fields']]
print('=== find GameModel: new classes f20 p20 with field 0x10 type fzg ===')
for i,t in new.items():
    for f in t['fields']:
        if f[0]==0x10 and f[1]=='fzg':
            print(i, t['name'], 'f',len(t['fields']),'m',len(t['methods']),'p',len(t['props']), 'header', t['header'])
print('=== find BattleEntitiesModel: field 0x60 type lgg AND field 0x18 type nbc ===')
for i,t in new.items():
    fmap={f[0]:f[1] for f in t['fields']}
    if fmap.get(0x60)=='lgg' and fmap.get(0x18)=='nbc':
        print(i, t['name'], 'f',len(t['fields']),'m',len(t['methods']),'p',len(t['props']), t['header'])
        for f in t['fields']: print('   ', hex(f[0]), f[1], f[2], '|', f[3])
print('=== find classes with field type fzg at 0x70 (BattleEntitiesUpdater?) ===')
for i,t in new.items():
    for f in t['fields']:
        if f[0]==0x70 and f[1]=='fzg':
            print(i, t['name'], 'f',len(t['fields']),'m',len(t['methods']),'p',len(t['props']), t['header'])
print('=== find BattleAimTargetUpdater: field type CinemachineBrain at 0x48 and fir at 0x28 ===')
for i,t in new.items():
    fmap={f[0]:f[1] for f in t['fields']}
    if fmap.get(0x48)=='CinemachineBrain' or (fmap.get(0x28)=='fir' and fmap.get(0x30) not in (None,'int')):
        if fmap.get(0x48)=='CinemachineBrain' or fmap.get(0x48)=='CinemachineBrain':
            print(i, t['name'], 'f',len(t['fields']),'m',len(t['methods']),'p',len(t['props']), t['header'])
print('=== all new classes with a CinemachineBrain field ===')
for i,t in new.items():
    for f in t['fields']:
        if f[1]=='CinemachineBrain' and len(t['fields'])<=15 and len(t['props'])==0:
            print(i, t['name'], 'f',len(t['fields']),'m',len(t['methods']),'p',len(t['props']), 'off',hex(f[0]))
print('=== find VoiceChatBattleParticipantModel: field 0x38 type irf ===')
for i,t in new.items():
    fmap={f[0]:f[1] for f in t['fields']}
    if fmap.get(0x38)=='irf':
        print(i, t['name'], 'f',len(t['fields']),'m',len(t['methods']),'p',len(t['props']), t['header'])
print('=== find VoiceChatBattleRoomModel: field 0x38 type mas ===')
for i,t in new.items():
    for f in t['fields']:
        if f[0]==0x38 and f[1]=='mas':
            print(i, t['name'], 'f',len(t['fields']),'m',len(t['methods']),'p',len(t['props']), t['header'])
print('=== old VoiceChatRoomModel / VoiceChatRoomParticipantModel ===')
for i,t in old.items():
    if t['name'] in ('VoiceChatRoomModel','VoiceChatRoomParticipantModel'):
        print(i, t['name'], t['header']); 
        for f in t['fields']: print('   ', hex(f[0]), f[1], f[2], '|', f[3])
print('=== new classes 36250..36295 (Kefir.Framework.Value image?) ===')
for i in range(36250, 36296):
    t=new.get(i)
    if t: print(i, t['name'], 'f',len(t['fields']),'m',len(t['methods']),'p',len(t['props']), t['header'][:90])
