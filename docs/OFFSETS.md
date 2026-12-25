# Offsets and Build Fingerprints

All offsets target **ROB RUN**, Steam appid `4262460`, build `27650318` (EAC_EOS), Unity IL2CPP metadata version 39.

## 1. Build fingerprints

From `vendor/RobRunExternal/offsets/robrun_offsets.json`:

| Input | SHA-256 |
| --- | --- |
| `GameAssembly.dll` | `03003754353ff08380dc8e91920f2c77f7977b370d413083acfe9b4bc65c18ab` |
| `global-metadata.dat` | `23bed54126a2b89e9c78cfdbd59dc3be2bc14a5817823cf057cde33984618cc9` |

- Metadata version: `39`
- PE preferred base: `0x180000000`
- The JSON offset maps in `offsets/` were generated from an earlier build (`26615022`, dump path `robrun26615022`), so field offsets were re-derived field-by-field against the new 27650318 IL2CPP dump by matching semantic field type and order rather than raw field index.
- `robrun_sdk_offsets.json` retains source line references into the 27650318 `dump.cs`.

## 2. Runtime class aliases

Build 27650318 renames managed game classes to short lowercase runtime names; framework types (`Dictionary`, `List`, `String`, `Func`, ...) keep their names. `g_class_aliases[]` in `src/overlay/rr_unity.c` is the single mapping; `u_is()` compares through it.

| Clean name | Runtime name |
| --- | --- |
| `UnityEntry` | `pkl` |
| `Game` | `yiu` |
| `GameModel` | `yim` |
| `BattleModel` | `fzg` |
| `BattleEntitiesModel` | `fzy` |
| `BattleEntitiesUpdater` | `fzc` |
| `BattleAimTargetUpdater` | `ood` |
| `BattleCameraModel` | `orq` |
| `BattleCharacterModel` | `sqq` |
| `PlayerBattleModel` | `nbc` |
| `WorldEntitiesModel` | `lgg` |
| `WorldModel` | `lgf` |
| `CarModel` | `ssf` |
| `HelicopterModel` | `nrv` |
| `DoorModel` | `nhc` |
| `ContainerModel` | `sip` |
| `CrouchModel` | `sef` |
| `BattleStanceModel` | `sya` |
| `HideObjectModel` | `ncc` |
| `LootModel` | `nwy` |
| `VehicleLootModel` | `nim` |
| `InteractPositionModel` | `nkd` |
| `PositionModel` | `nqz` |
| `TransformModel` | `nvf` |
| `CharacterTransformModel` | `nvp` |
| `CharacterReplicatedTransformModel` | `svx` |
| `InVehicleModel` | `ncx` |
| `HealthModel` | `nrq` |
| `WeaponModel` | `nef` |
| `BattleCharacterData` | `xxr` |
| `BattleCharacterCommonData` | `xxc` |
| `BattleCharacterPrivateData` | `xxh` |
| `BattleCharacterPublicData` | `xxg` |
| `BattleCharacterSlotData` | `xpe` |
| `BattleCharacterSlotModel` | `sfh` |
| `BattleCharacterSlotsModel` | `sfg` |
| `BattleCharacterStateModel` | `sfk` |
| `CharacterHideObjectStateModel` | `svj` |
| `LocationHideObjectDescription` | `vzd` |
| `VehicleSeatData` | `xof` |
| `HitBoxesModel` | `nct` |
| `AimTargetModel` | `fir` |
| `DoorStateModel` | `nhb` |

The memo also records runtime aliases observed live for the character class (`sqh` / `sqq`); the authoritative table is `rr_unity.c`, and `u_is()` handles both through the same alias list.

## 3. Class cache slots and scan helpers

Located by `fast_class_base()` / `fast_resolve_scene_classes()` in `rr_game.c`:

| Constant | Value | Meaning |
| --- | --- | --- |
| `RR_CLS_OFF_CHAR` | `0x02cba5d0` | `BattleCharacterModel` class slot |
| `RR_CLS_OFF_CAMERA` | `0x0288fc20` | `BattleCameraModel` class slot |
| `RR_CLS_OFF_WORLD` | `0x02c58fb0` | `WorldEntitiesModel` class slot |
| `RR_UNITY_GOM_RVA` | `0x2230768` | Legacy Unity GOM entry roots (stale in long-lived processes; fallback only) |

## 4. Managed field offsets (`robrun_offsets.h`)

### World / roster

| Macro | Offset | Field |
| --- | --- | --- |
| `RR_OFF_WEM_BATTLE_CHARS` | `0x18` | `WorldEntitiesModel._battleCharacters` (`Dictionary<int, BattleCharacterModel>`, stride `0x18`) |
| `RR_OFF_WEM_VEHICLES` | `0x58` | `WorldEntitiesModel._vehicles` (legacy, unused) |

### Character

| Macro | Offset | Field |
| --- | --- | --- |
| `RR_OFF_CHAR_ID` | `0x38` | `BattleCharacterModel.Id` |
| `RR_OFF_CHAR_DATA` | `0x40` | `BattleCharacterModel.Data` |
| `RR_OFF_CHAR_CONFIG` | `0x48` | `BattleCharacterModel.Config` |
| `RR_OFF_CHAR_TRANSFORM` | `0x58` | `BattleCharacterModel.Transform` (`ITransformModel`) |
| `RR_OFF_CHAR_REPL_TRANSFORM` | `0x60` | `BattleCharacterModel.ReplicatedTransform` |
| `RR_OFF_CHAR_WEAPON` | `0x150` | `BattleCharacterModel.Weapon` |
| `RR_OFF_CHAR_CROUCH` | `0x160` | `BattleCharacterModel.CrouchModel` |
| `RR_OFF_CHAR_STANCE` | `0x1F8` | `BattleCharacterModel.BattleStanceModel` |
| `RR_OFF_CHAR_PBM` | `0x260` | `BattleCharacterModel.PlayerBattleModel` (used to identify local player) |
| `RR_OFF_CHAR_ISDEAD` | `0xF0` | stale / unused |
| `RR_OFF_CHAR_PRIVATE` | `0x10` | `PrivateModel` (unused) |

### Transform

| Macro | Offset | Field |
| --- | --- | --- |
| `RR_OFF_CTM_X/Y/Z` | `0x10 / 0x14 / 0x18` | `CharacterTransformModel` float XYZ |
| `RR_OFF_CTM_PITCH/YAW/ROLL` | `0x1C / 0x20 / 0x24` | `CharacterTransformModel` rotation |
| `RR_OFF_TRANSFORM_X/Y/Z` | `0x10 / 0x18 / 0x20` | `TransformModel._x/_y/_z` wrappers |
| `RR_OFF_TRANSFORM_RX/RY/RZ` | `0x28 / 0x30 / 0x38` | `TransformModel` rotation wrappers |
| `RR_OFF_RTRANSFORM_POS` | `0x10` | `CharacterReplicatedTransformModel._position` wrapper |
| `RR_OFF_RTRANSFORM_RX/RY/RZ` | `0x18 / 0x20 / 0x28` | replicated rotation wrappers |

### Data / labels

| Macro | Offset | Field |
| --- | --- | --- |
| `RR_OFF_DATA_COMMON` | `0x20` | `BattleCharacterData.CommonData` |
| `RR_OFF_DATA_PRIVATE` | `0x28` | `BattleCharacterData.PrivateData` |
| `RR_OFF_DATA_PUBLIC` | `0x30` | `BattleCharacterData.PublicData` |
| `RR_OFF_COMMON_ROLE` | `0x20` | `BattleCharacterCommonData.Role` |
| `RR_OFF_PRIVATE_HEALTH` | `0x38` | `BattleCharacterPrivateData.Health` |
| `RR_OFF_PUBLIC_ARMOR` | `0x38` | `BattleCharacterPublicData.HasArmor` |
| `RR_OFF_PUBLIC_NICKNAME` | `0x48` | `BattleCharacterPublicData.Nickname` |
| `RR_OFF_WEAPON_ITEM` | `0x10` | `WeaponModel._itemInHands` |
| `RR_OFF_CROUCH_BOOL` | `0x10` | `CrouchModel._isCrouching` |
| `RR_OFF_STANCE_REF` | `0x18` | `BattleStanceModel._battleStance` |
| `RR_OFF_PBM_DATA` | `0x10` | `PlayerBattleModel.Data` |
| `RR_OFF_HEALTH_VALUE` | `0x10` | `HealthModel._health` |
| `RR_OFF_HEALTH_DEAD` | `0x18` | `HealthModel._isDead` |
| `RR_OFF_HEALTH_MAX` | `0x20` | `HealthModel._maxAmount` |

### Camera (`BattleCameraModel`)

| Macro | Offset | Field |
| --- | --- | --- |
| `RR_OFF_CAM_DIST` | `0x10` | `DistanceToFollowTarget` (float) |
| `RR_OFF_CAM_LOOK_ROT` | `0x14` | derived quaternion (`_flip * Orientation`) |
| `RR_OFF_CAM_V24` | `0x24` | Vector3 updated by camera controller |
| `RR_OFF_CAM_V30` | `0x30` | Vector3 updated by camera controller |
| `RR_OFF_CAM_FWD` | `0x3C` | stored forward vector (fallback) |
| `RR_OFF_CAM_RIGHT` | `0x48` | stored right vector (fallback) |
| `RR_OFF_CAM_UP` | `0x54` | stored up vector (fallback) |
| `RR_OFF_CAM_ROT` | `0x60` | `Orientation` quaternion (authoritative view basis) |
| `RR_OFF_CAM_POS` | `0x70` | `Position` Vector3 (authoritative camera position) |

## 5. World marker / SDK offsets (`robrun_sdk_offsets.h`)

| Macro | Offset | Field |
| --- | --- | --- |
| `RR_OFF_WEM_CONTAINERS` | `0x20` | `_containers` |
| `RR_OFF_WEM_DROPPED_LOOT` | `0x38` | `_loots` |
| `RR_OFF_WEM_VEHICLE_LOOT` | `0x40` | `_vehicleLoots` |
| `RR_OFF_WEM_DOORS` | `0x48` | `_doors` |
| `RR_OFF_WEM_CARS` | `0x60` | `_cars` |
| `RR_OFF_WEM_HELICOPTERS` | `0x68` | `_helicopters` |
| `RR_OFF_WEM_RANDOM_LOOT_OBJECTS` | `0xA0` | `_randomLootObjects` |
| `RR_OFF_WEM_LOOT_NODES` | `0xB0` | `_lootNodes` |
| `RR_OFF_WEM_HIDE_OBJECTS` | `0x1B0` | `_hideObjects` |
| `RR_OFF_CONTAINER_POS` | `0x28` | `ContainerModel.PositionModel` |
| `RR_OFF_DOOR_STATE` | `0x30` | `DoorModel.State` |
| `RR_OFF_DOOR_POS` | `0x38` | `DoorModel.Position` |
| `RR_OFF_DOOR_STATE_DATA` | `0x10` | `DoorStateModel._state` |
| `RR_OFF_DROPPED_LOOT_POS` | `0x28` | `LootModel.InteractPositionModel` |
| `RR_OFF_VEHICLE_LOOT_POS` | `0x28` | `VehicleLootModel.InteractPositionModel` |
| `RR_OFF_POS_X/Y/Z` | `0x10 / 0x14 / 0x18` | `PositionModel.X/Y/Z` |
| `RR_OFF_INTERACT_POS_X/Y/Z` | `0x10 / 0x14 / 0x18` | `InteractPositionModel` |
| `RR_OFF_LOOK_MODEL` | `0x70` | `LookDirectionModel` |
| `RR_OFF_CHAR_SKELETON` | `0x138` | `SkeletonModel` |
| `RR_OFF_CHAR_INVEH` | `0x1D0` | `InVehicleModel` |
| `RR_OFF_CHAR_STATE` | `0x1E8` | `StateModel` (runtime `sfk`) |
| `RR_OFF_COMMON_ITEM_IN_HANDS` | `0xB8` | `BattleCharacterCommonData.ItemInHands` |
| `RR_OFF_INVEH_ID` | `0x10` | `InVehicleModel._entityId` (`ard<int>` +0x18) |
| `RR_OFF_INVEH_TYPE` | `0x20` | `InVehicleModel._vehicleType` (`ard<desc>` +0x18) |
| `RR_OFF_STATE_HIDDEN` | `0x20` | `BattleCharacterStateModel._characterHiddenStateModel` |
| `RR_OFF_HIDDEN_ID_DATA` | `0x10` | `CharacterHideObjectStateModel._hideObjectEntityIdData` |
| `RR_OFF_HIDE_DESC` | `0x18` | `HideObjectModel.Description` |
| `RR_OFF_HIDE_DESC_ID` | `0x20` | `LocationHideObjectDescription.EntityId` |
| `RR_OFF_HIDE_DESC_TYPE` | `0x28` | type |
| `RR_OFF_HIDE_DESC_POS` | `0x30` | position |
| `RR_OFF_HIDE_DESC_ROT` | `0x3C` | rotation |
| `RR_OFF_HIDE_DESC_INTERACT` | `0x4C` | `InteractPoint` |
| `RR_OFF_HIDE_OCCUPANT` | `0x10` | `HideObjectModel._entityId` |

### Battle model

| Macro | Offset | Field |
| --- | --- | --- |
| `RR_OFF_BATTLE_ENTITIES` | `0x180` | `BattleEntitiesModel` |
| `RR_OFF_BATTLE_AIM` | `0x198` | `AimTargetModel` |
| `RR_OFF_BATTLE_CAMERA` | `0x358` | `BattleCameraModel` |
| `RR_OFF_BATTLE_TIME` | `0x4A0` | `TimeModel` |
| `RR_OFF_BATTLE_PLAYER_SLOTS` | `0x4D0` | `BattleCharacterSlotsModel` |
| `RR_OFF_BATTLE_WORLD_MODEL` | `0x518` | `WorldEntitiesModel` |
| `RR_OFF_BATTLE_PLAYER_BATTLE` | `0x540` | `PlayerBattleModel` |
| `RR_OFF_BATTLE_VOICE_ROOM` | `0x650` | `VoiceChatBattleRoomModel` |

## 6. When the game updates

1. Regenerate `GameAssembly.dll` / `global-metadata.dat` fingerprints and a fresh IL2CPP dump with Il2CppDumper (`tools/`).
2. Re-run the field/type matching scripts (`tools/align_types.py`, `audit_all.py`, `audit_map.py`, `resolve_*.py`, ...) to regenerate the JSON offset maps.
3. Update `robrun_offsets.h` / `robrun_sdk_offsets.h`.
4. Re-check the runtime class aliases in `rr_unity.c` and the class slot offsets `RR_CLS_OFF_*` (find the class cache block via the `BattleCharacterModel` class slot).
5. Recompile, map, and run the live validation in [TESTING.md](TESTING.md).