import pickle,sys,re
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
alias={
 'UnityEntry':'pkl','Game':'yiu','GameModel':'yim','BattleModel':'fzg','BattleEntitiesModel':'fzy','BattleEntitiesUpdater':'fzc','BattleAimTargetUpdater':'ood','BattleCameraModel':'orq',
 'BattleCharacterModel':'sqq','PlayerBattleModel':'nbc','WorldEntitiesModel':'lgg','WorldModel':'lgf','CarModel':'ssf','HelicopterModel':'nrv','DoorModel':'nhc','ContainerModel':'sip','CrouchModel':'sef','BattleStanceModel':'sya','HideObjectModel':'ncc','LootModel':'nwy','VehicleLootModel':'nim','InteractPositionModel':'nkd','PositionModel':'nqz','TransformModel':'nvf','CharacterTransformModel':'nvp','CharacterReplicatedTransformModel':'svx','InVehicleModel':'ncx','HealthModel':'nrq','WeaponModel':'nef','BattleCharacterData':'xxr','BattleCharacterCommonData':'xxc','BattleCharacterPrivateData':'xxh','BattleCharacterPublicData':'xxg','BattleCharacterSlotData':'xpe','BattleCharacterSlotModel':'sfh','BattleCharacterSlotsModel':'sfg','BattleCharacterStateModel':'sfk','CharacterHideObjectStateModel':'svj','LocationHideObjectDescription':'vzd','VehicleSeatData':'xof','HitBoxesModel':'nct','AimTargetModel':'fir','DoorStateModel':'nhb'
}
def findone(tbl,nm):
    rs=[(i,t) for i,t in tbl.items() if t['name']==nm or t['name'].split('.')[-1]==nm]
    return rs[0] if rs else (None,None)
only=sys.argv[1:]
for onm,nnm in alias.items():
    if only and onm not in only: continue
    oi,ot=findone(old,onm); ni,nt=findone(new,nnm)
    if not ot or not nt: print('MISSING',onm,nnm); continue
    om=[]; 
    for k,of in enumerate(ot['fields']):
        nf=nt['fields'][k] if k<len(nt['fields']) else None
        if not nf or nf['off']!=of['off']:
            om.append(f"f{k} old+0x{of['off']:x} {of['name']} ({of['type']}) -> " + (f"new+0x{nf['off']:x} {nf['name']} ({nf['type']})" if nf else 'MISSING'))
    print(f"## {onm}->{nnm} old f{len(ot['fields'])} m{len(ot['methods'])} p{len(ot['props'])} new f{len(nt['fields'])} m{len(nt['methods'])} p{len(nt['props'])} base {ot['base']}->{nt['base']} diffs={len(om)}")
    for l in om: print('   ',l)
    if not om and len(ot['fields'])==len(nt['fields']): print('    all offsets match')
