/* rr_license.c - Offline one-device license and best-effort tamper resistance.
 *
 * A license key looks like RR1.<base64url(payload)>.<base64url(r||s)>:
 *   payload = ASCII "v=1;mc=<Machine ID>;plan=full;iat=<unix>[;ord=..][;name=..]"
 *   signature = ECDSA P-256 / SHA-256 (raw r||s), verified with CNG/BCrypt.
 * Only the public key is embedded here. The private key stays with the seller
 * (tools\license-keygen.ps1; never committed).
 *
 * Free "friend" unlocks use a separate path: an issued code is checked against
 * a salted SHA-256 hash (E_FRIEND_KEY, obfuscated; the code itself is never
 * stored in this source or the binary) and saved as RRF1.<machine id>.<hmac>,
 * a token that only verifies on the same Machine ID.
 *
 * The Machine ID is a Crockford-base32 fingerprint of Windows MachineGuid,
 * SMBIOS system UUID and the system volume serial. Hardware/OS changes alter
 * it and require a reissued key (documented policy).
 *
 * This is best-effort protection, not a guarantee: repacking strings and a
 * public-key signature check raises the bar for casual copying and patching,
 * but a determined reverse engineer can still bypass an offline client-only
 * check. Stronger protection needs a commercial protector (VMProtect/Themida
 * or similar) and/or a server-side activation service.
 */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <bcrypt.h>
#include <intrin.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <wchar.h>

#include "rr_license.h"

#ifndef BCRYPT_ECDSA_P256_ALGORITHM
#define BCRYPT_ECDSA_P256_ALGORITHM L"ECDSA_P256"
#endif

#define LIC_CELLS 6
#define LIC_REFRESH_MS 2000u
#define LIC_TOKEN_MAX 1400
#define LIC_PAYLOAD_MAX 384

/* Obfuscated literals and public key (XOR-encoded so plain strings / keys do
 * not sit in the binary). Regenerate only with the seller keygen workflow. */
static const unsigned char E_PUBKEY[72] = {
    0xE2, 0xF7, 0x92, 0xFF, 0xFB, 0xE8, 0xF5, 0x02, 0xD6, 0xCF, 0x22, 0x80,
    0xEB, 0x01, 0x4E, 0x40, 0xF5, 0xBC, 0x21, 0xE5, 0x58, 0x42, 0x7C, 0x66,
    0x5F, 0x30, 0x1C, 0xEA, 0x1D, 0x0E, 0xDB, 0x63, 0xDA, 0x7A, 0x37, 0xC7,
    0x15, 0xA0, 0x77, 0x3A, 0xDD, 0xDD, 0x0F, 0x8D, 0xD1, 0xC6, 0xF5, 0x37,
    0x7B, 0x4D, 0x40, 0xAF, 0xF7, 0xA5, 0xD9, 0x0C, 0xE3, 0x22, 0xB4, 0x45,
    0xE0, 0x35, 0x9A, 0xFE, 0x82, 0x50, 0x37, 0x97, 0xBA, 0x84, 0x6C, 0xEB
};
static const unsigned char E_REG_CRYPTO[31] = {
    0x08, 0x37, 0xD3, 0xE6, 0x98, 0xAD, 0x5B, 0x63, 0x1F, 0x2D, 0x14, 0xF9,
    0xC5, 0xBB, 0x82, 0x61, 0x4D, 0x3C, 0x39, 0xC1, 0xED, 0xC5, 0xA9, 0x82,
    0x7C, 0x57, 0x3F, 0x0B, 0xF7, 0xCC, 0xB8
};
static const unsigned char E_REG_GUID[11] = {
    0x16, 0x19, 0xF6, 0xDA, 0xA6, 0x82, 0x6C, 0x61, 0x36, 0x09, 0x19
};
static const unsigned char E_LICENSE_FILE[11] = {
    0x37, 0x11, 0xF6, 0xD7, 0xA1, 0x9F, 0x6C, 0x08, 0x28, 0x05, 0x04
};
static const unsigned char E_ROBRUN_DIR[6] = {
    0x09, 0x17, 0xF7, 0xE0, 0xBA, 0x82
};
static const unsigned char E_TOKEN_PREFIX[4] = {
    0x09, 0x2A, 0xA4, 0x9C
};
static const unsigned char E_K32_DLL[12] = {
    0x30, 0x1D, 0xE7, 0xDC, 0xAA, 0x80, 0x3A, 0x14, 0x6D, 0x04, 0x11, 0xF6
};
static const unsigned char E_IS_DEBUGGER[17] = {
    0x12, 0x0B, 0xD1, 0xD7, 0xAD, 0x99, 0x6E, 0x41, 0x26, 0x12, 0x2D, 0xE8,
    0xD2, 0xA7, 0x94, 0x60, 0x5F
};
static const unsigned char E_CHECK_REMOTE[26] = {
    0x18, 0x10, 0xF0, 0xD1, 0xA4, 0xBE, 0x6C, 0x4B, 0x2C, 0x14, 0x18, 0xDE,
    0xD2, 0xB6, 0x84, 0x69, 0x4C, 0x2D, 0x17, 0xD2, 0xED, 0xD9, 0xAA, 0x93,
    0x7D, 0x44
};
static const unsigned char E_NTDLL_DLL[9] = {
    0x35, 0x0C, 0xF1, 0xDE, 0xA3, 0xC2, 0x6D, 0x4A, 0x2F
};
static const unsigned char E_NT_QUERY[25] = {
    0x15, 0x0C, 0xC4, 0xC7, 0xAA, 0x9E, 0x70, 0x6F, 0x2D, 0x06, 0x12, 0xE8,
    0xDA, 0xB5, 0x85, 0x67, 0x44, 0x26, 0x35, 0xF0, 0xF0, 0xDF, 0xBC, 0x85,
    0x60
};
/* Friend-code key = SHA-256("RR-FRIEND-v1|" + lowercase code), XOR-obfuscated
 * like the public key so neither the code nor the raw hash sits in the file. */
static const unsigned char E_FRIEND_KEY[32] = {
    0xCB, 0x81, 0xA8, 0x30, 0x62, 0x2B, 0xFA, 0xA1, 0x1E, 0x40, 0xE1, 0x5B,
    0x3D, 0x16, 0xD9, 0xCB, 0xC9, 0xFD, 0xBD, 0xED, 0x1E, 0x9B, 0x3F, 0xF6,
    0xFF, 0x4B, 0x94, 0x7E, 0x51, 0x23, 0x06, 0x63
};
static const unsigned char E_FRIEND_PREFIX[5] = {
    0x09, 0x2A, 0xD3, 0x83, 0xE1
};

static void xs_dec(char* out, const unsigned char* enc, size_t n) {
    for (size_t i = 0; i < n; ++i)
        out[i] = (char)(enc[i] ^ (unsigned char)(0x5B + (int)i * 29));
    out[n] = 0;
}

static INIT_ONCE g_once = INIT_ONCE_STATIC_INIT;
static CRITICAL_SECTION g_cs;
static char g_machine[RR_LICENSE_CODE_LEN + 1];
static volatile LONG g_cells[LIC_CELLS];
static volatile LONG g_last_refresh;
static int g_status = RR_LIC_STATUS_MISSING;
static char g_plan[16];
static char g_holder[40];

static int lic_sha256(const void* data, size_t len, unsigned char out[32]) {
    BCRYPT_ALG_HANDLE alg = NULL;
    BCRYPT_HASH_HANDLE hash = NULL;
    int ok = 0;
    if (BCryptOpenAlgorithmProvider(&alg, BCRYPT_SHA256_ALGORITHM, NULL, 0) < 0) return 0;
    if (BCryptCreateHash(alg, &hash, NULL, 0, NULL, 0, 0) >= 0) {
        ok = BCryptHashData(hash, (PUCHAR)data, (ULONG)len, 0) >= 0 &&
             BCryptFinishHash(hash, out, 32, 0) >= 0;
        BCryptDestroyHash(hash);
    }
    BCryptCloseAlgorithmProvider(alg, 0);
    return ok;
}

static int lic_hmac_sha256(const unsigned char key[32], const void* data, size_t len,
                           unsigned char out[32]) {
    BCRYPT_ALG_HANDLE alg = NULL;
    BCRYPT_HASH_HANDLE hash = NULL;
    int ok = 0;
    if (BCryptOpenAlgorithmProvider(&alg, BCRYPT_SHA256_ALGORITHM, NULL,
                                    BCRYPT_ALG_HANDLE_HMAC_FLAG) < 0) return 0;
    if (BCryptCreateHash(alg, &hash, NULL, 0, (PUCHAR)key, 32, 0) >= 0) {
        ok = BCryptHashData(hash, (PUCHAR)data, (ULONG)len, 0) >= 0 &&
             BCryptFinishHash(hash, out, 32, 0) >= 0;
        BCryptDestroyHash(hash);
    }
    BCryptCloseAlgorithmProvider(alg, 0);
    return ok;
}

/* Decode the obfuscated friend-code key (the plaintext code is never stored). */
static void lic_friend_key(unsigned char key[32]) {
    for (int i = 0; i < 32; ++i)
        key[i] = (unsigned char)(E_FRIEND_KEY[i] ^ (unsigned char)(0xA7 + i * 13));
}

/* Compare a typed friend code (case-insensitive) against the salted hash. */
static int lic_is_friend_code(const char* clean) {
    char lower[80];
    size_t n = 0;
    if (!clean) return 0;
    for (const char* p = clean; *p; ++p) {
        if (n + 1 >= sizeof(lower)) return 0;
        char ch = *p;
        if (ch >= 'A' && ch <= 'Z') ch = (char)(ch + 32);
        lower[n++] = ch;
    }
    lower[n] = 0;
    if (n < 4) return 0;
    char material[112];
    int len = _snprintf_s(material, sizeof(material), _TRUNCATE, "RR-FRIEND-v1|%s", lower);
    unsigned char digest[32], key[32];
    memset(digest, 0, sizeof(digest));
    int ok = len > 0 && lic_sha256(material, (size_t)len, digest);
    lic_friend_key(key);
    unsigned char diff = 0;
    for (int i = 0; i < 32; ++i) diff |= (unsigned char)(digest[i] ^ key[i]);
    SecureZeroMemory(digest, sizeof(digest));
    SecureZeroMemory(key, sizeof(key));
    SecureZeroMemory(material, sizeof(material));
    SecureZeroMemory(lower, sizeof(lower));
    return ok && diff == 0;
}

static int lic_read_machine_guid(char* out, size_t cap) {
    char path_a[64], value_a[32];
    xs_dec(path_a, E_REG_CRYPTO, sizeof(E_REG_CRYPTO));
    xs_dec(value_a, E_REG_GUID, sizeof(E_REG_GUID));
    wchar_t path[64], value[32];
    for (size_t i = 0; path_a[i] && i + 1 < _countof(path); ++i) path[i] = (wchar_t)(unsigned char)path_a[i];
    size_t path_len = strlen(path_a);
    path[path_len] = 0;
    for (size_t i = 0; value_a[i] && i + 1 < _countof(value); ++i) value[i] = (wchar_t)(unsigned char)value_a[i];
    size_t value_len = strlen(value_a);
    value[value_len] = 0;

    DWORD size = 0, type = 0;
    if (RegGetValueW(HKEY_LOCAL_MACHINE, path, value,
                     RRF_RT_REG_SZ | RRF_SUBKEY_WOW6464KEY, &type, NULL, &size) != ERROR_SUCCESS ||
        size < 4 || size > 512)
        return 0;
    wchar_t buffer[128];
    if (size > sizeof(buffer)) return 0;
    if (RegGetValueW(HKEY_LOCAL_MACHINE, path, value,
                     RRF_RT_REG_SZ | RRF_SUBKEY_WOW6464KEY, &type, buffer, &size) != ERROR_SUCCESS)
        return 0;
    buffer[127] = 0;
    int written = WideCharToMultiByte(CP_UTF8, 0, buffer, -1, out, (int)cap, NULL, NULL);
    if (written <= 1) return 0;
    size_t length = strlen(out);
    while (length && (out[length - 1] == ' ' || out[length - 1] == '\r' || out[length - 1] == '\n'))
        out[--length] = 0;
    return length > 0;
}

static int lic_read_smbios_uuid(unsigned char uuid[16]) {
    DWORD size = GetSystemFirmwareTable('RSMB', 0, NULL, 0);
    if (size < 16 || size > (2u << 20)) return 0;
    unsigned char* buf = (unsigned char*)malloc(size);
    if (!buf) return 0;
    DWORD got = GetSystemFirmwareTable('RSMB', 0, buf, size);
    int ok = 0;
    if (got >= 16 && got <= size) {
        DWORD off = 8;
        int guard = 0;
        while (off + 4 <= got && guard++ < 256) {
            unsigned char type = buf[off];
            unsigned char len = buf[off + 1];
            if (len < 4 || off + len > got) break;
            if (type == 127) break;
            if (type == 1 && len >= 0x19) {
                memcpy(uuid, buf + off + 8, 16);
                ok = 1;
                break;
            }
            DWORD next = off + len;
            while (next + 1 < got && !(buf[next] == 0 && buf[next + 1] == 0)) ++next;
            if (next + 1 >= got) break;
            off = next + 2;
        }
    }
    free(buf);
    return ok;
}

static unsigned int lic_read_volume_serial(void) {
    wchar_t windows[MAX_PATH];
    if (!GetWindowsDirectoryW(windows, _countof(windows))) return 0;
    wchar_t root[4] = { windows[0], L':', L'\\', 0 };
    DWORD serial = 0;
    if (!GetVolumeInformationW(root, NULL, 0, &serial, NULL, NULL, NULL, 0)) return 0;
    return (unsigned int)serial;
}

static void lic_build_machine_code(char out[RR_LICENSE_CODE_LEN + 1]) {
    static const char crockford[] = "0123456789ABCDEFGHJKMNPQRSTVWXYZ";
    char guid[128];
    int have_guid = lic_read_machine_guid(guid, sizeof(guid));
    unsigned char uuid[16];
    int have_uuid = lic_read_smbios_uuid(uuid);
    if (have_uuid) {
        int all_zero = 1, all_ff = 1;
        for (int i = 0; i < 16; ++i) {
            if (uuid[i] != 0x00) all_zero = 0;
            if (uuid[i] != 0xFF) all_ff = 0;
        }
        if (all_zero || all_ff) have_uuid = 0;
    }
    unsigned int serial = lic_read_volume_serial();

    char material[320];
    int n = _snprintf_s(material, sizeof(material), _TRUNCATE, "RR-LIC-v1|%s|",
                        have_guid ? guid : "-");
    if (n < 0) n = 0;
    if (have_uuid) {
        for (int i = 0; i < 16 && (size_t)n + 3 < sizeof(material); ++i)
            n += _snprintf_s(material + n, sizeof(material) - (size_t)n, _TRUNCATE, "%02x", uuid[i]);
    } else if ((size_t)n + 2 < sizeof(material)) {
        material[n++] = '-';
    }
    if ((size_t)n + 2 < sizeof(material))
        _snprintf_s(material + n, sizeof(material) - (size_t)n, _TRUNCATE, "|%08lx", (unsigned long)serial);

    unsigned char digest[32];
    memset(digest, 0, sizeof(digest));
    lic_sha256(material, strlen(material), digest);

    char raw[17];
    uint32_t acc = 0;
    int bits = 0, k = 0;
    for (int i = 0; i < 10; ++i) {
        acc = (acc << 8) | digest[i];
        bits += 8;
        while (bits >= 5 && k < 16) {
            bits -= 5;
            raw[k++] = crockford[(acc >> bits) & 31u];
            if (bits) acc &= (1u << bits) - 1u;
        }
    }
    while (k < 16) raw[k++] = crockford[0];
    raw[16] = 0;
    for (int g = 0; g < 4; ++g) {
        memcpy(out + g * 5, raw + g * 4, 4);
        out[g * 5 + 4] = g < 3 ? '-' : 0;
    }
    out[RR_LICENSE_CODE_LEN] = 0;
}

static unsigned int lic_cookie(int index) {
    unsigned int h = 2166136261u;
    for (const unsigned char* p = (const unsigned char*)g_machine; *p; ++p) {
        h ^= *p;
        h *= 16777619u;
    }
    h ^= (unsigned int)(index + 1) * 0x9E3779B9u;
    h *= 16777619u;
    return h | 1u;
}

static LONG lic_cell_value(int index) {
    return (LONG)(lic_cookie(index) ^ (0x524C4300u + (unsigned int)index * 0x101u));
}

static int lic_cells_ok(void) {
    for (int i = 0; i < LIC_CELLS; ++i) {
        if (InterlockedCompareExchange(&g_cells[i], 0, 0) != lic_cell_value(i))
            return 0;
    }
    return 1;
}

static void lic_set_cells(int valid) {
    for (int i = 0; i < LIC_CELLS; ++i)
        InterlockedExchange(&g_cells[i], valid ? lic_cell_value(i) : 0);
}

typedef LONG (NTAPI* LIC_NT_QUERY)(HANDLE, ULONG, PVOID, ULONG, PULONG);
typedef BOOL (WINAPI* LIC_IS_DEBUGGER)(void);
typedef BOOL (WINAPI* LIC_CHECK_REMOTE)(HANDLE, PBOOL);

static int lic_debugger_detected(void) {
    char k32_name[24], is_name[32], remote_name[40], ntdll_name[24], nq_name[40];
    xs_dec(k32_name, E_K32_DLL, sizeof(E_K32_DLL));
    xs_dec(is_name, E_IS_DEBUGGER, sizeof(E_IS_DEBUGGER));
    xs_dec(remote_name, E_CHECK_REMOTE, sizeof(E_CHECK_REMOTE));
    xs_dec(ntdll_name, E_NTDLL_DLL, sizeof(E_NTDLL_DLL));
    xs_dec(nq_name, E_NT_QUERY, sizeof(E_NT_QUERY));

    wchar_t wk32[24], wnt[24];
    for (size_t i = 0; k32_name[i] && i + 1 < _countof(wk32); ++i) wk32[i] = (wchar_t)(unsigned char)k32_name[i];
    wk32[strlen(k32_name)] = 0;
    for (size_t i = 0; ntdll_name[i] && i + 1 < _countof(wnt); ++i) wnt[i] = (wchar_t)(unsigned char)ntdll_name[i];
    wnt[strlen(ntdll_name)] = 0;

    HMODULE k32 = GetModuleHandleW(wk32);
    if (k32) {
        LIC_IS_DEBUGGER is_dbg = (LIC_IS_DEBUGGER)(void*)GetProcAddress(k32, is_name);
        if (is_dbg && is_dbg()) return 1;
        LIC_CHECK_REMOTE check_remote = (LIC_CHECK_REMOTE)(void*)GetProcAddress(k32, remote_name);
        if (check_remote) {
            BOOL remote = FALSE;
            if (check_remote(GetCurrentProcess(), &remote) && remote) return 1;
        }
    }
    HMODULE ntdll = GetModuleHandleW(wnt);
    if (ntdll) {
        LIC_NT_QUERY query = (LIC_NT_QUERY)(void*)GetProcAddress(ntdll, nq_name);
        if (query) {
            ULONG_PTR port = 0;
            ULONG ret = 0;
            if (query(GetCurrentProcess(), 7 /* ProcessDebugPort */, &port, sizeof(port), &ret) >= 0 && port != 0)
                return 1;
            ULONG flags = 1;
            if (query(GetCurrentProcess(), 31 /* ProcessDebugFlags */, &flags, sizeof(flags), &ret) >= 0 && flags == 0)
                return 1;
            HANDLE object = NULL;
            if (query(GetCurrentProcess(), 30 /* ProcessDebugObjectHandle */, &object, sizeof(object), &ret) >= 0 &&
                object != NULL) {
                CloseHandle(object);
                return 1;
            }
        }
    }
#if defined(_M_X64)
    unsigned char* peb = (unsigned char*)(uintptr_t)__readgsqword(0x60);
    if (peb) {
        DWORD global = *(DWORD*)(peb + 0xBC);
        if (global & 0x70u) return 1;
    }
#endif
    return 0;
}

static int b64u_value(int ch) {
    if (ch >= 'A' && ch <= 'Z') return ch - 'A';
    if (ch >= 'a' && ch <= 'z') return ch - 'a' + 26;
    if (ch >= '0' && ch <= '9') return ch - '0' + 52;
    if (ch == '-') return 62;
    if (ch == '_') return 63;
    return -1;
}

static int b64u_decode(const char* text, size_t len, unsigned char* out, size_t cap) {
    if (len == 0 || (len & 3u) == 1u) return -1;
    uint32_t acc = 0;
    int bits = 0;
    size_t n = 0;
    for (size_t i = 0; i < len; ++i) {
        int value = b64u_value((unsigned char)text[i]);
        if (value < 0) return -1;
        acc = (acc << 6) | (uint32_t)value;
        bits += 6;
        if (bits >= 8) {
            bits -= 8;
            if (n >= cap) return -1;
            out[n++] = (unsigned char)((acc >> bits) & 0xFFu);
            if (bits) acc &= (1u << bits) - 1u;
        }
    }
    if (bits && (acc & ((1u << bits) - 1u))) return -1;
    return (int)n;
}

static size_t b64u_encode(const unsigned char* data, size_t len, char* out, size_t cap) {
    static const char alphabet[] = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_";
    uint32_t acc = 0;
    int bits = 0;
    size_t n = 0;
    for (size_t i = 0; i < len; ++i) {
        acc = (acc << 8) | data[i];
        bits += 8;
        while (bits >= 6) {
            bits -= 6;
            if (n + 1 >= cap) return 0;
            out[n++] = alphabet[(acc >> bits) & 63u];
        }
        if (bits) acc &= (1u << bits) - 1u;
    }
    if (bits) {
        if (n + 1 >= cap) return 0;
        out[n++] = alphabet[(acc << (6 - bits)) & 63u];
    }
    out[n] = 0;
    return n;
}

static int lic_verify_signature(const unsigned char* payload, size_t payload_len,
                                const unsigned char sig[64]) {
    unsigned char pub[72];
    for (int i = 0; i < 72; ++i)
        pub[i] = (unsigned char)(E_PUBKEY[i] ^ (unsigned char)(0xA7 + i * 13));
    uint32_t magic = 0, key_bits = 0;
    memcpy(&magic, pub, 4);
    memcpy(&key_bits, pub + 4, 4);
    if (magic != 0x31534345u /* "ECS1" */ || key_bits != 32u) {
        SecureZeroMemory(pub, sizeof(pub));
        return 0;
    }

    unsigned char digest[32];
    int ok = 0;
    if (lic_sha256(payload, payload_len, digest)) {
        BCRYPT_ALG_HANDLE alg = NULL;
        BCRYPT_KEY_HANDLE key = NULL;
        if (BCryptOpenAlgorithmProvider(&alg, BCRYPT_ECDSA_P256_ALGORITHM, NULL, 0) >= 0) {
            if (BCryptImportKeyPair(alg, NULL, BCRYPT_ECCPUBLIC_BLOB, &key, pub, sizeof(pub), 0) >= 0) {
                ok = BCryptVerifySignature(key, NULL, digest, sizeof(digest),
                                           (PUCHAR)sig, 64, 0) >= 0;
                BCryptDestroyKey(key);
            }
            BCryptCloseAlgorithmProvider(alg, 0);
        }
    }
    SecureZeroMemory(pub, sizeof(pub));
    return ok;
}

/* Verify token signature + structure, then bind it to this Machine ID. */
static int lic_check_token(const char* raw, char* holder, size_t holder_cap,
                           char* plan, size_t plan_cap) {
    if (!raw) return RR_LIC_STATUS_INVALID;
    char tok[LIC_TOKEN_MAX + 1];
    size_t n = 0;
    for (const char* p = raw; *p; ++p) {
        if (*p == ' ' || *p == '\t' || *p == '\r' || *p == '\n') continue;
        if (n >= LIC_TOKEN_MAX) return RR_LIC_STATUS_INVALID;
        tok[n++] = *p;
    }
    tok[n] = 0;

    char prefix[8];
    xs_dec(prefix, E_TOKEN_PREFIX, sizeof(E_TOKEN_PREFIX));
    size_t prefix_len = strlen(prefix);
    if (n < prefix_len + 16 || strncmp(tok, prefix, prefix_len) != 0)
        return RR_LIC_STATUS_INVALID;
    const char* first = tok + prefix_len;
    const char* dot = strchr(first, '.');
    if (!dot || dot == first) return RR_LIC_STATUS_INVALID;
    const char* sig_text = dot + 1;
    if (!*sig_text || strchr(sig_text, '.')) return RR_LIC_STATUS_INVALID;

    unsigned char payload[LIC_PAYLOAD_MAX + 1];
    int payload_len = b64u_decode(first, (size_t)(dot - first), payload, LIC_PAYLOAD_MAX);
    if (payload_len < 8) return RR_LIC_STATUS_INVALID;
    for (int i = 0; i < payload_len; ++i)
        if (payload[i] < 0x20 || payload[i] > 0x7E) return RR_LIC_STATUS_INVALID;

    unsigned char sig[64];
    if (b64u_decode(sig_text, strlen(sig_text), sig, sizeof(sig)) != 64)
        return RR_LIC_STATUS_INVALID;
    if (!lic_verify_signature(payload, (size_t)payload_len, sig))
        return RR_LIC_STATUS_INVALID;

    char text[LIC_PAYLOAD_MAX + 1];
    memcpy(text, payload, (size_t)payload_len);
    text[payload_len] = 0;

    char mc[RR_LICENSE_CODE_LEN + 1] = "";
    char local_plan[16] = "";
    char local_holder[40] = "";
    int have_v = 0, have_mc = 0, have_plan = 0, have_iat = 0, have_ord = 0, have_name = 0;
    char* cursor = text;
    while (cursor && *cursor) {
        char* semi = strchr(cursor, ';');
        if (semi) *semi = 0;
        char* eq = strchr(cursor, '=');
        if (!eq) return RR_LIC_STATUS_INVALID;
        *eq = 0;
        const char* key = cursor;
        const char* value = eq + 1;
        if (!strcmp(key, "v")) {
            if (have_v++ || strcmp(value, "1")) return RR_LIC_STATUS_INVALID;
        } else if (!strcmp(key, "mc")) {
            if (have_mc++ || strlen(value) != RR_LICENSE_CODE_LEN) return RR_LIC_STATUS_INVALID;
            memcpy(mc, value, RR_LICENSE_CODE_LEN + 1);
        } else if (!strcmp(key, "plan")) {
            if (have_plan++ || strcmp(value, "full")) return RR_LIC_STATUS_INVALID;
            strcpy_s(local_plan, sizeof(local_plan), value);
        } else if (!strcmp(key, "iat")) {
            if (have_iat++) return RR_LIC_STATUS_INVALID;
            size_t digits = strlen(value);
            if (digits < 9 || digits > 12) return RR_LIC_STATUS_INVALID;
            for (const char* d = value; *d; ++d)
                if (*d < '0' || *d > '9') return RR_LIC_STATUS_INVALID;
        } else if (!strcmp(key, "ord")) {
            if (have_ord++) return RR_LIC_STATUS_INVALID;
            unsigned char length = (unsigned char)strlen(value);
            if (length < 1 || length > 32) return RR_LIC_STATUS_INVALID;
            for (const char* d = value; *d; ++d)
                if (*d < 0x21 || *d > 0x7E) return RR_LIC_STATUS_INVALID;
        } else if (!strcmp(key, "name")) {
            if (have_name++) return RR_LIC_STATUS_INVALID;
            unsigned char length = (unsigned char)strlen(value);
            if (length < 1 || length > 32) return RR_LIC_STATUS_INVALID;
            for (const char* d = value; *d; ++d)
                if (*d < 0x20 || *d > 0x7E) return RR_LIC_STATUS_INVALID;
            strcpy_s(local_holder, sizeof(local_holder), value);
        } else {
            return RR_LIC_STATUS_INVALID;
        }
        cursor = semi ? semi + 1 : NULL;
    }
    if (!have_v || !have_mc || !have_plan || !have_iat) return RR_LIC_STATUS_INVALID;
    if (strcmp(mc, g_machine) != 0) return RR_LIC_STATUS_WRONG_PC;
    if (plan && plan_cap) strcpy_s(plan, plan_cap, local_plan);
    if (holder && holder_cap) strcpy_s(holder, holder_cap, local_holder);
    return RR_LIC_STATUS_ACTIVE;
}

/* Normalize whitespace out of a token or typed code. Returns length or -1. */
static int lic_clean_token(const char* raw, char* out, size_t cap) {
    size_t n = 0;
    if (!raw || !cap) return -1;
    for (const char* p = raw; *p; ++p) {
        if (*p == ' ' || *p == '\t' || *p == '\r' || *p == '\n') continue;
        if (n + 1 >= cap) { out[0] = 0; return -1; }
        out[n++] = *p;
    }
    out[n] = 0;
    return (int)n;
}

static int lic_is_friend_token_text(const char* tok) {
    char prefix[8];
    xs_dec(prefix, E_FRIEND_PREFIX, sizeof(E_FRIEND_PREFIX));
    return strncmp(tok, prefix, strlen(prefix)) == 0;
}

/* Build the machine-bound friend token RRF1.<machine id>.<hmac>. */
static int lic_make_friend_token(char* out, size_t cap) {
    unsigned char key[32], mac[32];
    char msg[64], mac_text[64], prefix[8];
    memset(mac, 0, sizeof(mac));
    lic_friend_key(key);
    xs_dec(prefix, E_FRIEND_PREFIX, sizeof(E_FRIEND_PREFIX));
    int mlen = _snprintf_s(msg, sizeof(msg), _TRUNCATE, "RRF1|%s", g_machine);
    int ok = mlen > 0 && lic_hmac_sha256(key, msg, (size_t)mlen, mac) &&
             b64u_encode(mac, 32, mac_text, sizeof(mac_text)) > 0 &&
             _snprintf_s(out, cap, _TRUNCATE, "%s%s.%s", prefix, g_machine, mac_text) > 0;
    SecureZeroMemory(key, sizeof(key));
    SecureZeroMemory(mac, sizeof(mac));
    return ok;
}

/* Verify a saved RRF1.<machine id>.<hmac> friend token. */
static int lic_check_friend_token(const char* raw) {
    char tok[160], prefix[8], expected[128];
    xs_dec(prefix, E_FRIEND_PREFIX, sizeof(E_FRIEND_PREFIX));
    size_t prefix_len = strlen(prefix);
    if (lic_clean_token(raw, tok, sizeof(tok)) < 0) return RR_LIC_STATUS_INVALID;
    if (strncmp(tok, prefix, prefix_len) != 0) return RR_LIC_STATUS_INVALID;
    const char* rest = tok + prefix_len;
    if (strlen(rest) != RR_LICENSE_CODE_LEN + 1 + 43 || rest[RR_LICENSE_CODE_LEN] != '.')
        return RR_LIC_STATUS_INVALID;
    char mc[RR_LICENSE_CODE_LEN + 1];
    memcpy(mc, rest, RR_LICENSE_CODE_LEN);
    mc[RR_LICENSE_CODE_LEN] = 0;
    if (strcmp(mc, g_machine) != 0) return RR_LIC_STATUS_WRONG_PC;
    if (!lic_make_friend_token(expected, sizeof(expected))) return RR_LIC_STATUS_INVALID;
    unsigned char diff = 0;
    for (size_t i = 0; tok[i] || expected[i]; ++i)
        diff |= (unsigned char)(tok[i] ^ expected[i]);
    return diff == 0 ? RR_LIC_STATUS_ACTIVE : RR_LIC_STATUS_INVALID;
}

/* Try a saved/typed value: RRF1 friend token or signed RR1 license key. */
static int lic_check_any(const char* raw, char* holder, size_t holder_cap,
                         char* plan, size_t plan_cap) {
    char clean[LIC_TOKEN_MAX + 1];
    if (lic_clean_token(raw, clean, sizeof(clean)) < 0) return RR_LIC_STATUS_INVALID;
    if (lic_is_friend_token_text(clean)) {
        int status = lic_check_friend_token(clean);
        if (status == RR_LIC_STATUS_ACTIVE) {
            if (plan && plan_cap) strcpy_s(plan, plan_cap, "full");
            if (holder && holder_cap) strcpy_s(holder, holder_cap, "Friend");
        }
        return status;
    }
    return lic_check_token(raw, holder, holder_cap, plan, plan_cap);
}

static int lic_ascii_to_wide(const char* src, wchar_t* dst, size_t cap) {
    size_t i = 0;
    for (; src[i] && i + 1 < cap; ++i) dst[i] = (wchar_t)(unsigned char)src[i];
    dst[i] = 0;
    return i > 0;
}

static int lic_appdata_dir(wchar_t* out, size_t cap) {
    wchar_t appdata[MAX_PATH];
    DWORD length = GetEnvironmentVariableW(L"APPDATA", appdata, _countof(appdata));
    if (!length || length >= _countof(appdata)) return 0;
    char dir_a[16];
    xs_dec(dir_a, E_ROBRUN_DIR, sizeof(E_ROBRUN_DIR));
    wchar_t dir_w[16];
    lic_ascii_to_wide(dir_a, dir_w, _countof(dir_w));
    return swprintf_s(out, cap, L"%ls\\%ls", appdata, dir_w) > 0;
}

static int lic_appdata_path(wchar_t* out, size_t cap) {
    wchar_t dir[MAX_PATH];
    if (!lic_appdata_dir(dir, _countof(dir))) return 0;
    char file_a[24];
    xs_dec(file_a, E_LICENSE_FILE, sizeof(E_LICENSE_FILE));
    wchar_t file_w[24];
    lic_ascii_to_wide(file_a, file_w, _countof(file_w));
    return swprintf_s(out, cap, L"%ls\\%ls", dir, file_w) > 0;
}

static int lic_exe_path(wchar_t* out, size_t cap) {
    wchar_t exe[MAX_PATH];
    DWORD length = GetModuleFileNameW(NULL, exe, _countof(exe));
    if (!length || length >= _countof(exe)) return 0;
    wchar_t* slash = wcsrchr(exe, L'\\');
    if (!slash) return 0;
    slash[1] = 0;
    char file_a[24];
    xs_dec(file_a, E_LICENSE_FILE, sizeof(E_LICENSE_FILE));
    wchar_t file_w[24];
    lic_ascii_to_wide(file_a, file_w, _countof(file_w));
    return swprintf_s(out, cap, L"%ls%ls", exe, file_w) > 0;
}

static int lic_read_text_file(const wchar_t* path, char* out, size_t cap) {
    HANDLE file = CreateFileW(path, GENERIC_READ,
                              FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE,
                              NULL, OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, NULL);
    if (file == INVALID_HANDLE_VALUE) return 0;
    LARGE_INTEGER size;
    int ok = 0;
    if (GetFileSizeEx(file, &size) && size.QuadPart > 0 && size.QuadPart < (LONGLONG)cap) {
        DWORD got = 0;
        if (ReadFile(file, out, (DWORD)size.QuadPart, &got, NULL) && got > 0 && got < cap) {
            out[got] = 0;
            ok = 1;
        }
    }
    CloseHandle(file);
    if (!ok) return 0;
    const unsigned char* bytes = (const unsigned char*)out;
    if ((unsigned char)bytes[0] == 0xEF && (unsigned char)bytes[1] == 0xBB && (unsigned char)bytes[2] == 0xBF)
        memmove(out, out + 3, strlen(out + 3) + 1);
    return 1;
}

static int lic_load_file(char* out, size_t cap) {
    wchar_t path[MAX_PATH];
    if (lic_appdata_path(path, _countof(path)) && lic_read_text_file(path, out, cap))
        return 1;
    if (lic_exe_path(path, _countof(path)) && lic_read_text_file(path, out, cap))
        return 1;
    return 0;
}

static void lic_refresh_locked(void) {
    int status = RR_LIC_STATUS_MISSING;
    char plan[16] = "";
    char holder[40] = "";
    if (lic_debugger_detected()) {
        status = RR_LIC_STATUS_DEBUGGER;
    } else {
        char raw[LIC_TOKEN_MAX + 64];
        if (lic_load_file(raw, sizeof(raw)))
            status = lic_check_any(raw, holder, sizeof(holder), plan, sizeof(plan));
    }
    g_status = status;
    if (status == RR_LIC_STATUS_ACTIVE) {
        strcpy_s(g_plan, sizeof(g_plan), plan);
        strcpy_s(g_holder, sizeof(g_holder), holder);
    } else {
        g_plan[0] = 0;
        g_holder[0] = 0;
    }
    lic_set_cells(status == RR_LIC_STATUS_ACTIVE);
}

static BOOL CALLBACK lic_init_once(PINIT_ONCE once, PVOID param, PVOID* context) {
    (void)once;
    (void)param;
    (void)context;
    InitializeCriticalSection(&g_cs);
    lic_build_machine_code(g_machine);
    for (int i = 0; i < LIC_CELLS; ++i) g_cells[i] = 0;
    g_last_refresh = (LONG)(GetTickCount() - LIC_REFRESH_MS);
    return TRUE;
}

static void lic_ensure(void) {
    InitOnceExecuteOnce(&g_once, lic_init_once, NULL, NULL);
}

const char* rr_license_machine_code(void) {
    lic_ensure();
    return g_machine;
}

int rr_license_valid(void) {
    lic_ensure();
    DWORD now = GetTickCount();
    if ((DWORD)(now - (DWORD)InterlockedCompareExchange(&g_last_refresh, 0, 0)) >= LIC_REFRESH_MS) {
        if (TryEnterCriticalSection(&g_cs)) {
            DWORD locked_now = GetTickCount();
            if ((DWORD)(locked_now - (DWORD)g_last_refresh) >= LIC_REFRESH_MS) {
                InterlockedExchange(&g_last_refresh, (LONG)locked_now);
                lic_refresh_locked();
            }
            LeaveCriticalSection(&g_cs);
        }
    }
    return lic_cells_ok();
}

int rr_license_init(void) {
    lic_ensure();
    EnterCriticalSection(&g_cs);
    InterlockedExchange(&g_last_refresh, (LONG)GetTickCount());
    lic_refresh_locked();
    LeaveCriticalSection(&g_cs);
    return g_status;
}

int rr_license_activate(const char* token) {
    lic_ensure();
    char holder[40] = "";
    char plan[16] = "";
    char clean[LIC_TOKEN_MAX + 1];
    if (lic_clean_token(token, clean, sizeof(clean)) < 0) return RR_LIC_STATUS_INVALID;

    int status = lic_check_any(clean, holder, sizeof(holder), plan, sizeof(plan));
    int friend_code = 0;
    if (status != RR_LIC_STATUS_ACTIVE) {
        /* Hidden friend code: matched against the salted hash only. */
        if (lic_is_friend_code(clean)) { status = RR_LIC_STATUS_ACTIVE; friend_code = 1; }
    }
    if (status != RR_LIC_STATUS_ACTIVE) return status;
    if (lic_debugger_detected()) return RR_LIC_STATUS_DEBUGGER;

    /* Signed keys are stored as-is; friend codes are never written - only the
     * machine-bound RRF1 token derived from them. */
    char save[LIC_TOKEN_MAX + 1];
    const char* to_write = clean;
    if (friend_code || lic_is_friend_token_text(clean)) {
        if (!lic_make_friend_token(save, sizeof(save))) return RR_LIC_STATUS_INVALID;
        to_write = save;
    }
    size_t n = strlen(to_write);

    wchar_t dir[MAX_PATH], path[MAX_PATH], temp[MAX_PATH + 24];
    if (!lic_appdata_dir(dir, _countof(dir)) || !lic_appdata_path(path, _countof(path)))
        return RR_LIC_STATUS_IO;
    CreateDirectoryW(dir, NULL);
    if (swprintf_s(temp, _countof(temp), L"%ls.%lu.tmp", path, (unsigned long)GetCurrentProcessId()) < 0)
        return RR_LIC_STATUS_IO;
    HANDLE file = CreateFileW(temp, GENERIC_WRITE, 0, NULL, CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, NULL);
    if (file == INVALID_HANDLE_VALUE) return RR_LIC_STATUS_IO;
    DWORD written = 0;
    BOOL ok = WriteFile(file, to_write, (DWORD)n, &written, NULL) && written == (DWORD)n;
    if (ok) FlushFileBuffers(file);
    CloseHandle(file);
    if (!ok || !MoveFileExW(temp, path, MOVEFILE_REPLACE_EXISTING | MOVEFILE_WRITE_THROUGH)) {
        DeleteFileW(temp);
        return RR_LIC_STATUS_IO;
    }

    EnterCriticalSection(&g_cs);
    InterlockedExchange(&g_last_refresh, (LONG)GetTickCount());
    lic_refresh_locked();
    int result = g_status;
    LeaveCriticalSection(&g_cs);
    return result;
}

void rr_license_info(RR_LICENSE_INFO* out) {
    if (!out) return;
    memset(out, 0, sizeof(*out));
    out->valid = rr_license_valid() ? 1 : 0;
    lic_ensure();
    EnterCriticalSection(&g_cs);
    out->status = g_status;
    strcpy_s(out->machine, sizeof(out->machine), g_machine);
    strcpy_s(out->plan, sizeof(out->plan), g_plan);
    strcpy_s(out->holder, sizeof(out->holder), g_holder);
    LeaveCriticalSection(&g_cs);
}

const char* rr_license_status_key(int status) {
    switch (status) {
        case RR_LIC_STATUS_ACTIVE: return "active";
        case RR_LIC_STATUS_INVALID: return "invalid";
        case RR_LIC_STATUS_WRONG_PC: return "wrong_pc";
        case RR_LIC_STATUS_DEBUGGER: return "debugger";
        case RR_LIC_STATUS_IO: return "io";
        default: return "missing";
    }
}

const char* rr_license_status_message(int status) {
    switch (status) {
        case RR_LIC_STATUS_ACTIVE: return "License activated - Full Access";
        case RR_LIC_STATUS_INVALID: return "That license key is not valid. Copy the complete key and try again.";
        case RR_LIC_STATUS_WRONG_PC: return "That key is bound to a different PC. Send this Machine ID to the seller for a new key.";
        case RR_LIC_STATUS_DEBUGGER: return "Activation blocked: a debugger or tampering tool was detected.";
        case RR_LIC_STATUS_IO: return "The key is valid but could not be saved to %APPDATA%\\RobRun.";
        default: return "No license key found. Paste the license.key you received after purchase.";
    }
}
