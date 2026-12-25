#include <windows.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
#include "rr_mem.h"
#include "rr_unity.h"
static uint64_t kname(uint64_t k){ char nm[96]; if(!k) return 0; if(!u_class_name(k,nm,sizeof(nm))) return 0; printf(" [%s]",nm); return 1; }
int main(int argc,char**argv){
    SetConsoleOutputCP(CP_UTF8);
    if(!rr_drv_open()){printf("open fail %lu\n",GetLastError());return 1;}
    if(!rr_attach("ROB RUN.exe")){printf("no game\n");return 2;}
    printf("pid=%lu image=%llx\n",(unsigned long)g_rr_pid,(unsigned long long)rr_image_base());
    for(int i=1;i<argc;i++){
        uint64_t a=strtoull(argv[i],0,16);
        uint64_t k=rr_u64(a);
        printf("ADDR %llx: klass=%llx",(unsigned long long)a,(unsigned long long)k); kname(k); printf("\n");
        // dump first 0x30 qwords compactly
        for(int off=0;off<0x300;off+=8){
            uint64_t v=rr_u64(a+off);
            if(!v) continue;
            // print pointers that look like heap addresses or small ints
            printf("  +0x%03x = %llx",off,(unsigned long long)v);
            if(v>=0x10000ULL){ uint64_t kk=rr_u64(v); char nm[64]; if(kk && u_class_name(kk,nm,sizeof(nm))) printf(" ->%s",nm); }
            printf("\n");
        }
    }
    rr_drv_close(); return 0;
}