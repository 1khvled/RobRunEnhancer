# Offsets and Build Fingerprints

All offsets target **ROB RUN**, Steam appid `4262460`, **build `27672270`** (EAC_EOS; installed 2026-12-25 21:39), Unity IL2CPP metadata version 39.

> The previous build was `27650318`. The Steam update changed the layout of 7 mapped classes (`Game`, `GameModel`, `BattleModel`, `BattleEntitiesModel`, `BattleEntitiesUpdater`, `BattleAimTargetUpdater`, `BattleCameraModel`) and renamed runtime classes. All other mapped clean classes kept the same field count and offsets (see `tools/_cmp_pairs.out.txt`).

## 1. Build fingerprints

| Input | SHA-256 |
| --- | --- |
| `GameAssembly.dll` | `fa80731f1ab3be51371f96bca09962004ab08019119fe308a628e3d339165b9d` |
| `global-metadata.dat` (on disk, encrypted) | `5c50eda2905104faa0c55afb606186fcd17d43e1896e90b97955535679159026` |
| `ROB RUN.exe` | `52d68cca695756d24af94b442fdb46aad7200da06cc529ef75fa220b7ca17d48` |

- Metadata version: `39`; PE preferred base: `0x180000000`.
- Dump artifacts: `dump_27672270/dump.cs`, `dump_27672270/global-metadata-dec.dat`, parsed types in `tools/types_new.pkl` (all git-ignored, regenerate with Il2CppDumper / the scripts in `tools/`).
- `dump_27672270` was produced with `Il2CppDumper_v39`; the decrypted metadata was used to confirm raw runtime names including generic arity backtick suffixes.

## 2. Runtime class aliases

Build `27672270` renames managed game classes to different short lowercase names. `g_class_aliases[]` in `vendor/RobRunExternal/src/overlay/rr_unity.c` is the single mapping; `u_is()` / `class_named()` compare through it. Generics keep the raw metadata name with arity, e.g. `ga`1`.

### Game / entity classes

| Clean name | Runtime name | Clean name | Runtime name |
| --- | --- | --- | --- |
| `UnityEntry` | `vtt` | `Game` | `ago` |
| `GameModel` | `agk` | `BattleModel` | `zdd` |
| `BattleEntitiesModel` | `zxl` | `BattleEntitiesUpdater` | `zxq` |
| `BattleAimTargetUpdater` | `kuc` | `BattleCameraModel` | `kjt` |
| `BattleCharacterModel` | `ilb` | `PlayerBattleModel` | `yop` |
| `WorldEntitiesModel` | `eqj` | `WorldModel` | `eqv` |
| `CarModel` | `iii` | `HelicopterModel` | `ycq` |
| `DoorModel` | `ymh` | `ContainerModel` | `igd` |
| `CrouchModel` | `isy` | `BattleStanceModel` | `ilk` |
| `HideObjectModel` | `ywm` | `LootModel` | `yhy` |
| `VehicleLootModel` | `ygh` | `InteractPositionModel` | `ywl` |
| `PositionModel` | `yzq` | `TransformModel` | `ydv` |
| `CharacterTransformModel` | `ydi` | `CharacterReplicatedTransformModel` | `idd` |
| `InVehicleModel` | `ycd` | `HealthModel` | `yjx` |
| `WeaponModel` | `ysv` | `BattleCharacterData` | `bbp` |
| `BattleCharacterCommonData` | `bbh` | `BattleCharacterPrivateData` | `bbw` |
| `BattleCharacterPublicData` | `bbc` | `BattleCharacterSlotData` | `bbf` |
| `BattleCharacterSlotModel` | `izw` | `BattleCharacterSlotsModel` | `izc` |
| `BattleCharacterStateModel` | `izn` | `CharacterHideObjectStateModel` | `idv` |
| `LocationHideObjectDescription` | `dxl` | `VehicleSeatData` | `bki` |
| `HitBoxesModel` | `ycr` | `AimTargetModel` | `zgf` |
| `DoorStateModel` | `yma` | `BattleCharacterEntityView` | `hzm` |
| `BattleCharacterSlotDescription` | `gfi` | `VehicleSeatsModel` | `ygr` |
| `CarEntityView` | `urb` | `HelicopterEntityView` | `nma` |
| `PlayerRoleDescription` | `evl` | `InventoryItemDescription` | `xqf` |
| `DoorStateDescription` | `dyz` | `LootNodeLootDescription` | `xcu` |
| `LocationLootNodeDescription` | `xcr` | `RandomLootObjectModel` | `ynq` |
| `LootNodeModel` | `yhd` | `LootObjectItemDescription` | `xwq` |
| `RandomLootObjectDescription` | `xcg` | `TimeModel` | `vxo` |
| `PhysicsSceneModel` | `yof` | `PhysicsData` | `epy` |
| `PhysicsRegularGridData` | `epp` | `PhysicsShapesData` | `ekr` |
| `PhysicsStaticShapesData` | `erv` | `BVHTreeData` | `emo` |
| `BattleEntityIdData` | `bbm` | `ClientCharacterSlotsModel` | `vbm` |
| `BoolData` | `jjt` | `IntData` | `jjf` |

Voice classes (unused by active code): `VoiceChatParticipantsModel` = `tqq`, `VoiceChatBattleParticipantModel` = `zhc`, `VoiceChatRoomParticipantModel` = `wse`, `VoiceChatRoomModel` = `wsx` (tentative), `VoiceChatBattleRoomModel` = `rom` (tentative, matches `BattleModel+0x650` slot shape).

### Generic / framework aliases

| Clean name | Runtime name | Notes |
| --- | --- | --- |
| `Enum`1` | `jft`1` | `Enum<T>` : `ReadOnlyEnum<T>` |
| `ReadOnlyEnum`1` | `jff`1` | `ReadOnlyEnum<T>` |
| `ReferenceData`1` | `jmg`1` | `ReferenceData<T>` |
| `ReferenceMapData`2` | `jjk`2` | `ReferenceMapData<TKey,TValue>` |
| `PrimitiveModel`1` | `yzw`1` | `PrimitiveModel<T>` : `IPrimitiveModel<T>` |
| `IPrimitiveData`1` | `jjh`1` | interface |
| `IPrimitiveModel`1` | `yzp`1` | interface |
| `PhysicsLinkedListData` / `PhysicsLinkedListData`1` | `ejc`1` | generic form |
| `PhysicsShapeLinkedListData` / `PhysicsShapeLinkedListData`1` | `ekz`1` | generic form |
| `PhysicsLinkedListLinksData` | `ejf` | non-generic |

### Closure aliases

| Clean compiler name | Runtime name | Resolved as |
| --- | --- | --- |
| `<>c__DisplayClass5_0`1` | `ga`1` | `gz.ga<T>` (fields: `jff<T>` enum + `int` index) |
| `<>c__DisplayClass46_0` | `xcl` | `xcr.xcl` (fields `xck`, `xcu`, `xzw`) |
| `<>c__DisplayClass3_0` | `gvw` | `gvc.gvw` (field `xqf` at `+0x10`) |

### Serializer gotcha

`mem`, `myy`, and `mye<T>` are binary serializers, **not** `BoolData` / `IntData`. The real data wrappers are:

- `BoolData` = `jjt` (`PrimitiveData<bool>`)
- `IntData` = `jjf` (`PrimitiveData<int>`)
- `PrimitiveData<T>` = `jmi<T>` (field `aein`), `BasePrimitiveData<T>` = `jjn<T>`, `NullablePrimitiveData<T>` = `jjp<T>`
- `ReferenceData<T>` = `jmg<T>`, `ReferenceMapData<K,V>` = `jjk<K,V>`

## 3. Class cache slots

Located by `fast_class_base()` / `fast_resolve_scene_classes()` in `rr_game.c`; `fast_class_base()` probes the Build `27672270` metadata registration region via these offsets:

| Constant | Value | Meaning |
| --- | --- | --- |
| `RR_CLS_OFF_CHAR` | `0x02cca7a0` | `BattleCharacterModel` (`ilb`) class slot |
| `RR_CLS_OFF_CAMERA` | `0x028a0910` | `BattleCameraModel` (`kjt`) class slot |
| `RR_CLS_OFF_WORLD` | `0x02c69190` | `WorldEntitiesModel` (`eqj`) class slot |
| `RR_UNITY_GOM_RVA` | `0x2230768` | Legacy Unity GOM entry roots (still stale in long-lived processes; fallback only) |

On a live `27672270` process (pid 10792) the metadata region was `0x176e0000000`, giving class objects `0x176e2cca7a0`, `0x176e28a0910`, `0x176e2c69190`; all three validated.

## 4. Entry chain and Battle model (`robrun_sdk_offsets.h`)

| Macro | Offset | Field |
| --- | --- | --- |
| `RR_OFF_ENTRY_GAME` | `0x28` | `UnityEntry._game` |
| `RR_OFF_GAME_MODEL` | `0xC8` | `Game.GameModel` |
| `RR_OFF_GAME_BATTLE` | `0x20` | `GameModel._battleModel` |
| `RR_OFF_BATTLE_ENTITIES` | `0xC0` | `BattleModel.BattleEntitiesModel` |
| `RR_OFF_BATTLE_AIM` | `0x198` | `BattleModel.AimTargetModel` |
| `RR_OFF_BATTLE_CAMERA` | `0x360` | `BattleModel.BattleCameraModel` |
| `RR_OFF_BATTLE_TIME` | `0x5C0` | `BattleModel.TimeModel` |
| `RR_OFF_BATTLE_PLAYER_SLOTS` | `0x1B8` | `BattleModel.BattleCharacterSlotsModel` |
| `RR_OFF_BATTLE_WORLD_MODEL` | `0x528` | `BattleModel.WorldEntitiesModel` |
| `RR_OFF_BATTLE_PLAYER_BATTLE` | `0x450` | `BattleModel.PlayerBattleModel` |
| `RR_OFF_BATTLE_VOICE_ROOM` | `0x650` | `BattleModel.VoiceChatBattleRoomModel` (macro only, unused) |

> Do **not** use `BattleModel+0x180` as `BattleEntitiesModel` on this build: it points to an unrelated `oev` object. The verified field is `+0xC0`.

### BattleEntitiesModel (`zxl`)

| Macro | Offset | Field |
| --- | --- | --- |
| `RR_OFF_BATTLE_WORLD` | `0xD8` | `_worldEntitiesModel` |
| `RR_OFF_BATTLE_MODELS` | `0x58` | `_models` (`Dictionary<int,ndj>`) |
| `RR_OFF_BATTLE_SLOTS` | `0x98` | `_characterSlotModel` (`ClientCharacterSlotsModel` `vbm`) |
| `RR_OFF_BATTLE_PHYSICS_SCENE` | `0x48` | `_physicsSceneModel` (`PhysicsSceneModel` `yof`) |

### Updaters

| Macro | Offset | Field |
| --- | --- | --- |
| `RR_OFF_VIEWS_BATTLE` | `0x150` | `BattleEntitiesUpdater` (`zxq`) `_battleEntitiesModel` |
| `RR_OFF_VIEWS_CHARACTERS` | `0xE8` | `_characterEntityViews` (`Dictionary<int,hzm>`) |
| `RR_OFF_VIEWS_CARS` | `0x118` | `_carEntityViews` |
| `RR_OFF_VIEWS_HELICOPTERS` | `0x120` | `_helicopterEntityViews` |
| `RR_OFF_VIEWS_MODEL` | `0x158` | `_battleModel` |
| `RR_OFF_AIM_BATTLE` | `0x48` | `BattleAimTargetUpdater` (`kuc`) `_battleEntitiesModel` |
| `RR_OFF_AIM_BRAIN` | `0x18` | `_cinemachineBrain` |
| `RR_OFF_BRAIN_FOV` | `0x90` | `CinemachineBrain.m_CameraState.Lens.FieldOfView` |
| `RR_OFF_BRAIN_RAW_POS` | `0x100` | `CinemachineBrain.m_CameraState.RawPosition` |

`CinemachineBrain.m_CameraState.RawOrientation` is at `+0x10C` (diagnostic reference; raw live value matched `BattleCameraModel.Orientation`).

## 5. World model (unchanged layout)

`WorldEntitiesModel` (`eqj`) kept its `27650318` layout and offsets:

| Macro | Offset | Field |
| --- | --- | --- |
| `RR_OFF_WEM_BATTLE_CHARS` | `0x18` | `_battleCharacters` (`Dictionary<int, BattleCharacterModel>`, stride `0x18`) |
| `RR_OFF_WEM_CONTAINERS` | `0x20` | `_containers` |
| `RR_OFF_WEM_DROPPED_LOOT` | `0x38` | `_loots` |
| `RR_OFF_WEM_VEHICLE_LOOT` | `0x40` | `_vehicleLoots` |
| `RR_OFF_WEM_DOORS` | `0x48` | `_doors` |
| `RR_OFF_WEM_VEHICLES` | `0x58` | `_vehicles` (legacy, unused) |
| `RR_OFF_WEM_CARS` | `0x60` | `_cars` |
| `RR_OFF_WEM_HELICOPTERS` | `0x68` | `_helicopters` |
| `RR_OFF_WEM_RANDOM_LOOT_OBJECTS` | `0xA0` | `_randomLootObjects` |
| `RR_OFF_WEM_LOOT_NODES` | `0xB0` | `_lootNodes` |
| `RR_OFF_WEM_HIDE_OBJECTS` | `0x1B0` | `_hideObjects` |

Character / transform / data / weapon field macros in `robrun_offsets.h` and `robrun_sdk_offsets.h` are unchanged for this build (verified by field-count and offset comparison via `tools/_cmp_pairs.py`).

## 6. Camera (`BattleCameraModel` = `kjt`, 10 fields)

| Macro | Offset | Field |
| --- | --- | --- |
| `RR_OFF_CAM_LOOK_ROT` | `0x10` | `<bzrs>` stored look quaternion (reference) |
| `RR_OFF_CAM_ROT` | `0x20` | `<bzrg>` `Orientation` quaternion (**authoritative view basis**) |
| `RR_OFF_CAM_FWD` | `0x40` | `<bzrd>` stored `Forward` Vector3 (fallback) |
| `RR_OFF_CAM_POS` | `0x4C` | `<bzre>` `Position` Vector3 (**authoritative camera position**) |
| `RR_OFF_CAM_UP` | `0x58` | `<bzry>` stored `Up` Vector3 (fallback) |
| `RR_OFF_CAM_RIGHT` | `0x64` | `<bzri>` stored `Right` Vector3 (fallback) |
| `RR_OFF_CAM_DIST` | `0x70` | `<bzrb>` `DistanceToFollowTarget` float |
| — | `0x00` | static/base quaternion `bzlq` (not an instance field) |
| — | `0x30` | `<bzrx>` extra quaternion (observed zeros live) |
| — | `0x74` | `<bzrv>` float (observed `0.0` live) |

The old `27650318` macros `RR_OFF_CAM_V24` / `RR_OFF_CAM_V30` are gone. The old build read orientation at `+0x60` and position at `+0x70`; those addresses now belong to different fields.

`CinemachineBrain` FOV is read from `brain+0x90` and raw camera position from `brain+0x100` (the old `+0xB0` / `+0xFC` reads were stale). Live example: FOV `60.0`, raw position `(-470.805, 5.1456, -72.4666)`, `RawOrientation` `(0.10528, -0.61634, 0.08363, 0.77592)`.

## 7. Live validation evidence (build `27672270`, 2026-12-26)

- Process `ROB RUN` pid `10792`, image base `0x7ff7e5d30000`; overlay pid `27584` built `02:44:17`, launched with `ROBRUN_DIAG=1`.
- Discovery: `READ ... pid=10792 img=7ff7e5d30000 world=1796e955000 disc=1 count=170 cam=1 fov=60.0`.
- `WD ... gworld=1796e955000 gcam=178f79cfd00 n=9 views=1796f593c40 aim=178e934e690` (battle views and aim updater resolved).
- Camera: `CAM t=86602375 m=178f79cfd00 pos=-26.894,6.165,39.520 rot=-0.0361,-0.9068,0.0793,-0.4125 look=-0.0793,-0.4125,-0.0361,0.9068 dist=5.68 fwd=0.742,-0.174,-0.647 right=-0.657,-0.000,-0.754 up=0.131,0.985,-0.114`.
- ESP snapshot: local player `[0] kind=PLAYER valid=1 local=1 ... nbones=7`; remote players `nbones=94 rig=1`; `RENDER ... nrender=164..241 camvalid=1 focused=1`.
- Aim assist live: `AIM t=86725740 pick id=70384 addr=178ea997a80 dist=60 dx=91.9 dy=-16.3 fov=60.0 dt=64 step=64,-16 ... locked=1`, followed by `dx=66.8 step=64,-18`, `dx=46.0 step=45,-29`, proving target picking, lock persistence and bounded mouse correction steps.
- Cleaned overlay profile (2026-12-26): loot / containers / doors / vehicles / radar / skeleton / armor / weapon / head / cham off; players-only boxes + names + distance. After restart with that config `READ ... count=12` (all `PLAYER`), `RENDER ... nrender=12 camvalid=1`.

## 8. When the game updates

1. Locate the new `GameAssembly.dll` / `global-metadata.dat` under `D:\SteamLibrary\steamapps\common\Rob Run` and record SHA-256 fingerprints.
2. Dump with `Il2CppDumper_v39` into `dump_<buildid>/` (encrypted metadata needs decrypting first; see `tools/`), parse with `tools/_parse_new.py` to `tools/types_new.pkl`.
3. Compare all mapped classes against the previous dump (`tools/_cmp_pairs.py`); only changed classes need new offsets.
4. Re-derive raw runtime names from `global-metadata-dec.dat` (remember backtick arity for generics), update `g_class_aliases` in `rr_unity.c`, and re-check the class cache slot offsets `RR_CLS_OFF_*` via live probe (`tools/_live.exe`).
5. Update `robrun_offsets.h` / `robrun_sdk_offsets.h`, rebuild, run elevated `tools/rebuild-restart.ps1`, and verify in `%APPDATA%\RobRun\overlay-diag.log` (`READ ... cam=1 count>0`, `RENDER ... camvalid=1`, `CAM`, `AIM pick`).