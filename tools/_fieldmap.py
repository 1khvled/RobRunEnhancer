import pickle, re, collections, os, glob
root = r'C:\Users\Abdelli\Projects\RobRunEnhancer'
old, new = pickle.load(open(root + r'\tools\types2.pkl','rb'))
BT = chr(96)
alias = {
 'UnityEntry':'pkl','Game':'yiu','GameModel':'yim','BattleModel':'fzg','BattleEntitiesModel':'fzy','BattleEntitiesUpdater':'fzc','BattleAimTargetUpdater':'ood','BattleCameraModel':'orq',
 'BattleCharacterModel':'sqq','PlayerBattleModel':'nbc','WorldEntitiesModel':'lgg','WorldModel':'lgf','CarModel':'ssf','HelicopterModel':'nrv','DoorModel':'nhc','ContainerModel':'sip','CrouchModel':'sef','BattleStanceModel':'sya','HideObjectModel':'ncc','LootModel':'nwy','VehicleLootModel':'nim','InteractPositionModel':'nkd','PositionModel':'nqz','TransformModel':'nvf','CharacterTransformModel':'nvp','CharacterReplicatedTransformModel':'svx','InVehicleModel':'ncx','HealthModel':'nrq','WeaponModel':'nef','BattleCharacterData':'xxr','BattleCharacterCommonData':'xxc','BattleCharacterPrivateData':'xxh','BattleCharacterPublicData':'xxg','BattleCharacterSlotData':'xpe','BattleCharacterSlotModel':'sfh','BattleCharacterSlotsModel':'sfg','BattleCharacterStateModel':'sfk','CharacterHideObjectStateModel':'svj','LocationHideObjectDescription':'vzd','VehicleSeatData':'xof','HitBoxesModel':'nct','AimTargetModel':'fir','DoorStateModel':'nhb',
 'BattleCharacterEntityView':'wyf','BattleCharacterSlotDescription':'irf','VehicleSeatsModel':'nio','CarEntityView':'dfc','HelicopterEntityView':'trh','PlayerRoleDescription':'lpd','InventoryItemDescription':'vee','DoorStateDescription':'vno','LootNodeLootDescription':'zcm','LocationLootNodeDescription':'zct','RandomLootObjectModel':'nwv','LootNodeModel':'nwx','LootObjectItemDescription':'zcv','RandomLootObjectDescription':'zcn','TimeModel':'pzt','PhysicsSceneModel':'nbg','PhysicsData':'lup','PhysicsRegularGridData':'luc','PhysicsShapesData':'lot','PhysicsStaticShapesData':'ljj','BVHTreeData':'lhd','BattleEntityIdData':'xpz','BoolData':'arw','IntData':'arc','VoiceChatBattleRoomModel':'fwu','VoiceChatParticipantsModel':'mas','VoiceChatBattleParticipantModel':'fww','VoiceChatRoomModel':'maf','VoiceChatRoomParticipantModel':'maj',
 'Enum'+BT+'1':'acw'+BT+'1','ReferenceData'+BT+'1':'aae'+BT+'1','ReferenceMapData'+BT+'2':'arj'+BT+'2','PrimitiveModel'+BT+'1':'nfa'+BT+'1',
}
old_by = collections.defaultdict(list); new_by = collections.defaultdict(list)
for i,t in old.items(): old_by[t['name'].split('.')[-1]].append((i,t))
for i,t in new.items(): new_by[t['name'].split('.')[-1]].append((i,t))
def split_generic(s):
    if '<' not in s: return s, []
    head = s[:s.index('<')]; rest = s[s.index('<')+1:]
    if rest.endswith('>'): rest = rest[:-1]
    parts=[]; depth=0; cur=''
    for ch in rest:
        if ch in '<([': depth+=1
        elif ch in '>)]': depth-=1
        if ch==',' and depth==0: parts.append(cur.strip()); cur=''
        else: cur+=ch
    if cur.strip(): parts.append(cur.strip())
    return head, parts
def map_type(t, seen=None):
    t=t.strip()
    if t.endswith('[]'): return map_type(t[:-2], seen) + '[]'
    head, args = split_generic(t)
    if args:
        return map_type(head, seen) + '<' + ', '.join(map_type(a, seen) for a in args) + '>'
    if t in alias: return alias[t]
    return t
src = root + r'\vendor\RobRunExternal\src\overlay'
macros=[]
for fn in ('robrun_offsets.h','robrun_sdk_offsets.h'):
    txt=open(os.path.join(src,fn),encoding='utf-8').read()
    for m in re.finditer(r'#define\s+(RR_(?:OFF|SF)_[A-Z0-9_]+)\s+(0x[0-9A-Fa-f]+)u\s*/\*\s*(.*?)\s*\*/', txt):
        macros.append((m.group(1),int(m.group(2),16),m.group(3)))
used=set()
for fn in glob.glob(src+r'\*.c'):
    txt=open(fn,encoding='utf-8',errors='replace').read()
    used |= set(re.findall(r'\bRR_(?:OFF|SF)_[A-Z0-9_]+\b', txt))
bycls=collections.defaultdict(list)
for nm,val,com in macros:
    if nm not in used: continue
    parts=com.split('.'); cls=parts[-2]; fld=parts[-1]
    bycls[cls].append((nm,val,fld))
def get_cls(tbl_by, name):
    r=tbl_by.get(name,[])
    return r[0] if r else (None,None)
for cls in sorted(bycls):
    oi,ot=get_cls(old_by, cls)
    if not ot: print('### MISSING OLD', cls); continue
    an=alias.get(cls)
    ni,nt=get_cls(new_by, an) if an else (None,None)
    print('\n### %s (old#%s f%d) -> %s (%s)'%(cls,oi,len(ot['fields']),an, ('#%s f%d'%(ni,len(nt['fields']))) if nt else 'NO ALIAS'))
    for nm,val,fld in bycls[cls]:
        of=None; oidx=None
        for k,f in enumerate(ot['fields']):
            if f['name']==fld or f['name']=='<'+fld+'>k__BackingField': of=f; oidx=k; break
        if not of: print('  %-30s old=%-6s %-24s OLDFIELD NOT FOUND'%(nm,hex(val),fld)); continue
        exp=map_type(of['type'])
        line='  %-30s old=%-6s idx=%-3d %-30s exp_new_type=%-28s'%(nm,hex(val),oidx,of['type'],exp)
        if not nt: print(line); continue
        cands=[(k,f) for k,f in enumerate(nt['fields']) if f['type']==exp]
        if len(cands)==1:
            k,f=cands[0]; print(line+' UNIQUE -> new idx=%-3d off=0x%x name=%s'%(k,f['off'],f['name']))
        elif len(cands)==0:
            print(line+' NO CANDIDATE (types present: %s)'%sorted(set(f['type'] for f in nt['fields'])))
        else:
            # check same index/offset
            same = [ (k,f) for k,f in cands if k==oidx ]
            print(line+' %d CANDS %s%s'%(len(cands), [(k,hex(f['off'])) for k,f in cands], (' [sameidx off=0x%x]'%same[0][1]['off']) if same else ''))