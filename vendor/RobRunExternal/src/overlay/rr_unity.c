/* rr_unity.c - IL2CPP object helpers (see rr_unity.h for the layout map). */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <string.h>

#include "rr_mem.h"
#include "rr_unity.h"

uint64_t u_klass(uint64_t obj) {
    if (!PL(obj)) return 0;
    uint64_t k = rr_u64(obj);
    return PL(k) ? k : 0;
}

int u_class_name(uint64_t klass, char* out, size_t n) {
    if (!out || n == 0) return 0;
    out[0] = 0;
    if (!PL(klass)) return 0;
    uint64_t namep = rr_u64(klass + U_CLASS_NAME);
    if (!PL(namep)) return 0;
    /* Class names are NUL-terminated ASCII in the metadata, but a short name
     * can sit at the very end of a committed page: a 160-byte read then fails
     * with STATUS_PARTIAL_COPY even though the string is fine. Retry with
     * shorter windows instead of pretending the name is unreadable. */
    static const size_t tries[] = { 160, 96, 64, 32, 16, 8 };
    char tmp[160];
    size_t got = 0;
    for (size_t t = 0; t < sizeof(tries) / sizeof(tries[0]); t++) {
        size_t want = tries[t];
        if (want > sizeof(tmp)) want = sizeof(tmp);
        if (rr_read(namep, tmp, want)) { got = 0; break; }
        got = 1;
    }
    if (got) return 0;                 /* every window failed */
    tmp[sizeof(tmp) - 1] = 0;
    size_t i = 0;
    while (i + 1 < sizeof(tmp) && i + 1 < n && tmp[i]) { out[i] = tmp[i]; i++; }
    out[i] = 0;
    return i > 0;
}

/* Build-independent clean class name -> runtime class name in the obfuscated
 * release build. Managed game classes are renamed to short lowercase names;
 * framework types (Dictionary, List, String, Func, ...) are not. */
static const struct { const char* clean; const char* runtime; } g_class_aliases[] = {
    { "UnityEntry", "vtt" },
    { "Game", "ago" },
    { "GameModel", "agk" },
    { "BattleModel", "zdd" },
    { "BattleEntitiesModel", "zxl" },
    { "BattleEntitiesUpdater", "zxq" },
    { "BattleAimTargetUpdater", "kuc" },
    { "BattleCameraModel", "kjt" },
    { "BattleCharacterModel", "ilb" },
    { "PlayerBattleModel", "yop" },
    { "WorldEntitiesModel", "eqj" },
    { "WorldModel", "eqv" },
    { "CarModel", "iii" },
    { "HelicopterModel", "ycq" },
    { "DoorModel", "ymh" },
    { "ContainerModel", "igd" },
    { "CrouchModel", "isy" },
    { "BattleStanceModel", "ilk" },
    { "HideObjectModel", "ywm" },
    { "LootModel", "yhy" },
    { "VehicleLootModel", "ygh" },
    { "InteractPositionModel", "ywl" },
    { "PositionModel", "yzq" },
    { "TransformModel", "ydv" },
    { "CharacterTransformModel", "ydi" },
    { "CharacterReplicatedTransformModel", "idd" },
    { "InVehicleModel", "ycd" },
    { "HealthModel", "yjx" },
    { "WeaponModel", "ysv" },
    { "BattleCharacterData", "bbp" },
    { "BattleCharacterCommonData", "bbh" },
    { "BattleCharacterPrivateData", "bbw" },
    { "BattleCharacterPublicData", "bbc" },
    { "BattleCharacterSlotData", "bbf" },
    { "BattleCharacterSlotModel", "izw" },
    { "BattleCharacterSlotsModel", "izc" },
    { "BattleCharacterStateModel", "izn" },
    { "CharacterHideObjectStateModel", "idv" },
    { "LocationHideObjectDescription", "dxl" },
    { "VehicleSeatData", "bki" },
    { "HitBoxesModel", "ycr" },
    { "AimTargetModel", "zgf" },
    { "DoorStateModel", "yma" },
    { "BattleCharacterEntityView", "hzm" },
    { "BattleCharacterSlotDescription", "gfi" },
    { "VehicleSeatsModel", "ygr" },
    { "CarEntityView", "urb" },
    { "HelicopterEntityView", "nma" },
    { "PlayerRoleDescription", "evl" },
    { "InventoryItemDescription", "xqf" },
    { "DoorStateDescription", "dyz" },
    { "LootNodeLootDescription", "xcu" },
    { "LocationLootNodeDescription", "xcr" },
    { "RandomLootObjectModel", "ynq" },
    { "LootNodeModel", "yhd" },
    { "LootObjectItemDescription", "xwq" },
    { "RandomLootObjectDescription", "xcg" },
    { "TimeModel", "vxo" },
    { "PhysicsSceneModel", "yof" },
    { "PhysicsData", "epy" },
    { "PhysicsRegularGridData", "epp" },
    { "PhysicsShapesData", "ekr" },
    { "PhysicsStaticShapesData", "erv" },
    { "BVHTreeData", "emo" },
    { "BattleEntityIdData", "bbm" },
    { "BoolData", "jjt" },
    { "IntData", "jjf" },
    { "ClientCharacterSlotsModel", "vbm" },
    { "VoiceChatBattleRoomModel", "rom" },
    { "VoiceChatParticipantsModel", "tqq" },
    { "VoiceChatBattleParticipantModel", "zhc" },
    { "VoiceChatRoomParticipantModel", "wse" },
    { "VoiceChatRoomModel", "wsx" },
    { "Enum`1", "jft`1" },
    { "ReadOnlyEnum`1", "jff`1" },
    { "ReferenceData`1", "jmg`1" },
    { "ReferenceMapData`2", "jjk`2" },
    { "PrimitiveModel`1", "yzw`1" },
    { "IPrimitiveData`1", "jjh`1" },
    { "IPrimitiveModel`1", "yzp`1" },
    { "PhysicsLinkedListData", "ejc`1" },
    { "PhysicsLinkedListData`1", "ejc`1" },
    { "PhysicsShapeLinkedListData", "ekz`1" },
    { "PhysicsShapeLinkedListData`1", "ekz`1" },
    { "PhysicsLinkedListLinksData", "ejf" },
    { "<>c__DisplayClass5_0`1", "ga`1" },
    { "<>c__DisplayClass46_0", "xcl" },
    { "<>c__DisplayClass3_0", "gvw" },
};

const char* rr_runtime_class_name(const char* clean) {
    if (!clean) return clean;
    for (size_t i = 0; i < sizeof(g_class_aliases) / sizeof(g_class_aliases[0]); ++i)
        if (!_stricmp(clean, g_class_aliases[i].clean)) return g_class_aliases[i].runtime;
    return clean;
}

int u_is(uint64_t obj, const char* qualified) {
    uint64_t k = u_klass(obj);
    if (!k || !qualified) return 0;
    char name[160];
    if (!u_class_name(k, name, sizeof(name))) return 0;

    /* Accept both "Type" and "Namespace.Type"; the runtime does not always
     * report the namespace the dump uses for nested or global types. */
    const char* dot = strrchr(qualified, '.');
    const char* clean = dot ? dot + 1 : qualified;
    if (!_stricmp(name, rr_runtime_class_name(clean))) return 1;
    return !_stricmp(name, qualified);
}

int u_string(uint64_t str, char* out, size_t n) {
    if (!out || n == 0) return 0;
    out[0] = 0;
    if (!PL(str)) return 0;
    int32_t len = rr_i32(str + U_STR_LEN);
    if (len <= 0 || len > 4096) return 0;
    wchar_t wbuf[1025];
    if (len > 1024) len = 1024;
    if (!rr_read(str + U_STR_CHARS, wbuf, (size_t)len * 2)) return 0;
    wbuf[len] = 0;
    int written = WideCharToMultiByte(CP_UTF8, 0, wbuf, len, out, (int)n - 1, NULL, NULL);
    if (written <= 0) { out[0] = 0; return 0; }
    out[written < (int)n - 1 ? written : (int)n - 1] = 0;
    return written;
}

int u_dict(uint64_t dict, int* count, uint64_t* entries, int* stride_hint) {
    if (count) *count = 0;
    if (entries) *entries = 0;
    if (!PL(dict)) return 0;
    int32_t n = rr_i32(dict + U_DICT_COUNT);
    uint64_t ent = rr_u64(dict + U_DICT_ENTRIES);
    if (n <= 0 || n > 100000 || !PL(ent)) return 0;
    if (count) *count = n;
    if (entries) *entries = ent + U_ARR_DATA;
    if (stride_hint) *stride_hint = 0x18;   /* Dictionary<int, TRef> in IL2CPP */
    return n;
}
