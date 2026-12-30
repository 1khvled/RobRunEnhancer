# Offsets and Build Fingerprints

All offsets target **ROB RUN**, Steam appid `4262460`, **build `27754565`** (EAC_EOS; Steam update installed 2026-12-30), Unity IL2CPP metadata version 39.

> **Verification status: static re-derivation only.** The `27754565` dump was obtained offline and every alias/offset below was re-derived against it. The game was **not** launched, so nothing in this build is live-verified yet. Build `27672270` was live-verified on 2026-12-26; its evidence is kept as history in section 8.

> The previous build was `27672270`. Build `27754565` renamed all 88 runtime classes again and moved fields in 5 mapped game classes (`BattleModel`, `BattleEntitiesModel`, `BattleEntitiesUpdater`, `BattleAimTargetUpdater`, `BattleCameraModel`) plus one voice-chat offset. All other mapped clean classes kept their field counts and offsets.

## 1. Build fingerprints

| Input | SHA-256 |
| --- | --- |
| `GameAssembly.dll` (162,353,152 B, PE base `0x180000000`) | `70cf467457f22a15dfb1a8707e0ce2fa99eb630ecd891dac6b9335776419249e` |
| `global-metadata.dat` (on disk, encrypted, 33,350,388 B) | `830ca66da49b683889b0f62b64e247445e3b48db26bc6e0a5987384884f9f03b` |
| `ROB RUN.exe` (677,432 B) | `89ab65ab2bf782077184c961663a62f1cb2a8f44bde0deeb453bac0b935025c7` |
| `UnityPlayer.dll` | `410852b9efc50a720bba9b110930e7d1ab9dbb00f35499b4f84e3d1172f093f1` |

- Metadata version: `39`; decrypted payload 33,350,364 B, magic `AF 1B B1 FA`. Decryption was offline: `global-metadata.dat` is `GMEV` + version + 16-byte big-endian counter + AES-256-CTR payload, using the key material recovered from `GameAssembly.dll` (TEV deobfuscator RVA `0x680480`, string at VA `0x18889C060` / xref `0x18068B4B0`).
- Dump artifacts: `dump_27754565/dump.cs` (74,648,608 B, 2,149,298 lines), `dump_27754565/global-metadata-dec.dat`; parsed types in `tools/types_27754565.pkl` (37,089 types). All git-ignored.
- `dump_27754565` was produced with `Il2CppDumper_v39` (CodeRegistration `1877b80a0`, MetadataRegistration `1885556b0`).
- Old -> new type alignment: `tools/align_27754565.pkl` (`map` of 34,971 old -> new type pairs, structurally matched: `tools/types_new.pkl` is build `27672270`, 36,942 types). Never match obfuscated leaf names directly; generic leaf names collide and pickle type strings omit namespaces.

## 2. Runtime class aliases

Build `27754565` renames managed game classes to different short lowercase names. `g_class_aliases[]` in `vendor/RobRunExternal/src/overlay/rr_unity.c` is the single mapping; `u_is()` / `class_named()` compare through it. Generics keep the raw metadata name with backtick arity, e.g. `xew`2`.

### Game / entity classes

| Clean name | Runtime name | Clean name | Runtime name |
| --- | --- | --- | --- |
| `UnityEntry` | `swn` | `Game` | `yer` |
| `GameModel` | `yea` | `BattleModel` | `pen` |
| `BattleEntitiesModel` | `pct` | `BattleEntitiesUpdater` | `ped` |
| `BattleAimTargetUpdater` | `hfy` | `BattleCameraModel` | `hxq` |
| `BattleCharacterModel` | `aoy` | `PlayerBattleModel` | `rhu` |
| `WorldEntitiesModel` | `rlw` | `WorldModel` | `rld` |
| `CarModel` | `ads` | `HelicopterModel` | `rtx` |
| `DoorModel` | `rvi` | `ContainerModel` | `acr` |
| `CrouchModel` | `ajz` | `BattleStanceModel` | `aoi` |
| `HideObjectModel` | `rwq` | `LootModel` | `rgz` |
| `VehicleLootModel` | `rcb` | `InteractPositionModel` | `rwp` |
| `PositionModel` | `rnt` | `TransformModel` | `rzz` |
| `CharacterTransformModel` | `rzc` | `CharacterReplicatedTransformModel` | `azz` |
| `InVehicleModel` | `rtc` | `HealthModel` | `rxj` |
| `WeaponModel` | `rja` | `BattleCharacterData` | `dyj` |
| `BattleCharacterCommonData` | `dyl` | `BattleCharacterPrivateData` | `dye` |
| `BattleCharacterPublicData` | `dyz` | `BattleCharacterSlotData` | `dyr` |
| `BattleCharacterSlotModel` | `ant` | `BattleCharacterSlotsModel` | `anq` |
| `BattleCharacterStateModel` | `ang` | `CharacterHideObjectStateModel` | `azy` |
| `LocationHideObjectDescription` | `eck` | `VehicleSeatData` | `dub` |
| `HitBoxesModel` | `rtn` | `AimTargetModel` | `pca` |
| `DoorStateModel` | `rvs` | `BattleCharacterEntityView` | `foc` |
| `BattleCharacterSlotDescription` | `jts` | `VehicleSeatsModel` | `rcs` |
| `CarEntityView` | `ubn` | `HelicopterEntityView` | `ivm` |
| `PlayerRoleDescription` | `zyr` | `InventoryItemDescription` | `elj` |
| `DoorStateDescription` | `erk` | `LootNodeLootDescription` | `cwm` |
| `LocationLootNodeDescription` | `cwf` | `RandomLootObjectModel` | `rfx` |
| `LootNodeModel` | `rgc` | `LootObjectItemDescription` | `cwz` |
| `RandomLootObjectDescription` | `cwa` | `TimeModel` | `szc` |
| `PhysicsSceneModel` | `rhk` | `PhysicsData` | `zkz` |
| `PhysicsRegularGridData` | `zkg` | `PhysicsShapesData` | `zun` |
| `PhysicsStaticShapesData` | `zba` | `BVHTreeData` | `zvo` |
| `BattleEntityIdData` | `dyd` | `BoolData` | `xzl` |
| `IntData` | `xze` | `ClientCharacterSlotsModel` | `syb` |

Voice classes (unused by active code): `VoiceChatBattleRoomModel` = `oub`, `VoiceChatParticipantsModel` = `kvv`, `VoiceChatBattleParticipantModel` = `pgu`, `VoiceChatRoomParticipantModel` = `mlz`, `VoiceChatRoomModel` = `mlc`.

### Generic / framework aliases

| Clean name | Runtime name |
| --- | --- |
| ``Enum`1`` | ``xel`1`` |
| ``ReadOnlyEnum`1`` | ``xee`1`` |
| ``ReferenceData`1`` | ``xzs`1`` |
| ``ReferenceMapData`2`` | ``xew`2`` |
| ``PrimitiveModel`1`` | ``rnf`1`` |
| ``IPrimitiveData`1`` | ``xex`1`` |
| ``IPrimitiveModel`1`` | ``rnu`1`` |
| `PhysicsLinkedListData` / ``PhysicsLinkedListData`1`` | ``zxm`1`` |
| `PhysicsShapeLinkedListData` / ``PhysicsShapeLinkedListData`1`` | ``zuy`1`` |
| `PhysicsLinkedListLinksData` | `zxw` |

### Closure aliases

| Clean compiler name | Runtime name | Resolved as |
| --- | --- | --- |
| ``<>c__DisplayClass5_0`1`` | ``jy`1`` | `gz.jy<T>` |
| `<>c__DisplayClass46_0` | `cwi` | closure type |
| `<>c__DisplayClass3_0` | `jsm` | closure type |

### Serializer gotcha

`xnr`, `xno` and ``xnn<T>`` are binary serializers, **not** `BoolData` / `IntData`. The real data wrappers are:

- `BoolData` = `xzl` (`xzb<bool>`)
- `IntData` = `xze` (`xzb<int>`)
- `PrimitiveData<T>` = ``xzb<T>``, `BasePrimitiveData<T>` = ``xeq<T>``, `NullablePrimitiveData<T>` = ``xev<T>``
- `ReferenceData<T>` = ``xzs<T>``, `ReferenceMapData<K,V>` = ``xew<K,V>``

## 3. Class cache slots

Located by `fast_class_base()` / `fast_resolve_scene_classes()` in `rr_game.c`. The metadata-registration slot offsets live in a runtime arena and cannot be derived from static files alone; the constants were **not** refreshed for `27754565`:

| Constant | Value (still from `27672270`) | Meaning |
| --- | --- | --- |
| `RR_CLS_OFF_CHAR` | `0x02cca7a0` | `BattleCharacterModel` (`aoy`) class slot |
| `RR_CLS_OFF_CAMERA` | `0x028a0910` | `BattleCameraModel` (`hxq`) class slot |
| `RR_CLS_OFF_WORLD` | `0x02c69190` | `WorldEntitiesModel` (`rlw`) class slot |
| `RR_UNITY_GOM_RVA` | `0x2230768` | Legacy Unity GOM entry roots (stale in long-lived processes; fallback only) |

On `27754565` every fast slot is validated with `class_named()`; the old constants are rejected, `fast_class_base()` returns 0 and the overlay falls back to `entry_roots()`, `roster_character_class()`, `resolve_class()`, `resolve_camera_class()` and `resolve_world_class()` (live object graph + scans). The stale cached-base shortcut in `fast_class_base()` (which trusted an unvalidated `g_k_char`-derived base) was removed. Re-probe the slots in a live session if fast startup is needed; the `27672270` live region was `0x176e0000000`.

## 4. Entry chain and Battle model (`robrun_sdk_offsets.h`)

Entry chain for `27754565`: `UnityEntry` (`swn`) `+0x28` -> `Game` (`yer`) `+0xC8` -> `GameModel` (`yea`) `+0x20` -> `BattleModel` (`pen`).

| Macro | Offset | Previous (`27672270`) | Field |
| --- | --- | --- | --- |
| `RR_OFF_ENTRY_GAME` | `0x28` | `0x28` | `UnityEntry._game` |
| `RR_OFF_GAME_MODEL` | `0xC8` | `0xC8` | `Game.GameModel` |
| `RR_OFF_GAME_BATTLE` | `0x20` | `0x20` | `GameModel._battleModel` |
| `RR_OFF_BATTLE_ENTITIES` | `0x4A0` | `0xC0` | `BattleModel.BattleEntitiesModel` (`psz`) |
| `RR_OFF_BATTLE_AIM` | `0x198` | `0x198` | `BattleModel.AimTargetModel` (`pca`) |
| `RR_OFF_BATTLE_CAMERA` | `0x360` | `0x360` | `BattleModel.BattleCameraModel` (`hxq`) |
| `RR_OFF_BATTLE_TIME` | `0x4A8` | `0x5C0` | `BattleModel.TimeModel` (`szc`) |
| `RR_OFF_BATTLE_PLAYER_SLOTS` | `0x4C0` | `0x1B8` | `BattleModel.BattleCharacterSlotsModel` (`anq`) |
| `RR_OFF_BATTLE_WORLD_MODEL` | `0x518` | `0x528` | `BattleModel.WorldEntitiesModel` (`rlw`) |
| `RR_OFF_BATTLE_PLAYER_BATTLE` | `0x4B8` | `0x450` | `BattleModel.PlayerBattleModel` (`rhu`) |
| `RR_OFF_BATTLE_VOICE_ROOM` | `0x648` | `0x650` | `BattleModel.VoiceChatBattleRoomModel` (`oub`, macro only, unused) |

### BattleEntitiesModel (`pct`)

| Macro | Offset | Previous | Field |
| --- | --- | --- | --- |
| `RR_OFF_BATTLE_WORLD` | `0x60` | `0xD8` | `_worldEntitiesModel` (`rlw`) |
| `RR_OFF_BATTLE_MODELS` | `0x50` | `0x58` | `_models` (`Dictionary<int, izi>`) |
| `RR_OFF_BATTLE_SLOTS` | `0x78` | `0x98` | `_characterSlotModel` (`ClientCharacterSlotsModel` `syb`; its `+0x18` is `Dictionary<int, ant>`) |
| `RR_OFF_BATTLE_PHYSICS_SCENE` | `0xC0` | `0x48` | `_physicsSceneModel` (`PhysicsSceneModel` `rhk`) |

### Updaters

| Macro | Offset | Previous | Field |
| --- | --- | --- | --- |
| `RR_OFF_VIEWS_BATTLE` | `0xC0` | `0x150` | `BattleEntitiesUpdater` (`ped`) `_battleEntitiesModel` (`psz`) |
| `RR_OFF_VIEWS_CHARACTERS` | `0xC8` | `0xE8` | `_characterEntityViews` (`Dictionary<int, foc>`) |
| `RR_OFF_VIEWS_CARS` | `0x110` | `0x118` | `_carEntityViews` (`Dictionary<int, ubn>`) |
| `RR_OFF_VIEWS_HELICOPTERS` | `0x118` | `0x120` | `_helicopterEntityViews` (`Dictionary<int, ivm>`) |
| `RR_OFF_VIEWS_MODEL` | `0x30` | `0x158` | `_battleModel` (`pen`) |
| `RR_OFF_AIM_BATTLE` | `0x18` | `0x48` | `BattleAimTargetUpdater` (`hfy`) `_battleEntitiesModel` (`psz`) |
| `RR_OFF_AIM_BRAIN` | `0x60` | `0x18` | `_cinemachineBrain` (`CinemachineBrain`; nested `hfy.hfs` is at `hfy+0x58`, brain pointer at field `+0x08` -> `0x60`) |
| `RR_OFF_BRAIN_FOV` | `0x90` | `0x90` | `CinemachineBrain.m_CameraState.Lens.FieldOfView` (layout unchanged) |
| `RR_OFF_BRAIN_RAW_POS` | `0x100` | `0x100` | `CinemachineBrain.m_CameraState.RawPosition` (layout unchanged) |

`CinemachineBrain` (#28791) layout is unchanged; `m_CameraState.RawOrientation` is at `+0x10C`.

## 5. World model and other layouts (unchanged)

`WorldEntitiesModel` (`rlw`) kept its layout and offsets: the first 143 fields through `+0x3F8` and all marker/slot/hiding/vehicle macros match `27672270`.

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

Verified unchanged on `27754565`:

- `BattleCharacterModel` (`aoy`): all 105 fields and every macro in `robrun_offsets.h` / `robrun_sdk_offsets.h` (`CHAR_WEAPON 0x150`, `CHAR_CROUCH 0x160`, `CHAR_STANCE 0x1F8`, `CHAR_PBM 0x260`, `CHAR_STATE 0x1E8`, `CHAR_SKELETON 0x138`, `CHAR_INVEH 0x1D0`, `LOOK_MODEL 0x70`, ...). The `0x1E8` field is declared as base `ank`; runtime objects are `BattleCharacterStateModel` (`ang`).
- `PlayerBattleModel` (`rhu`): `RR_OFF_PBM_DATA 0x10`. `AimTargetModel` (`pca`) layout verified.
- `BattleCharacterEntityView` (`foc`) view chain: `foc+0x28 = fol`, nested `fuv` / `fbk` transforms at `+0x20` / `+0x28` / `+0x30`.
- `LookDirectionModel` (`rga`), `TimeModel` (`szc`), `SkeletonModel` (`ray`) + `BoneConfig` (`egl`), and the generic wrappers `rnf` / `xew` kept their layouts.
- World markers, battle slots, hiding models, vehicles and their `robrun_sdk_offsets.h` macros are unchanged.
- Voice chat: `kvv` string-keyed dictionary moved from `0x18` to **`0x20`** (`RR_OFF_VOICE_STRING_MAP`); `mlc` participants remain at `0x38`; `mlz` offsets unchanged; `pgu` mappings verified; `oub` offsets unchanged.

## 6. Camera (`BattleCameraModel` = `hxq`, 8 instance fields)

| Macro | Offset | Previous (`27672270` `kjt`) | Field |
| --- | --- | --- | --- |
| `RR_OFF_CAM_ROT` | `0x10` | `0x20` | raw rotation quaternion `donf` (**authoritative view basis**) |
| `RR_OFF_CAM_LOOK_ROT` | `0x4C` | `0x10` | derived look quaternion `dont` |
| `RR_OFF_CAM_FWD` | `0x40` | `0x40` | stored `Forward` Vector3 `donw` (fallback) |
| `RR_OFF_CAM_POS` | `0x5C` | `0x4C` | position Vector3 `donq` (**authoritative camera position**) |
| `RR_OFF_CAM_UP` | `0x30` | `0x58` | stored `Up` Vector3 `donk` (fallback) |
| `RR_OFF_CAM_RIGHT` | `0x68` | `0x64` | stored `Right` Vector3 `donx` (fallback) |
| `RR_OFF_CAM_DIST` | `0x3C` | `0x70` | follow-target scalar float `donm` |
| - | `0x20` | - | extra quaternion `dong` (private, not read) |

All eight are private `<name>k__BackingField` instance fields; the old build's `kjt` had 10 fields. The stored vector fields at `0x30/0x40/0x68` are only a fallback: the live view basis is derived from the raw rotation quaternion at `+0x10`. Field roles were cross-checked against `hxq` methods `endw` (RVA `0x12D2690`) and `hxv.cujh` (RVA `0x12D2E10`), plus transform helpers `GetPositionAndRotation` (`0x71D5C30`), `get_right` (`0x71DB890`), `get_up` (`0x71DBA80`), `get_forward` (`0x71DAF10`), `get_position` (`0x71DB7F0`), `CinemachineComponentBase.get_FollowTarget` (`0x69932A0`) and `Object.op_Implicit` (`0x71CB5D0`).

`CinemachineBrain` FOV is read from `brain+0x90` and raw camera position from `brain+0x100`, unchanged from `27672270`.

## 7. When the game updates

1. Locate the new `GameAssembly.dll` / `global-metadata.dat` under `D:\SteamLibrary\steamapps\common\Rob Run` and record SHA-256 fingerprints.
2. Decrypt `global-metadata.dat` offline (recover the AES key material from `GameAssembly.dll`), dump with `Il2CppDumper_v39` into `dump_<buildid>/`, and parse the types into `tools/types_<buildid>.pkl`.
3. Align old -> new types structurally (`tools/align_<buildid>.pkl`); never trust obfuscated leaf names, pickled namespaces or generic `name` truncation.
4. Re-derive raw runtime names from the decrypted metadata (remember backtick arity for generics), update `g_class_aliases` in `rr_unity.c`, and re-check every macro in `robrun_offsets.h` / `robrun_sdk_offsets.h` by field type and order.
5. Rebuild, run elevated `tools/rebuild-restart.ps1`, and verify in `%APPDATA%\RobRun\overlay-diag.log` (`READ ... cam=1 count>0`, `RENDER ... camvalid=1`, `CAM`, `AIM pick`). Only then mark the build live-verified. Re-probe `RR_CLS_OFF_*` in the live metadata region if fast class resolution is desired; otherwise the validated fallback path is used.

## 8. Historical: build `27672270` (live-verified 2026-12-26)

Fingerprints (superseded by section 1):

| Input | SHA-256 |
| --- | --- |
| `GameAssembly.dll` | `fa80731f1ab3be51371f96bca09962004ab08019119fe308a628e3d339165b9d` |
| `global-metadata.dat` (encrypted) | `5c50eda2905104faa0c55afb606186fcd17d43e1896e90b97955535679159026` |
| `ROB RUN.exe` | `52d68cca695756d24af94b442fdb46aad7200da06cc529ef75fa220b7ca17d48` |

That build's full alias table and per-macro values are in git history (commit `d4f978c` and earlier). Its live validation evidence:

- Process `ROB RUN` pid `10792`, image base `0x7ff7e5d30000`; overlay pid `27584` built `02:44:17`, launched with `ROBRUN_DIAG=1`.
- Discovery: `READ ... pid=10792 img=7ff7e5d30000 world=1796e955000 disc=1 count=170 cam=1 fov=60.0`.
- `WD ... gworld=1796e955000 gcam=178f79cfd00 n=9 views=1796f593c40 aim=178e934e690` (battle views and aim updater resolved).
- Camera: `CAM t=86602375 m=178f79cfd00 pos=-26.894,6.165,39.520 rot=-0.0361,-0.9068,0.0793,-0.4125 look=-0.0793,-0.4125,-0.0361,0.9068 dist=5.68 fwd=0.742,-0.174,-0.647 right=-0.657,-0.000,-0.754 up=0.131,0.985,-0.114`.
- ESP: `RENDER ... nrender=164..241 camvalid=1 focused=1`; local player `nbones=7`, remote players `nbones=94 rig=1`; cleaned players-only profile `READ ... count=12`, `RENDER ... nrender=12 camvalid=1`.
- Aim assist: `AIM t=86725740 pick id=70384 addr=178ea997a80 dist=60 dx=91.9 dy=-16.3 fov=60.0 dt=64 step=64,-16 ... locked=1`, followed by `dx=66.8 step=64,-18` and `dx=46.0 step=45,-29`.
- Fast class base in that live process: metadata region `0x176e0000000`, slots `0x176e2cca7a0` (character), `0x176e28a0910` (camera), `0x176e2c69190` (world); all three validated. Old `BattleCharacterModel` = `ilb`, `BattleCameraModel` = `kjt`, `WorldEntitiesModel` = `eqj`, `BattleModel` = `zdd`.
