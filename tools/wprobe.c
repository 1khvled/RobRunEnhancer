#include <windows.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include "rr_mem.h"
#include "rr_unity.h"
int main(int argc,char**argv){
    SetConsoleOutputCP(CP_UTF8);
    if(argc<2){printf("usage: wprobe <worldaddr> [charclass]\n");return 1;}
    if(!rr_drv_open()){printf("open fail %lu\n",GetLastError());return 1;}
    if(!rr_attach("ROB RUN.exe")){printf("no game\n");return 2;}
    uint64_t w=strtoull(argv[1],0,16);
    uint64_t kchar=argc>2?strtoull(argv[2],0,16):0;
    uint64_t wk=rr_u64(w); char wn[64]={0}; if(wk) u_class_name(wk,wn,sizeof(wn));
    printf("world=%llx klass=%llx %s\n",(unsigned long long)w,(unsigned long long)wk,wn);
    for(int off=0;off<0x140;off+=8){
        uint64_t v=rr_u64(w+off); if(!v) continue;
        char cn[64]={0}; int ok=0; if(v>=0x10000){ uint64_t c=rr_u64(v); if(c&&u_class_name(c,cn,sizeof(cn))) ok=1; }
        printf(" +%03x = %llx %s%s\n",off,(unsigned long long)v,ok?"->":"",ok?cn:"");
    }
    uint64_t dict=rr_u64(w+0x18), ent=0; int n=0,stride=0;
    printf("dict=%llx\n",(unsigned long long)dict);
    if(u_dict(dict,&n,&ent,&stride)){
        printf("dict n=%d stride=%x entries=%llx\n",n,stride,(unsigned long long)ent);
        for(int k=0;k<n && k<40;k++){
            uint8_t row[0x18]; if(!rr_read(ent+(uint64_t)k*stride,row,sizeof(row))) break;
            int32_t key; uint64_t obj; memcpy(&key,row+8,4); memcpy(&obj,row+0x10,8);
            uint64_t c=PL(obj)?rr_u64(obj):0; char cn[64]={0}; if(c) u_class_name(c,cn,sizeof(cn));
            printf("  [%d] key=%d obj=%llx cls=%llx %s match=%d\n",k,key,(unsigned long long)obj,(unsigned long long)c,cn,c==kchar);
            if(PL(obj)){
                printf("      fields:");
                for(int off=0;off<0x40;off+=8) printf(" %llx",(unsigned long long)rr_u64(obj+off));
                printf("\n");
            }
        }
    } else printf("u_dict fail\n");
    rr_drv_close(); return 0;
}
