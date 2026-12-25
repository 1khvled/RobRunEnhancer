#include <windows.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include "rr_mem.h"
static uint8_t buf[0x10000];
static uint64_t ru64(uint64_t a){uint64_t v=0; if(!rr_read(a,&v,8)) return 0; return v;}
static int rstr(uint64_t a,char*out,int n){out[0]=0; if(!rr_read(a,out,n-1)) return 0; out[n-1]=0; return 1;}
static void findpat(uint64_t lo,uint64_t hi,const char*pat,uint64_t*out,int max,int*count){
    int pl=(int)strlen(pat)+1; *count=0;
    for(uint64_t a=lo;a<hi;a+=sizeof(buf)){
        size_t sz=(size_t)((hi-a)<sizeof(buf)?(hi-a):sizeof(buf));
        if(!rr_read(a,buf,sz)) continue;
        for(size_t i=0;i+pl<=sz && *count<max;i++){
            if(memcmp(buf+i,pat,pl)==0) out[(*count)++]=a+i;
        }
    }
}
int main(int argc,char**argv){
    SetConsoleOutputCP(CP_UTF8);
    if(!rr_drv_open()){printf("open fail %lu\n",GetLastError());return 1;}
    if(!rr_attach("ROB RUN.exe")){printf("no game\n");return 2;}
    printf("pid=%lu image=%llx\n",(unsigned long)g_rr_pid,(unsigned long long)rr_image_base());
    uint64_t lo=0x24a20000000ULL, hi=lo+0x10000000ULL;
    if(argc>2){lo=strtoull(argv[1],0,16);hi=lo+strtoull(argv[2],0,16);}
    uint64_t kchar=0x24a22cba5d0ULL;
    uint64_t namep=ru64(kchar+0x10); char nm[64]; rstr(namep,nm,64);
    printf("kchar=%llx namep=%llx name=%s\n",(unsigned long long)kchar,(unsigned long long)namep,nm);
    uint64_t hits[32]; int nh=0;
    findpat(lo,hi,"pkl",hits,32,&nh);
    printf("pkl string hits=%d in [%llx,%llx]\n",nh,(unsigned long long)lo,(unsigned long long)hi);
    for(int i=0;i<nh && i<10;i++) printf("  str %llx prev=%016llx next=%016llx\n",(unsigned long long)hits[i],(unsigned long long)ru64(hits[i]-8),(unsigned long long)ru64(hits[i]+8));
    rr_drv_close();
    return 0;
}