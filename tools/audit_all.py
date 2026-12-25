import pickle, sys
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types2.pkl','rb'))
BT = chr(96)
def norm(n):
    b = n.split('.')[-1]
    if '<' in b:
        head = b[:b.index('<')]; rest = b[b.index('<')+1:]
        depth=0; ar=1
        for ch in rest:
            if ch in '<([': depth+=1
            elif ch in '>)]': depth-=1
            elif ch==',' and depth==0: ar+=1
        return head + BT + str(ar)
    return b
oi={}; ni={}
for i,t in old.items(): oi.setdefault(norm(t['name']),[]).append((i,t))
for i,t in new.items(): ni.setdefault(norm(t['name']),[]).append((i,t))
alias = {
 'UnityEntry':'pkl','Game':'yiu','GameModel':'yim','BattleModel':'fzg','BattleEntitiesModel':'fzy','BattleEntitiesUpdater':'fzc','BattleAimTargetUpdater':'ood','BattleCameraModel':'orq',
 'BattleCharacterModel':'sqq','PlayerBattleModel':'nbc','WorldEntitiesModel':'lgg','WorldModel':'lgf','CarModel':'ssf','HelicopterModel':'nrv','DoorModel':'nhc','ContainerModel':'sip','CrouchModel':'sef','BattleStanceModel':'sya','HideObjectModel':'ncc','LootModel':'nwy','VehicleLootModel':'nim','InteractPositionModel':'nkd','PositionModel':'nqz','TransformModel':'nvf','CharacterTransformModel':'nvp','CharacterReplicatedTransformModel':'svx','InVehicleModel':'ncx','HealthModel':'nrq','WeaponModel':'nef','BattleCharacterData':'xxr','BattleCharacterCommonData':'xxc','BattleCharacterPrivateData':'xxh','BattleCharacterPublicData':'xxg','BattleCharacterSlotData':'xpe','BattleCharacterSlotModel':'sfh','BattleCharacterSlotsModel':'sfg','BattleCharacterStateModel':'sfk','CharacterHideObjectStateModel':'svj','LocationHideObjectDescription':'vzd','VehicleSeatData':'xof','HitBoxesModel':'nct','AimTargetModel':'fir','DoorStateModel':'nhb',
 'BattleCharacterEntityView':'wyf','BattleCharacterSlotDescription':'irf','VehicleSeatsModel':'nio','CarEntityView':'dfc','HelicopterEntityView':'trh','PlayerRoleDescription':'lpd','InventoryItemDescription':'vee','DoorStateDescription':'vno','LootNodeLootDescription':'zcm','LocationLootNodeDescription':'zct','RandomLootObjectModel':'nwv','LootNodeModel':'nwx','LootObjectItemDescription':'zcv','RandomLootObjectDescription':'zcn','TimeModel':'pzt','PhysicsSceneModel':'nbg','PhysicsData':'lup','PhysicsRegularGridData':'luc','PhysicsShapesData':'lot','PhysicsStaticShapesData':'ljj','BVHTreeData':'lhd','BattleEntityIdData':'xpz','BoolData':'arw','IntData':'arc','VoiceChatBattleRoomModel':'fwu','VoiceChatParticipantsModel':'mas','VoiceChatBattleParticipantModel':'fww',
 'Enum'+BT+'1':'acw'+BT+'1','ReferenceData'+BT+'1':'aae'+BT+'1','ReferenceMapData'+BT+'2':'arj'+BT+'2','PrimitiveModel'+BT+'1':'nfa'+BT+'1',
}
def normnew(n):
    b = n.split('.')[-1]
    if BT in b: return b
    return norm(n)
for i,t in new.items(): pass
only = sys.argv[1:]
for onm,nnm in alias.items():
    if only and onm not in only: continue
    ors=oi.get(onm,[]); nrs=ni.get(nnm,[]) if BT in nnm else [(i,t) for i,t in new.items() if t['name'].split('.')[-1]==nnm]
    if len(ors)!=1 or len(nrs)!=1:
        print(f'!! {onm}->{nnm} old_matches={len(ors)} {[x[0] for x in ors]} new_matches={len(nrs)} {[x[0] for x in nrs]}')
        continue
    o=ors[0][1]; n=nrs[0][1]
    om=[]
    if o['kind']!=n['kind']: om.append(f"kind {o['kind']}->{n['kind']}")
    if len(o['fields'])!=len(n['fields']): om.append(f"fieldcount {len(o['fields'])}->{len(n['fields'])}")
    for k,of in enumerate(o['fields']):
        nf=n['fields'][k] if k<len(n['fields']) else None
        if not nf: om.append(f"f{k} old+0x{of['off']:x} {of['name']} MISSING")
        elif nf['off']!=of['off']: om.append(f"f{k} old+0x{of['off']:x} {of['name']} {of['type']} -> new+0x{nf['off']:x} {nf['name']} {nf['type']}")
    print(f"{onm}->{nnm} old#{ors[0][0]} new#{nrs[0][0]} {o['kind']} f{len(o['fields'])}->{len(n['fields'])} m{len(o['methods'])}->{len(n['methods'])} p{len(o['props'])}->{len(n['props'])} base={o['base']!r}->{n['base']!r} offdiffs={len(om)}")
    for l in om[:10]: print('   ',l)