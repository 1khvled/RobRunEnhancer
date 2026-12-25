import re, pickle, collections
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types.pkl','rb'))
targets = """AimTargetModel BattleAimTargetUpdater BattleCameraModel BattleCharacterEntityView BattleCharacterModel BattleCharacterPrivateData BattleCharacterSlotData BattleCharacterSlotDescription BattleCharacterSlotModel BattleCharacterSlotsModel BattleCharacterStateModel BattleEntitiesModel BattleEntitiesUpdater BattleEntityIdData BattleModel BoolData BVHTreeData CarEntityView CarModel CharacterHideObjectStateModel CinemachineBrain ContainerModel DoorModel DoorStateDescription DoorStateModel Game GameModel HelicopterEntityView HelicopterModel HideObjectModel IntData InteractPositionModel InventoryItemDescription LocationHideObjectDescription LocationLootNodeDescription LootModel LootNodeLootDescription LootNodeModel LootObjectItemDescription PhysicsData PhysicsLinkedListData PhysicsLinkedListLinksData PhysicsRegularGridData PhysicsSceneModel PhysicsShapeLinkedListData PhysicsShapesData PhysicsStaticShapesData PlayerRoleDescription PositionModel RandomLootObjectDescription RandomLootObjectModel TimeModel UnityEntry VehicleLootModel VehicleSeatData VehicleSeatsModel VoiceChatBattleParticipantModel VoiceChatBattleRoomModel VoiceChatParticipantsModel WorldEntitiesModel WorldModel""".split()
# find old targets by name (exact or suffix after dot for nested)
by_name = {}
for idx,t in old.items():
    nm = t['name'].split('.')[-1]
    by_name.setdefault(nm, []).append(t)
for tg in targets:
    cands = by_name.get(tg, [])
    if len(cands) != 1:
        print('OLD', tg, 'candidates', [(c['idx'], c['name'], c['ns']) for c in cands][:6])
print('--- new identity/name presence ---')
newnames = {}
for idx,t in new.items():
    newnames.setdefault(t['name'].split('.')[-1], []).append(t)
for tg in targets:
    if tg in newnames:
        print('NEW has', tg, [(c['idx'], c['name'], c['ns']) for c in newnames[tg][:4]])
# anchors: param names -> types
paramindex = collections.defaultdict(list)
for idx,t in new.items():
    seen=set()
    for rest,mn,ps,raw in t['methods']:
        for p in ps:
            if len(p) >= 7 and p not in ('cancellationToken','cancelled','instance','parameter'):
                if p not in seen: seen.add(p)
    for p in seen:
        paramindex[p].append(idx)
print('--- anchor test ---')
sample = ['battleCharacterTransformPosition','worldTickData','readyCheckStatus','physicsSceneModel','isLeftShoulderView','battleCharacterConfig']
for s in sample:
    print(s, '->', [(i, new[i]['name'], new[i]['idx']) for i in paramindex.get(s, [])][:10])
