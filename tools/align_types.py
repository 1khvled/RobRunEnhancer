import pickle, difflib, collections
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types.pkl','rb'))
maxo, maxn = max(old), max(new)
def tok(t):
    if not t: return 'MISSING'
    return f"{len(t['fields'])}:{tuple(f[0] for f in t['fields'])}:{len(t['props'])}"
ol = [tok(old.get(i)) for i in range(maxo+1)]
nl = [tok(new.get(i)) for i in range(maxn+1)]
sm = difflib.SequenceMatcher(None, ol, nl, autojunk=False)
blocks = sm.get_matching_blocks()
print('blocks', len(blocks))
# print blocks with length >= 5 and location relevant
big = [b for b in blocks if b.size >= 3]
print('big blocks', len(big))
# Map old idx to new idx using blocks (prefer the block covering)
o2n = {}
for b in big:
    for k in range(b.size):
        o2n[b.a + k] = b.b + k
targets_idx = {}
for idx,t in old.items():
    nm = t['name'].split('.')[-1]
    if nm in ('AimTargetModel','BattleAimTargetUpdater','BattleCameraModel','BattleCharacterModel','BattleCharacterSlotsModel','BattleCharacterStateModel','BattleEntitiesModel','BattleEntitiesUpdater','BattleEntityIdData','BattleModel','BoolData','BVHTreeData','CarEntityView','CarModel','CharacterHideObjectStateModel','ContainerModel','DoorModel','DoorStateDescription','DoorStateModel','Game','GameModel','HelicopterEntityView','HelicopterModel','HideObjectModel','IntData','InteractPositionModel','LocationHideObjectDescription','LootModel','LootNodeModel','PhysicsData','PhysicsRegularGridData','PhysicsSceneModel','PhysicsShapesData','PhysicsStaticShapesData','PlayerRoleDescription','PositionModel','RandomLootObjectModel','TimeModel','UnityEntry','VehicleLootModel','VehicleSeatData','VehicleSeatsModel','VoiceChatBattleParticipantModel','VoiceChatBattleRoomModel','VoiceChatParticipantsModel','WorldEntitiesModel','WorldModel','BattleCharacterPrivateData','BattleCharacterSlotData','BattleCharacterSlotDescription','BattleCharacterSlotModel','BattleCharacterEntityView','InventoryItemDescription','LocationLootNodeDescription','LootNodeLootDescription','LootObjectItemDescription','RandomLootObjectDescription','CinemachineBrain'):
        targets_idx.setdefault(nm, []).append(idx)
for nm, idxs in sorted(targets_idx.items()):
    for i in idxs:
        j = o2n.get(i)
        print(f"{nm} old#{i} -> new#{j} {new[j]['name'] if j is not None and j in new else '?'}")
# show unmatched targets & surrounding new types
for nm, idxs in sorted(targets_idx.items()):
    for i in idxs:
        if i in o2n: continue
        print('UNMAPPED', nm, i, 'sig', tok(old[i]))
# print blocks around old 5546..5560, 7965, etc
print('--- blocks near 5540..5570 ---')
for b in big:
    if 5500 <= b.a <= 5600: print('old', b.a, '-> new', b.b, 'size', b.size)
print('--- blocks near 7960..7975 ---')
for b in big:
    if 7900 <= b.a <= 8000: print('old', b.a, '-> new', b.b, 'size', b.size)
