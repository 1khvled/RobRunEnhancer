import pickle, collections
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types.pkl','rb'))
out = open(root + r'\recon\insp2.txt','w',encoding='utf-8')
def P(*a): print(*a, file=out)
def show(tbl, i, maxf=60, maxm=30):
    t = tbl.get(i)
    if not t: P(f"  #{i} MISSING"); return
    P(f"#{i} {t['name']} ns={t['ns']} kind={t['kind']} hdr={t['header'][:90]} base={t.get('base')}")
    P("   fields: " + "; ".join(f"{hex(f[0])}:{f[1]} {f[2]}" for f in t['fields'][:maxf]))
    if len(t['fields']) > maxf: P(f"   ...({len(t['fields'])} fields)")
    P("   props:  " + str(t['props'][:30]))
    P("   methods:" + str([(m[0], m[1]) for m in t['methods'][:maxm]]))
    if len(t['methods']) > maxm: P(f"   ...({len(t['methods'])} methods)")
byold = collections.defaultdict(list)
for i,t in old.items(): byold[t['name'].split('.')[-1]].append(i)
def findold(nm):
    for i in byold.get(nm, []): show(old, i)
P("=== OLD anchor classes ===")
for nm in ["BattleEntitiesModel","AimTargetModel","BattleAimTargetUpdater","BattleCameraModel","BattleEntitiesUpdater","BattleModel","Game","GameModel","UnityEntry","VoiceChatBattleParticipantModel","VoiceChatBattleRoomModel","WorldEntitiesModel","BattleCharacterSlotsModel","VoiceChatRoomModel","VoiceChatRoomParticipantModel","IntData","BoolData"]:
    P(f"--- old {nm}: {byold.get(nm)}")
    for i in byold.get(nm, []): show(old, i)
P("\n=== new classes by name ===")
newbyname = {t['name']: i for i,t in new.items()}
for nm in ["fzg","fzc","fir","orq","qfa","fzy","yim","ood","mas","dfc","wyf","trh","pzt"]:
    i = newbyname.get(nm)
    P(f"--- new {nm} = #{i}")
    if i is not None: show(new, i)
out.close()
