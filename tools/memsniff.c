#include <windows.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
#include "rr_mem.h"
static uint64_t g_lo,g_hi; static const char* g_pat; static int g_plen; static volatile LONG g_nhits; static uint64_t g_hits[64];
static DWORD WINAPI worker(LPVOID p){
    uintptr_t idx=(uintptr_t)p; int nt=16;
    static __declspec(thread) uint8_t buf[0x10000];
    for(uint64_t a=g_lo;a<g_hi;a+=0x10000ULL*nt){
        uint64_t pos=a+(uint64_t)idx*0x10000ULL;
        if(pos>=g_hi) break;
        size_t n=(size_t)((g_hi-pos)<0x10000?(g_hi-pos):0x10000);
        if(!rr_read(pos,buf,n)) continue;
        for(size_t i=0;i+n>0 && i+(size_t)g_plen<=n;i++){
            if(memcmp(buf+i,g_pat,(size_t)g_plen)==0){ LONG k=InterlockedIncrement(&g_nhits)-1; if(k<64) g_hits[k]=pos+i; }
        }
    }
    return 0;
}
static int scan(uint64_t lo,uint64_t hi){
    g_lo=lo; g_hi=hi; g_nhits=0;
    HANDLE th[16]; for(int i=0;i<16;i++) th[i]=CreateThread(NULL,0,worker,(LPVOID)(uintptr_t)i,0,NULL);
    WaitForMultipleObjects(16,th,TRUE,INFINITE); for(int i=0;i<16;i++) CloseHandle(th[i]);
    return g_nhits;
}
int main(int argc,char**argv){
    SetConsoleOutputCP(CP_UTF8);
    if(!rr_drv_open()){printf("open fail %lu\n",GetLastError());return 1;}
    if(!rr_attach("ROB RUN.exe")){printf("no game\n");return 2;}
    printf("pid=%lu image=%llx\n",(unsigned long)g_rr_pid,(unsigned long long)rr_image_base());
    const char* pat = argc>1?argv[1]:"sqq"; g_pat=pat; g_plen=(int)strlen(pat)+1;
    int only=argc>3?1:0; uint64_t onlylo=only?strtoull(argv[2],0,16):0, onlyhi=only?onlylo+strtoull(argv[3],0,16):0;
    uint64_t a=0x10000, hi=0x7FFFFFFFFFFFULL; int nreg=0;
    while(a<hi){
        RR_REGION r; if(!rr_query_region(a,&r)){a+=0x10000;continue;}
        if(r.size==0) break;
        if(r.state==0x1000 && r.size>=(1ULL<<20) && (r.protect&0xEE)){
            if(!only || (r.base>=onlylo && r.base<onlyhi)){
                DWORD t0=GetTickCount();
                int h=scan(r.base,r.base+r.size);
                DWORD dt=GetTickCount()-t0;
                printf("R%d base=%llx size=0x%llx type=0x%x hits=%d ms=%lu\n",nreg,(unsigned long long)r.base,(unsigned long long)r.size,r.type,h,(unsigned long)dt);
                for(int i=0;i<h && i<4;i++) printf("   hit %llx\n",(unsigned long long)g_hits[i]);
                fflush(stdout);
            }
        }
        uint64_t next=r.base+r.size; if(next<=a) break; a=next; nreg++;
    }
    rr_drv_close(); return 0;
}