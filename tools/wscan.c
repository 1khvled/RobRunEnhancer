#include <windows.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include "rr_mem.h"
#include "rr_unity.h"
static uint8_t buf[0x10000];
static int scan_range(uint64_t base,uint64_t size,uint64_t kworld,uint64_t kchar,int *hits,int *good){
    for(uint64_t a=base;a<base+size;a+=sizeof(buf)){
        size_t n=(size_t)((base+size-a)<sizeof(buf)?(base+size-a):sizeof(buf));
        if(!rr_read(a,buf,n)) continue;
        for(size_t i=0;i+8<=n;i+=8){
            uint64_t v; memcpy(&v,buf+i,8);
            if(v!=kworld) continue;
            uint64_t w=a+i; (*hits)++;
            uint64_t dict=rr_u64(w+0x18);
            char dn[64]={0}; int dnok=0;
            if(dict){ uint64_t dk=rr_u64(dict); if(dk && u_class_name(dk,dn,sizeof(dn))) dnok=1; }
            if(*hits<=40) printf("hit w=%llx dict=%llx dcls=%s\n",(unsigned long long)w,(unsigned long long)dict,dnok?dn:"-");
            if(dict){
                uint64_t ent=0; int nn=0,stride=0;
                if(u_dict(dict,&nn,&ent,&stride) && stride==0x18 && nn>=0 && nn<4096){
                    int live=0;
                    for(int k=0;k<nn;k++){
                        uint64_t obj=rr_u64(ent+(uint64_t)k*stride+0x10);
                        if(!PL(obj)) continue;
                        if(rr_u64(obj)==kchar) live++;
                    }
                    if(live){ (*good)++; printf("  GOOD w=%llx n=%d live=%d\n",(unsigned long long)w,nn,live); }
                    else if(*hits<=40) printf("  dict n=%d live=0\n",nn);
                } else if(*hits<=40) printf("  u_dict FAIL n=%d stride=%x\n",nn,stride);
            }
        }
    }
    return 0;
}
int main(int argc,char**argv){
    SetConsoleOutputCP(CP_UTF8);
    if(!rr_drv_open()){printf("open fail %lu\n",GetLastError());return 1;}
    if(!rr_attach("ROB RUN.exe")){printf("no game\n");return 2;}
    uint64_t kworld=0x1f7b2c58fb0ULL, kchar=0x1f7b2cba5d0ULL;
    if(argc>1) kworld=strtoull(argv[1],0,16);
    if(argc>2) kchar=strtoull(argv[2],0,16);
    DWORD t0=GetTickCount(); int hits=0,good=0; int nreg=0;
    uint64_t a=0x10000, hi=0x7FFFFFFFFFFFULL;
    while(a<hi){
        RR_REGION r;
        if(!rr_query_region(a,&r)){ a+=0x10000; continue; }
        if(r.size==0) break;
        if(r.state==0x1000 && r.size>=0x1000 && (r.protect&0xEE)){
            nreg++;
            scan_range(r.base,r.size,kworld,kchar,&hits,&good);
        }
        uint64_t nx=r.base+r.size; if(nx<=a) break; a=nx;
    }
    printf("regions=%d hits=%d good=%d ms=%lu\n",nreg,hits,good,(unsigned long)(GetTickCount()-t0));
    rr_drv_close();
    return good?0:3;
}
