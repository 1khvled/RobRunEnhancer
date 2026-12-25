import pickle, collections
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
def show(tbl,i,nf=30,nm=30):
    t=tbl[i]
    print(f"#{i} {t['name']} {t['kind']} ns={t['ns']!r} f{len(t['fields'])} m{len(t['methods'])} p{len(t['props'])} base={t['base']} ifaces={t['ifaces']}")
    for k,f in enumerate(t['fields'][:nf]): print(f"  F[{k:2}] {hex(f['off'])} {f['type']} {f['name']}{' S' if f['static'] else ''}")
    if len(t['fields'])>nf: print("  ...")
    print("  P:", "; ".join(f"{p['type']} {p['name']}" for p in t['props'][:20]))
    print("  M:", "; ".join(f"{m['ret']} {m['name']}({','.join(m['params'])}){' S' if m['static'] else ''}" for m in t['methods'][:nm]))
print("=== OLD VoiceChatBattleRoomModel"); show(old,7056) if 7056 in old else None
for i,t in old.items():
    if t['name'].split('.')[-1] in ('VoiceChatBattleRoomModel','VoiceChatParticipantsModel','VoiceChatBattleParticipantModel','VoiceChatRoomModel','VoiceChatRoomParticipantModel','VoiceChatParticipantModel'):
        print("OLD IDX",i,t['name']); show(old,i,12,20)
print("\n=== NEW fse 6647"); show(new,6647,20,30)
print("\n=== NEW fwu 6951"); show(new,6951,20,30)
print("\n=== OLD 7828 BattleAimTargetUpdater? already; OLD VoiceChat stuff")
