import pickle
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types.pkl','rb'))
name2new = {}
for i,t in new.items(): name2new.setdefault(t['name'], []).append(i)
def findnew(name):
    for i,t in new.items():
        if t['name']==name: return i
    return None
fzg = findnew('fzg'); print('fzg', fzg)
fir = findnew('fir'); print('fir', fir)
print('=== NEW fir (AimTargetModel?) fields/props/methods ===')
t=new[fir]; 
for f in t['fields']: print(' ', hex(f[0]), f[1], f[2], '|', f[3])
print(' props', t['props'])
for r,mn,ps,raw in t['methods']: print('  method', r, mn, ps)
print('=== NEW fzc (BattleEntitiesUpdater?) selected fields ===')
t=new[6564]
for f in t['fields']:
    if f[0] in (0x18,0x70,0x110,0x118,0x120): print(' ', hex(f[0]), f[1], f[2], '|', f[3])
print('=== search new classes referencing lgg / nbc / CinemachineBrain / mas ===')
for needle, label in [('lgg','WorldEntitiesModel'), ('nbc','PlayerBattleModel'), ('CinemachineBrain','CinemachineBrain'), ('mas','VoiceChatParticipantsModel')]:
    print('---', label, needle)
    cnt=0
    for i,t in new.items():
        hits=[f for f in t['fields'] if f[1]==needle]
        if hits:
            print(' ', i, t['name'], 'f',len(t['fields']),'p',len(t['props']), 'fields:', [(hex(f[0]),f[2]) for f in hits][:6])
            cnt+=1
            if cnt>=25: break
