import pickle, collections, re, os
root=r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old,new=pickle.load(open(root+r'\tools\types2.pkl','rb'))
alias={
'UnityEntry':'pkl','Game':'yiu','GameModel':'yim','BattleModel':'fzg','BattleCharacterModel':'sqq',
'BattleCharacterSlotsModel':'sfg','BattleCharacterSlotModel':'sfh','BattleCharacterSlotData':'???',
'BattleCharacterData':'xxr','BattleCharacterCommonData':'xxc','BattleCharacterPrivateData':'xxh','BattleCharacterPublicData':'xxg',
'BattleCharacterStateModel':'sfk','BattleEntitiesModel':'fzy','BattleEntitiesUpdater':'fzc','BattleCameraModel':'orq',
'BattleAimTargetUpdater':'ood','AimTargetModel':'fir','WorldEntitiesModel':'lgg','CharacterTransformModel':'nvp',
'TransformModel':'nvf','CharacterReplicatedTransformModel':'svx','CrouchModel':'sef','BattleStanceModel':'sya',
'WeaponModel':'nef','PlayerBattleModel':'nbc','HealthModel':'nrq','InVehicleModel':'ncx','HideObjectModel':'ncc',
'PositionModel':'nqz','InteractPositionModel':'nkd','ContainerModel':'sip','LootModel':'nwy','VehicleLootModel':'nim',
'DoorModel':'nhc','DoorStateModel':'nhb','VehicleSeatsModel':'nid','VehicleSeatData':'xof','CarModel':'ssf',
'HelicopterModel':'nrv','LocationHideObjectDescription':'vzd','CharacterHideObjectStateModel':'svj',
'VoiceChatBattleRoomModel':'fwu','VoiceChatRoomModel':'maf','VoiceChatParticipantsModel':'mas','VoiceChatRoomParticipantModel':'maj',
'VoiceChatBattleParticipantModel':'fww','HitBoxesModel':'nct'}
new_by=collections.defaultdict(list)
for i,t in new.items(): new_by[t['name']].append(i)
old_by=collections.defaultdict(list)
for i,t in old.items(): old_by[t['name'].split('.')[-1]].append(i)
# macros
src=root+r'\vendor\RobRunExternal\src\overlay'
macros=[]
for fn in ('robrun_offsets.h','robrun_sdk_offsets.h'):
    txt=open(os.path.join(src,fn),encoding='utf-8').read()
    for m in re.finditer(r'#define\s+(RR_(?:OFF|SF)_[A-Z0-9_]+)\s+(0x[0-9A-Fa-f]+)u\s*/\*\s*(.*?)\s*\*/', txt):
        macros.append((m.group(1),int(m.group(2),16),m.group(3)))
bycls=collections.defaultdict(list)
for nm,val,com in macros:
    parts=com.split('.')
    cls=parts[-2] if len(parts)>=2 else parts[-1]
    fld=parts[-1]
    bycls[cls].append((nm,val,fld))
for cls in sorted(bycls):
    ois=old_by.get(cls,[])
    if not ois:
        print('\n###',cls,'NOT FOUND in old'); continue
    oi=ois[0]; ot=old[oi]
    an=alias.get(cls); nids=new_by.get(an,[]) if an and an!='???' else []
    nt=new[nids[0]] if nids else None
    print('\n### %s old#%d %s f%d m%d p%d -> new %s'%(cls,oi,ot['name'],len(ot['fields']),len(ot['methods']),len(ot['props']), ('#%d %s f%d m%d p%d'%(nids[0],nt['name'],len(nt['fields']),len(nt['methods']),len(nt['props'])) if nt else 'UNKNOWN')))
    for nm,val,fld in bycls[cls]:
        idx=None
        for k,f in enumerate(ot['fields']):
            if f['name']==fld or f['name']=='<'+fld+'>k__BackingField': idx=k; of=f; break
        if idx is None:
            print('  %-30s old=%-6s %-28s NOT FOUND'%(nm,hex(val),fld)); continue
        oo=of['off']; match=(oo==val)
        nf=None
        if nt:
            if idx < len(nt['fields']): nf=nt['fields'][idx]
        nfs=('new[%d] off=%s type=%s name=%s'%(idx,hex(nf['off']),nf['type'],nf['name'])) if nf else 'n/a'
        print('  %-30s old=%-6s%s idx=%-3d %-28s %-22s | %s'%(nm,hex(val),'' if match else '!',idx,of['type'][:28],fld,nfs))
