import pickle, collections
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types.pkl','rb'))
targets = """AimTargetModel BattleAimTargetUpdater BattleCameraModel BattleCharacterEntityView BattleCharacterModel BattleCharacterPrivateData BattleCharacterSlotData BattleCharacterSlotDescription BattleCharacterSlotModel BattleCharacterSlotsModel BattleCharacterStateModel BattleEntitiesModel BattleEntitiesUpdater BattleEntityIdData BattleModel BoolData BVHTreeData CarEntityView CarModel CharacterHideObjectStateModel CinemachineBrain ContainerModel DoorModel DoorStateDescription DoorStateModel Game GameModel HelicopterEntityView HelicopterModel HideObjectModel IntData InteractPositionModel InventoryItemDescription LocationHideObjectDescription LocationLootNodeDescription LootModel LootNodeLootDescription LootNodeModel LootObjectItemDescription PhysicsData PhysicsLinkedListData PhysicsLinkedListLinksData PhysicsRegularGridData PhysicsSceneModel PhysicsShapeLinkedListData PhysicsShapesData PhysicsStaticShapesData PlayerRoleDescription PositionModel RandomLootObjectDescription RandomLootObjectModel TimeModel UnityEntry VehicleLootModel VehicleSeatData VehicleSeatsModel VoiceChatBattleParticipantModel VoiceChatBattleRoomModel VoiceChatParticipantsModel WorldEntitiesModel WorldModel""".split()
by_old = collections.defaultdict(list)
for idx,t in old.items():
    by_old[t['name'].split('.')[-1]].append(t)
by_sig = collections.defaultdict(list)
for idx,t in new.items():
    offs = tuple(f[0] for f in t['fields'])
    by_sig[(len(offs), offs)].append(t)
for tg in targets:
    olist = by_old.get(tg, [])
    if not olist:
        print(f'## {tg}: OLD NOT PARSED'); continue
    for o in olist:
        offs = tuple(f[0] for f in o['fields'])
        cands = by_sig.get((len(offs), offs), [])
        # also name match in new
        nm = [t for t in new.values() if t['name'].split('.')[-1] == tg]
        out = [f"old#{o['idx']} f{len(o['fields'])} m{len(o['methods'])} p{len(o['props'])}"]
        if nm: out.append('NAME:' + ','.join(f"{t['idx']}:{t['name']}" for t in nm[:3]))
        # filter candidates by prop count when unique
        if len(cands) <= 12:
            out.append('SIG:' + ','.join(f"{t['idx']}:{t['name']}[m{len(t['methods'])} p{len(t['props'])}]" for t in cands))
        else:
            pc = [t for t in cands if len(t['props']) == len(o['props'])]
            out.append(f'SIGMANY({len(cands)}) propmatch={len(pc)}:' + ','.join(f"{t['idx']}:{t['name']}[m{len(t['methods'])} p{len(t['props'])}]" for t in pc[:12]))
        print(f'## {tg}: ' + ' | '.join(out))
