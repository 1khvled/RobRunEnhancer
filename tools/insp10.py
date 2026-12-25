import pickle, collections
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types2.pkl','rb'))
new_by = {t['name']: i for i,t in new.items()}
old_by = collections.defaultdict(list)
for i,t in old.items(): old_by[t['name'].split('.')[-1]].append(i)
def show(tbl, i, nm=None):
    t = tbl.get(i)
    if not t: print(f"  #{i} MISSING"); return
    print(f"{'OLD' if tbl is old else 'NEW'} #{i} {t['name']} ns={t['ns']!r} kind={t['kind']} f{len(t['fields'])} m{len(t['methods'])} p{len(t['props'])} base={t['base']!r} ifaces={t['ifaces']}")
    print("   F:", "; ".join(f"{hex(f['off'])}:{f['type']} {f['name']}{' S' if f['static'] else ''}" for f in t['fields'][:24]))
    if len(t['fields'])>24: print("      ...total", len(t['fields']))
    print("   M:", "; ".join(f"{m['ret']} {m['name']}({','.join(m['params'])}){' S' if m['static'] else ''}" for m in t['methods'][:20]))
for nm in ['fir','fse','fwu','pkl','owf','fzc','ood','sfg','bmd','nct','pzt','nyz']:
    show(new, new_by.get(nm))
    print()
print("======== OLD ========")
for nm in ['AimTargetModel','UnityEntry','Game','GameModel','BattleCameraModel','BattleEntitiesUpdater','VoiceChatBattleRoomModel','VoiceChatBattleParticipantModel','VoiceChatRoomModel','VoiceChatRoomParticipantModel','VoiceChatParticipantsModel','HitBoxesModel','TimeModel','RaycastModel']:
    for i in old_by[nm]:
        show(old,i)
        print()
