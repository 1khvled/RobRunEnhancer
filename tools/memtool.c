/* memtool.c - diagnostic memory scanner using the RobRun driver transport. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
#include "rr_mem.h"

#define CHUNK 0x10000u
static uint8_t buf[CHUNK];

static int region_ok(const RR_REGION* r) {
    return r->state == 0x1000 && r->size >= 0x1000 && (r->protect & 0xEE) && !(r->protect & 0x100);
}
static void hexdump(const uint8_t* p, int n) {
    for (int i = 0; i < n; i++) printf("%02x%s", p[i], (i % 16 == 15) ? "\n" : " ");
    if (n % 16) printf("\n");
}
static void save_file(const char* path, const uint8_t* data, size_t n) {
    FILE* f = fopen(path, "wb");
    if (!f) { printf("cannot write %s\n", path); return; }
    fwrite(data, 1, n, f);
    fclose(f);
    printf("wrote %s (%zu bytes)\n", path, n);
}

int main(int argc, char** argv) {
    SetConsoleOutputCP(CP_UTF8);
    if (!rr_drv_open()) { printf("driver open failed (err %lu)\n", GetLastError()); return 1; }
    if (!rr_attach("ROB RUN.exe")) { printf("ROB RUN.exe not found\n"); return 2; }
    printf("pid=%lu image=%llx\n", (unsigned long)g_rr_pid, (unsigned long long)rr_image_base());
    for (int m = 0; m < 2; ++m) {
        const char* name = m == 0 ? "GameAssembly.dll" : "UnityPlayer.dll";
        uint64_t base = 0; uint32_t size = 0;
        if (rr_module(name, &base, &size)) printf("%s base=%llx size=0x%x\n", name, (unsigned long long)base, size);
        else printf("%s not found\n", name);
    }

    int mode = argc > 1 && !strcmp(argv[1], "strings") ? 1 : 0;
    if (mode == 1) {
        /* search for ASCII needle argv[2] */
        const char* needle = argc > 2 ? argv[2] : "BattleCharacterModel";
        size_t nl = strlen(needle);
        int hits = 0;
        uint64_t a = 0x10000, hi = 0x7FFFFFFFFFFFULL;
        while (a < hi && hits < 40) {
            RR_REGION r;
            if (!rr_query_region(a, &r)) { a += CHUNK; continue; }
            if (r.size == 0) break;
            if (region_ok(&r)) {
                for (uint64_t off = 0; off < r.size && hits < 40; off += CHUNK) {
                    size_t n = (size_t)((r.size - off) < CHUNK ? (r.size - off) : CHUNK);
                    if (!rr_read(r.base + off, buf, n)) continue;
                    for (size_t i = 0; i + nl <= n && hits < 40; i++) {
                        if (memcmp(buf + i, needle, nl) == 0) {
                            printf("HIT %llx region=%llx+%llx prot=0x%x\n", (unsigned long long)(r.base + off + i), (unsigned long long)r.base, (unsigned long long)r.size, r.protect);
                            uint8_t around[96];
                            if (rr_read(r.base + off + i - 32, around, sizeof(around))) hexdump(around, 96);
                            hits++;
                        }
                    }
                }
            }
            uint64_t next = r.base + r.size; if (next <= a) break; a = next;
        }
        printf("hits=%d\n", hits);
        return 0;
    }

    int regions = 0, found = 0; uint64_t total = 0;
    uint64_t hit = 0, hit_region = 0, hit_rsize = 0;
    uint64_t a = 0x10000, hi = 0x7FFFFFFFFFFFULL;
    while (a < hi) {
        RR_REGION r;
        if (!rr_query_region(a, &r)) { a += CHUNK; continue; }
        if (r.size == 0) break;
        if (region_ok(&r)) {
            regions++; total += r.size;
            for (uint64_t off = 0; off < r.size; off += CHUNK) {
                size_t n = (size_t)((r.size - off) < CHUNK ? (r.size - off) : CHUNK);
                if (!rr_read(r.base + off, buf, n)) continue;
                for (size_t i = 0; i + 4 <= n; i++) {
                    if (buf[i] == 0xAF && buf[i+1] == 0x1B && buf[i+2] == 0xB1 && buf[i+3] == 0xFA) {
                        if (found < 8) {
                            printf("MAGIC at %llx (region %llx size 0x%llx off 0x%llx prot=0x%x)\n",
                                   (unsigned long long)(r.base + off + i), (unsigned long long)r.base,
                                   (unsigned long long)r.size, (unsigned long long)(off + i), r.protect);
                            uint8_t hdr[128];
                            if (rr_read(r.base + off + i, hdr, sizeof(hdr))) hexdump(hdr, 128);
                        }
                        if (!found) { hit = r.base + off + i; hit_region = r.base; hit_rsize = r.size; }
                        found++;
                    }
                }
            }
        }
        uint64_t next = r.base + r.size; if (next <= a) break; a = next;
    }
    printf("regions=%d total=%llu MB found=%d\n", regions, (unsigned long long)(total >> 20), found);
    if (hit && argc > 1 && !strcmp(argv[1], "dump")) {
        /* dump from the region containing the magic start to its end */
        uint64_t start = hit_region;
        size_t sz = (size_t)hit_rsize;
        if (sz > 0x8000000u) sz = 0x8000000u;
        uint8_t* out = (uint8_t*)malloc(sz);
        if (out) {
            size_t got = 0;
            for (uint64_t off = 0; off < sz; ) {
                size_t n = (size_t)((sz - off) < CHUNK ? (sz - off) : CHUNK);
                if (rr_read(start + off, out + off, n)) got += n;
                off += n;
            }
            printf("dumped region %llx size 0x%zx magic_off=0x%llx readable=%zu\n", (unsigned long long)start, sz, (unsigned long long)(hit - start), got);
            save_file(argc > 2 ? argv[2] : "C:\\Users\\Abdelli\\Projects\\RobRunEnhancer\\recon\\metadata_region.bin", out, sz);
            free(out);
        }
    }
    rr_drv_close();
    return 0;
}
