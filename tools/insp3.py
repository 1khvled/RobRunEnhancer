import pickle, collections, sys
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types.pkl','rb'))
oldn = collections.defaultdict(list); newn = collections.defaultdict(list)
for i,t in old.items(): oldn[t['name'].split('.')[-1]].append(i); oldn[t['name']].append(i)
for i,t in new.items(): newn[t['name']].append(i)
def desc(tbl, i):
    t = tbl[i]
    return f"#{i} {t['name']} ns='{t['ns']}' f{len(t['fields'])} m{len(t['methods'])} p{len(t['props'])} hdr='{t['header'][:70]}' base='{t.get('base','')[:40]}' offs={[hex(f[0]) for f in t['fields']][:12]} types={[f[1] for f in t['fields']][:8]}"
qold = ["PhysicsSceneModel","PlayerBattleModel","InventoryModels","WorldSettingsOverrideModel","EntitiesParamsModel","SettlementModel","PhysicsBodiesModel","LocationDescriptionEntitiesModel","IEntityModel","PlotModel","WorldEntitiesModel","IReplicationGridLayers","ClientCharacterSlotsModel","VehiclesClientModel","LocationPlotSpotsModel","LocationDescription","SectorDescription","SettlementBonusModel","GlobalModel","TimeModel","DirtyCashModel","PlotGradeDescription","PlayerEntityModel","PlotEntityModel","IBattleEntitiesModel","IUpdater","PlayerRotationInputModel","RaycastModel","HitBoxesModel","AimTargetModel","BattleAimTargetUpdater","WeaponViewDescriptions","CinemachineBrain","Game","GameModel","UnityEntry","VoiceChatBattleParticipantModel","VoiceChatBattleRoomModel","VoiceChatRoomModel","VoiceChatParticipantsModel","WorldModel"]
print("=== OLD lookups ===")
for nm in qold:
    for i in oldn.get(nm, [])[:2]: print(" ", nm, "->", desc(old, i))
qnew = ["zbp","mwt","lgg","ndi","qb","bvp","tzn","nbc","tzv","njv","nsw","pzt","nsh","tqf","ozj","ppi","nww","lgp","tbt","nbg","zrp","zjx","llh","wwo","fxm","fir","orq","qfa","yim","ood","nyz","nct","bmd","tbm"]
print("=== NEW lookups ===")
for nm in qnew:
    for i in newn.get(nm, [])[:2]: print(" ", nm, "->", desc(new, i))
