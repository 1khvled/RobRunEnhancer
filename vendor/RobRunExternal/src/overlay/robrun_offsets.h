/* robrun_offsets.h - Managed field offsets for the obfuscated release build.
 *
 * Build: ROB RUN appid 4262460, build 27650318 (EAC_EOS).
 * Class names are obfuscated; the clean->runtime class alias table lives in
 * rr_unity.c (rr_runtime_class_name / u_is).
 *
 * Offsets were re-derived field-by-field against the new IL2CPP dump by
 * matching semantic field type and order, not the old raw field index.
 */
#ifndef ROBRUN_OFFSETS_H
#define ROBRUN_OFFSETS_H

#define RR_OFF_WEM_BATTLE_CHARS     0x18u   /* WorldEntitiesModel._battleCharacters (Dictionary<int, BattleCharacterModel>) */
#define RR_OFF_WEM_VEHICLES         0x58u   /* legacy WorldEntitiesModel._vehicles (unused) */
#define RR_OFF_CHAR_ID              0x38u   /* BattleCharacterModel.Id */
#define RR_OFF_CHAR_DATA            0x40u   /* BattleCharacterModel.Data */
#define RR_OFF_CHAR_CONFIG          0x48u   /* BattleCharacterModel.Config */
#define RR_OFF_CHAR_TRANSFORM       0x58u   /* BattleCharacterModel.Transform (ITransformModel; runtime CharacterTransformModel) */
#define RR_OFF_CHAR_REPL_TRANSFORM  0x60u   /* BattleCharacterModel.ReplicatedTransform */
#define RR_OFF_CHAR_ISDEAD          0xF0u   /* stale/unused */
#define RR_OFF_CHAR_PRIVATE         0x10u   /* BattleCharacterModel.PrivateModel (unused) */
#define RR_OFF_CTM_X                0x10u   /* CharacterTransformModel float X */
#define RR_OFF_CTM_Y                0x14u   /* CharacterTransformModel float Y */
#define RR_OFF_CTM_Z                0x18u   /* CharacterTransformModel float Z */
#define RR_OFF_CTM_PITCH            0x1Cu   /* CharacterTransformModel float Pitch */
#define RR_OFF_CTM_YAW              0x20u   /* CharacterTransformModel float Yaw */
#define RR_OFF_CTM_ROLL             0x24u   /* CharacterTransformModel float Roll */
#define RR_OFF_TRANSFORM_X          0x10u   /* TransformModel._x (wrapper) */
#define RR_OFF_TRANSFORM_Y          0x18u   /* TransformModel._y (wrapper) */
#define RR_OFF_TRANSFORM_Z          0x20u   /* TransformModel._z (wrapper) */
#define RR_OFF_TRANSFORM_RX         0x28u   /* TransformModel._rx (wrapper) */
#define RR_OFF_TRANSFORM_RY         0x30u   /* TransformModel._ry (wrapper) */
#define RR_OFF_TRANSFORM_RZ         0x38u   /* TransformModel._rz (wrapper) */
#define RR_OFF_RTRANSFORM_POS       0x10u   /* CharacterReplicatedTransformModel._position (wrapper) */
#define RR_OFF_RTRANSFORM_RX        0x18u   /* CharacterReplicatedTransformModel._rx (wrapper) */
#define RR_OFF_RTRANSFORM_RY        0x20u   /* CharacterReplicatedTransformModel._ry (wrapper) */
#define RR_OFF_RTRANSFORM_RZ        0x28u   /* CharacterReplicatedTransformModel._rz (wrapper) */
#define RR_OFF_DATA_COMMON          0x20u   /* BattleCharacterData.CommonData */
#define RR_OFF_DATA_PRIVATE         0x28u   /* BattleCharacterData.PrivateData */
#define RR_OFF_DATA_PUBLIC          0x30u   /* BattleCharacterData.PublicData */
#define RR_OFF_COMMON_ROLE          0x20u   /* BattleCharacterCommonData.Role (IPrimitiveData<PlayerRoleDescription>) */
#define RR_OFF_PRIVATE_HEALTH       0x38u   /* BattleCharacterPrivateData.Health (IPrimitiveData<int>) */
#define RR_OFF_PUBLIC_ARMOR         0x38u   /* BattleCharacterPublicData.HasArmor (IPrimitiveData<bool>) */
#define RR_OFF_PUBLIC_NICKNAME      0x48u   /* BattleCharacterPublicData.Nickname (IPrimitiveData<string>) */
#define RR_OFF_CHAR_WEAPON          0x150u  /* BattleCharacterModel.Weapon (IWeaponModel; runtime WeaponModel) */
#define RR_OFF_CHAR_CROUCH          0x160u  /* BattleCharacterModel.CrouchModel */
#define RR_OFF_CHAR_STANCE          0x1F8u  /* BattleCharacterModel.BattleStanceModel */
#define RR_OFF_CHAR_PBM             0x260u  /* BattleCharacterModel.PlayerBattleModel */
#define RR_OFF_WEAPON_ITEM          0x10u   /* WeaponModel._itemInHands */
#define RR_OFF_CROUCH_BOOL          0x10u   /* CrouchModel._isCrouching (BoolData wrapper) */
#define RR_OFF_STANCE_REF           0x18u   /* BattleStanceModel._battleStance (wrapper) */
#define RR_OFF_PBM_DATA             0x10u   /* PlayerBattleModel.Data */
#define RR_OFF_CAM_DIST             0x10u   /* BattleCameraModel.DistanceToFollowTarget (float) */
#define RR_OFF_CAM_LOOK_ROT         0x14u   /* derived quaternion (_flip * Orientation) */
#define RR_OFF_CAM_V24              0x24u   /* Vector3 updated by camera controller */
#define RR_OFF_CAM_V30              0x30u   /* Vector3 updated by camera controller */
/* The stored vector fields at 0x3c/0x48/0x54 are only a fallback: the live
 * view basis is derived from the Orientation quaternion at +0x60. */
#define RR_OFF_CAM_FWD              0x3Cu   /* stored Vector3 field */
#define RR_OFF_CAM_RIGHT            0x48u   /* stored Vector3 field */
#define RR_OFF_CAM_UP               0x54u   /* stored Vector3 field */
#define RR_OFF_CAM_ROT              0x60u   /* BattleCameraModel.Orientation (Quaternion) */
#define RR_OFF_CAM_POS              0x70u   /* BattleCameraModel.Position (Vector3) */
#define RR_OFF_HEALTH_VALUE         0x10u   /* HealthModel._health (IPrimitiveData<int>) */
#define RR_OFF_HEALTH_DEAD          0x18u   /* HealthModel._isDead */
#define RR_OFF_HEALTH_MAX           0x20u   /* HealthModel._maxAmount */

/* Static-field globals are not resolved for the obfuscated build; discovery
 * uses the live object graph and validated scans instead. */
#define RR_SF_WORLDMODEL            0u
#define RR_SF_BATTLECAMERAMODEL     0u
#define RR_SF_WORLDENTITIESMODEL    0u
#define RR_SF_BATTLECHARACTERMODEL  0u

#endif /* ROBRUN_OFFSETS_H */
