/* robrun_sdk_offsets.h - Supplemental managed instance fields for the
 * obfuscated release build (appid 4262460, build 27754565).
 * Class names are translated through rr_runtime_class_name()/u_is().
 */
#ifndef ROBRUN_SDK_OFFSETS_H
#define ROBRUN_SDK_OFFSETS_H

/* WorldEntitiesModel (runtime rlw) */
#define RR_OFF_WEM_CONTAINERS            0x20u  /* _containers */
#define RR_OFF_WEM_DROPPED_LOOT          0x38u  /* _loots */
#define RR_OFF_WEM_VEHICLE_LOOT          0x40u  /* _vehicleLoots */
#define RR_OFF_WEM_DOORS                 0x48u  /* _doors */
#define RR_OFF_WEM_CARS                  0x60u  /* _cars */
#define RR_OFF_WEM_HELICOPTERS           0x68u  /* _helicopters */
#define RR_OFF_WEM_RANDOM_LOOT_OBJECTS   0xA0u  /* _randomLootObjects */
#define RR_OFF_WEM_LOOT_NODES            0xB0u  /* _lootNodes */
#define RR_OFF_WEM_HIDE_OBJECTS          0x1B0u /* _hideObjects */

/* World marker models (layouts unchanged) */
#define RR_OFF_CONTAINER_POS             0x28u  /* ContainerModel.PositionModel */
#define RR_OFF_DOOR_STATE                0x30u  /* DoorModel.State */
#define RR_OFF_DOOR_POS                  0x38u  /* DoorModel.Position */
#define RR_OFF_DOOR_STATE_DATA           0x10u  /* DoorStateModel._state */
#define RR_OFF_DROPPED_LOOT_POS          0x28u  /* LootModel.InteractPositionModel */
#define RR_OFF_VEHICLE_LOOT_POS          0x28u  /* VehicleLootModel.InteractPositionModel */
#define RR_OFF_POS_X                     0x10u  /* PositionModel.X */
#define RR_OFF_POS_Y                     0x14u
#define RR_OFF_POS_Z                     0x18u
#define RR_OFF_INTERACT_POS_X            0x10u  /* InteractPositionModel.X */
#define RR_OFF_INTERACT_POS_Y            0x14u
#define RR_OFF_INTERACT_POS_Z            0x18u

/* BattleCharacterModel (runtime aoy) and data */
#define RR_OFF_LOOK_MODEL                0x70u  /* LookDirectionModel */
#define RR_OFF_CHAR_SKELETON             0x138u /* SkeletonModel */
#define RR_OFF_CHAR_INVEH                0x1D0u /* InVehicleModel */
#define RR_OFF_CHAR_STATE                0x1E8u /* StateModel (runtime sfk) */
#define RR_OFF_COMMON_ITEM_IN_HANDS      0xB8u  /* BattleCharacterCommonData.ItemInHands */
#define RR_OFF_INVEH_ID                  0x10u  /* InVehicleModel._entityId (ard<int> +0x18) */
#define RR_OFF_INVEH_TYPE                0x20u  /* InVehicleModel._vehicleType (ard<desc> +0x18) */
#define RR_OFF_STATE_HIDDEN              0x20u  /* BattleCharacterStateModel._characterHiddenStateModel */
#define RR_OFF_HIDDEN_ID_DATA            0x10u  /* CharacterHideObjectStateModel._hideObjectEntityIdData */

/* Hiding objects */
#define RR_OFF_HIDE_DESC                 0x18u  /* HideObjectModel.Description */
#define RR_OFF_HIDE_DESC_ID              0x20u  /* LocationHideObjectDescription.EntityId */
#define RR_OFF_HIDE_DESC_TYPE            0x28u
#define RR_OFF_HIDE_DESC_POS             0x30u  /* LocationHideObjectDescription.Position */
#define RR_OFF_HIDE_DESC_ROT             0x3Cu
#define RR_OFF_HIDE_DESC_INTERACT        0x4Cu  /* LocationHideObjectDescription.InteractPoint */
#define RR_OFF_HIDE_OCCUPANT             0x10u  /* HideObjectModel._entityId */

/* BattleModel (runtime pen) / BattleEntitiesModel (runtime pct) */
#define RR_OFF_BATTLE_ENTITIES           0x4A0u /* BattleModel.BattleEntitiesModel */
#define RR_OFF_BATTLE_AIM                0x198u /* BattleModel.AimTargetModel */
#define RR_OFF_BATTLE_CAMERA             0x360u /* BattleModel.BattleCameraModel */
#define RR_OFF_BATTLE_TIME               0x4A8u /* BattleModel.TimeModel */
#define RR_OFF_BATTLE_PLAYER_SLOTS       0x4C0u /* BattleModel.BattleCharacterSlotsModel */
#define RR_OFF_BATTLE_WORLD_MODEL        0x518u /* BattleModel.WorldEntitiesModel */
#define RR_OFF_BATTLE_PLAYER_BATTLE      0x4B8u /* BattleModel.PlayerBattleModel */
#define RR_OFF_BATTLE_VOICE_ROOM         0x648u /* BattleModel.VoiceChatBattleRoomModel */
#define RR_OFF_BATTLE_WORLD              0x60u  /* BattleEntitiesModel._worldEntitiesModel */
#define RR_OFF_BATTLE_MODELS             0x50u  /* BattleEntitiesModel._models */
#define RR_OFF_BATTLE_SLOTS              0x78u  /* BattleEntitiesModel._characterSlotModel (ClientCharacterSlotsModel) */
#define RR_OFF_BATTLE_PHYSICS_SCENE      0xC0u  /* BattleEntitiesModel._physicsSceneModel */

/* BattleEntitiesUpdater (runtime ped) */
#define RR_OFF_VIEWS_BATTLE              0xC0u  /* _battleEntitiesModel */
#define RR_OFF_VIEWS_CHARACTERS          0xC8u  /* _characterEntityViews */
#define RR_OFF_VIEWS_CARS                0x110u /* _carEntityViews */
#define RR_OFF_VIEWS_HELICOPTERS         0x118u /* _helicopterEntityViews */
#define RR_OFF_VIEWS_MODEL               0x30u  /* _battleModel */

/* BattleAimTargetUpdater (runtime hfy) */
#define RR_OFF_AIM_BATTLE                0x18u  /* _battleEntitiesModel */
#define RR_OFF_AIM_BRAIN                 0x60u  /* _cinemachineBrain */
#define RR_OFF_BRAIN_FOV                 0x90u  /* CinemachineBrain m_CameraState.Lens.FieldOfView */
#define RR_OFF_BRAIN_RAW_POS             0x100u /* CinemachineBrain m_CameraState.RawPosition */

/* Voice chat (hide evidence unsupported in this build; field kept for reference) */
#define RR_OFF_VOICE_ROOM_PARTICIPANTS   0x38u
#define RR_OFF_VOICE_STRING_MAP          0x20u
#define RR_OFF_VOICE_SLOT                0x38u
#define RR_OFF_VOICE_HIDE_ID             0x64u  /* NOT present in pgu in this build */
#define RR_OFF_VOICE_USER_ID             0x18u
#define RR_OFF_VOICE_SPEAKING            0x21u

/* BattleCharacterSlotsModel (runtime anq) and slot chain */
#define RR_OFF_SLOTS_DICTIONARY          0x10u  /* BattleCharacterSlotsModel._slots */
#define RR_OFF_CLIENT_SLOTS_BY_ENTITY_ID 0x18u  /* ClientCharacterSlotsModel._slotByEntityId (Dictionary<int,ant>) */
#define RR_OFF_SLOT_DATA                 0x10u  /* BattleCharacterSlotModel._data */
#define RR_OFF_SLOT_DESC                 0x18u  /* BattleCharacterSlotModel.Description */
#define RR_OFF_SLOT_MODEL_NICKNAME       0x20u  /* BattleCharacterSlotModel.<Nickname> string */
#define RR_OFF_SLOT_ENTITY_ID            0x20u  /* BattleCharacterSlotData.EntityId (ard<int> +0x18) */
#define RR_OFF_SLOT_CLAN_TAG             0x30u  /* BattleCharacterSlotData.ClanTag (ard<string> +0x18) */
#define RR_OFF_SLOT_USER_ID              0x38u  /* BattleCharacterSlotData.EOSProductUserId (ard<string> +0x18) */
#define RR_OFF_SLOT_NICKNAME             0x48u  /* nickname raw string if reached via public data (unused) */

/* Vehicles */
#define RR_OFF_SEATS_DATA                0x10u  /* VehicleSeatsModel._data (ReferenceMapData) */
#define RR_OFF_SEAT_OCCUPIED             0x20u  /* VehicleSeatData.Occupied (ard<bool>) */
#define RR_OFF_SEAT_ENTITY_ID            0x28u  /* VehicleSeatData.EntityId (ard<int>) */
#define RR_OFF_CAR_ID                    0x10u
#define RR_OFF_CAR_OWNER_ROLE            0x48u
#define RR_OFF_CAR_DESC                  0x78u
#define RR_OFF_CAR_TRANSFORM             0xC0u
#define RR_OFF_CAR_SEATS                 0xE0u
#define RR_OFF_HELI_ID                   0x10u
#define RR_OFF_HELI_OWNER_ROLE           0xE8u
#define RR_OFF_HELI_DESC                 0x48u
#define RR_OFF_HELI_TRANSFORM            0x70u
#define RR_OFF_HELI_SEATS                0x90u

/* Entry chain: UnityEntry (swn) -> Game (yer) -> GameModel (yea) -> BattleModel (pen) */
#define RR_OFF_ENTRY_GAME                0x28u  /* UnityEntry._game */
#define RR_OFF_GAME_MODEL                0xC8u  /* Game.GameModel */
#define RR_OFF_GAME_BATTLE               0x20u  /* GameModel._battleModel */

#endif /* ROBRUN_SDK_OFFSETS_H */
