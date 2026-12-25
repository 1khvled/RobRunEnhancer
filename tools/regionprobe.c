#include <windows.h>
#include <stdio.h>
#include <stdint.h>
#include "rr_mem.h"
int main(void) {
    SetConsoleOutputCP(CP_UTF8);
    if (!rr_drv_open()) { printf("driver open failed err=%lu\n", GetLastError()); return 1; }
    if (!rr_attach("ROB RUN.exe")) { printf("game not found\n"); return 2; }
    printf("pid=%lu image=%llx\n", (unsigned long)g_rr_pid, (unsigned long long)rr_image_base());
    uint64_t a = 0x10000, hi = 0x7FFFFFFFFFFFULL;
    int n = 0; unsigned long long total = 0;
    while (a < hi) {
        RR_REGION r;
        if (!rr_query_region(a, &r)) { a += 0x10000; continue; }
        if (r.size == 0) break;
        if (r.state == 0x1000 && r.size >= 0x1000 && (r.protect & 0xEE)) {
            total += r.size; n++;
            if (r.size >= (1ULL<<27) || n <= 8 || (r.base <= 0x24a22cba5d0ULL && r.base + r.size > 0x24a22cba5d0ULL))
                printf("%d base=%llx size=0x%llx prot=0x%x type=0x%x\n", n, (unsigned long long)r.base, (unsigned long long)r.size, r.protect, r.type);
        }
        uint64_t next = r.base + r.size; if (next <= a) break; a = next;
    }
    printf("regions=%d total=%llu MB\n", n, total >> 20);
    rr_drv_close();
    return 0;
}